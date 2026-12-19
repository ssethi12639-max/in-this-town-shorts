"""Our own animated reconstructions for documentaries: a tiny flat-shaded 3D renderer (numpy + cairo)
and ready-made animated scenes. Every scene is a function fn(ctx, t, dur) drawing the current viewport
(docu.VW x docu.VH), so it works full-screen or as one half of a split shot:

    split(clip(LAUNCH, 1170), anim(apollo_stack("cruise")))
    anim(tank_cutaway("heater"))

These are illustrations based on the sources, not footage, and the engine labels them
"ANIMATED RECONSTRUCTION" on screen.
"""
import math
import numpy as np
import cairo
import docu
from docu import txt, SANS, MONO, SERIF, clamp, lerp, ease, card_bg, hexc, load_image

# ---------------------------------------------------------------- tiny 3D renderer
def rot(ax=0.0, ay=0.0, az=0.0):
    cx, sx, cy, sy, cz, sz = math.cos(ax), math.sin(ax), math.cos(ay), math.sin(ay), math.cos(az), math.sin(az)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Rz @ Ry @ Rx

class Part:
    """A named group of faces: each face is (points (k,3), outward normal (3,), rgb, spec)."""
    def __init__(self, name):
        self.name, self.faces = name, []
    def add(self, pts, n, col, spec=0.35):
        self.faces.append((np.asarray(pts, float), np.asarray(n, float)/np.linalg.norm(n), hexc(col)[:3], spec))
        return self

def ring(x, r, n, a0=0.0, a1=2*math.pi):
    a = np.linspace(a0, a1, n + 1)
    return np.stack([np.full_like(a, x), r*np.cos(a), r*np.sin(a)], 1), a

