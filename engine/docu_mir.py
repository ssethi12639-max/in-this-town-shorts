"""Animated reconstructions for the Mir 1997 documentary (docs/05_mir).

Every scene is fn(ctx, t, dur) drawing into docu.VW x docu.VH (full screen or one half of a split).
They are illustrations of what the written sources say (Wikipedia: 'Mir', 'Mir EO-23', 'Progress M-34', 'Spektr',
'Shuttle-Mir program', 'Michael Foale'; NASA photo captions). Shapes and sizes are rough, not to scale,
and no numbers are drawn that are not in those sources.
"""
import math
import numpy as np
import cairo
import docu
from docu import txt, SANS, MONO, SERIF, clamp, lerp, ease
from docu_anim import Part, box, frustum, disc, render, fit_view, rot, puff, project
from docu_space import _stars, _dot, _title, _cap, _fs, _u, _big

WHITE, WHITE2, GOLDP, BLUEP = "#d8d5cc", "#bdb9ae", "#b8923c", "#2c3650"

def _xf(part, Rm, off):
    """Rotate and move a part built along +x into place."""
    Rm = np.asarray(Rm, float); off = np.asarray(off, float)
    part.faces = [(pts @ Rm.T + off, Rm @ n, col, spec) for pts, n, col, spec in part.faces]
    return part

def _module(name, length, r, col=WHITE, n=16, taper=None):
    p = Part(name)
    frustum(p, 0, length, r, r, col, n=n, stripes=(2, WHITE2))
    disc(p, length, r*0.55 if taper else r, "#9a968c", 1, n=n)
    return p

def _wing(name, c, s, col=BLUEP):
    p = Part(name); box(p, c, s, col, spec=0.6); return p

AX_Y = rot(az=math.pi/2)        # +x -> +y
AX_NY = rot(az=-math.pi/2)      # +x -> -y
AX_Z = rot(ay=-math.pi/2)       # +x -> +z
AX_NZ = rot(ay=math.pi/2)       # +x -> -z
NODE = np.array([14.2, 0, 0])

def _mir(with_progress_docked=False):
    parts = []
    k1 = Part("kvant1"); frustum(k1, -6, 0, 2.0, 2.0, WHITE, n=16, stripes=(2, WHITE2)); disc(k1, -6, 1.2, "#9a968c", -1, n=16); parts.append(k1)
    core = Part("core"); frustum(core, 0, 9, 2.1, 2.1, WHITE, n=16, stripes=(2, WHITE2)); frustum(core, 9, 13.2, 1.45, 1.45, WHITE, n=16)
    disc(core, 9, 2.1, "#a8a49a", 1, n=16); frustum(core, 13.2, 15.2, 1.15, 1.15, "#c9c6bd", n=14); parts.append(core)
    for nm, R in (("kvant2", AX_Y), ("kristall", AX_NY), ("spektr", AX_Z), ("priroda", AX_NZ)):
        m = _module(nm, 12.0, 2.0, taper=True); _xf(m, R, NODE + R @ np.array([1.15, 0, 0])); parts.append(m)
    soy = Part("soyuz"); frustum(soy, 15.2, 17.5, 1.1, 1.1, "#8e8a6e", n=14); frustum(soy, 17.5, 19.8, 1.3, 1.3, "#7d7a62", n=14)
    disc(soy, 19.8, 1.3, "#5a584a", 1, n=14); box(soy, (18.6, 0, 0), (1.6, 10.0, 0.04), BLUEP, 0.6); parts.append(soy)
    # solar wings (rough): core, Kvant-2, Kristall, Priroda in dark blue; Spektr's four in gold
    parts.append(_wing("core_w", (4.5, 0, 0), (3.0, 20.0, 0.05)))
    parts.append(_wing("k2_w", (14.2, 11.0, 0), (3.0, 0.05, 20.0)))
    parts.append(_wing("kr_w", (14.2, -11.0, 0), (3.0, 0.05, 18.0)))
    parts.append(_wing("k1_w", (-3.0, 0, 0), (2.5, 0.05, 14.0)))
    sw = Part("spektr_w")
    for zz in (9.6, 12.0):
        box(sw, (14.2 + 6.0, 0, zz + 1.15), (10.0, 2.6, 0.05), GOLDP, 0.7)
        box(sw, (14.2 - 6.0, 0, zz + 1.15), (10.0, 2.6, 0.05), GOLDP, 0.7)
    parts.append(sw)
    if with_progress_docked: parts.append(_progress(-6.0, docked=True))
    return parts

