"""Tiny 2D animation engine for vertical 'In this town' shorts.
Renders cairo frames -> ffmpeg, with Kokoro narration and a generated music pad."""
import math, os, subprocess, re, random
import numpy as np
import cairo
import soundfile as sf

W, H, FPS = 1080, 1920, 30
SR = 24000
TTS_DIR = os.environ.get("KOKORO_DIR", os.path.expanduser("~/.cache/kokoro"))
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VIDEOS = os.path.join(REPO, "videos")
FONT = "Inter"

_kokoro = None
def tts(text, voice, speed=1.0):
    import hashlib
    key = hashlib.md5(f"{text}|{voice}|{speed}".encode()).hexdigest()
    os.makedirs(f"{TTS_DIR}/cache", exist_ok=True)
    cp = f"{TTS_DIR}/cache/{key}.npy"
    if os.path.exists(cp): return np.load(cp)
    a = _tts(text, voice, speed); np.save(cp, a); return a

def _tts(text, voice, speed=1.0):
    global _kokoro
    if _kokoro is None:
        from kokoro_onnx import Kokoro
        _kokoro = Kokoro(f"{TTS_DIR}/kokoro-v1.0.onnx", f"{TTS_DIR}/voices-v1.0.bin")
    s, sr = _kokoro.create(text, voice=voice, speed=speed, lang="en-us")
    assert sr == SR
    # trim leading/trailing silence
    a = np.abs(s); idx = np.where(a > 0.01)[0]
    if len(idx): s = s[max(0, idx[0]-600): idx[-1]+1200]
    return s.astype(np.float32)

# ---------------------------------------------------------------- easing / util
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return x*x*(3-2*x)
def ease_out_back(x):
    x = clamp(x); c1, c3 = 1.70158, 2.70158
    return 1 + c3*(x-1)**3 + c1*(x-1)**2
def lerp(a, b, t): return a + (b-a)*t
def hexc(h, a=1.0):
    h = h.lstrip('#')
    if len(h) == 3: h = ''.join(c*2 for c in h)
    return (int(h[0:2],16)/255, int(h[2:4],16)/255, int(h[4:6],16)/255, a)
def mix(c1, c2, t):
    a, b = hexc(c1) if isinstance(c1, str) else c1, hexc(c2) if isinstance(c2, str) else c2
    return tuple(lerp(a[i], b[i], t) for i in range(4))
def col(ctx, c):
    c = hexc(c) if isinstance(c, str) else c
    ctx.set_source_rgba(*c) if len(c) == 4 else ctx.set_source_rgb(*c)

def rrect(ctx, x, y, w, h, r):
    r = min(r, w/2, h/2)
    ctx.new_sub_path()
    ctx.arc(x+w-r, y+r, r, -math.pi/2, 0); ctx.arc(x+w-r, y+h-r, r, 0, math.pi/2)
    ctx.arc(x+r, y+h-r, r, math.pi/2, math.pi); ctx.arc(x+r, y+r, r, math.pi, 1.5*math.pi)
    ctx.close_path()

def ellipse(ctx, cx, cy, rx, ry):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, 2*math.pi); ctx.restore()

def text(ctx, s, x, y, size, color="#ffffff", weight=cairo.FONT_WEIGHT_BOLD, align="center",
         stroke=None, stroke_w=0, font=FONT):
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, weight)
    ctx.set_font_size(size)
    xb, yb, tw, th, xa, ya = ctx.text_extents(s)
    if align == "center": x0 = x - tw/2 - xb
    elif align == "right": x0 = x - tw - xb
    else: x0 = x - xb
    ctx.move_to(x0, y); ctx.text_path(s)
    if stroke:
        col(ctx, stroke); ctx.set_line_width(stroke_w); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke_preserve()
    col(ctx, color); ctx.fill()
    return tw

def text_w(ctx, s, size, font=FONT):
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size); return ctx.text_extents(s)[4]

# ---------------------------------------------------------------- backgrounds
def sky(ctx, top, bottom):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, *(hexc(top) if isinstance(top, str) else top))
    g.add_color_stop_rgba(1, *(hexc(bottom) if isinstance(bottom, str) else bottom))
    ctx.set_source(g); ctx.paint()

def stars(ctx, t, n=60, seed=3, alpha=1.0):
    rnd = random.Random(seed)
    for i in range(n):
        x, y, r = rnd.random()*W, rnd.random()*900, rnd.uniform(1.5, 4)
        tw = 0.5 + 0.5*math.sin(t*2 + i)
        ctx.set_source_rgba(1, 1, 0.9, alpha*(0.3 + 0.7*tw)); ctx.arc(x, y, r, 0, 2*math.pi); ctx.fill()

