"""Landscape documentary engine (1920x1080, 24 fps) for the channel's long-form videos.

A film is a list of Beats. Each Beat has narration (spoken by a deep narrator) and one or more
Shots that share the beat's time: archival photos with slow Ken Burns moves, real archival film
clips, and drawn cards (chapter titles, transcript quotes, big numbers, maps/diagrams).
Everything is rendered in parallel chunks, then encoded to fit under GitHub's 100 MB file limit.

Only public-domain or freely licensed media may be used (see engine/archive.py); every photo and
clip shows a small source credit, and the description lists them all.
"""
import math, os, subprocess, re, hashlib, json, shutil, sys, tempfile
from multiprocessing import Pool
import numpy as np
import cairo
import soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import tts, SR, clamp, ease, lerp, hexc, sfx_boom, sfx_whoosh, sfx_rumble, _smooth  # noqa: E402

W, H, FPS = 1920, 1080, 24
VW, VH = W, H                 # the current drawing viewport (half the frame inside a split shot)
XF = 0.7                      # cross-dissolve between shots, seconds
SERIF, SANS, MONO = "Playfair Display", "Inter", "JetBrains Mono"
NARRATOR = ("am_fenrir", 0.92, 0.93)   # voice, Kokoro speed, pitch factor (<1 = deeper and a touch slower)

# ---------------------------------------------------------------- narration voice
def deep_voice(text, voice=None, speed=None, pitch=None):
    v, s, p = NARRATOR
    v, s, p = voice or v, speed or s, pitch or p
    a = tts(text, v, s)
    if p != 1.0:                                  # resample: lower pitch + formants, slightly slower
        n = int(len(a)/p); a = np.interp(np.arange(n)*p, np.arange(len(a)), a).astype(np.float32)
    # warmth: gentle low-shelf boost around the chest register
    a = fft_eq(a, lambda f: 1 + 0.45/(1 + (f/220.0)**2) - 0.15/(1 + (6500.0/np.maximum(f, 1))**2))
    return (a/(np.abs(a).max() + 1e-6)*0.92).astype(np.float32)

def fft_eq(x, gain):
    """Zero-phase EQ in the frequency domain. gain(freqs_hz) -> linear gain."""
    n = len(x); X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1/SR)
    return np.fft.irfft(X*gain(f), n).astype(np.float32)

def radio(a):
    """Air-to-ground radio colour for transcript readings: band-pass, a little crunch and hiss."""
    b = fft_eq(a, lambda f: 1/(1 + (300.0/np.maximum(f, 1))**4) / (1 + (f/2800.0)**4))
    b = np.tanh(b/(np.abs(b).max() + 1e-6)*2.2)
    rnd = np.random.default_rng(3); b = b + rnd.standard_normal(len(b)).astype(np.float32)*0.012
    return (b/(np.abs(b).max() + 1e-6)*0.75).astype(np.float32)

def split_sentences(text):
    parts = re.split(r'(?<=[.!?…])\s+(?=[A-Z0-9"“‘(])', text.strip())
    return [p for p in parts if p.strip()]

# ---------------------------------------------------------------- shots
class Shot:
    def __init__(self, kind, w=1.0, **kw):
        self.kind, self.w, self.kw = kind, w, kw

def photo(key, w=1.0, z=(1.0, 1.12), p0=(0.5, 0.5), p1=None, fit=None, credit="NASA"):
    """Archival still. z: zoom start/end. p0/p1: focus point (0..1 of the image) at start/end."""
    return Shot("photo", w, key=key, z=z, p0=p0, p1=p1 or p0, fit=fit, credit=credit)

def clip(path, t0, w=1.0, speed=1.0, gain=0.0, z=(1.0, 1.06), credit="NASA archival film, 1970", crop=None):
    """Real archival footage from t0 seconds. gain: how loud its own soundtrack plays under the narration.
    crop: (x, y, w, h) fraction of the source frame to keep (e.g. to cut off a burned-in caption)."""
    return Shot("clip", w, path=path, t0=t0, speed=speed, gain=gain, z=z, credit=credit, crop=crop)

def draw(fn, w=1.0, credit=None):
    """Drawn shot: fn(ctx, t, dur) paints the viewport (docu.VW x docu.VH; the full frame unless inside a split)."""
    return Shot("draw", w, fn=fn, credit=credit)

def anim(fn, w=1.0):
    """Our own animated reconstruction (see docu_anim.py), labelled as such on screen."""
    return Shot("draw", w, fn=fn, credit="Animated reconstruction", label="ANIMATED RECONSTRUCTION")

