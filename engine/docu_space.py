"""Animated reconstructions for deep-space stories (first used by docs/04_voyager).

Every scene is fn(ctx, t, dur) drawing into docu.VW x docu.VH (full screen or one half of a split).
They are illustrations based on the written sources, not footage; docu.anim(...) labels them on screen.
Numbers drawn here come from the sources named in the documentary's script.py.
"""
import math
import numpy as np
import cairo
import docu
from docu import txt, SANS, MONO, SERIF, clamp, lerp, ease
from docu_anim import Part, box, frustum, disc, render, fit_view, rot, puff, project

GOLD = (0.83, 0.66, 0.3)
def _fs(big=24): return big - 5 if docu.VW < 1500 else big
def _u(): return min(docu.VW, docu.VH)/1080
def _big(): return docu.VW > 1500

def _stars(ctx, t, seed=4, n=240, drift=3.0, alpha=1.0):
    VW, VH = docu.VW, docu.VH
    ctx.set_source_rgb(0.004, 0.006, 0.014); ctx.rectangle(0, 0, VW, VH); ctx.fill()
    rnd = np.random.default_rng(seed)
    for x, y, s in rnd.random((n, 3)):
        ctx.set_source_rgba(1, 1, 1, (0.12 + 0.6*s*s)*alpha); ctx.arc((x*VW + t*drift*s) % VW, y*VH, 0.5 + 1.4*s*s, 0, 2*math.pi); ctx.fill()

def _dot(ctx, x, y, a, r, rgb=(1, 1, 1)):
    puff(ctx, x, y, r*4, 0.35*a, rgb); ctx.set_source_rgba(*rgb, a); ctx.arc(x, y, r, 0, 2*math.pi); ctx.fill()

def _title(ctx, t, s, sub=None):
    a = clamp((t - 0.2)/0.6)
    txt(ctx, s, docu.VW/2, 104, _fs(30), "#f4efe4", SANS, True, "center", a, 5)
    if sub: txt(ctx, sub, docu.VW/2, 146, _fs(22), "#c9a86a", SANS, True, "center", a, 2)

def _cap(ctx, t, dur, s, sub=None):
    if not s: return
    VW, VH = docu.VW, docu.VH
    a = clamp((t - 0.4)/0.6)*clamp((dur - t)/0.5)
    txt(ctx, s, VW/2, VH - 112, _fs(36), "#f4efe4", SERIF, False, "center", a)
    if sub: txt(ctx, sub, VW/2, VH - 72, _fs(22), "#c9a86a", SANS, True, "center", a, 3)

# ---------------------------------------------------------------- the spacecraft (rough shapes, metres)
def _voyager():
    bus, dish, inner, booms, rtg, plat, rec = (Part(n) for n in ("bus", "dish", "dish_in", "booms", "rtg", "plat", "record"))
    frustum(bus, -0.24, 0.24, 0.95, 0.95, "#3b3d42", n=10, stripes=(1, "#4a4c52"))          # ten-sided bus
    disc(bus, -0.24, 0.95, "#2c2e33", -1, n=10); disc(bus, 0.24, 0.95, "#5a5d63", 1, n=10)
    frustum(dish, 0.3, 0.95, 0.35, 1.85, "#e9e8e2", n=32, spec=0.5)                          # 3.7 m high-gain dish
    frustum(inner, 0.32, 0.95, 0.33, 1.83, "#d6d4cc", n=32, inward=True, spec=0.3)
    for k in range(3):                                                                         # subreflector struts
        a = k*2*math.pi/3; y, z = 1.6*math.cos(a), 1.6*math.sin(a)
        box(dish, (1.45, y*0.5, z*0.5), (1.1, 0.05, 0.05), "#c8c8c8")
    box(dish, (2.0, 0, 0), (0.08, 0.5, 0.5), "#d9d9d9")
    box(booms, (-0.1, 0, -2.0), (0.08, 0.08, 3.2), "#8c8f95")                                 # RTG boom
    for i in range(3): box(rtg, (-0.1, 0, -1.6 - i*0.62), (0.42, 0.42, 0.5), "#2a2c30")   # three RTGs
    box(booms, (-0.1, 0, 2.0), (0.08, 0.08, 3.0), "#8c8f95")                                  # science boom
    box(plat, (-0.1, 0.1, 3.6), (0.5, 0.45, 0.6), "#6a6d74")                                  # scan platform (cameras)
    box(plat, (-0.1, 0.45, 3.65), (0.22, 0.3, 0.3), "#3a3c41")
    box(booms, (-0.1, 4.2, 0.6), (0.05, 8.0, 0.05), "#b9bcc2")                                 # magnetometer boom (shortened)
    rec.add([(-0.1, 0.96, -0.2), (0.15, 0.96, -0.2), (0.15, 0.96, 0.18), (-0.1, 0.96, 0.18)], [0, 1, 0], "#d8b04c", 0.9)
    return [booms, rtg, bus, rec, inner, dish, plat]
VOY = _voyager()

def _sun(ctx, x, y, r, a=1.0):
    puff(ctx, x, y, r*9, 0.25*a, (1, 0.85, 0.55)); puff(ctx, x, y, r*3, 0.6*a, (1, 0.92, 0.7)); _dot(ctx, x, y, a, r, (1, 0.97, 0.88))