def frustum(part, x0, x1, r0, r1, col, n=28, a0=0.0, a1=2*math.pi, inward=False, stripes=None, spec=0.35):
    """Cylinder/cone along x from (x0, r0) to (x1, r1). stripes: alternate colour every k segments."""
    p0, a = ring(x0, r0, n, a0, a1); p1, _ = ring(x1, r1, n, a0, a1); h = max(1e-6, x1 - x0)
    for i in range(n):
        am = (a[i] + a[i + 1])/2
        nrm = np.array([(r0 - r1)/h, math.cos(am), math.sin(am)])
        if inward: nrm = -nrm
        c = col if not stripes or (i//stripes[0]) % 2 == 0 else stripes[1]
        part.add([p0[i], p0[i + 1], p1[i + 1], p1[i]], nrm, c, spec)
    return part

def disc(part, x, r, col, sign=1, n=28):
    p, _ = ring(x, r, n)
    part.add(p[:-1], [sign, 0, 0], col, 0.2); return part

def box(part, c, s, col, spec=0.3):
    c, s = np.asarray(c, float), np.asarray(s, float)/2
    for ax in range(3):
        for sg in (-1, 1):
            n = np.zeros(3); n[ax] = sg
            u, v = [k for k in range(3) if k != ax]
            pts = []
            for du, dv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                p = c.copy(); p[ax] += sg*s[ax]; p[u] += du*s[u]; p[v] += dv*s[v]; pts.append(p)
            part.add(pts, n, col, spec)
    return part

LIGHT = np.array([-0.45, 0.55, 0.7]); LIGHT /= np.linalg.norm(LIGHT)
HALF = LIGHT + np.array([0, 0, 1.0]); HALF /= np.linalg.norm(HALF)

def fit_view(parts, R, center, frac_w, frac_h, VW, VH, dist=60.0, origin=(0, 0, 0)):
    """Centre and scale so the (untransformed) parts fill frac_w of the width / frac_h of the height."""
    P = np.concatenate([f[0] for p in parts for f in p.faces]) - np.asarray(origin, float)
    q = P @ R.T; z = dist - q[:, 2]; x = q[:, 0]/z*dist; y = -q[:, 1]/z*dist
    sc = min(frac_w*VW/(x.max() - x.min()), frac_h*VH/(y.max() - y.min()))
    return (center[0] - sc*(x.max() + x.min())/2, center[1] - sc*(y.max() + y.min())/2), sc

def render(ctx, parts, R, center, scale, dist=60.0, origin=(0, 0, 0), xforms=None, glow=None, edge=0.0):
    """Flat-shaded, back-face-culled, painter-sorted perspective render.
    xforms: {part name: (R3, t3)} applied in object space before the camera rotation R.
    glow: {part name: (rgb, amount)} adds a self-lit colour (e.g. lit windows, hot surfaces)."""
    xforms, glow = xforms or {}, glow or {}
    o = np.asarray(origin, float); polys = []
    for part in parts:
        Rp, tp = xforms.get(part.name, (None, None))
        for pts, n, col, spec in part.faces:
            P, N = pts, n
            if Rp is not None: P = (P - o) @ Rp.T + o + tp; N = Rp @ N
            q = (P - o) @ R.T; nc = R @ N
            if nc[2] <= 0.02: continue
            z = dist - q[:, 2]
            if (z < 1).any(): continue
            xs = center[0] + scale*q[:, 0]/z*dist; ys = center[1] - scale*q[:, 1]/z*dist
            lam = max(0.0, float(nc @ LIGHT)); sp = max(0.0, float(nc @ HALF))**24*spec*2.2
            k = 0.16 + 0.84*lam
            rgb = [min(1, c*k + sp) for c in col]
            if part.name in glow:
                g, amt = glow[part.name]; rgb = [min(1, c*(1 - amt) + gc*amt) for c, gc in zip(rgb, g)]
            polys.append((z.mean(), xs, ys, rgb))
    polys.sort(key=lambda p: -p[0])
    for _, xs, ys, rgb in polys:
        ctx.move_to(xs[0], ys[0])
        for x, y in zip(xs[1:], ys[1:]): ctx.line_to(x, y)
        ctx.close_path(); ctx.set_source_rgb(*rgb)
        if edge: ctx.fill_preserve(); ctx.set_source_rgba(0, 0, 0, edge); ctx.set_line_width(0.6); ctx.stroke()
        else: ctx.fill()

def project(p, R, center, scale, dist=60.0, origin=(0, 0, 0)):
    q = (np.asarray(p, float) - np.asarray(origin, float)) @ R.T
    z = dist - q[..., 2]
    return np.stack([center[0] + scale*q[..., 0]/z*dist, center[1] - scale*q[..., 1]/z*dist], -1), z

# ---------------------------------------------------------------- the Apollo spacecraft (dimensions roughly to scale, metres)
SM_R, SM_X0, SM_X1 = 1.96, 0.0, 7.5
PANEL_A = (math.radians(70), math.radians(118))      # the blown-off panel, on the side facing the viewer
def _apollo():
    sm = Part("sm"); panel = Part("panel"); smin = Part("sm_inside"); bell = Part("bell"); cm = Part("cm"); lm = Part("lm")
    # service module: outer skin with radiator stripes, leaving a gap where the panel sits
    a0, a1 = PANEL_A
    frustum(sm, SM_X0, SM_X1, SM_R, SM_R, "#c9ccd1", n=30, a0=a1, a1=a0 + 2*math.pi, stripes=(3, "#aeb3ba"))
    frustum(panel, 0.6, 6.9, SM_R + 0.01, SM_R + 0.01, "#d4d7dc", n=6, a0=a0, a1=a1)
    frustum(sm, SM_X0, 0.6, SM_R, SM_R, "#c9ccd1", n=6, a0=a0, a1=a1)
    frustum(sm, 6.9, SM_X1, SM_R, SM_R, "#c9ccd1", n=6, a0=a0, a1=a1)
    frustum(smin, 0.6, 6.9, SM_R - 0.05, SM_R - 0.05, "#2a2c30", n=30, inward=True, spec=0.05)
    disc(sm, SM_X0, SM_R, "#8d9299", -1)
    for x, col in ((2.4, "#3a3d42"), (4.6, "#3a3d42")):                 # shelves / bays seen through the hole
        disc(smin, x, SM_R - 0.06, col, 1)
    frustum(bell, -2.9, 0.0, 1.25, 0.45, "#5c6068", n=24, spec=0.5)       # main engine bell
    # command module: cone + docking tunnel
    frustum(cm, SM_X1, SM_X1 + 3.2, SM_R, 0.42, "#e6e8ea", n=30, spec=0.9)
    frustum(cm, SM_X1 + 3.2, SM_X1 + 3.9, 0.42, 0.42, "#b9bcc1", n=12)
    disc(cm, SM_X1 + 3.9, 0.42, "#9a9ea5", 1, n=12)
    # lunar module docked nose to nose: ascent stage then gold descent stage
    x = SM_X1 + 3.9
    box(lm, (x + 1.3, 0.25, 0), (2.6, 3.0, 3.6), "#b8b9b4")
    box(lm, (x + 0.55, 0.9, 1.1), (0.9, 0.7, 0.7), "#2b2d31")         # windows
    frustum(lm, x + 2.6, x + 4.6, 2.15, 2.15, "#c99a3a", n=8, stripes=(1, "#a87d2b"), spec=0.6)
    disc(lm, x + 4.6, 2.15, "#8f6c25", 1, n=8)
    for k in range(4):                                                  # folded landing legs
        a = math.pi/4 + k*math.pi/2; y, z = 2.35*math.cos(a), 2.35*math.sin(a)
        box(lm, (x + 3.6, y, z), (2.4, 0.22, 0.22), "#d8c48a")
    return [bell, sm, smin, panel, cm, lm]
APOLLO = _apollo()

def capsule():
    cm = Part("cm"); shield = Part("shield")
    frustum(cm, 0.0, 3.2, SM_R, 0.42, "#c9ccd0", n=30, spec=0.6)
    disc(cm, 3.2, 0.42, "#9a9ea5", 1, n=12)
    frustum(shield, -0.35, 0.0, SM_R*0.92, SM_R, "#7a5b3c", n=30, spec=0.1)
    disc(shield, -0.35, SM_R*0.92, "#5e4630", -1)
    return [shield, cm]
CAPSULE = capsule()

# ---------------------------------------------------------------- shared backgrounds
def space_bg(ctx, t, seed=4, earth=None, earth_pos=None, earth_r=0.14):
    VW, VH = docu.VW, docu.VH
    earth_pos = earth_pos or ((0.12, 0.84) if VW > 1500 else (0.8, 0.8))
    ctx.set_source_rgb(0.004, 0.006, 0.012); ctx.rectangle(0, 0, VW, VH); ctx.fill()
    rnd = np.random.default_rng(seed)
    for x, y, s in rnd.random((220, 3)):
        ctx.set_source_rgba(1, 1, 1, 0.15 + 0.55*s*s); ctx.arc((x*VW + t*3*s) % VW, y*VH, 0.5 + 1.3*s*s, 0, 2*math.pi); ctx.fill()
    if earth:
        s, _ = load_image(earth); r = earth_r*min(VW, VH)*2.2; ex, ey = earth_pos[0]*VW, earth_pos[1]*VH
        ctx.save(); ctx.arc(ex, ey, r*0.47, 0, 2*math.pi); ctx.clip()
        sc = r/min(s.get_width(), s.get_height()); ctx.translate(ex, ey); ctx.scale(sc, sc)
        ctx.translate(-s.get_width()/2, -s.get_height()/2); ctx.set_source_surface(s, 0, 0); ctx.paint(); ctx.restore()

def caption(ctx, t, dur, s, sub=None):
    VW, VH = docu.VW, docu.VH
    a = clamp((t - 0.4)/0.6)*clamp((dur - t)/0.5)
    txt(ctx, s, VW/2, VH - 120, 30 if VW < 1500 else 36, "#f4efe4", SERIF, False, "center", a)
    if sub: txt(ctx, sub, VW/2, VH - 78, 20 if VW < 1500 else 24, "#c9a86a", SANS, True, "center", a, 3)

def puff(ctx, x, y, r, a, rgb=(1, 1, 1)):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *rgb, a); g.add_color_stop_rgba(1, *rgb, 0)
    ctx.set_source(g); ctx.arc(x, y, r, 0, 2*math.pi); ctx.fill()