def split(left, right, w=1.0, credit=None):
    """Two shots side by side, e.g. split(clip(...), anim(...)): archive on one side, our animation on the other."""
    cr = credit or " · ".join(x for x in (_side_credit(left, "Left"), _side_credit(right, "Right")) if x)
    return Shot("split", w, a=left, b=right, credit=cr)

def _side_credit(sh, side):
    if sh.kind == "photo": return f"{side}: photo, {sh.kw['credit']}"
    if sh.kind == "clip": return f"{side}: {sh.kw['credit']}"
    return f"{side}: {sh.kw.get('credit') or 'illustration'}"

class Beat:
    def __init__(self, text="", shots=(), pause=0.55, lead=0.0, hold=None, lower=None, tag=None,
                 mood=None, sfx=None, quote=None):
        """text: narration ('' for a silent, music/footage-only beat; then give hold seconds).
        lower: (title, subtitle) lower-third shown at the start.  tag: small top-left label (e.g. a clock).
        mood: 'calm' | 'tense' | 'dread' | 'hope' music colour from this beat on.
        sfx: [(seconds, 'boom'|'whoosh'|'rumble', gain)].  quote: (who, line) read over radio before the narration."""
        self.text, self.shots, self.pause, self.lead, self.hold = text, list(shots), pause, lead, hold
        self.lower, self.tag, self.mood, self.sfx, self.quote = lower, tag, mood, sfx or [], quote

# ---------------------------------------------------------------- image cache (per process)
_IMG = {}
def load_image(path, fit_bg=False):
    key = (path, fit_bg)
    if key in _IMG: return _IMG[key]
    from PIL import Image, ImageFilter, ImageEnhance
    im = Image.open(path).convert("RGB")
    if max(im.size) > 2600: im.thumbnail((2600, 2600))
    if fit_bg:
        im = im.resize((W//4, int(W//4*im.height/im.width)))
        im = im.filter(ImageFilter.GaussianBlur(12)); im = ImageEnhance.Brightness(im).enhance(0.45)
    a = np.array(im.convert("RGBA"))[:, :, [2, 1, 0, 3]].copy()      # -> BGRA (cairo ARGB32 little-endian)
    s = cairo.ImageSurface.create_for_data(memoryview(a), cairo.FORMAT_ARGB32, im.width, im.height)
    _IMG[key] = (s, a); return _IMG[key]

def paint_image(ctx, s, cx, cy, scale, alpha=1.0):
    ctx.save(); ctx.translate(VW/2, VH/2); ctx.scale(scale, scale); ctx.translate(-cx, -cy)
    ctx.set_source_surface(s, 0, 0); ctx.get_source().set_filter(cairo.FILTER_GOOD)
    ctx.paint_with_alpha(alpha) if alpha < 1 else ctx.paint(); ctx.restore()

def draw_photo(ctx, sh, u, assets):
    kw = sh.kw; path = os.path.join(assets, kw["key"] + ".jpg")
    s, _ = load_image(path); iw, ih = s.get_width(), s.get_height()
    fit = kw["fit"] if kw["fit"] is not None else (iw/ih < 1.15)
    k = ease(u)*0.85 + u*0.15
    z = lerp(kw["z"][0], kw["z"][1], k)
    if fit:
        bg, _ = load_image(path, fit_bg=True)
        sc = max(VW/bg.get_width(), VH/bg.get_height())*1.05
        paint_image(ctx, bg, bg.get_width()/2, bg.get_height()/2, sc)
        base = min(VW/iw, VH/ih)*0.94
    else:
        base = max(VW/iw, VH/ih)
    sc = base*z
    fx = lerp(kw["p0"][0], kw["p1"][0], k); fy = lerp(kw["p0"][1], kw["p1"][1], k)
    cx, cy = fx*iw, fy*ih
    if not fit:   # keep the frame covered
        hw, hh = VW/2/sc, VH/2/sc
        cx = clamp(cx, hw, iw - hw); cy = clamp(cy, hh, ih - hh)
    else:
        cx = lerp(iw/2, cx, 0.35); cy = lerp(ih/2, cy, 0.35)
        ctx.save(); ctx.set_source_rgba(0, 0, 0, 0.5)
        ctx.rectangle(VW/2 - cx*sc + 8, VH/2 - cy*sc + 10, iw*sc, ih*sc); ctx.fill(); ctx.restore()
    paint_image(ctx, s, cx, cy, sc)

# ---------------------------------------------------------------- video clips (ffmpeg -> raw BGRA frames)
class Decoder:
    def __init__(self, sh, local_start):
        kw = sh.kw; self.sh = sh; self.i0 = int(round(local_start*FPS)); self.i = self.i0 - 1; self.frame = None
        t0 = kw["t0"] + local_start*kw["speed"]
        crop = ""
        if kw.get("crop"):
            x, y, w, h = kw["crop"]; crop = f"crop=iw*{w}:ih*{h}:iw*{x}:ih*{y},"
        vf = (f"{crop}setpts=PTS/{kw['speed']},fps={FPS},split[a][b];"
              f"[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:2,eq=brightness=-0.22[bg];"
              f"[b]scale=-2:{H}:flags=lanczos,eq=contrast=1.05:saturation=0.92[fg];[bg][fg]overlay=(W-w)/2:0,format=bgra")
        self.p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-ss", f"{t0:.3f}", "-i", kw["path"], "-an",
                                   "-filter_complex", vf, "-f", "rawvideo", "-pix_fmt", "bgra", "-"],
                                  stdout=subprocess.PIPE, bufsize=W*H*4*2)
    def get(self, local_t):
        want = max(self.i0, int(local_t*FPS + 1e-6))
        while self.i < want:
            buf = self.p.stdout.read(W*H*4)
            if len(buf) < W*H*4: break                 # clip ran out: hold the last frame
            self.frame = bytearray(buf); self.i += 1
        if self.frame is None: self.frame = bytearray(W*H*4)
        return cairo.ImageSurface.create_for_data(self.frame, cairo.FORMAT_ARGB32, W, H)
    def close(self):
        try: self.p.kill()
        except Exception: pass