def _progress(x_end=0.0, docked=False):
    p = Part("progress")
    frustum(p, -7.2, -4.2, 1.35, 1.35, "#8c8a78", n=14); frustum(p, -4.2, -1.2, 1.1, 1.1, "#b6b29c", n=14); frustum(p, -1.2, 0, 1.1, 0.5, "#a6a28c", n=14)
    disc(p, -7.2, 1.35, "#55534a", -1, n=14)
    box(p, (-5.6, 0, 0), (1.4, 10.0, 0.04), BLUEP, 0.6)
    if docked: _xf(p, np.eye(3), (x_end, 0, 0))
    return p

MIR = _mir()
PROG = _progress()

def _label(ctx, p, R, center, sc, s, a, dx=60, dy=-50, col="#f4efe4", dist=90):
    (x, y), _ = project(p, R, center, sc, dist)
    ctx.set_source_rgba(1, 1, 1, 0.6*a); ctx.set_line_width(1.5); ctx.move_to(x, y); ctx.line_to(x + dx, y + dy); ctx.stroke()
    txt(ctx, s, x + dx + (8 if dx >= 0 else -8), y + dy - 6, _fs(22), col, SANS, True, "left" if dx >= 0 else "right", a, 3)

def _earth_limb(ctx, t):
    VW, VH = docu.VW, docu.VH
    r = VW*1.6; cx, cy = VW*0.5, VH + r*0.97
    g = cairo.RadialGradient(cx, cy, r*0.96, cx, cy, r*1.03)
    g.add_color_stop_rgba(0, 0.1, 0.25, 0.5, 1); g.add_color_stop_rgba(0.6, 0.2, 0.45, 0.8, 0.9); g.add_color_stop_rgba(1, 0.3, 0.55, 1, 0)
    ctx.set_source(g); ctx.arc(cx, cy, r*1.03, 0, 2*math.pi); ctx.fill()