def _planet(ctx, x, y, r, kind, t=0.0):
    """Our own drawn Jupiter or Saturn (not a photo): banded disc, rings for Saturn."""
    if kind == "saturn":
        ctx.save(); ctx.translate(x, y); ctx.scale(1, 0.28)
        for rr, a in ((2.25, 0.35), (2.0, 0.55), (1.7, 0.5), (1.45, 0.25)):
            ctx.set_source_rgba(0.85, 0.78, 0.6, a); ctx.set_line_width(r*0.16); ctx.arc(0, 0, r*rr, math.pi, 2*math.pi); ctx.stroke()
        ctx.restore()
    bands = [(0.9, 0.82, 0.68), (0.78, 0.6, 0.45), (0.93, 0.88, 0.78), (0.72, 0.52, 0.38), (0.9, 0.84, 0.72), (0.8, 0.66, 0.5)] if kind == "jupiter" \
        else [(0.93, 0.87, 0.68), (0.86, 0.78, 0.58), (0.95, 0.9, 0.74), (0.84, 0.75, 0.55)]
    ctx.save(); ctx.arc(x, y, r, 0, 2*math.pi); ctx.clip()
    n = 14
    for i in range(n):
        c = bands[i % len(bands)]; ctx.set_source_rgb(*c)
        y0 = y - r + 2*r*i/n + math.sin(t*0.3)*r*0.01; ctx.rectangle(x - r, y0 - 1, 2*r, 2*r/n + 3); ctx.fill()
    if kind == "jupiter":
        ctx.save(); ctx.translate(x + r*0.28, y + r*0.36); ctx.scale(1, 0.55); ctx.set_source_rgb(0.75, 0.38, 0.25); ctx.arc(0, 0, r*0.16, 0, 2*math.pi); ctx.fill(); ctx.restore()
    g = cairo.RadialGradient(x - r*0.5, y - r*0.2, r*0.2, x, y, r*1.05)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(0.7, 0, 0, 0, 0.15); g.add_color_stop_rgba(1, 0, 0, 0, 0.85)
    ctx.set_source(g); ctx.rectangle(x - r, y - r, 2*r, 2*r); ctx.fill(); ctx.restore()
    if kind == "saturn":
        ctx.save(); ctx.translate(x, y); ctx.scale(1, 0.28)
        for rr, a in ((2.25, 0.35), (2.0, 0.55), (1.7, 0.5), (1.45, 0.25)):
            ctx.set_source_rgba(0.88, 0.8, 0.62, a); ctx.set_line_width(r*0.16); ctx.arc(0, 0, r*rr, 0, math.pi); ctx.stroke()
        ctx.restore()

def voyager(mode="cruise", text=None, sub=None):
    """mode: cruise | dark (far out, the Sun just a bright star) | signal (radio waves to Earth) | quiet (only a carrier tone) |
    jupiter | saturn | turn (turning back towards the Sun for the family portrait)."""
    def fn(ctx, t, dur):
        VW, VH = docu.VW, docu.VH
        _stars(ctx, t, seed=7, alpha=0.7 if mode == "dark" else 1.0)
        big = _big()
        if mode in ("cruise", "signal", "quiet", "turn"): _sun(ctx, VW*0.08, VH*0.3, 8*_u(), 0.9)
        if mode == "dark": _dot(ctx, VW*0.1, VH*0.28, 0.9, 3.0*_u(), (1, 0.95, 0.85))
        if mode == "jupiter": _planet(ctx, VW*0.25, VH*0.62, VH*0.55, "jupiter", t)
        if mode == "saturn": _planet(ctx, VW*0.2, VH*0.55, VH*0.22, "saturn", t)
        yaw = 0.8 + 0.06*math.sin(t*0.15) + (0.7*ease(clamp((t - 1.0)/max(1, dur - 2))) if mode == "turn" else 0.0)
        R = rot(0.4, yaw, 0.15 + 0.03*math.sin(t*0.2))
        cx = VW*(0.62 if mode in ("jupiter", "saturn") else 0.55)
        center, sc = fit_view(VOY, R, (cx, VH*0.47), 0.55 if big else 0.85, 0.62, VW, VH, dist=70)
        if mode == "dark": sc *= 0.55; center = (VW*0.55 + (center[0] - VW*0.55)*0.55, VH*0.47 + (center[1] - VH*0.47)*0.55)
        glow = {"dish": ((1, 0.85, 0.6), 0.15)} if mode in ("cruise", "jupiter", "saturn") else None
        render(ctx, VOY, R, center, sc, dist=70, glow=glow)
        if mode in ("signal", "quiet"):
            (dx, dy), _ = project((2.0, 0, 0), R, center, sc, 70)
            for k in range(6):
                ph = (t*0.35 + k/6) % 1.0; rr = 40 + ph*VW*0.7
                a = (1 - ph)*(0.5 if mode == "signal" else 0.22)
                ctx.set_source_rgba(0.55, 0.8, 1, a); ctx.set_line_width(2 if mode == "signal" else 1.2)
                ctx.arc(dx, dy, rr, math.pi*0.82, math.pi*1.18); ctx.stroke()
        _cap(ctx, t, dur, text, sub)
    return fn