def draw_clip(ctx, sh, lt, u, decs, key):
    d = decs.get(key)
    if d is None: d = decs[key] = Decoder(sh, lt)
    surf = d.get(lt)
    z = lerp(sh.kw["z"][0], sh.kw["z"][1], u)*(1.0 if VW == W else 1.12)
    ctx.save(); ctx.translate(VW/2, VH/2); ctx.scale(z, z); ctx.translate(-W/2, -H/2)
    ctx.set_source_surface(surf, 0, 0); ctx.paint(); ctx.restore()

# ---------------------------------------------------------------- text + overlays
def txt(ctx, s, x, y, size, color="#ffffff", font=SANS, bold=False, align="left", alpha=1.0, spacing=0.0):
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    if spacing:
        widths = [ctx.text_extents(c).x_advance + spacing for c in s]; tw = sum(widths) - spacing
    else:
        tw = ctx.text_extents(s).x_advance
    x0 = x - tw/2 if align == "center" else (x - tw if align == "right" else x)
    r, g, b, a = hexc(color, alpha); ctx.set_source_rgba(r, g, b, a)
    if spacing:
        cx = x0
        for c, wd in zip(s, widths): ctx.move_to(cx, y); ctx.show_text(c); cx += wd
    else:
        ctx.move_to(x0, y); ctx.show_text(s)
    return tw

def wrap(ctx, s, size, font, maxw, bold=False):
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size); lines, cur = [], ""
    for w in s.split():
        t = (cur + " " + w).strip()
        if ctx.text_extents(t).x_advance > maxw and cur: lines.append(cur); cur = w
        else: cur = t
    if cur: lines.append(cur)
    return lines

def lower_third(ctx, t, title, sub, dur=5.5):
    if t > dur + 0.8: return
    a = clamp(t/0.6)*clamp((dur + 0.8 - t)/0.8)
    x, y = 120, H - 190
    ln = ease(clamp((t - 0.1)/0.7))
    ctx.set_source_rgba(1, 1, 1, 0.85*a); ctx.rectangle(x, y - 46, 4, 92*ln); ctx.fill()
    txt(ctx, title.upper(), x + 26, y - 8, 34, "#ffffff", SANS, True, alpha=a, spacing=3)
    txt(ctx, sub, x + 26, y + 34, 27, "#d8d2c4", SANS, alpha=a*clamp((t - 0.35)/0.6))

def corner_tag(ctx, t, s, total):
    a = clamp(t/0.5)*clamp((total - t)/0.5)
    txt(ctx, s, 80, 92, 30, "#f3e7c9", MONO, alpha=0.9*a)

def credit_tag(ctx, s, a):
    txt(ctx, s, W - 60, H - 46, 19, "#ffffff", SANS, align="right", alpha=0.55*a)

_VIG = None
def vignette(ctx):
    global _VIG
    if _VIG is None:
        _VIG = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(_VIG)
        g = cairo.RadialGradient(W/2, H/2, H*0.35, W/2, H/2, W*0.68)
        g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.62)
        c.set_source(g); c.paint()
    ctx.set_source_surface(_VIG, 0, 0); ctx.paint()