# ---------------------------------------------------------------- scenes
def apollo_stack(mode="cruise", earth=None, text=None, sub=None, t_event=1.6):
    """The docked Odyssey + Aquarius stack in slow 'barbecue roll'.
    mode: cruise | explosion | venting | lifeboat | sm_jettison | lm_jettison"""
    def fn(ctx, t, dur):
        VW, VH = docu.VW, docu.VH
        space_bg(ctx, t, 4, earth)
        roll = 0.0 if mode in ("explosion", "venting", "sm_jettison") else t*0.05
        R = rot(0.32 + roll, -0.55 + 0.03*math.sin(t*0.2), 0.08)
        origin = (7.0, 0, 0)
        (cx, cy), sc = fit_view(APOLLO, R, (VW/2, VH*0.46), (0.86 if VW > 1500 else 0.76) if mode != "lm_jettison" else 0.55, 0.55, VW, VH, origin=origin)
        xf, glow = {}, {}
        hole = mode in ("explosion", "venting", "sm_jettison")
        te = t - t_event
        shake = (0, 0)
        if mode == "explosion" and 0 < te < 1.2:
            k = (1.2 - te)/1.2*14; shake = (math.sin(te*90)*k, math.cos(te*73)*k)
        if hole:
            am = sum(PANEL_A)/2; out = np.array([0, math.cos(am), math.sin(am)])
            if mode == "explosion" and te < 0:
                pass
            else:
                d = 9.0 if mode != "explosion" else max(0, te)*7.0
                xf["panel"] = (rot(max(0, te)*0.9 if mode == "explosion" else 1.3, 0.4, 0.2), out*d + np.array([d*0.15, 0, 0]))
                if mode != "explosion": xf["panel"] = (np.eye(3), out*400)   # gone
        if mode == "sm_jettison":
            k = ease(clamp(t/max(1, dur*0.85)))
            off = np.array([-9.0*k, -1.5*k, 0]); xf.update({n: (rot(0, 0, -0.25*k), off) for n in ("sm", "sm_inside", "bell", "panel")})
            xf["panel"] = (np.eye(3), out*400)
        if mode == "lm_jettison":
            k = ease(clamp(t/max(1, dur*0.85)))
            xf["lm"] = (rot(0.3*k, 0, 0.2*k), np.array([6.0*k, 0.6*k, 0]))
            for n in ("sm", "sm_inside", "bell", "panel"): xf[n] = (np.eye(3), np.array([0, 0, 900.0]))   # already gone
        if mode == "lifeboat":
            k = ease(clamp(t/max(1, dur*0.6)))
            glow["cm"] = ((0.35, 0.6, 1.0), 0.35*(1 - k)); glow["lm"] = ((1.0, 0.78, 0.4), 0.38*k)
        ctx.save(); ctx.translate(*shake)
        render(ctx, APOLLO, R, (cx, cy), sc, origin=origin, xforms=xf, glow=glow)
        # venting oxygen and debris
        if hole and (mode != "explosion" or te > 0):
            am = sum(PANEL_A)/2; base = np.array([3.7, (SM_R)*math.cos(am), (SM_R)*math.sin(am)])
            if mode == "sm_jettison": base = base + xf["sm"][1]
            outv = np.array([0.15, math.cos(am), math.sin(am)])
            rnd = np.random.default_rng(9); n = 90
            em = rnd.random(n)*3.0; sp = rnd.normal(0, 0.35, (n, 3)); spd = 2.0 + rnd.random(n)*3
            age = ((te if mode == "explosion" else t) - em) % 3.0
            strength = 1.0 if mode == "explosion" else (0.6 if mode == "venting" else 0.25)
            P = base + (outv + sp)*(spd*age)[:, None]
            xy, z = project(P, R, (cx, cy), sc, origin=origin)
            ctx.set_operator(cairo.OPERATOR_ADD)
            for (x, y), a_, ag in zip(xy, z, age):
                puff(ctx, x, y, (0.4 + ag*1.1)*sc, 0.16*strength*clamp(1 - ag/3.0), (0.85, 0.9, 1.0))
            ctx.set_operator(cairo.OPERATOR_OVER)
            if mode == "explosion" and te < 3.5:                         # fragments
                rnd = np.random.default_rng(5)
                for k in range(40):
                    v = outv + rnd.normal(0, 0.6, 3); p = base + v*te*(4 + rnd.random()*6)
                    (x, y), _ = project(p, R, (cx, cy), sc, origin=origin)
                    s = 2 + rnd.random()*4
                    ctx.save(); ctx.translate(x, y); ctx.rotate(te*(3 + k)); ctx.set_source_rgba(0.85, 0.85, 0.8, clamp(1 - te/3.5))
                    ctx.rectangle(-s, -s/2, 2*s, s); ctx.fill(); ctx.restore()
        ctx.restore()
        if mode == "explosion" and 0 <= te < 0.6:
            ctx.set_source_rgba(1, 0.97, 0.9, 0.85*(1 - te/0.6)); ctx.rectangle(0, 0, VW, VH); ctx.fill()
        # labels
        if mode in ("cruise", "lifeboat") and t > 1.0:
            a = clamp((t - 1.0)/0.8)*clamp((dur - t)/0.6)
            fs = 17 if VW < 1500 else 22
            for p, label, sub_, col, dy in (((SM_X1 + 1.6, 0, 0), "ODYSSEY", "powering down" if mode == "lifeboat" else "command module", "#bcd3ff" if mode == "lifeboat" else "#efe7d6", -1),
                                         ((SM_X1 + 6.5, 0, 0), "AQUARIUS", "the lifeboat" if mode == "lifeboat" else "lunar module", "#ffd28a" if mode == "lifeboat" else "#efe7d6", 1),
                                         ((3.7, 0, 0), "SERVICE MODULE", "oxygen tanks, fuel cells", "#c9c9c9", 1)):
                (x, y), _ = project(np.array(p), R, (cx, cy), sc, origin=origin)
                y += dy*(3.3*sc)
                x = min(max(x, 120), VW - 120)
                txt(ctx, label, x, y, fs, col, SANS, True, "center", a, 3)
                txt(ctx, sub_, x, y + fs*1.3, fs - 4, "#a8a294", SANS, False, "center", a)
        if text: caption(ctx, t, dur, text, sub)
    return fn