def sun(ctx, x, y, r, color="#ffd35c", glow=True, t=0):
    if glow:
        g = cairo.RadialGradient(x, y, r*0.6, x, y, r*3)
        c = hexc(color); g.add_color_stop_rgba(0, c[0], c[1], c[2], 0.45); g.add_color_stop_rgba(1, c[0], c[1], c[2], 0)
        ctx.set_source(g); ctx.arc(x, y, r*3, 0, 2*math.pi); ctx.fill()
    col(ctx, color); ctx.arc(x, y, r, 0, 2*math.pi); ctx.fill()

def moon(ctx, x, y, r, skyc):
    col(ctx, "#f4efd6"); ctx.arc(x, y, r, 0, 2*math.pi); ctx.fill()
    col(ctx, skyc); ctx.arc(x+r*0.45, y-r*0.2, r*0.9, 0, 2*math.pi); ctx.fill()

def town(ctx, ground_y, base="#3b4a6b", window="#ffd97a", seed=7, lit=0.6, scale=1.0, roof="#2c3854"):
    rnd = random.Random(seed); x = -40
    while x < W + 40:
        w = rnd.randint(130, 230)*scale; h = rnd.randint(180, 420)*scale
        col(ctx, base); ctx.rectangle(x, ground_y-h, w, h); ctx.fill()
        if rnd.random() < 0.6:  # pointed roof
            col(ctx, roof); ctx.move_to(x-12, ground_y-h); ctx.line_to(x+w/2, ground_y-h-w*0.45); ctx.line_to(x+w+12, ground_y-h); ctx.close_path(); ctx.fill()
        for wy in np.arange(ground_y-h+40*scale, ground_y-60*scale, 80*scale):
            for wx in np.arange(x+25*scale, x+w-45*scale, 60*scale):
                on = rnd.random() < lit
                col(ctx, window if on else mix(base, "#000000", 0.25)); rrect(ctx, wx, wy, 30*scale, 40*scale, 4); ctx.fill()
        x += w + rnd.randint(8, 40)

def ground(ctx, y, color="#5b8c5a", top=None):
    col(ctx, color); ctx.rectangle(0, y, W, H-y); ctx.fill()
    if top: col(ctx, top); ctx.rectangle(0, y, W, 18); ctx.fill()

def room(ctx, wall="#f1d9b5", floor="#b9835a", floor_y=1250, window=True, night=False):
    col(ctx, wall); ctx.paint()
    col(ctx, floor); ctx.rectangle(0, floor_y, W, H-floor_y); ctx.fill()
    col(ctx, mix(floor, "#000000", 0.25)); ctx.rectangle(0, floor_y, W, 14); ctx.fill()
    if window:
        col(ctx, "#ffffff"); rrect(ctx, 640, 360, 300, 360, 18); ctx.fill()
        col(ctx, "#1b2440" if night else "#9fd4f5"); rrect(ctx, 660, 380, 260, 320, 10); ctx.fill()
        if night: stars(ctx, 0, n=8, seed=9)
        col(ctx, "#ffffff"); ctx.rectangle(785, 380, 10, 320); ctx.rectangle(660, 535, 260, 10); ctx.fill()

def hill(ctx, color, peak_y, base_y=None, snow=False):
    base_y = base_y or H
    col(ctx, color); ctx.move_to(-100, base_y); ctx.curve_to(150, peak_y+120, 350, peak_y, W/2, peak_y)
    ctx.curve_to(W-350, peak_y, W-150, peak_y+120, W+100, base_y); ctx.close_path(); ctx.fill()

def vignette(ctx, strength=0.55):
    g = cairo.RadialGradient(W/2, H*0.45, H*0.25, W/2, H*0.45, H*0.75)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, strength)
    ctx.set_source(g); ctx.paint()