def mir(mode="overview", text=None, sub=None):
    """mode: overview | spektr (Spektr and its four gold arrays labelled) | soyuz (the docked lifeboat) |
    approach (the cargo ship closing in) | impact (the ship strikes Spektr's array and hull) |
    dark (after the collision: no power, slowly tumbling) | sealed (Spektr closed off, in vacuum)."""
    def fn(ctx, t, dur):
        VW, VH = docu.VW, docu.VH
        _stars(ctx, t, seed=21, drift=2.0)
        if mode in ("overview", "spektr", "soyuz"): _earth_limb(ctx, t)
        u = t/max(1.0, dur)
        yaw = -0.75 + 0.05*t
        if mode == "dark": R = rot(0.5 + 0.05*t, -0.9 + 0.09*t, 0.2 + 0.07*t)    # the uncontrolled tumble
        else: R = rot(0.55, yaw, 0.12)
        parts = list(MIR); xf = {}
        if mode in ("impact", "dark", "sealed"):
            k = ease(clamp((t - dur*0.45)/0.6)) if mode == "impact" else 1.0
            c = np.array([14.2 + 6.0, 0, 10.75])
            Rb = rot(0.35*k, 0.0, 0.18*k); xf["spektr_w"] = (Rb, c - Rb @ c)
        center, sc = fit_view(MIR, R, (VW*0.5, VH*0.52), 0.62 if _big() else 0.9, 0.66, VW, VH, dist=90)
        glow = {"spektr": ((0.2, 0.2, 0.25), 0.55), "spektr_w": ((0.15, 0.13, 0.1), 0.4)} if mode == "sealed" else {}
        if mode == "spektr": glow = {"spektr_w": ((1, 0.85, 0.4), 0.35 + 0.15*math.sin(t*2))}
        if mode == "soyuz": glow = {"soyuz": ((1, 0.85, 0.5), 0.3 + 0.1*math.sin(t*2))}
        if mode in ("approach", "impact"):
            if mode == "approach": pos = np.array([lerp(-60, -34, ease(u)), lerp(-8, -3, ease(u)), lerp(30, 17, ease(u))])
            else:
                k = ease(clamp(t/(dur*0.45)))
                pos = np.array([lerp(-34, 12.5, k), lerp(-3, 0.0, k), lerp(17, 11.5, k)])
                if t > dur*0.45: pos = pos + np.array([-1.2, 0.4, 1.6])*ease(clamp((t - dur*0.45)/1.5))
            Rp = rot(0.0, -0.45, 0.05)
            xf["progress"] = (Rp, pos)
            parts = parts + [PROG]
        if mode == "dark": ctx.save(); render(ctx, parts, R, center, sc, dist=90, xforms=xf, glow={"core": ((0, 0, 0), 0.35)}); ctx.restore()
        else: render(ctx, parts, R, center, sc, dist=90, xforms=xf, glow=glow)
        if mode == "impact" and t > dur*0.45:
            (hx, hy), _ = project((12.5, 0.0, 11.5), R, center, sc, 90)
            a = clamp(1 - (t - dur*0.45)/1.2)
            puff(ctx, hx, hy, 160*_u()*(1.2 - a), 0.9*a, (1, 0.9, 0.7))
            rnd = np.random.default_rng(3)
            for i in range(26):
                ang, sp = rnd.random()*2*math.pi, 40 + rnd.random()*160
                d = (t - dur*0.45)*sp*_u()
                ctx.set_source_rgba(0.9, 0.85, 0.7, clamp(1 - (t - dur*0.45)/2.5)); ctx.rectangle(hx + math.cos(ang)*d, hy + math.sin(ang)*d, 3, 3); ctx.fill()
        a = clamp((t - 0.6)/0.6)
        if mode == "spektr":
            _label(ctx, (14.2, 0, 12.5), R, center, sc, "SPEKTR", a, 70, -70, "#ffd68a")
            txt(ctx, "Four solar arrays · about half the station's power", VW/2, VH - 150, _fs(24), "#c9a86a", SANS, True, "center", a, 2)
            txt(ctx, "Living quarters for the American astronauts", VW/2, VH - 112, _fs(24), "#c9a86a", SANS, True, "center", a, 2)
        if mode == "overview":
            for p, s, dx, dy in (((14.2, 0, 12.5), "SPEKTR", 70, -60), ((3.0, 0, 2.1), "CORE MODULE", -80, 70), ((-5, 0, 2.0), "KVANT-1", -70, -70),
                                 ((14.2, 12.5, 0), "KVANT-2", 60, -60), ((14.2, -12.5, 0), "KRISTALL", -60, 60), ((14.2, 0, -12.5), "PRIRODA", 60, 60)):
                _label(ctx, p, R, center, sc, s, a*clamp((t - 1.0)/0.8), dx, dy)
        if mode == "soyuz": _label(ctx, (19.8, 0, 1.3), R, center, sc, "SOYUZ TM-25 · THE LIFEBOAT", a, -60, -90, "#ffd68a")
        if mode == "sealed": _label(ctx, (14.2, 0, 12.5), R, center, sc, "SPEKTR · SEALED OFF, IN VACUUM", a, 70, -60, "#9fb6d6")
        _cap(ctx, t, dur, text, sub)
    return fn