def tank_cutaway(mode="heater"):
    """Cutaway of oxygen tank 2. mode: 'heater' (pre-launch boil-off: heater tube glows, gauge stuck at 29 °C),
    'normal' (a routine stir: the fans spin) or 'stir' (in flight: fans on, damaged wires spark, fire, the tank bursts)."""
    def fn(ctx, t, dur):
        VW, VH = docu.VW, docu.VH
        card_bg(ctx, t*0.3, 31, "#070a10")
        r = min(VW, VH)*(0.30 if VW > 1500 else 0.29); cx, cy = VW*(0.42 if VW > 1500 else 0.36), VH*0.47
        k = clamp(t/max(1, dur*0.8))
        burst = mode == "stir" and k > 0.82
        # shell
        if not burst:
            for rr, w_, col in ((r + 10, 10, (0.55, 0.58, 0.62)), (r, 3, (0.8, 0.82, 0.86))):
                ctx.set_line_width(w_); ctx.set_source_rgb(*col); ctx.arc(cx, cy, rr, 0, 2*math.pi); ctx.stroke()
            g = cairo.RadialGradient(cx - r*0.3, cy - r*0.3, r*0.1, cx, cy, r)
            g.add_color_stop_rgba(0, 0.55, 0.75, 1, 0.35); g.add_color_stop_rgba(1, 0.2, 0.35, 0.7, 0.25)
            ctx.set_source(g); ctx.arc(cx, cy, r - 2, 0, 2*math.pi); ctx.fill()
        heat = ease(k) if mode == "heater" else (0.0 if mode == "normal" else 0.15)
        # heater / fan tube
        tw = r*0.16
        hot = (0.7 + 0.3*heat, 0.45 + 0.1*(1 - heat), 0.35*(1 - heat))
        ctx.set_source_rgb(*([0.6, 0.62, 0.66] if heat < 0.05 else hot)); ctx.rectangle(cx - tw/2, cy - r*0.85, tw, r*1.7); ctx.fill()
        if heat > 0.05:
            for i in range(3): puff(ctx, cx, cy - r*0.4 + i*r*0.4, r*0.45, 0.35*heat, (1, 0.45, 0.15))
        # fans
        fan_on = (mode == "stir" and k > 0.12) or (mode == "normal" and 0.15 < k < 0.75)
        for fy in (cy - r*0.55, cy + r*0.55):
            ctx.save(); ctx.translate(cx, fy); ctx.rotate((t*14) if fan_on else 0.3)
            ctx.set_source_rgb(0.85, 0.87, 0.9)
            for b in range(3):
                ctx.rotate(2*math.pi/3); ctx.move_to(0, 0); ctx.curve_to(r*0.08, -r*0.05, r*0.2, -r*0.03, r*0.24, 0); ctx.curve_to(r*0.2, r*0.03, r*0.08, r*0.04, 0, 0); ctx.fill()
            ctx.restore()
        # wires (their Teflon insulation darkens with heat; in flight they spark and burn)
        wx = cx + tw*0.9
        dmg = heat if mode == "heater" else (0.0 if mode == "normal" else 1.0)
        ctx.set_line_width(4)
        ctx.set_source_rgb(0.85 - 0.45*dmg, 0.85 - 0.6*dmg, 0.8 - 0.65*dmg)
        ctx.move_to(wx, cy - r*1.05); ctx.line_to(wx, cy + r*0.6); ctx.stroke()
        if mode == "stir" and k > 0.3:
            f = clamp((k - 0.3)/0.5)
            ctx.set_operator(cairo.OPERATOR_ADD)
            for i in range(int(4 + 26*f)):
                y = cy - r*0.2 + (i/30.0)*r*0.8*(1 if i % 2 else -1)
                puff(ctx, wx + math.sin(t*20 + i)*6, y, r*(0.08 + 0.12*f), 0.5, (1, 0.55, 0.15))
            ctx.set_operator(cairo.OPERATOR_OVER)
        if burst:
            b = (k - 0.82)/0.18
            for i in range(14):
                a = i*2*math.pi/14 + 0.3
                ctx.set_source_rgba(0.7, 0.72, 0.76, 1 - b*0.6); ctx.set_line_width(8)
                rr = r + b*r*0.9; ctx.arc(cx, cy, rr, a, a + 0.32); ctx.stroke()
            puff(ctx, cx, cy, r*(1 + 2*b), 0.9*(1 - b), (1, 0.95, 0.85))
        # labels with leader lines
        a = clamp((t - 0.6)/0.8)*(0 if burst else 1)
        fs = 18 if VW < 1500 else 24
        lx = cx + r + (30 if VW < 1500 else 90)
        for (px, py, label) in ((cx + tw/2, cy - r*0.2, "Heater tube"), (cx + r*0.24, cy - r*0.55, "Fan"),
                                (wx, cy + r*0.35, "Teflon-insulated wires" if VW > 1500 else "Teflon wires")):
            ctx.set_source_rgba(0.8, 0.75, 0.6, 0.7*a); ctx.set_line_width(1.5)
            ctx.move_to(px, py); ctx.line_to(lx - 10, py); ctx.stroke()
            txt(ctx, label, lx, py + fs*0.35, fs, "#efe7d6", SANS, True, alpha=a)
        txt(ctx, "OXYGEN TANK 2 (CUTAWAY)", cx, cy - r - 50, fs - 2, "#c9a86a", SANS, True, "center", clamp(t/0.6), 4)
        if mode == "heater":
            temp = lerp(29, 540, ease(clamp((t - 0.8)/max(1, dur*0.7))))
            gx = VW*0.80 if VW > 1500 else VW*0.47; gy = cy + r + (80 if VW > 1500 else 120)
            txt(ctx, f"Heater tube  {temp:,.0f} °C", gx, gy - 46 if VW > 1500 else gy, fs + 4, "#ff9a6a", MONO, False, "center", clamp(t/0.8))
            txt(ctx, "Tank gauge  29 °C  (its maximum)", gx, (gy - 6) if VW > 1500 else gy + 40, fs, "#a9c7ff", MONO, False, "center", clamp(t/0.8))
        else:
            p = clamp((k - 0.35)/0.45) if mode == "stir" else 0
            txt(ctx, "Fans: ON" if fan_on else "Fans: OFF", cx, cy + r + 70, fs + 2, "#a9e0a9" if fan_on else "#c9c9c9", MONO, False, "center", clamp(t/0.6)*(0 if burst else 1))
            if p > 0 and not burst: txt(ctx, "Pressure rising", cx, cy + r + 110, fs, "#ff8a75", MONO, False, "center", p)
    return fn