# ---------------------------------------------------------------- characters
def face(ctx, cx, cy, r, expr="neutral", t=0, blink_seed=0, look=0.0, talking=False):
    """Draw eyes / mouth on a head centred at (cx, cy) of radius r."""
    ink = (0.13, 0.12, 0.16)
    ex, ey, er = r*0.36, cy - r*0.05, r*0.12
    blink = ((t + blink_seed*1.37) % 3.4) < 0.12
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for s in (-1, 1):
        x = cx + s*ex + look*r*0.12
        ctx.set_source_rgb(*ink)
        if expr in ("closed", "laugh") or blink:
            ctx.set_line_width(r*0.07)
            if expr == "laugh":
                ctx.arc_negative(x, ey+er*0.6, er, 0, math.pi)  # ^ ^
            else:
                ctx.move_to(x-er, ey); ctx.line_to(x+er, ey)
            ctx.stroke()
        else:
            rr = er*1.25 if expr == "surprised" else er
            ctx.arc(x, ey, rr, 0, 2*math.pi); ctx.fill()
            ctx.set_source_rgb(1, 1, 1); ctx.arc(x+rr*0.35, ey-rr*0.35, rr*0.33, 0, 2*math.pi); ctx.fill()
    # brows
    ctx.set_source_rgb(*ink); ctx.set_line_width(r*0.06)
    if expr in ("sad", "cry", "worried"):
        for s in (-1, 1):
            x = cx + s*ex; ctx.move_to(x - s*er*1.3, ey - er*2.6); ctx.line_to(x + s*er*1.2, ey - er*1.9); ctx.stroke()
    elif expr == "angry":
        for s in (-1, 1):
            x = cx + s*ex; ctx.move_to(x - s*er*1.3, ey - er*1.9); ctx.line_to(x + s*er*1.2, ey - er*2.6); ctx.stroke()
    # mouth
    my = cy + r*0.38; mw = r*0.28
    ctx.set_line_width(r*0.07)
    if talking and int(t*9) % 2 == 0 and expr not in ("laugh",):
        ctx.set_source_rgb(*ink); ellipse(ctx, cx, my, mw*0.45, r*0.1); ctx.fill()
    elif expr in ("happy", "smile"):
        ctx.arc(cx, my - mw*0.6, mw, 0.15*math.pi, 0.85*math.pi); ctx.stroke()
    elif expr == "laugh":
        ctx.set_source_rgb(*ink); ctx.move_to(cx-mw, my-mw*0.25); ctx.curve_to(cx-mw, my+mw*1.2, cx+mw, my+mw*1.2, cx+mw, my-mw*0.25); ctx.close_path(); ctx.fill()
        ctx.set_source_rgb(0.9, 0.4, 0.45); ellipse(ctx, cx, my+mw*0.45, mw*0.5, mw*0.22); ctx.fill()
    elif expr in ("sad", "cry"):
        ctx.arc(cx, my + mw*0.9, mw*0.8, 1.2*math.pi, 1.8*math.pi); ctx.stroke()
    elif expr == "surprised":
        ctx.set_source_rgb(*ink); ellipse(ctx, cx, my+r*0.04, mw*0.4, mw*0.55); ctx.fill()
    elif expr == "worried":
        ctx.move_to(cx-mw, my+4); ctx.curve_to(cx-mw*0.3, my-8, cx+mw*0.3, my+14, cx+mw, my); ctx.stroke()
    else:
        ctx.move_to(cx-mw*0.6, my); ctx.line_to(cx+mw*0.6, my); ctx.stroke()
    # blush
    if expr in ("happy", "laugh", "smile"):
        ctx.set_source_rgba(1, 0.45, 0.45, 0.35)
        for s in (-1, 1): ellipse(ctx, cx + s*r*0.6, cy + r*0.25, r*0.16, r*0.09); ctx.fill()
    if expr == "cry":
        ctx.set_source_rgba(0.45, 0.75, 1, 0.9)
        for s in (-1, 1):
            k = (t*1.3 + (0.5 if s > 0 else 0)) % 1
            ellipse(ctx, cx + s*ex, ey + er*2 + k*r*0.7, r*0.06, r*0.09); ctx.fill()