_VIGH = None
def vignette_half(ctx):
    global _VIGH
    if _VIGH is None:
        _VIGH = cairo.ImageSurface(cairo.FORMAT_ARGB32, W//2, H); c = cairo.Context(_VIGH)
        g = cairo.RadialGradient(W/4, H/2, H*0.3, W/4, H/2, H*0.75)
        g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.6)
        c.set_source(g); c.paint()
    ctx.set_source_surface(_VIGH, 0, 0); ctx.paint()

_GRAIN = []
def grain(ctx, fi):
    if not _GRAIN:
        rnd = np.random.default_rng(11)
        for _ in range(6):
            n = (rnd.standard_normal((H//2, W//2))*22 + 128).clip(0, 255).astype(np.uint8)
            a = np.dstack([n, n, n, np.full_like(n, 255)]).copy()
            s = cairo.ImageSurface.create_for_data(memoryview(a), cairo.FORMAT_ARGB32, W//2, H//2)
            _GRAIN.append((s, a))
    s = _GRAIN[fi % len(_GRAIN)][0]
    ctx.save(); ctx.scale(2, 2); ctx.set_source_surface(s, 0, 0)
    ctx.set_operator(cairo.OPERATOR_OVERLAY); ctx.paint_with_alpha(0.10); ctx.restore()

# ---------------------------------------------------------------- reusable drawn cards
def card_bg(ctx, t, seed=1, tint="#0b0d12"):
    r, g, b, _ = hexc(tint); ctx.set_source_rgb(r, g, b); ctx.paint()
    rnd = np.random.default_rng(seed)
    pts = rnd.random((140, 3))
    for x, y, s in pts:
        ctx.set_source_rgba(1, 1, 1, 0.12 + 0.35*s)
        ctx.arc((x*W + t*6*s) % W, y*H, 0.6 + 1.4*s, 0, 2*math.pi); ctx.fill()

def chapter_card(num, title, seed=None):
    def fn(ctx, t, dur):
        card_bg(ctx, t, seed or num)
        a = clamp((t - 0.2)/0.9)*clamp((dur - t)/0.6)
        txt(ctx, f"CHAPTER {num}" if isinstance(num, int) else str(num), W/2, H/2 - 70, 30, "#c9a86a", SANS, True, "center", a, 8)
        ctx.set_source_rgba(0.79, 0.66, 0.42, 0.7*a); wd = 160*ease(clamp((t - 0.4)/0.8))
        ctx.rectangle(W/2 - wd, H/2 - 40, 2*wd, 2); ctx.fill()
        txt(ctx, title, W/2, H/2 + 60, 96, "#f4efe4", SERIF, False, "center", a)
    return draw(fn)

def title_card(title, sub):
    def fn(ctx, t, dur):
        card_bg(ctx, t, 99, "#07080b")
        a = clamp((t - 0.5)/1.5)*clamp((dur - t)/1.0)
        txt(ctx, title, W/2, H/2 + 10, 128, "#f4efe4", SERIF, True, "center", a)
        txt(ctx, sub, W/2, H/2 + 92, 34, "#c9a86a", SANS, False, "center", a*clamp((t - 1.3)/1.2), 6)
    return draw(fn)

def quote_card(stamp, who, line, note="Air-to-ground transcript"):
    """Typewriter transcript line, e.g. ('055:55:20', 'SWIGERT', 'Okay, Houston, we've had a problem here.')."""
    def fn(ctx, t, dur):
        card_bg(ctx, t, 7, "#06070a")
        a = clamp(t/0.5)*clamp((dur - t)/0.6)
        txt(ctx, note.upper(), W/2, 300, 24, "#8f8a7d", SANS, True, "center", a, 5)
        txt(ctx, f"{stamp}   {who}", W/2, 420, 36, "#c9a86a", MONO, False, "center", a)
        n = int(len(line)*clamp((t - 0.6)/max(0.8, min(2.6, dur*0.45))))
        lines = wrap(ctx, line, 66, SERIF, 1400)
        shown, y, cx = n, 560, W/2
        for L in lines:
            part = L[:max(0, shown)]; shown -= len(L) + 1
            ctx.select_font_face(SERIF); ctx.set_font_size(66); x0 = W/2 - ctx.text_extents(L).x_advance/2
            if part: cx = x0 + txt(ctx, part, x0, y, 66, "#f4efe4", SERIF, False, "left", a); cy = y
            y += 92
        if (t*2) % 2 < 1.2 and n < len(line) and n > 0:
            txt(ctx, "|", cx + 6, cy, 60, "#c9a86a", MONO, False, "left", a)
    return draw(fn)

def stat_card(big, small, sub="", count=None):
    """Big number. count=(start, end, fmt) animates the number."""
    def fn(ctx, t, dur):
        card_bg(ctx, t, 5)
        a = clamp(t/0.6)*clamp((dur - t)/0.6)
        s = big
        if count:
            v = lerp(count[0], count[1], ease(clamp((t - 0.3)/max(1.0, dur*0.5))))
            s = count[2].format(v)
        txt(ctx, s, W/2, H/2 + 40, 170, "#f4efe4", SERIF, True, "center", a)
        txt(ctx, small.upper(), W/2, H/2 + 130, 34, "#c9a86a", SANS, True, "center", a, 6)
        if sub: txt(ctx, sub, W/2, H/2 + 190, 30, "#a8a294", SANS, False, "center", a*clamp((t - 0.8)/0.8))
    return draw(fn)

def list_card(heading, items):
    def fn(ctx, t, dur):
        card_bg(ctx, t, 13)
        a = clamp(t/0.5)*clamp((dur - t)/0.6)
        txt(ctx, heading.upper(), 260, 260, 30, "#c9a86a", SANS, True, alpha=a, spacing=6)
        step = max(0.6, (dur*0.6)/max(1, len(items)))
        for i, it in enumerate(items):
            b = a*clamp((t - 0.6 - i*step)/0.6)
            txt(ctx, it, 260, 380 + i*100, 54, "#f4efe4", SERIF, alpha=b)
    return draw(fn)

# ---------------------------------------------------------------- Earth-Moon trajectory diagram
def _bez(p0, p1, p2, p3, n=80):
    t = np.linspace(0, 1, n)[:, None]
    return ((1-t)**3)*p0 + 3*((1-t)**2)*t*p1 + 3*(1-t)*t*t*p2 + t**3*p3

EARTH, MOON = np.array([360.0, 560.0]), np.array([1540.0, 540.0])
def free_return_path():
    """Outbound above the line, round the far side of the Moon, home below it: the figure-eight."""
    out = _bez(EARTH + [60, -50], np.array([760, 260]), np.array([1260, 300]), MOON + [-20, 110])
    ang = np.linspace(math.radians(100), math.radians(-120), 70)
    loop = np.stack([MOON[0] + 125*np.cos(ang)*1.0 + 10, MOON[1] + 125*np.sin(ang)], 1)
    loop = loop[::-1] if np.linalg.norm(loop[0] - out[-1]) > np.linalg.norm(loop[-1] - out[-1]) else loop
    back = _bez(loop[-1], np.array([1250, 860]), np.array([760, 840]), EARTH + [70, 55])
    pts = np.concatenate([out, loop, back])
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    return pts, d/d[-1]
_PATH = None

def trajectory(f0, f1, marks=(), title="", earth_img=None, moon_img=None, hold_end=0.0):
    """Animated free-return trajectory. The craft moves from fraction f0 to f1 of the path.
    marks: [(fraction, label)] shown once the craft passes them (a red one if the label starts with '!')."""
    def fn(ctx, t, dur):
        global _PATH
        if _PATH is None: _PATH = free_return_path()
        pts, fr = _PATH
        card_bg(ctx, t*0.5, 21, "#05070b")
        a = clamp(t/0.6)*clamp((dur - t)/0.6)
        k = ease(clamp(t/max(0.5, dur - 0.8 - hold_end)))
        f = lerp(f0, f1, k)
        # bodies
        for (c, r, img, col) in ((EARTH, 70, earth_img, (0.25, 0.5, 0.95)), (MOON, 34, moon_img, (0.75, 0.75, 0.72))):
            g = cairo.RadialGradient(c[0], c[1], r*0.6, c[0], c[1], r*2.4)
            g.add_color_stop_rgba(0, *col, 0.25*a); g.add_color_stop_rgba(1, *col, 0); ctx.set_source(g)
            ctx.arc(c[0], c[1], r*2.4, 0, 2*math.pi); ctx.fill()
            if img:
                s, _ = load_image(img); ctx.save(); ctx.arc(c[0], c[1], r, 0, 2*math.pi); ctx.clip()
                sc = 2*r/min(s.get_width(), s.get_height())*1.08
                ctx.translate(c[0], c[1]); ctx.scale(sc, sc); ctx.translate(-s.get_width()/2, -s.get_height()/2)
                ctx.set_source_surface(s, 0, 0); ctx.paint_with_alpha(a); ctx.restore()
            else:
                ctx.set_source_rgba(*col, a); ctx.arc(c[0], c[1], r, 0, 2*math.pi); ctx.fill()
        txt(ctx, "EARTH", EARTH[0], EARTH[1] + 120, 24, "#9fb7d9", SANS, True, "center", a, 4)
        txt(ctx, "MOON", MOON[0], MOON[1] + 200, 24, "#c9c6bd", SANS, True, "center", a, 4)
        # planned path (dashed) and travelled path (solid)
        ctx.set_line_width(2); ctx.set_dash([10, 12]); ctx.set_source_rgba(1, 1, 1, 0.22*a)
        ctx.move_to(*pts[0])
        for p in pts[1:]: ctx.line_to(*p)
        ctx.stroke(); ctx.set_dash([])
        n = int(np.searchsorted(fr, f))
        if n > 1:
            ctx.set_line_width(4); ctx.set_source_rgba(0.79, 0.66, 0.42, 0.95*a); ctx.move_to(*pts[0])
            for p in pts[1:n]: ctx.line_to(*p)
            ctx.stroke()
        cur = pts[max(0, min(len(pts) - 1, n))]
        g = cairo.RadialGradient(cur[0], cur[1], 0, cur[0], cur[1], 30)
        g.add_color_stop_rgba(0, 1, 0.95, 0.8, a); g.add_color_stop_rgba(1, 1, 0.9, 0.6, 0); ctx.set_source(g)
        ctx.arc(cur[0], cur[1], 30, 0, 2*math.pi); ctx.fill()
        for mf, label in marks:
            if f + 1e-4 < mf: continue
            red = label.startswith("!"); label = label.lstrip("!")
            i = int(np.searchsorted(fr, mf)); p = pts[min(i, len(pts) - 1)]
            ctx.set_source_rgba(*((0.95, 0.3, 0.25) if red else (0.95, 0.9, 0.8)), a)
            ctx.arc(p[0], p[1], 7, 0, 2*math.pi); ctx.fill()
            above = p[1] < 540
            txt(ctx, label, p[0], p[1] + (-26 if above else 46), 26, "#ff8a75" if red else "#efe7d6", SANS, True, "center", a)
        if title: txt(ctx, title.upper(), W/2, 120, 30, "#c9a86a", SANS, True, "center", a, 6)
    return draw(fn)

# ---------------------------------------------------------------- planning
class Film:
    def __init__(self, beats, assets, out, credits_line=None):
        self.beats, self.assets, self.out = beats, assets, out
        self.plan()

    def plan(self):
        t = 1.0                                     # a second of black at the very start
        self.shots = []                              # (start, end, shot, beat)
        for b in self.beats:
            parts = []
            if b.quote:
                who, line, voice = b.quote if len(b.quote) == 3 else (*b.quote, "am_michael")
                q = radio(tts(line, voice, 1.0)); parts += [q, np.zeros(int(0.7*SR), np.float32)]
            for i, sent in enumerate(split_sentences(b.text)):
                if i: parts.append(np.zeros(int(0.30*SR), np.float32))
                parts.append(deep_voice(sent))
            b.audio = np.concatenate(parts) if parts else np.zeros(0, np.float32)
            b.start = t
            b.dur = b.lead + len(b.audio)/SR + (b.pause if len(b.audio) else 0)
            if b.hold: b.dur = max(b.dur, b.hold)
            ws = sum(s.w for s in b.shots); s0 = t
            for s in b.shots:
                d = b.dur*s.w/ws; self.shots.append([s0, s0 + d, s, b]); s0 += d
            t += b.dur
        self.total = t + 1.5
        if self.shots: self.shots[-1][1] = self.total     # last shot runs into the fade-out
        self.nframes = int(self.total*FPS)

    # ------------------------------------------------------------ frames
    def shot_at(self, T):
        lo, hi = 0, len(self.shots) - 1
        while lo < hi:
            m = (lo + hi + 1)//2
            if self.shots[m][0] <= T: lo = m
            else: hi = m - 1
        return lo

    def draw_shot(self, ctx, i, T, decs):
        s0, s1, sh, _ = self.shots[i]
        lt = T - s0; u = lt/max(1e-3, s1 - s0)
        if sh.kind == "split":
            global VW, VH
            for side, sub in enumerate((sh.kw["a"], sh.kw["b"])):
                x0 = side*W/2
                ctx.save(); ctx.rectangle(x0, 0, W/2, H); ctx.clip(); ctx.translate(x0, 0)
                VW, VH = W/2, H
                try: self._draw_one(ctx, sub, lt, u, s1 - s0, decs, (i, side))
                finally: VW, VH = W, H
                if sub.kind != "draw":
                    vignette_half(ctx)
                if sub.kw.get("label"):
                    txt(ctx, sub.kw["label"], 40, 64, 18, "#e8d9b0", SANS, True, alpha=0.8*clamp(lt/0.8), spacing=4)
                elif sub.kind in ("photo", "clip"):
                    txt(ctx, "ARCHIVE", 40, 64, 18, "#ffffff", SANS, True, alpha=0.65*clamp(lt/0.8), spacing=4)
                ctx.restore()
            ctx.set_source_rgba(0, 0, 0, 1); ctx.rectangle(W/2 - 3, 0, 6, H); ctx.fill()
        else:
            self._draw_one(ctx, sh, lt, u, s1 - s0, decs, i)
            if sh.kw.get("label"):
                txt(ctx, sh.kw["label"], 80, 64 if not self.shots[i][3].tag else 140, 18, "#e8d9b0", SANS, True, alpha=0.8*clamp(lt/0.8), spacing=4)

    def _draw_one(self, ctx, sh, lt, u, dur, decs, key):
        if sh.kind == "photo": draw_photo(ctx, sh, min(u, 1.15), self.assets)
        elif sh.kind == "clip": draw_clip(ctx, sh, lt, min(u, 1.1), decs, key)
        else: sh.kw["fn"](ctx, lt, dur)

    def frame(self, ctx, fi, decs):
        T = fi/FPS
        ctx.set_source_rgb(0, 0, 0); ctx.paint()
        if not self.shots: return
        i = self.shot_at(T); s0, s1, sh, b = self.shots[i]
        if T >= s0 - 0.001:
            if i > 0 and T - s0 < XF:
                self.draw_shot(ctx, i - 1, T, decs)
                ctx.push_group(); self.draw_shot(ctx, i, T, decs); ctx.pop_group_to_source()
                ctx.paint_with_alpha(ease((T - s0)/XF))
            else:
                self.draw_shot(ctx, i, T, decs)
            if sh.kind not in ("draw", "split"): vignette(ctx)
            cr = sh.kw.get("credit")
            if cr:
                ca = clamp((T - s0)/0.8)*clamp((s1 - T)/0.5)
                credit_tag(ctx, f"Photo: {cr}" if sh.kind == "photo" else cr, ca)
            if b.lower: lower_third(ctx, T - b.start, *b.lower)
            if b.tag: corner_tag(ctx, T - b.start, b.tag, b.dur)
        grain(ctx, 0)
        fade = clamp((T - 0.6)/1.4)*clamp((self.total - T)/1.6)
        if fade < 1:
            ctx.set_source_rgba(0, 0, 0, 1 - fade); ctx.paint()
        # close decoders that are no longer needed
        for j in list(decs):
            jj = j[0] if isinstance(j, tuple) else j
            if self.shots[jj][1] + XF + 0.2 < T: decs.pop(j).close()

    # ------------------------------------------------------------ audio
    def audio(self):
        n = int(self.total*SR); voice = np.zeros(n, np.float32); fx = np.zeros(n, np.float32)
        for b in self.beats:
            i = int((b.start + b.lead)*SR); e = min(n, i + len(b.audio)); voice[i:e] += b.audio[:e - i]
            for at, kind, g in b.sfx:
                sig = {"boom": lambda: sfx_boom(3.0), "whoosh": lambda: sfx_whoosh(1.6, True),
                       "rumble": lambda: sfx_rumble(4.0)}[kind]()
                i = int((b.start + at)*SR); e = min(n, i + len(sig)); fx[i:e] += sig[:e - i]*g
        clips = []
        for s0, s1, sh, b in self.shots:
            for x in ((sh.kw["a"], sh.kw["b"]) if sh.kind == "split" else (sh,)):
                if x.kind == "clip" and x.kw["gain"]: clips.append((s0, s1, x))
        for s0, s1, sh in clips:                              # archival soundtracks
            d = s1 - s0 + XF
            raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{sh.kw['t0']:.3f}", "-t", f"{d*sh.kw['speed']:.3f}",
                                  "-i", sh.kw["path"], "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                 capture_output=True).stdout
            a = np.frombuffer(raw, np.float32).copy()
            if not len(a): continue
            a = a/(np.abs(a).max() + 1e-6)
            f = int(0.6*SR); a[:f] *= np.linspace(0, 1, f)[:len(a[:f])]; a[-f:] *= np.linspace(1, 0, f)[-len(a[-f:]):]
            i = int(s0*SR); e = min(n, i + len(a)); fx[i:e] += a[:e - i]*sh.kw["gain"]
        mus = self.music(n)
        env = _smooth(np.abs(voice), int(0.25*SR)); env = np.clip(env/0.02, 0, 1)
        mix = voice + mus*(1 - 0.55*env) + fx*(1 - 0.5*env)
        return (mix/(np.abs(mix).max() + 1e-6)*0.9).astype(np.float32)

    def music(self, n):
        """Low cinematic underscore: a dark pad, a hopeful pad and a heartbeat pulse, blended by each beat's mood."""
        from engine import music as pad
        tot = n/SR
        dark = pad(tot, [[45, 52, 57, 60], [41, 48, 53, 57], [43, 50, 55, 59], [40, 47, 52, 55]], bpm=34, vol=1.0, seed=2)
        hope = pad(tot, [[48, 55, 60, 64], [53, 57, 60, 65], [55, 59, 62, 67], [52, 55, 60, 64]], bpm=34, vol=1.0, seed=4)
        tt = np.arange(n)/SR
        drone = (np.sin(2*np.pi*55*tt) + 0.5*np.sin(2*np.pi*82.4*tt + 1)).astype(np.float32)*0.25
        pulse = np.zeros(n, np.float32); beat = 60/58; kl = int(0.3*SR); kt = np.arange(kl)/SR
        kick = (np.sin(2*np.pi*(42 + 50*np.exp(-kt*25))*kt)*np.exp(-kt*10)).astype(np.float32)
        for k in range(int(tot/beat)):
            for off, g in ((0, 1.0), (0.28, 0.6)):
                i = int((k*beat + off)*SR); e = min(n, i + kl)
                if i < n: pulse[i:e] += kick[:e - i]*g
        w = {m: np.zeros(n, np.float32) for m in ("calm", "tense", "dread", "hope")}
        mood = "calm"
        for b in self.beats:
            mood = b.mood or mood
            i = int(b.start*SR); e = min(n, int((b.start + b.dur)*SR)); w[mood][i:e] = 1
        w["calm"][:int(self.beats[0].start*SR)] = 1
        for k in w: w[k] = _smooth(_smooth(w[k], int(3*SR)), int(3*SR)).astype(np.float32)
        out = (dark*(w["calm"]*0.8 + w["tense"]*0.9 + w["dread"]*1.0) + hope*w["hope"]
               + drone*(w["tense"]*0.8 + w["dread"]*1.3 + w["calm"]*0.3) + pulse*(w["tense"]*0.55 + w["dread"]*0.3))
        f = int(2*SR); out[-f:] *= np.linspace(1, 0, f); out[:f] *= np.linspace(0, 1, f)
        return out/(np.abs(out).max() + 1e-6)*0.16

    # ------------------------------------------------------------ render + encode
    def render(self, workdir, procs=4, target_mb=92, only=None, stills=None):
        """Render in parallel chunks, then a 2-pass encode sized under target_mb (GitHub's limit is 100 MB).
        stills: list of seconds -> writes PNG previews instead of a video."""
        global _FILM
        _FILM = self; os.makedirs(workdir, exist_ok=True)
        if stills:
            for T in stills:
                s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s); decs = {}
                self.frame(c, int(T*FPS), decs); [d.close() for d in decs.values()]
                s.write_to_png(os.path.join(workdir, f"still_{T:07.1f}.png"))
            return
        fr = only or (0, self.nframes); step = (fr[1] - fr[0] + procs - 1)//procs
        jobs = [(k, fr[0] + k*step, min(fr[1], fr[0] + (k + 1)*step), workdir) for k in range(procs)]
        import multiprocessing as mp
        with mp.get_context("fork").Pool(procs) as pool:
            parts = pool.map(_render_chunk, jobs)
        lst = os.path.join(workdir, "parts.txt")
        open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
        silent = os.path.join(workdir, "video.mp4")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent], check=True)
        wav = os.path.join(workdir, "audio.wav"); au = self.audio(); sf.write(wav, au[int(fr[0]/FPS*SR):int(fr[1]/FPS*SR)], SR)
        dur = (fr[1] - fr[0])/FPS
        akbps = 128; vkbps = int((target_mb*8e6/dur)/1000 - akbps - 8)
        log = os.path.join(workdir, "x264")
        common = ["-c:v", "libx264", "-preset", "slow", "-b:v", f"{vkbps}k", "-maxrate", f"{int(vkbps*2.2)}k",
                  "-bufsize", f"{vkbps*4}k", "-pix_fmt", "yuv420p", "-g", "96", "-passlogfile", log]
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", silent, *common, "-pass", "1", "-an", "-f", "null", "-"], check=True)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", silent, "-i", wav, *common, "-pass", "2",
                        "-af", "loudnorm=I=-15:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", f"{akbps}k", "-ar", "48000",
                        "-movflags", "+faststart", "-shortest", self.out], check=True)
        return self.out

_FILM = None
def _render_chunk(job):
    k, f0, f1, workdir = job
    film = _FILM; out = os.path.join(workdir, f"part{k}.mp4")
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "15",
                          "-pix_fmt", "yuv420p", "-g", "96", out], stdin=subprocess.PIPE)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s); decs = {}
    for fi in range(f0, f1):
        film.frame(c, fi, decs); s.flush(); p.stdin.write(bytes(s.get_data()))
    for d in decs.values(): d.close()
    p.stdin.close(); p.wait()
    return out