def co2_mailbox(phase="fit"):
    """phase 'fit': the square command-module canister won't fit the lunar module's round socket.
    phase 'build': the 'mailbox' adapter is assembled and the CO2 level falls."""
    def fn(ctx, t, dur):
        VW, VH = docu.VW, docu.VH
        card_bg(ctx, t*0.3, 37, "#070a10")
        fs = 20 if VW < 1500 else 24; u = min(VW, VH)/1080
        if phase == "fit":
            hx, hy = VW*0.68, VH*0.5; rr = 120*u
            ctx.set_source_rgb(0.25, 0.27, 0.3); ctx.rectangle(hx - 190*u, hy - 190*u, 380*u, 380*u); ctx.fill()
            ctx.set_source_rgb(0.04, 0.05, 0.06); ctx.arc(hx, hy, rr, 0, 2*math.pi); ctx.fill()
            txt(ctx, "Lunar module socket: round", hx if VW > 1500 else VW/2, hy + 250*u, fs, "#efe7d6", SANS, True, "center", clamp(t/0.6))
            k = ease(clamp((t - 0.5)/max(1, dur*0.4))); bounce = math.sin(clamp((t - 0.5 - dur*0.4)/0.5)*math.pi)*20*u
            sx = lerp(VW*0.2, hx - 30*u, k) - bounce; side = 230*u
            ctx.set_source_rgb(0.78, 0.8, 0.84); ctx.rectangle(sx - side/2, hy - side/2, side, side); ctx.fill()
            ctx.set_source_rgb(0.55, 0.58, 0.62)
            for i in range(5): ctx.rectangle(sx - side/2 + 18*u, hy - side/2 + 20*u + i*42*u, side - 36*u, 14*u)
            ctx.fill()
            txt(ctx, "Command module canister: square", VW*0.24 if VW > 1500 else VW/2, hy + (250*u if VW > 1500 else -300*u), fs, "#efe7d6", SANS, True, "center", clamp(t/0.6))
            if t > 0.6 + dur*0.45:
                a = clamp((t - 0.6 - dur*0.45)/0.4)
                ctx.set_source_rgba(1, 0.35, 0.3, a); ctx.set_line_width(14*u)
                for d in (1, -1): ctx.move_to(hx - 90*u, hy - 90*u*d); ctx.line_to(hx + 90*u, hy + 90*u*d)
                ctx.stroke()
                txt(ctx, "It doesn't fit", hx if VW > 1500 else VW/2, hy - (240*u if VW > 1500 else 230*u), fs + 8, "#ff8a75", SERIF, False, "center", a)
        else:
            steps = [("Plastic bags", "#9fd0ff"), ("Cardboard covers from the flight plan", "#d9b47a"),
                     ("Suit hoses", "#8a8f98"), ("Duct tape", "#b9b9b9")]
            n = len(steps); k = clamp(t/max(1, dur*0.75))
            bx, by, side = VW*(0.38 if VW > 1500 else 0.5), VH*0.44, 260*u
            ctx.set_source_rgb(0.78, 0.8, 0.84); ctx.rectangle(bx - side/2, by - side/2, side, side); ctx.fill()
            done = int(k*n + 1e-6)
            if done >= 1:
                ctx.set_source_rgba(0.62, 0.82, 1, 0.35); ctx.arc(bx, by - side*0.1, side*0.85, math.pi, 2*math.pi); ctx.fill()
            if done >= 2:
                ctx.set_source_rgb(0.85, 0.7, 0.48); ctx.rectangle(bx - side*0.75, by - side*0.12, side*0.2, side*0.62); ctx.rectangle(bx + side*0.55, by - side*0.12, side*0.2, side*0.62); ctx.fill()
            if done >= 3:
                ctx.set_source_rgb(0.5, 0.53, 0.58); ctx.set_line_width(28*u)
                ctx.move_to(bx, by - side*0.95); ctx.curve_to(bx + side*0.6, by - side*1.2, bx + side*1.2, by - side*0.8, bx + side*1.3, by - side*0.1); ctx.stroke()
            if done >= 4:
                ctx.set_source_rgba(0.75, 0.75, 0.75, 0.95)
                for i in range(5): ctx.rectangle(bx - side*0.8, by - side*0.4 + i*side*0.2, side*1.6, side*0.06)
                ctx.fill()
            for i, (label, col) in enumerate(steps):
                a = clamp((k*n - i)*1.5)
                txt(ctx, ("✓ " if i < done else "  ") + label, VW*(0.66 if VW > 1500 else 0.12), VH*0.30 + i*58*u if VW > 1500 else VH*0.70 + i*44*u,
                    fs, col, SANS, True, alpha=max(0.25, a))
            # CO2 meter
            mx, my, mh = (VW*0.66 if VW > 1500 else VW*0.86), (VH*0.62 if VW > 1500 else VH*0.18), 220*u
            lvl = lerp(0.82, 0.86, clamp(t/(dur*0.6))) if k < 1 else lerp(0.86, 0.25, ease(clamp((t - dur*0.75)/max(0.5, dur*0.25))))
            if VW > 1500:
                ctx.set_source_rgba(1, 1, 1, 0.15); ctx.rectangle(mx, my, 420*u, 26*u); ctx.fill()
                ctx.set_source_rgb(*((1, 0.4, 0.3) if lvl > 0.6 else (0.5, 0.85, 0.55))); ctx.rectangle(mx, my, 420*u*lvl, 26*u); ctx.fill()
                txt(ctx, "CO₂ IN THE CABIN", mx, my - 14*u, fs - 4, "#c9a86a", SANS, True, alpha=1, spacing=3)
            else:
                ctx.set_source_rgba(1, 1, 1, 0.15); ctx.rectangle(mx, my, 26*u, mh); ctx.fill()
                ctx.set_source_rgb(*((1, 0.4, 0.3) if lvl > 0.6 else (0.5, 0.85, 0.55))); ctx.rectangle(mx, my + mh*(1 - lvl), 26*u, mh*lvl); ctx.fill()
                txt(ctx, "CO₂", mx + 13*u, my - 14*u, fs - 2, "#c9a86a", SANS, True, "center")
    return fn