def person(ctx, x, y, h, body="#e0614f", skin="#f2c9a0", hair="#3a2a22", hair_style="short",
           expr="neutral", t=0, seed=0, arms="down", bob=True, look=0.0, talking=False,
           legs="#2e3550", walk=0.0, prop=None, alpha=1.0):
    """Feet at (x, y); total height h."""
    if alpha < 1: ctx.push_group()
    b = (math.sin(t*3 + seed) * h*0.008) if bob else 0
    head_r = h*0.22; body_h = h*0.42; leg_h = h*0.18
    hy = y - leg_h - body_h - head_r*0.85 + b
    bw = h*0.34
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    # legs
    ctx.set_source_rgba(*hexc(legs)); ctx.set_line_width(h*0.07)
    sw = math.sin(walk*10)*h*0.05 if walk else 0
    for s in (-1, 1):
        ctx.move_to(x + s*bw*0.22, y - leg_h - 4); ctx.line_to(x + s*bw*0.22 + s*sw, y); ctx.stroke()
    # body
    col(ctx, body); rrect(ctx, x - bw/2, y - leg_h - body_h + b, bw, body_h + 6, bw*0.45); ctx.fill()
    # arms
    ctx.set_source_rgba(*hexc(body)); ctx.set_line_width(h*0.065)
    sy = y - leg_h - body_h*0.8 + b
    for s in (-1, 1):
        ctx.move_to(x + s*bw*0.42, sy)
        mode = arms if isinstance(arms, str) else arms[0 if s < 0 else 1]
        if mode == "up":
            ctx.line_to(x + s*bw*0.8, sy - h*0.25)
        elif mode == "wave":
            a = math.sin(t*10)*0.35
            ctx.line_to(x + s*bw*0.75 + s*math.sin(a)*h*0.08, sy - h*0.24)
        elif mode == "out":
            ctx.line_to(x + s*bw*1.05, sy + h*0.02)
        elif mode == "hold":
            ctx.line_to(x + s*bw*0.25, sy + h*0.15)
        elif mode == "face":   # hands to face (crying / laughing)
            ctx.line_to(x + s*head_r*0.55, hy + head_r*0.55)
        else:
            ctx.line_to(x + s*bw*0.55, sy + h*0.22)
        ctx.stroke()
    # head
    col(ctx, skin); ctx.arc(x, hy, head_r, 0, 2*math.pi); ctx.fill()
    # hair
    if hair_style != "bald":
        col(ctx, hair)
        if hair_style == "long":
            ctx.arc(x, hy - head_r*0.05, head_r*1.06, math.pi*0.95, math.pi*2.05); ctx.fill()
            rrect(ctx, x - head_r*1.08, hy - head_r*0.2, head_r*0.32, head_r*1.4, head_r*0.15); ctx.fill()
            rrect(ctx, x + head_r*0.76, hy - head_r*0.2, head_r*0.32, head_r*1.4, head_r*0.15); ctx.fill()
        elif hair_style == "bun":
            ctx.arc(x, hy - head_r*0.05, head_r*1.04, math.pi*1.02, math.pi*1.98); ctx.fill()
            ctx.arc(x, hy - head_r*1.1, head_r*0.38, 0, 2*math.pi); ctx.fill()
        elif hair_style == "spiky":
            ctx.move_to(x - head_r, hy - head_r*0.1)
            for i in range(7):
                a = math.pi + i*math.pi/6
                ctx.line_to(x + math.cos(a)*head_r*1.35, hy + math.sin(a)*head_r*1.35 - head_r*0.1)
                a2 = a + math.pi/12; ctx.line_to(x + math.cos(a2)*head_r*0.95, hy + math.sin(a2)*head_r*0.95)
            ctx.close_path(); ctx.fill()
        else:
            ctx.arc(x, hy - head_r*0.08, head_r*1.03, math.pi*1.05, math.pi*1.95); ctx.fill()
    face(ctx, x, hy, head_r, expr, t, seed, look, talking)
    if prop: prop(ctx, x, y, h, hy, head_r, b)
    if alpha < 1: ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha)
    return hy, head_r

def head_top(y, h):
    """y of the top of the head for a person of height h with feet at y."""
    return y - h*0.18 - h*0.42 - h*0.22*0.85 - h*0.22

def tag(ctx, x, y, s, size=64, bg="#ffffff", fg="#1d1d28", pop=1.0, glow=None):
    ctx.save(); ctx.translate(x, y); ctx.scale(pop, pop)
    w = text_w(ctx, s, size) + size*0.8; h = size*1.35
    if glow:
        g = cairo.RadialGradient(0, 0, 10, 0, 0, w)
        c = hexc(glow); g.add_color_stop_rgba(0, c[0], c[1], c[2], 0.6); g.add_color_stop_rgba(1, c[0], c[1], c[2], 0)
        ctx.set_source(g); ctx.arc(0, 0, w, 0, 2*math.pi); ctx.fill()
    ctx.set_source_rgba(0, 0, 0, 0.25); rrect(ctx, -w/2 + 4, -h/2 + 8, w, h, h/2); ctx.fill()
    col(ctx, bg); rrect(ctx, -w/2, -h/2, w, h, h/2); ctx.fill()
    text(ctx, s, 0, size*0.36, size, fg)
    ctx.restore()

def speech(ctx, x, y, s, size=54, tail="down", pop=1.0, w_max=None):
    ctx.save(); ctx.translate(x, y); ctx.scale(pop, pop)
    w = text_w(ctx, s, size) + size*1.0; h = size*1.6
    col(ctx, "#ffffff"); rrect(ctx, -w/2, -h/2, w, h, 30); ctx.fill()
    ctx.move_to(-20, h/2 - 2); ctx.line_to(0, h/2 + 34); ctx.line_to(22, h/2 - 2); ctx.close_path(); ctx.fill()
    text(ctx, s, 0, size*0.36, size, "#1d1d28")
    ctx.restore()