# ---------------------------------------------------------------- 2D cutaways
def _tube(ctx, x0, y0, x1, r, fill=(0.82, 0.8, 0.74), line=(0.35, 0.34, 0.3)):
    ctx.set_source_rgb(*fill); ctx.rectangle(x0, y0 - r, x1 - x0, 2*r); ctx.fill()
    ctx.set_source_rgb(*line); ctx.set_line_width(3); ctx.move_to(x0, y0 - r); ctx.line_to(x1, y0 - r); ctx.move_to(x0, y0 + r); ctx.line_to(x1, y0 + r); ctx.stroke()

def fire():
    """The Vika backup oxygen canister burning in Kvant-1, and smoke spreading through the station."""
    def fn(ctx, t, dur):
        VW, VH = docu.VW, docu.VH
        ctx.set_source_rgb(0.03, 0.03, 0.04); ctx.rectangle(0, 0, VW, VH); ctx.fill()
        y, r = VH*0.55, VH*0.2
        x0, x1 = VW*0.06, VW*0.94
        _tube(ctx, x0, y, x1, r, fill=(0.3, 0.29, 0.27))
        kx = VW*0.2
        txt(ctx, "KVANT-1", kx, y - r - 20, _fs(22), "#c9a86a", SANS, True, "center", 1, 3)
        txt(ctx, "CORE MODULE  →", VW*0.62, y - r - 20, _fs(22), "#c9a86a", SANS, True, "center", 1, 3)
        ctx.set_source_rgb(0.2, 0.19, 0.17); ctx.rectangle(VW*0.34, y - r, 6, 2*r); ctx.fill()
        cx, cy = kx, y + r - 30*_u()
        on = clamp((t - 0.6)/0.4)*clamp((dur - 1.0 - t)/1.5 + 0.35)
        top = cy - 40*_u()
        ctx.save(); ctx.rectangle(x0, y - r, x1 - x0, 2*r); ctx.clip()
        puff(ctx, cx, top - 60*_u(), 380*_u(), 0.6*on, (1, 0.5, 0.15))                      # firelight on the walls
        s_ = ease(clamp((t - 0.8)/max(1, dur*0.7)))                                          # smoke spreading along the station
        for i in range(18):
            xx = kx + (x1 - kx)*s_*(i/17); ph = t*0.4 + i
            puff(ctx, xx + math.sin(ph)*20, y - r*0.45 + math.cos(ph*0.7)*r*0.3, r*1.5, 0.7*clamp(s_*3 - i/18), (0.38, 0.37, 0.36))
        ctx.set_source_rgb(0.18, 0.18, 0.2); ctx.rectangle(cx - 18*_u(), cy - 40*_u(), 36*_u(), 44*_u()); ctx.fill()   # the canister
        rnd = np.random.default_rng(int(t*24))
        ctx.set_operator(cairo.OPERATOR_ADD)
        for i in range(48):
            h = (80 + rnd.random()*200)*_u()*on; w = (10 + rnd.random()*22)*_u()
            xx = cx + (rnd.random() - 0.5)*46*_u()
            g = cairo.LinearGradient(xx, top, xx, top - h)
            g.add_color_stop_rgba(0, 1, 0.95, 0.75, 0.8*on); g.add_color_stop_rgba(0.35, 1, 0.5, 0.1, 0.55*on); g.add_color_stop_rgba(1, 0.6, 0.1, 0.02, 0)
            ctx.set_source(g); ctx.rectangle(xx - w/2, top - h, w, h); ctx.fill()
        for i in range(40):                                                                  # molten metal spraying out
            ph = (t*1.1 + i/40) % 1.0; ang = -math.pi/2 + (((i*37) % 40)/40 - 0.5)*3.0
            d = ph*260*_u()
            ctx.set_source_rgba(1, 0.75, 0.3, (1 - ph)*on); ctx.arc(cx + math.cos(ang)*d, top + math.sin(ang)*d + ph*ph*90*_u(), 3*_u(), 0, 2*math.pi); ctx.fill()
        ctx.set_operator(cairo.OPERATOR_OVER); ctx.restore()
        _title(ctx, t, "THE FIRE", "A backup oxygen canister ('Vika') burns in Kvant-1")
    return fn