def reentry():
    """Odyssey falls into the atmosphere: plasma glow, and a blackout timer that runs past the usual 4 minutes to 6."""
    def fn(ctx, t, dur):
        VW, VH = docu.VW, docu.VH
        g = cairo.LinearGradient(0, 0, 0, VH)
        g.add_color_stop_rgb(0, 0.02, 0.03, 0.08); g.add_color_stop_rgb(1, 0.10, 0.06, 0.08)
        ctx.set_source(g); ctx.rectangle(0, 0, VW, VH); ctx.fill()
        k = clamp(t/max(1, dur*0.9)); heat = math.sin(math.pi*clamp(k*1.1))
        cx, cy = VW*0.5, VH*0.42; sc = min(VW, VH)/9
        R = rot(0.2 + 0.03*math.sin(t*3), -0.45, 0.72)
        # plasma trail
        ctx.set_operator(cairo.OPERATOR_ADD)
        rnd = np.random.default_rng(2)
        for i in range(60):
            ph = (t*2.2 + rnd.random()) % 1.0
            x = cx - 60*u_(VW) + ph*VW*0.55 + rnd.normal(0, 30); y = cy - ph*VH*0.42 + rnd.normal(0, 40)
            puff(ctx, x, y, 40 + 80*ph, 0.22*heat*(1 - ph), (1, 0.55, 0.2))
        puff(ctx, cx - 80*u_(VW), cy + 70*u_(VW), 230*u_(VW), 0.75*heat, (1, 0.7, 0.35))
        ctx.set_operator(cairo.OPERATOR_OVER)
        render(ctx, CAPSULE, R, (cx, cy), sc, dist=40, origin=(1.3, 0, 0), glow={"shield": ((1, 0.6, 0.2), 0.8*heat)})
        # blackout timer
        secs = lerp(0, 360, k); fs = 22 if VW < 1500 else 28
        bx, by, bw = VW*0.15, VH*0.80, VW*0.7
        ctx.set_source_rgba(1, 1, 1, 0.15); ctx.rectangle(bx, by, bw, 10); ctx.fill()
        ctx.set_source_rgb(1, 0.55, 0.3); ctx.rectangle(bx, by, bw*secs/360, 10); ctx.fill()
        mx = bx + bw*240/360; ctx.set_source_rgb(1, 1, 1); ctx.rectangle(mx - 1, by - 14, 2, 38); ctx.fill()
        txt(ctx, "usual: 4:00", mx, by + 52, fs - 6, "#d8d2c4", SANS, False, "center")
        txt(ctx, f"RADIO BLACKOUT  {int(secs)//60}:{int(secs) % 60:02d}", VW/2, by - 30, fs, "#ffffff", MONO, False, "center")
        txt(ctx, "timer sped up", bx + bw, by + 52, fs - 8, "#8f8a7d", SANS, False, "right")
    return fn