def heart(ctx, x, y, s, color="#ff5a7a"):
    col(ctx, color); ctx.move_to(x, y + s*0.35)
    ctx.curve_to(x - s*1.1, y - s*0.4, x - s*0.4, y - s*1.1, x, y - s*0.45)
    ctx.curve_to(x + s*0.4, y - s*1.1, x + s*1.1, y - s*0.4, x, y + s*0.35); ctx.fill()

# ---------------------------------------------------------------- captions
def split_words(txt): return re.findall(r"\S+", txt)

def word_timeline(txt, start, dur):
    words = split_words(txt)
    weights = [len(re.sub(r"[^\w']", "", w)) + 2.5 + (4 if re.search(r"[.,!?…:;]$", w) else 0) for w in words]
    tot = sum(weights); t = start; out = []
    for w, k in zip(words, weights):
        d = dur * k / tot; out.append([w, t, t + d]); t += d
    return out

def chunks(wt, max_words=3):
    out, cur = [], []
    for w in wt:
        cur.append(w)
        if len(cur) >= max_words or re.search(r"[.,!?…:;\"]$", w[0]):
            out.append(cur); cur = []
    if cur: out.append(cur)
    return out

def draw_caption(ctx, wt, t, y=1560, size=92):
    for ch in chunks(wt):
        if ch[0][1] <= t < ch[-1][2] + (0.0):
            age = t - ch[0][1]; pop = 0.85 + 0.15*ease_out_back(age/0.18)
            ctx.save(); ctx.translate(W/2, y); ctx.scale(pop, pop)
            words = [c[0] for c in ch]
            sp = size*0.28
            widths = [text_w(ctx, w.upper(), size) for w in words]
            total = sum(widths) + sp*(len(words)-1)
            if total > W*0.88:
                s = W*0.88/total; ctx.scale(s, s)
            x = -total/2
            for (w, a, b), ww in zip(ch, widths):
                active = a <= t
                c = "#ffe14d" if (a <= t < b) else ("#ffffff" if active else "#ffffff")
                text(ctx, w.upper(), x, 0, size, c, align="left", stroke="#0b0b12", stroke_w=16)
                x += ww + sp
            ctx.restore()
            return

# ---------------------------------------------------------------- music
def music(total, chords, bpm=70, vol=0.10, seed=1):
    n = int(total*SR); out = np.zeros(n, np.float32)
    bar = 4*60/bpm; ns = int(bar*SR); tt = np.arange(ns)/SR
    env = np.minimum(1, tt/0.8) * np.minimum(1, (bar - tt)/0.6)
    i = 0; pos = 0
    while pos < n:
        ch = chords[i % len(chords)]; seg = np.zeros(ns, np.float32)
        for k, m in enumerate(ch):
            f = 440*2**((m-69)/12)
            for d in (-0.15, 0.15):
                seg += np.sin(2*np.pi*(f*(1+d/100))*tt + k).astype(np.float32)*0.12
        # gentle arpeggio
        step = bar/8
        for j in range(8):
            m = ch[j % len(ch)] + 12; f = 440*2**((m-69)/12)
            s0 = int(j*step*SR); L = int(step*1.8*SR); L = min(L, ns - s0)
            te = np.arange(L)/SR
            seg[s0:s0+L] += (np.sin(2*np.pi*f*te)*np.exp(-te*3.2)*0.10).astype(np.float32)
        seg *= env
        e = min(n, pos+ns); out[pos:e] += seg[:e-pos]; pos += ns; i += 1
    fade = int(1.5*SR); out[-fade:] *= np.linspace(1, 0, fade)
    out[:int(0.5*SR)] *= np.linspace(0, 1, int(0.5*SR))
    return out / (np.abs(out).max() + 1e-6) * vol

def _kick(n):
    t = np.arange(n)/SR; f = 45 + 80*np.exp(-t*30)
    return (np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*9)).astype(np.float32)
def _snare(n, rnd):
    t = np.arange(n)/SR
    return ((rnd.standard_normal(n)*0.6 + np.sin(2*np.pi*185*t)*0.5)*np.exp(-t*22)).astype(np.float32)
def _hat(n, rnd):
    t = np.arange(n)/SR; x = rnd.standard_normal(n); x = np.diff(x, prepend=0)
    return (x*np.exp(-t*70)*0.35).astype(np.float32)
def _bass(f, n):
    t = np.arange(n)/SR
    w = sum(np.sin(2*np.pi*f*k*t)/k for k in (1, 2, 3, 4))
    return (w*np.minimum(1, t/0.01)*np.exp(-t*2.5)).astype(np.float32)