def leak(phase="leak"):
    """phase: leak (air escaping from Spektr through the hole) | cut (cables in the hatchway cut, hatch closed) |
    sealed (Spektr in vacuum, the rest of the station holding pressure)."""
    def fn(ctx, t, dur):
        VW, VH = docu.VW, docu.VH
        ctx.set_source_rgb(0.03, 0.03, 0.04); ctx.rectangle(0, 0, VW, VH); ctx.fill()
        y, r = VH*0.55, VH*0.16
        hx = VW*0.42
        vac = 1.0 if phase == "sealed" else (ease(clamp((t - 1.5)/max(1, dur - 2.5))) if phase == "cut" else 0.0)
        _tube(ctx, VW*0.04, y, hx, r, fill=(0.8, 0.78, 0.72))                                        # the rest of Mir
        _tube(ctx, hx + 14, y, VW*0.96, r, fill=tuple(lerp(a, b, vac*0.8) for a, b in zip((0.8, 0.78, 0.72), (0.16, 0.18, 0.24))))
        txt(ctx, "REST OF MIR", VW*0.22, y - r - 20, _fs(22), "#c9a86a", SANS, True, "center", 1, 3)
        txt(ctx, "SPEKTR", VW*0.7, y - r - 20, _fs(22), "#c9a86a", SANS, True, "center", 1, 3)
        # the hole in Spektr's hull and escaping air
        px = VW*0.8
        ctx.set_source_rgb(0, 0, 0); ctx.arc(px, y - r, 9*_u(), 0, 2*math.pi); ctx.fill()
        air = (1 - vac) if phase != "sealed" else 0
        for i in range(18):
            ph = (t*0.8 + i/18) % 1.0
            sx = lerp(VW*0.5, px, ph) + math.sin(i*2.3)*20; sy = lerp(y + r*0.6*math.sin(i), y - r, ph)
            if phase == "leak" or vac < 1: ctx.set_source_rgba(0.75, 0.85, 1, 0.55*(1 - ph)*air + 0.2*air); ctx.arc(sx, sy, 3*_u(), 0, 2*math.pi); ctx.fill()
        for i in range(8):
            ph = (t*0.9 + i/8) % 1.0
            ctx.set_source_rgba(0.75, 0.85, 1, 0.5*(1 - ph)*air); ctx.arc(px + math.sin(i)*ph*40, y - r - ph*120*_u(), (3 + ph*10)*_u(), 0, 2*math.pi); ctx.fill()
        # cables through the open hatchway
        cut = ease(clamp((t - 0.6)/0.8)) if phase == "cut" else (1.0 if phase == "sealed" else 0.0)
        for i, yy in enumerate((-0.5, -0.15, 0.2, 0.55)):
            ctx.set_source_rgb(0.15, 0.15, 0.15); ctx.set_line_width(5*_u())
            ctx.move_to(VW*0.28, y + yy*r); ctx.line_to(hx - 6 - 30*cut, y + yy*r); ctx.stroke()
            ctx.move_to(hx + 20 + 30*cut, y + yy*r); ctx.line_to(VW*0.6, y + yy*r); ctx.stroke()
            if cut < 1: ctx.move_to(hx - 6, y + yy*r); ctx.line_to(hx + 20, y + yy*r); ctx.stroke()
        # the hatch
        close = ease(clamp((t - 1.4)/0.8)) if phase == "cut" else (1.0 if phase == "sealed" else 0.0)
        ctx.set_source_rgb(0.55, 0.5, 0.42); ctx.rectangle(hx, y - r, 14, 2*r*close); ctx.fill()
        ctx.set_source_rgb(0.35, 0.33, 0.3); ctx.rectangle(hx, y - r, 14, 2*r); ctx.set_line_width(2); ctx.stroke()
        # pressure gauge (illustrative: no values)
        gx, gy, gr = VW*0.5, VH*0.2 + 40, 52*_u()
        p = 1 - (ease(clamp(t/max(1, dur)))*0.35 if phase == "leak" else (0.35*(1 - close) if phase == "cut" else 0))
        ctx.set_source_rgb(0.12, 0.12, 0.14); ctx.arc(gx, gy, gr, 0, 2*math.pi); ctx.fill()
        ctx.set_source_rgb(0.6, 0.58, 0.5); ctx.set_line_width(3); ctx.arc(gx, gy, gr, math.pi*0.75, math.pi*2.25); ctx.stroke()
        ang = math.pi*0.75 + p*math.pi*1.5
        ctx.set_source_rgb(1, 0.45, 0.3) if p < 0.9 else ctx.set_source_rgb(0.9, 0.9, 0.85)
        ctx.set_line_width(4); ctx.move_to(gx, gy); ctx.line_to(gx + math.cos(ang)*gr*0.85, gy + math.sin(ang)*gr*0.85); ctx.stroke()
        txt(ctx, "STATION PRESSURE (illustration)", gx, gy + gr + 30, _fs(18), "#9a968c", SANS, True, "center", 1, 2)
        title = {"leak": ("THE LEAK", "The hull of Spektr is punctured"), "cut": ("CUT THE CABLES, CLOSE THE HATCH", "Air and power cables ran through the open hatchway"),
                 "sealed": ("SPEKTR SEALED OFF", "The rest of the station holds its air")}[phase]
        _title(ctx, t, *title)
    return fn