# ---------------------------------------------------------------- the route past Jupiter and Saturn (not to scale)
def _route_pts():
    # top-down, Sun at origin, distances squashed (r -> sqrt) so all fits; angles chosen for clarity
    E = (math.radians(200), 1.0); J = (math.radians(105), 5.2); S = (math.radians(55), 9.5)
    def P(a, r): q = math.sqrt(r); return np.array([q*math.cos(a), q*math.sin(a)])
    pe, pj, ps = P(*E), P(*J), P(*S)
    out = ps + (ps - pj)*0.9 + np.array([0.6, 0.9])
    c1 = pe + np.array([-0.6, 1.4]); c2 = pj + np.array([-0.9, -0.3])
    c3 = pj + (pj - c2)*0.6; c4 = ps + np.array([-0.4, -0.5])
    def bez(a, b, c, d, n=60):
        s = np.linspace(0, 1, n)[:, None]; return (1-s)**3*a + 3*(1-s)**2*s*b + 3*(1-s)*s**2*c + s**3*d
    seg = np.concatenate([bez(pe, c1, c2, pj), bez(pj, c3, c4, ps)[1:], bez(ps, ps + (ps - c4)*0.5, out - np.array([0.2, 0.4]), out)[1:]])
    return pe, pj, ps, seg

def solar_route(f0=0.0, f1=1.0, title="", marks=True):
    """Voyager 1's path: Earth (Sept 1977) -> Jupiter (March 1979) -> Saturn (Nov 1980) -> out of the plane of the planets."""
    pe, pj, ps, seg = _route_pts()
    stops = [(0, "EARTH", "Launch · 5 Sept 1977"), (59, "JUPITER", "Closest · 5 March 1979"), (118, "SATURN", "Closest · 12 Nov 1980")]
    def fn(ctx, t, dur):
        VW, VH = docu.VW, docu.VH
        _stars(ctx, t, seed=3, alpha=0.6)
        lo = np.minimum(seg.min(0), -3.2); hi = np.maximum(seg.max(0), 3.2)
        s = min(VW*0.86/(hi[0] - lo[0]), VH*0.7/(hi[1] - lo[1]))
        mid = (lo + hi)/2; c = np.array([VW/2 - mid[0]*s, VH*0.56 + mid[1]*s])
        def P(p): return c[0] + p[0]*s, c[1] - p[1]*s
        _sun(ctx, *P((0, 0)), 9*_u())
        for r, nm in ((1.0, "Earth"), (5.2, "Jupiter"), (9.5, "Saturn")):
            ctx.set_source_rgba(0.6, 0.7, 0.85, 0.28); ctx.set_line_width(1.2); ctx.arc(*P((0, 0)), math.sqrt(r)*s, 0, 2*math.pi); ctx.stroke()
        k = lerp(f0, f1, ease(clamp((t - 0.6)/max(1.0, dur - 1.8))))
        n = max(2, int(k*(len(seg) - 1)) + 1)
        ctx.set_source_rgba(1, 0.78, 0.4, 0.95); ctx.set_line_width(3*_u()); ctx.set_dash([])
        ctx.move_to(*P(seg[0]))
        for p in seg[1:n]: ctx.line_to(*P(p))
        ctx.stroke()
        for (x, y), col, r in ((P(pe), (0.45, 0.7, 1.0), 6), (P(pj), (0.9, 0.75, 0.55), 13), (P(ps), (0.93, 0.86, 0.62), 11)):
            _dot(ctx, x, y, 1, r*_u(), col)
        if marks:
            for i, nm, lab in stops:
                if n - 1 >= i:
                    x, y = P(seg[i]); a = clamp((n - 1 - i)/6)
                    txt(ctx, nm, x + 22, y - 12, _fs(22), "#f4efe4", SANS, True, "left", a, 3)
                    txt(ctx, lab, x + 22, y + 16, _fs(18), "#c9a86a", SANS, False, "left", a)
        hx, hy = P(seg[n - 1]); _dot(ctx, hx, hy, 1, 4*_u(), (1, 0.9, 0.6))
        txt(ctx, "Not to scale", VW - (60 if _big() else 30), VH - 60, _fs(18), "#8a8f98", SANS, False, "right", 0.8)
        _title(ctx, t, title or "VOYAGER 1'S ROUTE")
    return fn