def music_mood(total, chords, mood="upbeat", bpm=100, vol=0.13, seed=1):
    """Pad + bass + synthesized drums. mood: 'upbeat' (bouncy game-like beat),
    'suspense' (heartbeat kick, ticking, low drone), 'emotional' (soft pad, light pulse)."""
    rnd = np.random.default_rng(seed)
    n = int(total*SR); out = music(total, chords, bpm=bpm, vol=1.0, seed=seed)*0.55
    beat = 60/bpm; nb = int(total/beat) + 1
    kick, sn, hat = _kick(int(0.35*SR)), _snare(int(0.25*SR), rnd), _hat(int(0.08*SR), rnd)
    def put(sig, at, g):
        i = int(at*SR); e = min(n, i + len(sig))
        if i < n: out[i:e] += sig[:e - i]*g
    for b in range(nb):
        at = b*beat; bar_pos = b % 4; ch = chords[(b//4) % len(chords)]
        root = 440*2**((ch[0] - 12 - 69)/12)
        if mood == "upbeat":
            if bar_pos in (0, 2): put(kick, at, 0.9)
            if bar_pos == 2: put(kick, at + beat*0.75, 0.5)
            if bar_pos in (1, 3): put(sn, at, 0.45)
            put(hat, at, 0.5); put(hat, at + beat/2, 0.35)
            put(_bass(root, int(beat*0.5*SR)), at, 0.35); put(_bass(root, int(beat*0.5*SR)), at + beat/2, 0.25)
        elif mood == "suspense":
            if bar_pos == 0: put(kick, at, 0.8); put(kick, at + beat*0.35, 0.55)
            put(hat, at, 0.25)
            if bar_pos == 0: put(_bass(root, int(beat*4*SR)), at, 0.3)
        else:  # emotional
            if bar_pos == 0: put(kick, at, 0.35)
            if bar_pos == 0: put(_bass(root, int(beat*4*SR)), at, 0.22)
            put(hat, at + beat/2, 0.12)
    fade = int(1.2*SR); out[-fade:] *= np.linspace(1, 0, fade)
    out[:int(0.3*SR)] *= np.linspace(0, 1, int(0.3*SR))
    return out/(np.abs(out).max() + 1e-6)*vol

def duck(music_sig, voice, amount=0.45):
    """Lower the music while the narrator speaks."""
    env = np.abs(voice); k = int(0.15*SR)
    env = np.convolve(env, np.ones(k)/k, mode="same"); env = np.clip(env/0.03, 0, 1)
    return music_sig*(1 - amount*env)

# ---------------------------------------------------------------- build
class Scene:
    def __init__(self, lines, draw, pad=0.35, cam=(1.0, 1.06), gy=1180, zoom=1.2,
                 mood=None, sfx=None, fx=None, fade_in="black", lead=0.0):
        """lines: a str, or a list of str / (text, voice) / (text, voice, fx) where fx is "deep", "echo" or "deep+echo".
        draw(ctx, t, S).  mood: this scene's music mood (cross-fades with its neighbours).
        sfx: [(seconds into the scene, signal, gain)].  fx(ctx, t, S): drawn over everything (glitches, flashes, titles).
        fade_in: "black", "white" or None.  lead: seconds of silence before the first line."""
        self.gy, self.zoom = gy, zoom
        self.lines = [lines] if isinstance(lines, (str, tuple)) else lines
        self.draw, self.pad, self.cam = draw, pad, cam
        self.mood, self.sfx, self.fx, self.fade_in, self.lead = mood, sfx or [], fx, fade_in, lead

def voice_fx(a, fx):
    """'deep' lowers the pitch (and slows it a little); 'echo' adds a roomy, mysterious echo."""
    for f in (fx or "").split("+"):
        if f == "deep":
            n = int(len(a)/0.8); a = np.interp(np.arange(n)*0.8, np.arange(len(a)), a).astype(np.float32)
        elif f == "echo":
            out = np.zeros(len(a) + int(0.5*SR), np.float32)
            for d, g in ((0, 1.0), (0.09, 0.32), (0.19, 0.2), (0.31, 0.12)):
                i = int(d*SR); out[i:i + len(a)] += a*g
            a = out/max(1.0, np.abs(out).max()/0.95)
    return a

def _smooth(x, k):
    c = np.cumsum(np.r_[0, x]); h = k//2
    i0 = np.clip(np.arange(len(x)) - h, 0, len(x)); i1 = np.clip(np.arange(len(x)) + h, 0, len(x))
    return (c[i1] - c[i0])/np.maximum(1, i1 - i0)

# ---------------------------------------------------------------- sound effects (all synthesized)
def sfx_chime():
    """A soft computer start-up chime."""
    out = np.zeros(int(2.2*SR), np.float32)
    for k, m in enumerate((60, 67, 72, 76)):
        f = 440*2**((m - 69)/12); i = int(k*0.07*SR); t = np.arange(len(out) - i)/SR
        out[i:] += (np.sin(2*np.pi*f*t) + 0.3*np.sin(4*np.pi*f*t))*np.exp(-t*2.2)*np.minimum(1, t/0.01)*0.25
    return out/np.abs(out).max()*0.8
def sfx_click():
    t = np.arange(int(0.05*SR))/SR
    return (np.sin(2*np.pi*1800*t)*np.exp(-t*160)*0.7).astype(np.float32)
def sfx_glitch(dur=0.6, seed=4):
    rnd = np.random.default_rng(seed); n = int(dur*SR); out = np.zeros(n, np.float32); i = 0
    while i < n:
        L = int(rnd.uniform(0.02, 0.08)*SR); f = rnd.uniform(80, 900); t = np.arange(L)/SR
        seg = np.sign(np.sin(2*np.pi*f*t))*0.5 + rnd.standard_normal(L)*0.4
        seg = np.round(seg*4)/4   # bit-crush
        out[i:i + L] += seg[:max(0, min(L, n - i))]*(rnd.random() > 0.25); i += L
    return out*0.6
def sfx_whoosh(dur=1.0, up=True, seed=5):
    rnd = np.random.default_rng(seed); n = int(dur*SR); x = rnd.standard_normal(n)
    k = np.linspace(0.02, 0.4, n) if up else np.linspace(0.4, 0.02, n)
    y = np.zeros(n); acc = 0.0
    for j in range(0, n, 64):   # cheap moving low-pass with a changing cutoff
        a = k[j]; seg = x[j:j + 64]
        for v in range(len(seg)): acc += a*(seg[v] - acc); y[j + v] = acc
    env = np.sin(np.linspace(0, np.pi, n))**1.5
    y = y*env; return (y/np.abs(y).max()*0.7).astype(np.float32)
def sfx_boom(dur=2.0):
    t = np.arange(int(dur*SR))/SR; f = 32 + 60*np.exp(-t*6)
    rnd = np.random.default_rng(2); nz = np.convolve(rnd.standard_normal(len(t)), np.ones(40)/40, "same")
    y = np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*1.8) + nz*np.exp(-t*4)*0.8
    return (y/np.abs(y).max()*0.9).astype(np.float32)
def sfx_rumble(dur=3.0, seed=6):
    rnd = np.random.default_rng(seed); n = int(dur*SR)
    y = np.convolve(rnd.standard_normal(n), np.ones(120)/120, "same")
    y *= np.minimum(1, np.arange(n)/(0.3*SR))*np.minimum(1, (n - np.arange(n))/(0.5*SR))
    return (y/np.abs(y).max()*0.8).astype(np.float32)
def sfx_shimmer(dur=2.0, seed=7):
    """Sparkly magic rising tones."""
    rnd = np.random.default_rng(seed); n = int(dur*SR); out = np.zeros(n, np.float32)
    for k in range(18):
        m = 76 + rnd.integers(0, 14); f = 440*2**((m - 69)/12); i = int(k/18*dur*0.8*SR); t = np.arange(n - i)/SR
        out[i:] += np.sin(2*np.pi*f*t)*np.exp(-t*4)*0.2
    return out/np.abs(out).max()*0.6

# ---------------------------------------------------------------- screen effects for Scene.fx
def flash(ctx, a, color=(1, 1, 1)):
    if a > 0: ctx.set_source_rgba(*color, clamp(a)); ctx.paint()

def glitch(ctx, k, seed=0):
    """Digital glitch over the current frame: shifted slices and RGB-tinted bars. k = 0..1 strength."""
    if k <= 0: return
    src = ctx.get_target(); cp = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c2 = cairo.Context(cp); c2.set_source_surface(src, 0, 0); c2.paint()
    rnd = random.Random(seed)
    for i in range(int(4 + 16*k)):
        y = rnd.uniform(0, H); h = rnd.uniform(8, 140); dx = rnd.uniform(-1, 1)*120*k
        ctx.save(); ctx.rectangle(0, y, W, h); ctx.clip(); ctx.set_source_surface(cp, dx, 0); ctx.paint()
        ctx.set_source_rgba(*rnd.choice(((0, 1, 1), (1, 0, 1), (1, 1, 1))), 0.18*k); ctx.paint(); ctx.restore()

def build(scenes, out_path, default_voice, chords, title="", speed=1.0, bpm=70, mood=None):
    """mood=None keeps the original soft pad; 'upbeat', 'suspense' or 'emotional' add drums and bass."""
    audio_parts = []; t0 = 0.0
    for sc in scenes:
        sc.wt = []; sc.lt = []; sc.start = t0; local = sc.lead; segs = [np.zeros(int(sc.lead*SR), np.float32)]
        for ln in sc.lines:
            if isinstance(ln, str): txt, v, fx = ln, default_voice, None
            else: txt, v, fx = (tuple(ln) + (None,))[:3]
            a = voice_fx(tts(txt, v, speed), fx)
            d = len(a)/SR
            sc.wt += word_timeline(txt, local, d); sc.lt.append((local, local + d))
            segs.append(a); gap = np.zeros(int(0.18*SR), np.float32); segs.append(gap)
            local += d + 0.18
        sc.dur = (local - 0.18 if sc.lines else local) + sc.pad
        aud = np.concatenate(segs)[: int(sc.dur*SR)]
        aud = np.pad(aud, (0, int(sc.dur*SR) - len(aud)))
        audio_parts.append(aud); t0 += sc.dur
    total = t0 + 0.6
    voice = np.concatenate(audio_parts + [np.zeros(int(0.6*SR), np.float32)])
    n = len(voice)
    if any(sc.mood for sc in scenes):
        bpm_for = {"upbeat": 106, "suspense": 86, "emotional": 74}
        if mood: bpm_for[mood] = bpm
        key = [sc.mood or mood for sc in scenes]
        mus = np.zeros(n, np.float32)
        for m in set(key):
            w = np.zeros(n, np.float32)
            for sc, k in zip(scenes, key):
                if k == m: w[int(sc.start*SR): int((sc.start + sc.dur)*SR) + (int(0.6*SR) + 1 if sc is scenes[-1] else 0)] = 1
            w = _smooth(w, int(0.8*SR))
            sig = music_mood(n/SR, chords, mood=m, bpm=bpm_for[m]) if m else music(n/SR, chords, bpm=bpm)*1.3
            sig = np.pad(sig, (0, max(0, n - len(sig))))[:n]   # rounding can leave it a sample short
            mus += w*sig
        fade = int(1.2*SR); mus[-fade:] *= np.linspace(1, 0, fade)
        mus = duck(mus, voice)
    elif mood:
        mus = duck(music_mood(n/SR, chords, mood=mood, bpm=bpm)[:n], voice)
    else:
        mus = music(n/SR, chords, bpm=bpm)
        mus = np.pad(mus, (0, max(0, n - len(mus))))[:n]   # rounding can leave it a sample short
    fxa = np.zeros(n, np.float32)
    for sc in scenes:
        for at, sig, g in sc.sfx:
            i = int((sc.start + at)*SR); e = min(n, i + len(sig))
            if 0 <= i < n: fxa[i:e] += sig[:e - i]*g
    mixd = voice*0.95 + mus + fxa
    mixd = mixd / max(1.0, np.abs(mixd).max()/0.98)
    wav = out_path.replace(".mp4", ".wav"); sf.write(wav, mixd, SR)

    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
                             "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
                             "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                             "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out_path],
                            stdin=subprocess.PIPE)
    nframes = int(total*FPS)
    for f in range(nframes):
        T = f/FPS
        sc = scenes[-1]
        for s in scenes:
            if s.start <= T < s.start + s.dur: sc = s; break
        t = T - sc.start
        ctx.save()
        ctx.set_source_rgb(0, 0, 0); ctx.paint()
        z = lerp(sc.cam[0], sc.cam[1], ease(t/sc.dur))
        ctx.translate(W/2, H*0.45); ctx.scale(z, z); ctx.translate(-W/2, -H*0.45)
        ctx.translate(W/2, 1330); ctx.scale(sc.zoom, sc.zoom); ctx.translate(-W/2, -sc.gy)
        sc.draw(ctx, t, sc)
        ctx.restore()
        vignette(ctx, 0.35)
        draw_caption(ctx, sc.wt, t)
        if title:
            text(ctx, title, W/2, 200, 52, "#ffffff", stroke="#0b0b12", stroke_w=10)
        if sc.fx: sc.fx(ctx, t, sc)
        # transition flash in
        if sc is not scenes[0] and sc.fade_in == "black" and t < 0.2:
            ctx.set_source_rgba(0, 0, 0, 1 - t/0.2); ctx.paint()
        elif sc is not scenes[0] and sc.fade_in == "white" and t < 0.45:
            ctx.set_source_rgba(1, 1, 1, 1 - t/0.45); ctx.paint()
        if T > total - 0.6:
            ctx.set_source_rgba(0, 0, 0, clamp((T - (total-0.6))/0.6)); ctx.paint()
        surf.flush(); proc.stdin.write(bytes(surf.get_data()))
    proc.stdin.close(); proc.wait()
    return total