def power(phase="lost"):
    """How much of the station's power came from Spektr's arrays (about half), and the ~70% restored after the repairs."""
    def fn(ctx, t, dur):
        VW, VH = docu.VW, docu.VH
        ctx.set_source_rgb(0.03, 0.03, 0.04); ctx.rectangle(0, 0, VW, VH); ctx.fill()
        bx, by, bw, bh = VW*0.18, VH*0.45, VW*0.64, VH*0.12
        ctx.set_source_rgb(0.15, 0.15, 0.17); ctx.rectangle(bx, by, bw, bh); ctx.fill()
        if phase == "lost":
            k = ease(clamp((t - 1.5)/1.2))
            ctx.set_source_rgb(0.3, 0.45, 0.75); ctx.rectangle(bx, by, bw*0.5, bh); ctx.fill()
            ctx.set_source_rgba(0.8, 0.62, 0.25, 1 - 0.85*k); ctx.rectangle(bx + bw*0.5, by, bw*0.5, bh); ctx.fill()
            txt(ctx, "OTHER ARRAYS", bx + bw*0.25, by + bh + 46, _fs(22), "#9fb6d6", SANS, True, "center", 1, 3)
            txt(ctx, "SPEKTR'S FOUR ARRAYS", bx + bw*0.75, by + bh + 46, _fs(22), "#e0b860", SANS, True, "center", 1, 3)
            txt(ctx, "about half", bx + bw*0.75, by - 24, _fs(26), "#f4efe4", SERIF, False, "center", clamp((t - 0.5)/0.6))
            if k > 0: txt(ctx, "CUT OFF", bx + bw*0.75, by + bh/2 + 10, _fs(32), "#ff7a5a", SANS, True, "center", k, 6)
            _title(ctx, t, "MIR'S ELECTRICAL POWER", "Illustration of the shares given in the sources")
        else:
            k = ease(clamp((t - 0.8)/1.4))
            ctx.set_source_rgb(0.3, 0.45, 0.75); ctx.rectangle(bx, by, bw*0.7*k, bh); ctx.fill()
            ctx.set_source_rgba(1, 1, 1, 0.5); ctx.set_line_width(2); ctx.move_to(bx + bw, by - 10); ctx.line_to(bx + bw, by + bh + 10); ctx.stroke()
            txt(ctx, "about 70% of the power before the collision", VW/2, by + bh + 50, _fs(24), "#f4efe4", SERIF, False, "center", k)
            _title(ctx, t, "AFTER THE REPAIRS", "Spektr's arrays reconnected through a special hatch cover")
    return fn