# ---------------------------------------------------------------- a signal crossing the gap
def light_signal(hours="almost a day", dist="", title="", back=False, note=None):
    """Earth on the left, Voyager on the right, a radio pulse crossing between them (one way, or there and back)."""
    def fn(ctx, t, dur):
        VW, VH = docu.VW, docu.VH
        _stars(ctx, t, seed=9, alpha=0.6)
        ex, vx, y = VW*0.1, VW*0.9, VH*0.52
        _dot(ctx, ex, y, 1, 14*_u(), (0.4, 0.65, 1.0)); _dot(ctx, vx, y, 1, 4*_u(), (1, 0.9, 0.65))
        txt(ctx, "EARTH", ex, y + 60, _fs(22), "#f4efe4", SANS, True, "center", 1, 3)
        txt(ctx, "VOYAGER 1", vx, y + 60, _fs(22), "#f4efe4", SANS, True, "center", 1, 3)
        ctx.set_source_rgba(0.6, 0.7, 0.85, 0.25); ctx.set_line_width(1); ctx.set_dash([6, 10]); ctx.move_to(ex + 30, y); ctx.line_to(vx - 20, y); ctx.stroke(); ctx.set_dash([])
        T = max(1.0, dur - 1.2); u = clamp((t - 0.6)/T)
        if back:
            leg = u*2; x = lerp(ex + 20, vx - 10, leg) if leg < 1 else lerp(vx - 10, ex + 20, leg - 1)
            col = (0.55, 0.85, 1) if leg < 1 else (1, 0.8, 0.45)
            lab = "COMMAND" if leg < 1 else "REPLY"
        else:
            x = lerp(vx - 10, ex + 20, u); col = (1, 0.8, 0.45); lab = "SIGNAL"
        _dot(ctx, x, y, 1, 6*_u(), col); txt(ctx, lab, x, y - 30, _fs(18), "#dfe6ee", MONO, True, "center", 0.9, 2)
        txt(ctx, hours, VW/2, y - 150*_u(), _fs(54), "#f4efe4", SERIF, False, "center", clamp((t - 0.8)/0.6))
        if dist: txt(ctx, dist, VW/2, y - 92*_u(), _fs(24), "#c9a86a", SANS, True, "center", clamp((t - 1.2)/0.6), 3)
        if note: txt(ctx, note, VW/2, y + 170*_u(), _fs(22), "#b8bec8", SANS, False, "center", clamp((t - 1.6)/0.6))
        _title(ctx, t, title or "THE SPEED OF LIGHT")
    return fn

# ---------------------------------------------------------------- telemetry
def telemetry(mode="ok", title=None):
    """mode: ok (readable frames) | stuck (the same pattern of ones and zeros, over and over) | back (readable again)."""
    rnd = np.random.default_rng(5)
    rows_ok = ["FDS  %04X  %s" % (int(rnd.integers(0, 65535)), " ".join("%02X" % int(v) for v in rnd.integers(0, 255, 10))) for _ in range(40)]
    def fn(ctx, t, dur):
        VW, VH = docu.VW, docu.VH
        ctx.set_source_rgb(0.02, 0.03, 0.035); ctx.rectangle(0, 0, VW, VH); ctx.fill()
        puff(ctx, VW*0.5, VH*0.5, VW*0.7, 0.1, (0.4, 0.9, 0.7) if mode != "stuck" else (1, 0.4, 0.3))
        big = _big(); x0 = 120 if big else 40; fs = _fs(24); lh = fs*1.55
        head = {"ok": "TELEMETRY · READABLE", "stuck": "TELEMETRY · UNREADABLE (from 14 NOV 2023)", "back": "ENGINEERING DATA · 20 APRIL 2024"}[mode]
        txt(ctx, head, x0, 170, _fs(24), "#c9a86a", MONO, True, "left", clamp(t/0.5), 1)
        scroll = t*2.2; n = int((VH - 300)/lh)
        for i in range(n):
            k = int(scroll) + i
            if mode == "stuck":
                s = ("1010 1100 " * 8)[:64 if big else 30]; col = "#ff8a75"
            else:
                s = rows_ok[k % len(rows_ok)][:64 if big else 30]; col = "#9ff0c8"
            a = clamp((t*6 - i)/3) * (0.35 + 0.65*(i/n))
            txt(ctx, s, x0, 240 + i*lh - (scroll % 1)*lh, fs, col, MONO, False, "left", a)
        if mode == "back" and t > 1.0:
            txt(ctx, "HEALTH AND STATUS: OK", VW/2, VH - 120, _fs(34), "#f4efe4", SANS, True, "center", clamp((t - 1.0)/0.5), 4)
        if title: _title(ctx, t, title)
    return fn