def u_(VW): return min(VW, 1920)/1920*1.6

def ship_systems():
    """Inside Aquarius after the power-down: power and water draining, cabin temperature falling to 3 °C."""
    def fn(ctx, t, dur):
        VW, VH = docu.VW, docu.VH
        card_bg(ctx, t*0.3, 41, "#06080c")
        k = ease(clamp(t/max(1, dur*0.85))); fs = 20 if VW < 1500 else 24
        items = [("POWER", 1 - 0.55*k, (0.95, 0.8, 0.35), ""), ("WATER", 1 - 0.6*k, (0.45, 0.7, 1.0), "200 ml per person per day"),
                 ("CABIN TEMP.", 1 - 0.8*k, (1.0, 0.45, 0.35), f"{lerp(20, 3, k):.0f} °C" if k > 0.98 else "")]
        n = len(items); bw = min(120, VW*0.12); gap = (VW - n*bw)/(n + 1); top, hgt = VH*0.2, VH*0.5
        for i, (label, lvl, col, note) in enumerate(items):
            x = gap + i*(bw + gap)
            ctx.set_source_rgba(1, 1, 1, 0.1); ctx.rectangle(x, top, bw, hgt); ctx.fill()
            ctx.set_source_rgb(*col); ctx.rectangle(x, top + hgt*(1 - lvl), bw, hgt*lvl); ctx.fill()
            txt(ctx, label, x + bw/2, top + hgt + 44, fs, "#efe7d6", SANS, True, "center", 1, 2)
            if note: txt(ctx, note, x + bw/2, top + hgt + 80, fs - 4, "#c9a86a", SANS, False, "center", clamp((t - 1)/0.8))
        if k > 0.98: txt(ctx, "3 °C", gap*3 + bw*2.5, top - 24, fs + 14, "#ff8a75", SERIF, True, "center")
    return fn