def thumb():
    """Foale's trick: his thumb held still against a window, timing how fast the stars moved past it."""
    def fn(ctx, t, dur):
        VW, VH = docu.VW, docu.VH
        ctx.set_source_rgb(0.05, 0.05, 0.06); ctx.rectangle(0, 0, VW, VH); ctx.fill()
        cx, cy, r = VW*0.5, VH*0.52, min(VW, VH)*0.36
        ctx.save(); ctx.arc(cx, cy, r, 0, 2*math.pi); ctx.clip()
        ctx.set_source_rgb(0.0, 0.004, 0.015); ctx.paint()
        rnd = np.random.default_rng(9)
        ang = t*0.05
        for x, y, s in rnd.random((160, 3)):
            px, py = (x - 0.5)*2.6*r, (y - 0.5)*2.6*r
            qx = cx + px*math.cos(ang) - py*math.sin(ang); qy = cy + px*math.sin(ang) + py*math.cos(ang)
            ctx.set_source_rgba(1, 1, 1, 0.25 + 0.7*s*s); ctx.arc(qx, qy, 0.8 + 1.8*s*s, 0, 2*math.pi); ctx.fill()
        # the thumb, fixed against the glass
        ctx.set_source_rgb(0.62, 0.47, 0.38)
        tx, ty = cx + r*0.12, cy + r*0.92
        ctx.save(); ctx.translate(tx, ty); ctx.rotate(-0.12); ctx.scale(1, 2.3); ctx.arc(0, 0, r*0.16, 0, 2*math.pi); ctx.restore(); ctx.fill()
        ctx.set_source_rgba(0.85, 0.75, 0.68, 0.6); ctx.save(); ctx.translate(tx + 2, cy + r*0.62); ctx.scale(1, 0.75); ctx.arc(0, 0, r*0.09, 0, 2*math.pi); ctx.restore(); ctx.fill()
        ctx.restore()
        ctx.set_source_rgb(0.5, 0.48, 0.42); ctx.set_line_width(14*_u()); ctx.arc(cx, cy, r, 0, 2*math.pi); ctx.stroke()
        _title(ctx, t, "A THUMB ON THE WINDOW", "Timing the stars to work out how the station was spinning")
    return fn

def toru():
    """The TORU test: the commander flies the cargo ship in by remote control from inside Mir."""
    def fn(ctx, t, dur):
        VW, VH = docu.VW, docu.VH
        _stars(ctx, t, seed=31, drift=1.5)
        y = VH*0.55
        mx = VW*0.72
        ctx.set_source_rgb(0.82, 0.8, 0.74); ctx.rectangle(mx, y - 50*_u(), VW*0.24, 100*_u()); ctx.fill()
        ctx.set_source_rgb(0.72, 0.58, 0.28); ctx.rectangle(mx + VW*0.06, y - 190*_u(), 30*_u(), 140*_u()); ctx.fill()
        ctx.rectangle(mx + VW*0.06, y + 50*_u(), 30*_u(), 140*_u()); ctx.fill()
        txt(ctx, "MIR", mx + VW*0.12, y + 8, _fs(26), "#1d1d22", SANS, True, "center", 1, 4)
        px = lerp(VW*0.1, VW*0.42, ease(clamp(t/max(1, dur))))
        ctx.set_source_rgb(0.7, 0.68, 0.58); ctx.rectangle(px - 60*_u(), y - 26*_u(), 120*_u(), 52*_u()); ctx.fill()
        ctx.set_source_rgb(0.18, 0.22, 0.35); ctx.rectangle(px - 40*_u(), y - 110*_u(), 24*_u(), 220*_u()); ctx.fill()
        txt(ctx, "PROGRESS", px, y + 70*_u() + 20, _fs(22), "#c9a86a", SANS, True, "center", 1, 3)
        ctx.set_source_rgba(1, 1, 1, 0.5); ctx.set_dash([10, 10], t*20); ctx.set_line_width(2)
        ctx.move_to(px + 60*_u(), y); ctx.line_to(mx, y); ctx.stroke(); ctx.set_dash([])
        for i in range(3):
            ph = (t*0.6 + i/3) % 1.0
            ctx.set_source_rgba(0.55, 0.8, 1, (1 - ph)*0.6); ctx.set_line_width(2)
            ctx.arc(mx, y - 30*_u(), 30 + ph*(mx - px)*0.9, math.pi*0.85, math.pi*1.15); ctx.stroke()
        a = clamp((t - 1.0)/0.6)
        txt(ctx, "TORU · manual remote control from inside the station", VW/2, VH - 150, _fs(24), "#f4efe4", SANS, True, "center", a, 2)
        txt(ctx, "The test: could Russia stop paying for the automatic 'Kurs' docking system?", VW/2, VH - 110, _fs(22), "#c9a86a", SANS, True, "center", a, 1)
        _title(ctx, t, "THE DOCKING TEST", "25 June 1997")
    return fn