# ---------------------------------------------------------------- the flight data subsystem's memory
def memory_chip(mode="chip"):
    """mode: whole (all 68 KB) | chip (one bad chip, about 3% of it corrupted) | move (code relocated, unused code deleted)."""
    rnd = np.random.default_rng(11)
    bad = set(map(int, rnd.choice(400, 12, replace=False)))          # 12 of 400 cells = 3%
    def fn(ctx, t, dur):
        VW, VH = docu.VW, docu.VH
        ctx.set_source_rgb(0.03, 0.035, 0.05); ctx.rectangle(0, 0, VW, VH); ctx.fill()
        big = _big()
        if mode == "whole":
            _title(ctx, t, "THE WHOLE COMPUTER MEMORY", "about 68 kilobytes, built in the 1970s")
            cols, rows = (34, 16) if big else (20, 20); cw = min(VW*0.8/cols, VH*0.55/rows)
            x0 = VW/2 - cols*cw/2; y0 = VH*0.32
            for i in range(cols*rows):
                a = clamp((t*60 - i)/40)
                ctx.set_source_rgba(0.35, 0.6, 0.85, 0.75*a); ctx.rectangle(x0 + (i % cols)*cw + 1, y0 + (i//cols)*cw + 1, cw - 2, cw - 2); ctx.fill()
            return
        cols = 20; cw = min(VW*0.6, VH*0.58)/cols; x0 = VW/2 - cols*cw/2; y0 = VH*0.27
        ctx.set_source_rgb(0.12, 0.13, 0.16); ctx.rectangle(x0 - 16, y0 - 16, cols*cw + 32, cols*cw + 32); ctx.fill()
        for p in range(10):                                         # chip pins
            for side in (-1, 1):
                ctx.set_source_rgb(0.7, 0.7, 0.72); ctx.rectangle(x0 + p*cols*cw/10 + 8, (y0 - 30) if side < 0 else (y0 + cols*cw + 16), 10, 14); ctx.fill()
        k = ease(clamp((t - 1.0)/max(1, dur - 2.5)))
        for i in range(cols*cols):
            cx_, cy_ = x0 + (i % cols)*cw, y0 + (i//cols)*cw
            if i in bad:
                fl = 0.6 + 0.4*(math.sin(t*7 + i) > 0)
                if mode == "move": fl *= 1 - 0.6*k
                ctx.set_source_rgba(0.95, 0.25, 0.2, fl)
            else:
                ctx.set_source_rgba(0.35, 0.6, 0.85, 0.8)
            ctx.rectangle(cx_ + 1, cy_ + 1, cw - 2, cw - 2); ctx.fill()
        if mode == "chip":
            _title(ctx, t, "ONE FAULTY MEMORY CHIP", "about 3% of it corrupted beyond repair")
        else:
            _title(ctx, t, "MOVING THE CODE", "unused code deleted to make room")
            # code blocks fly from the bad cells to free space beside the chip
            for j, i in enumerate(sorted(bad)):
                sx, sy = x0 + (i % cols)*cw, y0 + (i//cols)*cw
                tx = (x0 - 110*_u() - (j % 2)*40*_u()) if j % 2 == 0 else (x0 + cols*cw + 70*_u() + (j % 3)*30*_u())
                ty = y0 + (j/len(bad))*cols*cw
                u = ease(clamp((t - 1.0 - j*0.12)/1.6))
                ctx.set_source_rgba(0.5, 1, 0.7, 0.95); ctx.rectangle(lerp(sx, tx, u), lerp(sy, ty, u), cw - 2, cw - 2); ctx.fill()
            a = clamp((t - 2.2)/0.6)
            txt(ctx, "deleted: old code for sending data from Jupiter", VW/2, VH - 110, _fs(22), "#ff9c8a", MONO, False, "center", a)
    return fn

# ---------------------------------------------------------------- the launch: Centaur makes up for an early shutdown
def centaur_burn():
    def fn(ctx, t, dur):
        VW, VH = docu.VW, docu.VH
        ctx.set_source_rgb(0.03, 0.035, 0.05); ctx.rectangle(0, 0, VW, VH); ctx.fill()
        _title(ctx, t, "5 SEPTEMBER 1977 · THE CLIMB TO ORBIT")
        big = _big(); bx = VW*0.18 if big else VW*0.1; bw = VW*(0.64 if big else 0.8); fs = _fs(22)
        # second stage: shuts down early
        u2 = clamp((t - 0.6)/1.6)
        y1 = VH*0.36
        txt(ctx, "TITAN SECOND STAGE · fuel left", bx, y1 - 18, fs, "#dfe6ee", SANS, True, "left", 1, 2)
        ctx.set_source_rgb(0.15, 0.16, 0.2); ctx.rectangle(bx, y1, bw, 34); ctx.fill()
        left2 = 1 - 0.82*u2
        ctx.set_source_rgb(0.85, 0.55, 0.3); ctx.rectangle(bx, y1, bw*left2, 34); ctx.fill()
        if u2 >= 1: txt(ctx, "SHUT DOWN EARLY · about 1,200 lb unburned", bx, y1 + 74, fs, "#ff9c8a", MONO, True, "left", clamp((t - 2.2)/0.4))
        # Centaur: burns longer than planned, nearly to empty
        y2 = VH*0.62; u3 = clamp((t - 2.8)/max(1.0, dur - 3.8))
        txt(ctx, "CENTAUR UPPER STAGE · fuel left", bx, y2 - 18, fs, "#dfe6ee", SANS, True, "left", clamp((t - 2.6)/0.4), 2)
        ctx.set_source_rgb(0.15, 0.16, 0.2); ctx.rectangle(bx, y2, bw, 34); ctx.fill()
        left3 = lerp(1.0, 0.012, ease(u3))
        ctx.set_source_rgb(0.45, 0.75, 1.0); ctx.rectangle(bx, y2, bw*left3, 34); ctx.fill()
        plan = 0.3                                                     # where a normal burn would have stopped
        ctx.set_source_rgba(1, 1, 1, 0.7); ctx.set_line_width(2); ctx.set_dash([5, 5]); ctx.move_to(bx + bw*plan, y2 - 8); ctx.line_to(bx + bw*plan, y2 + 42); ctx.stroke(); ctx.set_dash([])
        txt(ctx, "planned cut-off", bx + bw*plan, y2 + 72, _fs(18), "#b8bec8", SANS, False, "center", clamp((t - 2.8)/0.4))
        if u3 >= 1: txt(ctx, "CUT-OFF: 3.4 SECONDS OF FUEL TO SPARE", VW/2, VH - 110, _fs(32), "#f4efe4", SANS, True, "center", clamp((t - 2.8 - (dur - 3.8))/0.4), 3)
    return fn

# ---------------------------------------------------------------- the heliosphere
def heliosphere(mode="cross"):
    """mode: cross (Voyager 1 moving out through the termination shock and the heliopause) | particles (Aug 2012 readings)."""
    def fn(ctx, t, dur):
        VW, VH = docu.VW, docu.VH
        _stars(ctx, t, seed=21, alpha=0.5)
        if mode == "particles":
            ctx.set_source_rgba(0, 0, 0, 0.6); ctx.rectangle(0, 0, VW, VH); ctx.fill()
            _title(ctx, t, "WHAT VOYAGER 1 MEASURED · 2012")
            big = _big(); x0, x1 = VW*(0.14 if big else 0.1), VW*(0.86 if big else 0.92); y0, y1 = VH*0.28, VH*0.78
            ctx.set_source_rgba(1, 1, 1, 0.4); ctx.set_line_width(1.5); ctx.move_to(x0, y0); ctx.line_to(x0, y1); ctx.line_to(x1, y1); ctx.stroke()
            xc = lerp(x0, x1, 0.62)
            ctx.set_source_rgba(1, 1, 1, 0.5); ctx.set_dash([6, 6]); ctx.move_to(xc, y0); ctx.line_to(xc, y1); ctx.stroke(); ctx.set_dash([])
            txt(ctx, "25 AUG 2012", xc, y0 - 14, _fs(20), "#f4efe4", SANS, True, "center", 1, 2)
            u = clamp((t - 0.6)/max(1, dur - 1.6))
            xs = np.linspace(0, 1, 160)
            sol = np.where(xs < 0.62, 0.72 + 0.04*np.sin(xs*60), 0.08 + 0.02*np.sin(xs*50))
            cos = np.where(xs < 0.62, 0.25 + 0.15*xs, 0.62 + 0.03*np.sin(xs*40))
            for arr, col, lab, ly in ((sol, (1, 0.75, 0.35), "particles from the Sun", 0), (cos, (0.55, 0.8, 1), "cosmic rays from outside", 1)):
                m = max(2, int(u*len(xs)))
                ctx.set_source_rgb(*col); ctx.set_line_width(3)
                ctx.move_to(lerp(x0, x1, xs[0]), lerp(y1, y0, arr[0]))
                for xv, yv in zip(xs[1:m], arr[1:m]): ctx.line_to(lerp(x0, x1, xv), lerp(y1, y0, yv))
                ctx.stroke()
                txt(ctx, lab, x0 + 20, y1 + 50 + ly*36, _fs(20), "#%02x%02x%02x" % tuple(int(c*255) for c in col), SANS, True, "left", 1)
            txt(ctx, "shape of the change only · not real data", x1, y1 + 50, _fs(16), "#8a8f98", SANS, False, "right", 0.8)
            return
        cx, cy = VW*0.3, VH*0.55; R = min(VW*0.42, VH*0.42)
        g = cairo.RadialGradient(cx, cy, 0, cx, cy, R*1.15)
        g.add_color_stop_rgba(0, 1, 0.75, 0.4, 0.22); g.add_color_stop_rgba(0.62, 1, 0.6, 0.3, 0.1); g.add_color_stop_rgba(1, 0.5, 0.3, 0.6, 0.0)
        ctx.set_source(g); ctx.arc(cx, cy, R*1.15, 0, 2*math.pi); ctx.fill()
        for rr, lab, col in ((0.62, "TERMINATION SHOCK", (1, 0.75, 0.45)), (1.0, "HELIOPAUSE", (0.75, 0.6, 1))):
            ctx.save(); ctx.translate(cx, cy); ctx.scale(1.15, 1)
            ctx.arc(0, 0, R*rr, 0, 2*math.pi); ctx.restore(); ctx.set_source_rgba(*col, 0.85); ctx.set_line_width(3); ctx.stroke()
        _sun(ctx, cx, cy, 7*_u())
        txt(ctx, "TERMINATION SHOCK", cx, cy - R*0.62 - 14, _fs(18), "#ffcf9a", SANS, True, "center", 0.95, 2)
        txt(ctx, "HELIOPAUSE", cx, cy - R*1.0 - 14, _fs(18), "#c8b6ff", SANS, True, "center", 0.95, 2)
        txt(ctx, "INTERSTELLAR SPACE", VW*0.82, VH*0.22, _fs(22), "#dfe6ee", SANS, True, "center", 0.8, 4)
        u = ease(clamp((t - 0.5)/max(1, dur - 1.5)))
        rr = lerp(0.2, 1.22, u); a = math.radians(-18)
        vx, vy = cx + R*rr*1.15*math.cos(a), cy + R*rr*math.sin(a)
        _dot(ctx, vx, vy, 1, 5*_u(), (1, 0.95, 0.7))
        lab = "VOYAGER 1 · 2004" if rr < 0.68 else ("VOYAGER 1 · 2012" if rr < 1.08 else "VOYAGER 1 · INTERSTELLAR SPACE")
        txt(ctx, lab, vx + 16, vy + 34, _fs(18), "#f4efe4", SANS, True, "left", 1, 2)
        _title(ctx, t, "THE SUN'S BUBBLE", "the heliosphere · not to scale")
    return fn

# ---------------------------------------------------------------- the family portrait (14 Feb 1990)
def family_portrait():
    def fn(ctx, t, dur):
        VW, VH = docu.VW, docu.VH
        _stars(ctx, t, seed=31, alpha=0.6)
        cx, cy = VW*0.36, VH*0.6
        ctx.save(); ctx.translate(cx, cy); ctx.scale(1, 0.32)
        orbits = [(0.06, "Venus"), (0.09, "Earth"), (0.3, "Jupiter"), (0.46, "Saturn"), (0.66, "Uranus"), (0.84, "Neptune")]
        R = min(VW*0.42, VH*0.95)
        for r, nm in orbits:
            ctx.set_source_rgba(0.6, 0.7, 0.85, 0.3); ctx.set_line_width(2.5); ctx.arc(0, 0, r*R, 0, 2*math.pi); ctx.stroke()
        ctx.restore()
        _sun(ctx, cx, cy, 6*_u())
        ang = {"Venus": 1.5, "Earth": 2.75, "Jupiter": 2.9, "Saturn": 3.3, "Uranus": 3.6, "Neptune": 3.9}
        pts = {}
        for r, nm in orbits:
            px, py = cx + r*R*math.cos(ang[nm]), cy + 0.32*r*R*math.sin(ang[nm]); pts[nm] = (px, py)
            _dot(ctx, px, py, 1, (5 if nm in ("Jupiter", "Saturn") else 3.5)*_u(), (0.45, 0.7, 1) if nm == "Earth" else (0.95, 0.88, 0.7))
            txt(ctx, nm, px, py + 30, _fs(16), "#dfe6ee", SANS, True, "center", 0.85, 2)
        vx, vy = VW*0.84, VH*0.22
        _dot(ctx, vx, vy, 1, 5*_u(), (1, 0.9, 0.6)); txt(ctx, "VOYAGER 1", vx, vy - 26, _fs(20), "#f4efe4", SANS, True, "center", 1, 3)
        txt(ctx, "about 32° above the plane of the planets", vx, vy + 40, _fs(16), "#c9a86a", SANS, False, "center", 0.9)
        k = clamp((t - 1.0)/1.0)
        order = ["Neptune", "Uranus", "Saturn", "Jupiter", "Earth", "Venus"]
        i = min(len(order) - 1, int(clamp((t - 1.0)/max(1, dur - 2.0))*len(order)))
        tx, ty = pts[order[i]]
        ctx.set_source_rgba(1, 0.85, 0.5, 0.35*k); ctx.move_to(vx, vy); ctx.line_to(tx - 30, ty); ctx.line_to(tx + 30, ty); ctx.close_path(); ctx.fill()
        _title(ctx, t, "14 FEBRUARY 1990 · LOOKING BACK", "60 frames · six planets · not to scale")
    return fn

# ---------------------------------------------------------------- the Golden Record
def golden_record(items=()):
    """Our own drawing of the gold-plated record, with what it carries listed beside it."""
    def fn(ctx, t, dur):
        VW, VH = docu.VW, docu.VH
        ctx.set_source_rgb(0.02, 0.02, 0.03); ctx.rectangle(0, 0, VW, VH); ctx.fill()
        big = _big(); cx, cy = (VW*0.3, VH*0.52) if big else (VW*0.5, VH*0.42); r = min(VW, VH)*(0.3 if big else 0.28)
        puff(ctx, cx, cy, r*1.8, 0.25, GOLD)
        g = cairo.RadialGradient(cx - r*0.3, cy - r*0.3, r*0.1, cx, cy, r)
        g.add_color_stop_rgb(0, 0.98, 0.86, 0.5); g.add_color_stop_rgb(0.6, 0.83, 0.64, 0.28); g.add_color_stop_rgb(1, 0.55, 0.4, 0.15)
        ctx.set_source(g); ctx.arc(cx, cy, r, 0, 2*math.pi); ctx.fill()
        for k in range(26):                                              # grooves
            ctx.set_source_rgba(0.35, 0.25, 0.08, 0.25); ctx.set_line_width(1); ctx.arc(cx, cy, r*(0.38 + 0.6*k/26), 0, 2*math.pi); ctx.stroke()
        a = t*0.5                                                        # a slow glint going round
        ctx.save(); ctx.translate(cx, cy); ctx.rotate(a)
        gl = cairo.LinearGradient(-r, 0, r, 0); gl.add_color_stop_rgba(0.4, 1, 1, 1, 0); gl.add_color_stop_rgba(0.5, 1, 1, 0.9, 0.35); gl.add_color_stop_rgba(0.6, 1, 1, 1, 0)
        ctx.set_source(gl); ctx.arc(0, 0, r, 0, 2*math.pi); ctx.fill(); ctx.restore()
        ctx.set_source_rgb(0.72, 0.55, 0.22); ctx.arc(cx, cy, r*0.3, 0, 2*math.pi); ctx.fill()
        ctx.set_source_rgb(0.1, 0.08, 0.04); ctx.arc(cx, cy, r*0.03, 0, 2*math.pi); ctx.fill()
        txt(ctx, "12 inches · copper, plated with gold", cx, cy + r + 50, _fs(20), "#c9a86a", SANS, True, "center", clamp(t/0.6), 2)
        if items:
            x0 = VW*0.58 if big else VW*0.12; y0 = VH*0.3 if big else VH*0.78
            for i, s in enumerate(items):
                aa = clamp((t - 0.8 - i*0.7)/0.5)
                txt(ctx, s, x0, y0 + i*(58 if big else 42), _fs(30), "#f4efe4", SERIF, False, "left", aa)
    return fn

# ---------------------------------------------------------------- power from the RTGs
def power_curve():
    """Electrical power falling year by year (about 470 W at launch; the fuel's half-life is 87.7 years and the thermocouples age)."""
    def fn(ctx, t, dur):
        VW, VH = docu.VW, docu.VH
        ctx.set_source_rgb(0.03, 0.035, 0.05); ctx.rectangle(0, 0, VW, VH); ctx.fill()
        _title(ctx, t, "POWER FROM THE PLUTONIUM GENERATORS", "about 470 watts at launch · less every year")
        big = _big(); x0, x1 = VW*(0.14 if big else 0.12), VW*(0.86 if big else 0.92); y0, y1 = VH*0.28, VH*0.76
        ctx.set_source_rgba(1, 1, 1, 0.4); ctx.set_line_width(1.5); ctx.move_to(x0, y0); ctx.line_to(x0, y1); ctx.line_to(x1, y1); ctx.stroke()
        for yr in (1977, 1990, 2000, 2012, 2026):
            x = lerp(x0, x1, (yr - 1977)/49); txt(ctx, str(yr), x, y1 + 36, _fs(18), "#b8bec8", SANS, False, "center", 0.9)
        u = clamp((t - 0.5)/max(1, dur - 1.5)); xs = np.linspace(0, 1, 120); m = max(2, int(u*len(xs)))
        ys = 0.92*np.exp(-xs*0.95)                                        # a smooth decline: illustrative shape
        ctx.set_source_rgb(1, 0.75, 0.35); ctx.set_line_width(3.5)
        ctx.move_to(lerp(x0, x1, xs[0]), lerp(y1, y0, ys[0]))
        for xv, yv in zip(xs[1:m], ys[1:m]): ctx.line_to(lerp(x0, x1, xv), lerp(y1, y0, yv))
        ctx.stroke()
        steps = [(0.27, "cameras off (1990)"), (0.75, "heaters and instruments switched off, one by one"), (0.98, "two instruments still on (2026)")]
        for xv, lab in steps:
            if u > xv:
                px = lerp(x0, x1, xv); py = lerp(y1, y0, 0.92*math.exp(-xv*0.95))
                _dot(ctx, px, py, 1, 5, (1, 0.9, 0.7))
                txt(ctx, lab, px - 10 if xv > 0.6 else px + 10, py - 26, _fs(18), "#f4efe4", SANS, True, "right" if xv > 0.6 else "left", clamp((u - xv)*8))
        txt(ctx, "shape only · not exact figures", x1, y0 - 10, _fs(16), "#8a8f98", SANS, False, "right", 0.8)
    return fn

# ---------------------------------------------------------------- gravity assist at Jupiter
def gravity_assist():
    def fn(ctx, t, dur):
        VW, VH = docu.VW, docu.VH
        _stars(ctx, t, seed=13, alpha=0.6)
        jx, jy, jr = VW*0.5, VH*0.56, min(VW, VH)*0.15
        _planet(ctx, jx, jy, jr, "jupiter", t)
        e, q = 1.5, jr*1.5; pp = q*(1 + e); th_max = math.acos(-1/e)*0.93
        th = np.linspace(-th_max, th_max, 200); r = pp/(1 + e*np.cos(th))
        rot_a = math.radians(-115)                       # come in from lower left, leave towards upper right
        xs = jx + r*np.cos(th + rot_a); ys = jy - r*np.sin(th + rot_a)
        ok = (xs > -50) & (xs < VW + 50) & (ys > -50) & (ys < VH + 50); xs, ys = xs[ok], ys[ok]
        u = clamp((t - 0.5)/max(1, dur - 1.5)); m = max(2, int(u*len(xs)))
        ctx.set_source_rgba(1, 0.8, 0.45, 0.95); ctx.set_line_width(3)
        ctx.move_to(xs[0], ys[0])
        for x, y in zip(xs[1:m], ys[1:m]): ctx.line_to(x, y)
        ctx.stroke(); _dot(ctx, xs[m - 1], ys[m - 1], 1, 5*_u(), (1, 0.95, 0.75))
        _title(ctx, t, "A GRAVITY ASSIST", "Jupiter's pull bends the path and speeds Voyager up")
    return fn