def hatch_repair():
    """August 1997: two cosmonauts in spacesuits enter the airless Spektr and pass its power cables through a new hatch cover."""
    def fn(ctx, t, dur):
        VW, VH = docu.VW, docu.VH
        ctx.set_source_rgb(0.02, 0.02, 0.03); ctx.rectangle(0, 0, VW, VH); ctx.fill()
        y, r = VH*0.55, VH*0.2
        _tube(ctx, VW*0.44, y, VW*0.98, r, fill=(0.12, 0.13, 0.17), line=(0.3, 0.3, 0.32))
        _tube(ctx, VW*0.02, y, VW*0.4, r, fill=(0.75, 0.73, 0.67))
        ctx.set_source_rgb(0.55, 0.5, 0.42); ctx.rectangle(VW*0.4, y - r, VW*0.04, 2*r); ctx.fill()
        for i, yy in enumerate((-0.4, 0.0, 0.4)):
            k = ease(clamp((t - 1.0 - i*0.5)/1.0))
            ctx.set_source_rgb(0.9, 0.7, 0.2); ctx.set_line_width(4*_u())
            ctx.move_to(VW*0.2, y + yy*r); ctx.line_to(lerp(VW*0.4, VW*0.8, k), y + yy*r*(1 - 0.3*k)); ctx.stroke()
        for j, sx in enumerate((VW*0.62, VW*0.8)):                                     # two suited figures
            bob = math.sin(t*0.8 + j)*6
            ctx.set_source_rgb(0.85, 0.85, 0.82); ctx.arc(sx, y - r*0.35 + bob, 20*_u(), 0, 2*math.pi); ctx.fill()
            ctx.rectangle(sx - 22*_u(), y - r*0.2 + bob, 44*_u(), 80*_u()); ctx.fill()
            beam = cairo.LinearGradient(sx, y - r*0.35, sx + 200*_u(), y + r*0.5)
            beam.add_color_stop_rgba(0, 1, 0.95, 0.8, 0.35); beam.add_color_stop_rgba(1, 1, 0.95, 0.8, 0)
            ctx.set_source(beam); ctx.move_to(sx + 10, y - r*0.35 + bob); ctx.line_to(sx + 220*_u(), y + r*0.2); ctx.line_to(sx + 140*_u(), y + r*0.7); ctx.close_path(); ctx.fill()
        txt(ctx, "AIRLESS SPEKTR", VW*0.71, y - r - 20, _fs(22), "#9fb6d6", SANS, True, "center", 1, 3)
        txt(ctx, "NEW HATCH COVER", VW*0.42, y + r + 40, _fs(20), "#c9a86a", SANS, True, "center", 1, 3)
        _title(ctx, t, "THE REPAIR FROM INSIDE", "August 1997 · Solovyov and Vinogradov, in spacesuits")
    return fn
