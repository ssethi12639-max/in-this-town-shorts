"""Animated reconstructions for aviation stories (first used by docs/03_earhart).

Every scene is fn(ctx, t, dur) drawing into docu.VW x docu.VH (full screen or one half of a split).
They are illustrations based on the written sources, not footage; docu.anim(...) labels them on screen.
Coastlines: Natural Earth 1:50m land polygons (public domain), in engine/ne_land_50m.json.
"""
import json, math, os
import numpy as np
import cairo
import docu
from docu import txt, SANS, MONO, SERIF, clamp, lerp, ease, hexc
from docu_anim import Part, box, frustum, disc, render, fit_view, rot, puff, project

HERE = os.path.dirname(os.path.abspath(__file__))
_LAND = None
def land():
    global _LAND
    if _LAND is None: _LAND = json.load(open(os.path.join(HERE, "ne_land_50m.json")))
    return _LAND

def _fs(big=24): return big - 5 if docu.VW < 1500 else big
def _u(): return min(docu.VW, docu.VH)/1080

# ---------------------------------------------------------------- places (lon east 0..360 for the Pacific, lat)
PL = {"Lae": (147.0, -6.73), "Howland Island": (183.38, 0.81), "Baker Island": (183.52, 0.19),
      "Gardner Island (Nikumaroro)": (185.48, -4.67), "Nikumaroro": (185.48, -4.67),
      "New Britain": (152.2, -4.2), "Gilbert Islands": (173.0, 1.42), "Marshall Islands": (169.6, 5.9),
      "Saipan": (145.75, 15.2), "Darwin": (130.84, -12.46), "Honolulu": (202.1, 21.3), "Nauru": (166.93, -0.52)}
# The 1937 route (east from Oakland), lon continuous from -160 to 210
ROUTE = [("Oakland", -122.2, 37.8), ("Burbank", -118.3, 34.2), ("Tucson", -110.9, 32.2), ("New Orleans", -90.1, 29.95),
         ("Miami", -80.2, 25.8), ("San Juan", -66.1, 18.5), ("Caripito", -63.1, 10.1), ("Paramaribo", -55.2, 5.85),
         ("Fortaleza", -38.5, -3.7), ("Natal", -35.2, -5.8), ("Saint-Louis", -16.5, 16.0), ("Dakar", -17.4, 14.7),
         ("Gao", 0.0, 16.3), ("Fort-Lamy", 15.0, 12.1), ("El Fasher", 25.35, 13.6), ("Khartoum", 32.5, 15.6),
         ("Massawa", 39.45, 15.6), ("Assab", 42.7, 13.0), ("Karachi", 67.0, 24.9), ("Calcutta", 88.4, 22.6),
         ("Akyab", 92.9, 20.15), ("Rangoon", 96.2, 16.8), ("Bangkok", 100.5, 13.75), ("Singapore", 103.8, 1.35),
         ("Bandoeng", 107.6, -6.9), ("Soerabaia", 112.75, -7.25), ("Koepang", 123.6, -10.2), ("Darwin", 130.84, -12.46),
         ("Lae", 147.0, -6.73)]
PLANNED = [("Lae", 147.0, -6.73), ("Howland Island", 183.38, 0.81), ("Honolulu", 202.1, 21.3), ("Oakland", 237.8, 37.8)]

class View:
    def __init__(self, lon0, lon1, lat0, lat1, fill=0.96):
        self.lon0, self.lon1, self.lat0, self.lat1, self.fill = lon0, lon1, lat0, lat1, fill
    def setup(self):
        VW, VH = docu.VW, docu.VH
        w, h = self.lon1 - self.lon0, self.lat1 - self.lat0
        self.s = max(VW*self.fill/w, VH*self.fill/h) if self.fill > 1 else min(VW*self.fill/w, VH*self.fill/h)
        self.x0 = VW/2 - self.s*w/2; self.y0 = VH/2 - self.s*h/2
    def p(self, lon, lat):
        return self.x0 + (lon - self.lon0)*self.s, self.y0 + (self.lat1 - lat)*self.s

_BASE = {}
def _base(view, key, grid=10):
    """Ocean, graticule and land, rendered once per view and viewport size."""
    VW, VH = docu.VW, docu.VH
    k = (key, VW, VH)
    if k in _BASE: return _BASE[k]
    view.setup()
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(VW), int(VH)); c = cairo.Context(surf)
    g = cairo.LinearGradient(0, 0, 0, VH); g.add_color_stop_rgb(0, 0.04, 0.09, 0.15); g.add_color_stop_rgb(1, 0.02, 0.05, 0.09)
    c.set_source(g); c.paint()
    c.set_source_rgba(1, 1, 1, 0.06); c.set_line_width(1)
    for lat in range(-80, 90, grid):
        if view.lat0 <= lat <= view.lat1:
            x0, y = view.p(view.lon0, lat); x1, _ = view.p(view.lon1, lat); c.move_to(x0, y); c.line_to(x1, y); c.stroke()
    for lon in range(-180, 400, grid):
        if view.lon0 <= lon <= view.lon1:
            x, y0 = view.p(lon, view.lat0); _, y1 = view.p(lon, view.lat1); c.move_to(x, y0); c.line_to(x, y1); c.stroke()
    eq = view.p(view.lon0, 0)[1]
    if 0 < eq < VH:
        c.set_source_rgba(0.8, 0.7, 0.45, 0.18); c.set_dash([6, 8]); c.move_to(0, eq); c.line_to(VW, eq); c.stroke(); c.set_dash([])
    for off in (-360, 0, 360):
        for poly in land():
            lo = [q[0] + off for q in poly]
            if max(lo) < view.lon0 - 1 or min(lo) > view.lon1 + 1: continue
            for i, q in enumerate(poly):
                x, y = view.p(q[0] + off, q[1]); c.move_to(x, y) if i == 0 else c.line_to(x, y)
            c.close_path()
        c.set_source_rgb(0.42, 0.40, 0.35); c.fill_preserve(); c.set_source_rgba(0.75, 0.72, 0.62, 0.6); c.set_line_width(0.8); c.stroke()
    _BASE[k] = surf; return surf

def _dot(ctx, x, y, a=1.0, r=6, col=(1, 0.85, 0.5)):
    ctx.set_source_rgba(*col, a); ctx.arc(x, y, r, 0, 2*math.pi); ctx.fill()

def _label(ctx, s, x, y, a=1.0, size=None, col="#f4efe4", right=True, bold=True):
    size = size or _fs(22)
    txt(ctx, s, x + (14 if right else -14), y - 10, size, col, SANS, bold, "left" if right else "right", a)

def _line(ctx, pts, col, lw, a=1.0, dash=None):
    ctx.set_source_rgba(*hexc(col)[:3], a); ctx.set_line_width(lw); ctx.set_dash(dash or [])
    ctx.move_to(*pts[0]); [ctx.line_to(*p) for p in pts[1:]]; ctx.stroke(); ctx.set_dash([])

def _partial(P, f):
    P = np.asarray(P, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    if f >= 1: return P
    L = d[-1]*max(0.0, f); i = max(0, min(int(np.searchsorted(d, L)) - 1, len(P) - 2))
    q = P[i] + (P[i + 1] - P[i])*((L - d[i])/max(1e-9, d[i + 1] - d[i]))
    return np.vstack([P[:i + 1], q])

def _plane_icon(ctx, x, y, ang, s=1.0, col=(1, 1, 1)):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s); ctx.set_source_rgb(*col)
    ctx.move_to(14, 0); ctx.line_to(-10, -3); ctx.line_to(-10, 3); ctx.close_path(); ctx.fill()
    ctx.rectangle(-2, -13, 6, 26); ctx.fill(); ctx.rectangle(-12, -6, 3, 12); ctx.fill(); ctx.restore()

def _title(ctx, t, s, note="Approximate routes and positions"):
    VW, VH = docu.VW, docu.VH
    if s: txt(ctx, s, 40 if VW > 1500 else 26, 104, _fs(34), "#f4efe4", SERIF, False, "left", clamp(t/0.6))
    if note: txt(ctx, note, VW - 24, VH - 22, 14 if VW < 1500 else 16, "#7f8c99", SANS, False, "right")

# ---------------------------------------------------------------- the whole 1937 route
WORLD = View(-165, 215, -42, 58)
def world_route(f0=0.0, f1=1.0, planned=False, title="", count=None):
    """The world flight, drawn from fraction f0 to f1 of the flown route. planned: dashed Pacific legs still to come."""
    P = None
    def fn(ctx, t, dur):
        nonlocal P
        VW, VH = docu.VW, docu.VH
        ctx.set_source_surface(_base(WORLD, "world", 15), 0, 0); ctx.paint(); WORLD.setup()
        P = [WORLD.p(lo, la) for _, lo, la in ROUTE]
        f = lerp(f0, f1, ease(clamp((t - 0.4)/max(1.0, dur*0.75))))
        _line(ctx, P, "#e8d7a8", 2.5, 0.35)
        Q = _partial(P, f); _line(ctx, Q, "#ffd35c", 4 if VW > 1500 else 3)
        for name, lo, la in ROUTE:
            x, y = WORLD.p(lo, la); _dot(ctx, x, y, 0.8, 3.5)
        x, y = Q[-1]; puff(ctx, x, y, 26, 0.7, (1, 0.9, 0.6)); _dot(ctx, x, y, 1, 6, (1, 1, 1))
        if planned:
            a = clamp((t - 1.0)/1.0)
            PP = [WORLD.p(lo, la) for _, lo, la in PLANNED]
            _line(ctx, PP, "#9fd0ff", 3, a, [10, 8])
            for nm, lo, la in PLANNED[1:3]:
                x, y = WORLD.p(lo, la); _dot(ctx, x, y, a, 6, (0.62, 0.82, 1)); _label(ctx, nm, x, y, a, right=False)
        for nm in ("Oakland", "Miami", "Natal", "Karachi", "Lae"):
            lo, la = next((r[1], r[2]) for r in ROUTE if r[0] == nm); x, y = WORLD.p(lo, la)
            _label(ctx, nm, x, y, 0.9, _fs(19), right=nm != "Lae")
        if count:
            a = clamp((t - 0.5)/0.6)
            v = lerp(count[0], count[1], ease(clamp((t - 0.4)/max(1.0, dur*0.75))))
            txt(ctx, f"{v:,.0f} miles", VW - 40, 104, _fs(40), "#ffd35c", SERIF, True, "right", a)
        _title(ctx, t, title)
    return fn

# ---------------------------------------------------------------- the central Pacific
PAC = View(128, 210, -16, 24)
PAC_HALF = View(140, 196, -14, 20)
def _lop_pts(view, length=8.0):
    lo, la = PL["Howland Island"]; b = math.radians(157)
    d = np.linspace(-length, length, 2)
    return [view.p(lo + math.sin(b)*k, la + math.cos(b)*k) for k in d]

def pacific_map(mode="leg", title="", marks=(), note="Approximate routes and positions"):
    """mode: leg (Lae to Howland, drawn as it flies) | lop (the 157-337 line through Howland) | search (where the
    ships and planes looked) | niku (Gardner Island on the line, ~400 mi SE) | theories (the main ideas, one by one)."""
    def fn(ctx, t, dur):
        VW, VH = docu.VW, docu.VH
        view = PAC if VW > 1500 else PAC_HALF
        ctx.set_source_surface(_base(view, "pac" if view is PAC else "pach", 5), 0, 0); ctx.paint(); view.setup()
        fs = _fs(22)
        lae, how = view.p(*PL["Lae"]), view.p(*PL["Howland Island"])
        k = ease(clamp((t - 0.4)/max(1.0, dur*0.7)))
        # the leg
        if mode == "leg":
            Q = _partial([lae, how], k*0.97)
            _line(ctx, [lae, how], "#e8d7a8", 2.5, 0.3, [8, 8]); _line(ctx, Q, "#ffd35c", 4 if VW > 1500 else 3)
            x, y = Q[-1]; _plane_icon(ctx, x, y, math.atan2(how[1] - lae[1], how[0] - lae[0]), 1.2 if VW > 1500 else 0.9)
            if VW > 1500:
                txt(ctx, "2,556 miles", (lae[0] + how[0])/2, (lae[1] + how[1])/2 - 22, fs + 4, "#ffd35c", SERIF, True, "center", clamp((t - 1)/0.8))
        else:
            _line(ctx, [lae, view.p(181.5, 0.3)], "#ffd35c", 3, 0.75)
        for nm in ("Lae", "Howland Island") + tuple(marks):
            x, y = view.p(*PL[nm]); _dot(ctx, x, y, 1, 7 if nm == "Howland Island" else 5)
            _label(ctx, nm, x, y, 1, fs, right=PL[nm][0] < (view.lon0 + view.lon1)/2 + 6)
        if mode == "lop":
            A, B = _lop_pts(view, 9.0)
            c = ((A[0] + B[0])/2, (A[1] + B[1])/2)
            a2 = (lerp(c[0], A[0], k), lerp(c[1], A[1], k)); b2 = (lerp(c[0], B[0], k), lerp(c[1], B[1], k))
            _line(ctx, [a2, b2], "#ff9a6a", 3, 1, [12, 8])
            txt(ctx, "157° – 337°", b2[0] + 16, b2[1], fs, "#ff9a6a", SANS, True, "left", clamp((t - 1.2)/0.6))
            puff(ctx, *how, 60, 0.35*(0.6 + 0.4*math.sin(t*3)), (1, 0.8, 0.5))
        if mode == "search":
            a = clamp((t - 0.6)/1.0)
            x0, y0 = view.p(178.5, 6.5); x1, y1 = view.p(183.6, 0.5)
            ctx.set_source_rgba(0.62, 0.82, 1, 0.18*a); ctx.rectangle(x0, y0, x1 - x0, y1 - y0); ctx.fill()
            ctx.set_source_rgba(0.62, 0.82, 1, 0.6*a); ctx.set_line_width(2); ctx.rectangle(x0, y0, x1 - x0, y1 - y0); ctx.stroke()
            txt(ctx, "First searches: north and west", (x0 + x1)/2, y0 - 14, fs - 2, "#9fd0ff", SANS, True, "center", a)
            for i in range(6):          # sweeping search tracks
                yy = lerp(y0, y1, (i + 0.5)/6); xx = lerp(x0, x1, clamp(k*1.3 - i*0.12))
                _line(ctx, [(x0, yy), (xx, yy)], "#9fd0ff", 1.5, 0.6*a)
        if mode == "niku":
            A, B = _lop_pts(view, 9.0); _line(ctx, [A, B], "#ff9a6a", 2, 0.5, [12, 8])
            n = view.p(*PL["Nikumaroro"]); a = clamp((t - 0.8)/0.8)
            Q = _partial([how, n], k); _line(ctx, Q, "#ffd35c", 3, a)
            _dot(ctx, *n, a, 7, (1, 0.6, 0.4)); _label(ctx, "Gardner Island (Nikumaroro)", *n, a, fs)
            if VW > 1500: txt(ctx, "about 400 miles", (how[0] + n[0])/2 + 24, (how[1] + n[1])/2, fs - 2, "#ffd35c", SANS, True, "left", a)
        if mode == "theories":
            items = [("Ran out of fuel, sank near Howland", PL["Howland Island"], (0.62, 0.82, 1)),
                     ("Gardner Island (Nikumaroro)", PL["Nikumaroro"], (1, 0.6, 0.4)),
                     ("Captured by Japanese forces? (Saipan)", PL["Saipan"], (1, 0.85, 0.5)),
                     ("Turned back: New Britain", PL["New Britain"], (0.8, 0.8, 0.8))]
            step = max(1.0, dur*0.7/len(items))
            for i, (s, (lo, la), col) in enumerate(items):
                a = clamp((t - 0.5 - i*step)/0.6)
                if a <= 0: continue
                x, y = view.p(lo, la); puff(ctx, x, y, 50, 0.4*a, col); _dot(ctx, x, y, a, 8, col)
                right = lo < 180
                txt(ctx, s, x + (18 if right else -18), y + (30 if s.startswith("Ran") else -14), fs, "#f4efe4", SANS, True, "left" if right else "right", a)
        _title(ctx, t, title, note)
    return fn

# ---------------------------------------------------------------- a Lockheed Electra 10E (rough proportions, metres)
def _shift(part, d):
    d = np.asarray(d, float)
    part.faces = [(p + d, n, c, s) for p, n, c, s in part.faces]; return part

def _slab(part, outline, axis_n, thick, col, spec=0.45):
    """Flat plate: outline (k,3) in its mid-plane, axis_n the plate normal, thickness thick."""
    O = np.asarray(outline, float); n = np.asarray(axis_n, float); n = n/np.linalg.norm(n); h = n*thick/2
    part.add(O + h, n, col, spec); part.add((O - h)[::-1], -n, col, spec)
    for i in range(len(O)):
        a, b = O[i], O[(i + 1) % len(O)]
        e = b - a; sn = np.cross(e, n); sn = sn if np.dot(sn, a - O.mean(0)) > 0 else -sn
        part.add([a + h, b + h, b - h, a - h], sn, col, spec)
    return part

METAL, DARK, GLASS = "#c7cbd0", "#4a4f57", "#2a3a4a"
def _electra():
    body = Part("body")
    xs = [6.0, 5.4, 4.3, 2.5, -1.0, -3.5, -5.6]
    rs = [0.12, 0.55, 0.82, 0.9, 0.88, 0.6, 0.22]
    for i in range(len(xs) - 1):
        frustum(body, xs[i + 1], xs[i], rs[i + 1], rs[i], METAL, n=18, spec=0.6)
    disc(body, 6.0, 0.12, METAL, 1, 18)
    glass = Part("glass")
    frustum(glass, 4.35, 5.0, 0.84, 0.66, GLASS, n=18, a0=math.radians(35), a1=math.radians(145), spec=0.9)
    wing = Part("wing")
    _slab(wing, [(3.2, -0.45, 0), (2.4, -0.25, 8.4), (1.0, -0.25, 8.4), (0.0, -0.45, 0), (1.0, -0.25, -8.4), (2.4, -0.25, -8.4)], (0, 1, 0), 0.32, METAL)
    tail = Part("tail")
    _slab(tail, [(-4.6, 0.25, 0), (-5.2, 0.25, 3.2), (-6.1, 0.25, 3.2), (-6.0, 0.25, 0), (-6.1, 0.25, -3.2), (-5.2, 0.25, -3.2)], (0, 1, 0), 0.14, METAL)
    for z in (3.1, -3.1):
        _slab(tail, [(-5.2, -0.4, z), (-5.5, 1.5, z), (-6.25, 1.5, z), (-6.3, -0.4, z)], (0, 0, 1), 0.12, METAL)
    eng = []
    for z, nm in ((2.7, "engL"), (-2.7, "engR")):
        e = Part(nm); frustum(e, -0.6, 3.2, 0.22, 0.58, METAL, n=16, spec=0.6); frustum(e, 3.2, 4.0, 0.58, 0.5, DARK, n=16)
        disc(e, 4.0, 0.5, DARK, 1, 16); _shift(e, (0, -0.2, z)); eng.append(e)
    return [body, glass, wing, tail] + eng
ELECTRA = _electra()

def _sky(ctx, phase, t):
    VW, VH = docu.VW, docu.VH
    g = cairo.LinearGradient(0, 0, 0, VH)
    if phase == "night":
        g.add_color_stop_rgb(0, 0.01, 0.02, 0.05); g.add_color_stop_rgb(1, 0.05, 0.07, 0.13)
    elif phase == "dawn":
        g.add_color_stop_rgb(0, 0.10, 0.14, 0.28); g.add_color_stop_rgb(0.55, 0.62, 0.45, 0.42); g.add_color_stop_rgb(0.7, 0.95, 0.68, 0.42); g.add_color_stop_rgb(1, 0.5, 0.5, 0.55)
    else:
        g.add_color_stop_rgb(0, 0.32, 0.47, 0.64); g.add_color_stop_rgb(1, 0.72, 0.8, 0.86)
    ctx.set_source(g); ctx.rectangle(0, 0, VW, VH); ctx.fill()
    if phase == "night":
        rnd = np.random.default_rng(9)
        for x, y, s in rnd.random((160, 3)):
            ctx.set_source_rgba(1, 1, 1, 0.15 + 0.5*s*s); ctx.arc(x*VW, y*VH*0.6, 0.5 + 1.2*s*s, 0, 2*math.pi); ctx.fill()

def _clouds(ctx, t, y0, phase, speed=60, n=26, seed=5):
    VW, VH = docu.VW, docu.VH
    rnd = np.random.default_rng(seed)
    col = {"night": (0.16, 0.18, 0.24), "dawn": (0.95, 0.78, 0.66), "day": (0.95, 0.96, 0.98)}[phase]
    for i in range(n):
        x, y, s = rnd.random(3)
        depth = 0.4 + 0.6*y
        cx = ((x*VW*1.4 + t*speed*depth*_u()) % (VW*1.4)) - VW*0.2
        cy = y0 + y*(VH - y0)*0.9
        puff(ctx, cx, cy, (90 + 160*s)*depth*_u(), 0.55, col)

def _sea(ctx, t, y0, phase, speed=90):
    VW, VH = docu.VW, docu.VH
    g = cairo.LinearGradient(0, y0, 0, VH)
    top = {"night": (0.03, 0.05, 0.09), "dawn": (0.25, 0.3, 0.38), "day": (0.18, 0.36, 0.5)}[phase]
    g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, top[0]*0.5, top[1]*0.6, top[2]*0.7)
    ctx.set_source(g); ctx.rectangle(0, y0, VW, VH - y0); ctx.fill()
    rnd = np.random.default_rng(3)
    for x, y, s in rnd.random((140, 3)):
        yy = y0 + (y**1.6)*(VH - y0); d = (yy - y0)/(VH - y0)
        xx = ((x*VW*1.2 + t*speed*(0.2 + d)*_u()) % (VW*1.2)) - VW*0.1
        ctx.set_source_rgba(1, 1, 1, 0.08 + 0.12*d); ctx.rectangle(xx, yy, (10 + 40*d)*_u(), 1.5 + 2*d); ctx.fill()

def electra(mode="cruise", text=None, sub=None):
    """mode: lae (heavy take-off run over the water's edge) | night (over the clouds in the dark) |
    dawn (sunrise, overcast below) | low (1,000 ft over empty sea, looking) | gone (empty ocean)."""
    def fn(ctx, t, dur):
        VW, VH = docu.VW, docu.VH
        phase = {"night": "night", "dawn": "dawn"}.get(mode, "day")
        _sky(ctx, phase, t)
        if mode == "dawn":
            sx, sy = VW*0.78, VH*0.6; puff(ctx, sx, sy, 380*_u(), 0.6, (1, 0.8, 0.5)); _dot(ctx, sx, sy, 0.9, 34*_u(), (1, 0.93, 0.75))
        if mode in ("night", "dawn"):
            _clouds(ctx, t, VH*0.62, phase, 70, 34)
        else:
            _sea(ctx, t, VH*(0.58 if mode != "lae" else 0.66), phase, 140 if mode == "low" else 90)
            if mode in ("low", "gone"): _clouds(ctx, t, VH*0.05, "day", 20, 10, seed=11)
        if mode == "gone":
            return _cap(ctx, t, dur, text, sub)
        bob = 0.08*math.sin(t*1.3)
        if mode == "lae":
            pitch = 0.06 + 0.05*ease(clamp(t/max(1, dur)))
            R = rot(0.22, -0.95, pitch + bob*0.2)
        elif mode == "low":
            R = rot(0.38, -0.55 + 0.05*math.sin(t*0.25), -0.05 + bob*0.3)
        else:
            R = rot(0.18, -1.2 + 0.04*math.sin(t*0.2), bob*0.3)
        center, sc = fit_view(ELECTRA, R, (VW*0.5, VH*(0.45 if mode != "lae" else 0.5)), 0.66 if VW > 1500 else 0.9, 0.5, VW, VH, dist=80)
        glow = {"glass": ((0.95, 0.75, 0.45), 0.3)} if mode == "night" else ({"body": ((1, 0.75, 0.5), 0.12)} if mode == "dawn" else None)
        render(ctx, ELECTRA, R, center, sc, dist=80, glow=glow)
        for z in (2.7, -2.7):   # spinning propellers (a soft disc)
            (px, py), _ = project((4.05, -0.2, z), R, center, sc, 80)
            ctx.save(); ctx.translate(px, py); ctx.scale(0.35 + 0.25*abs(math.sin(R[0, 2])), 1)
            ctx.set_source_rgba(0.85, 0.88, 0.92, 0.18); ctx.arc(0, 0, 1.2*sc, 0, 2*math.pi); ctx.fill(); ctx.restore()
        if mode == "night":
            (lx, ly), _ = project((1.7, -0.25, 8.45), R, center, sc, 80)
            _dot(ctx, lx, ly, 0.6 + 0.4*(math.sin(t*6) > 0), 5, (1, 0.25, 0.2))
        _cap(ctx, t, dur, text, sub)
    return fn

def _cap(ctx, t, dur, s, sub):
    if not s: return
    VW, VH = docu.VW, docu.VH
    a = clamp((t - 0.4)/0.6)*clamp((dur - t)/0.5)
    txt(ctx, s, VW/2, VH - 112, _fs(36), "#f4efe4", SERIF, False, "center", a)
    if sub: txt(ctx, sub, VW/2, VH - 72, _fs(22), "#c9a86a", SANS, True, "center", a, 3)

# ---------------------------------------------------------------- the radio room on the Itasca
LOG = [("2:45", "Cloudy and overcast. Broken up by static."),
       ("about 5:00", "Another routine report. Still faint."),
       ("6:14", "About 200 miles out. Asks for a bearing."),
       ("6:45", "About 100 miles out. Asks for a bearing again."),
       ("7:30–7:40", "Half an hour of fuel left. Can't see the ship. Flying at 1,000 feet."),
       ("7:58", "Can't hear Itasca. Asks for voice signals."),
       ("last", "Flying a line of position, 157–337.")]
def radio_log(upto=7, start=0):
    """Itasca's log of what it heard from the Electra on the morning of 2 July 1937 (wording paraphrased)."""
    def fn(ctx, t, dur):
        VW, VH = docu.VW, docu.VH
        ctx.set_source_rgb(0.03, 0.035, 0.03); ctx.rectangle(0, 0, VW, VH); ctx.fill()
        puff(ctx, VW*0.5, VH*0.45, VW*0.7, 0.12, (0.9, 0.75, 0.4))
        big = VW > 1500
        x0 = 120 if big else 50; y = 150 if big else 140
        txt(ctx, "USCGC ITASCA · RADIO LOG · 2 JULY 1937 (local time)", x0, y - 50, _fs(24), "#c9a86a", MONO, True, "left", clamp(t/0.5))
        n = upto - start; step = max(0.9, dur*0.75/max(1, n))
        for i, (tm, s) in enumerate(LOG[:upto]):
            if i < start: a = 0.45
            else: a = clamp((t - 0.5 - (i - start)*step)/0.5)
            if a <= 0: continue
            txt(ctx, tm, x0, y + 40, _fs(30), "#ffd35c" if i >= start else "#9b8a5a", MONO, True, "left", a)
            lines = docu.wrap(ctx, s, _fs(34), SERIF, VW - x0 - (330 if big else 180))
            for j, L in enumerate(lines):
                txt(ctx, L, x0 + (260 if big else 170), y + 40 + j*44, _fs(34), "#efe9dc" if i >= start else "#8f8a7d", SERIF, False, "left", a)
            y += 44*len(lines) + (34 if big else 26)
        # signal strength
        lvl = min(1.0, 0.25 + 0.12*min(upto, 6))
        bx = VW - (90 if big else 50); h = VH*0.55
        txt(ctx, "SIGNAL", bx, VH*0.2 - 14, _fs(16), "#8f8a7d", SANS, True, "center", 1, 3)
        for i in range(12):
            on = i/12 < lvl*(0.9 + 0.1*math.sin(t*9 + i))
            ctx.set_source_rgba(*(0.5 + 0.5*on, 0.85*on + 0.3, 0.3, 0.9 if on else 0.25))
            ctx.rectangle(bx - 22, VH*0.2 + h - (i + 1)*h/12 + 4, 44, h/12 - 8); ctx.fill()
        txt(ctx, "Wording paraphrased from the log", VW - 24, VH - 22, 15, "#7f8c99", SANS, False, "right")
    return fn

# ---------------------------------------------------------------- radio direction finding with a loop aerial
def rdf_loop(mode="works"):
    """A loop aerial turns; signal strength drops to a sharp minimum when the loop is edge-on to the beacon.
    mode: works | fails (no clear minimum, so no direction)."""
    def fn(ctx, t, dur):
        VW, VH = docu.VW, docu.VH
        ctx.set_source_rgb(0.04, 0.06, 0.09); ctx.rectangle(0, 0, VW, VH); ctx.fill()
        big = VW > 1500
        cx, cy = (VW*0.3, VH*0.48) if big else (VW*0.5, VH*0.32)
        ang = t*0.9
        r = (150 if big else 120)*_u()
        # the loop, seen at an angle: an ellipse whose width follows the turn
        ctx.save(); ctx.translate(cx, cy); ctx.scale(max(0.05, abs(math.cos(ang))), 1)
        ctx.set_line_width(14); ctx.set_source_rgb(0.8, 0.72, 0.5); ctx.arc(0, 0, r, 0, 2*math.pi); ctx.stroke(); ctx.restore()
        ctx.set_source_rgb(0.5, 0.5, 0.55); ctx.rectangle(cx - 5, cy + r, 10, 110*_u()); ctx.fill()
        txt(ctx, "loop aerial", cx, cy + r + 150*_u(), _fs(24), "#9aa3ad", SANS, True, "center")
        # signal strength against loop angle
        gx, gy, gw, gh = ((VW*0.55, VH*0.25, VW*0.38, VH*0.45) if big else (VW*0.1, VH*0.6, VW*0.8, VH*0.25))
        ctx.set_source_rgba(1, 1, 1, 0.15); ctx.set_line_width(1.5); ctx.rectangle(gx, gy, gw, gh); ctx.stroke()
        txt(ctx, "SIGNAL STRENGTH", gx, gy - 14, _fs(18), "#8f8a7d", SANS, True, "left", 1, 3)
        rnd = np.random.default_rng(int(t*8))
        xs = np.linspace(0, 1, 160)
        if mode == "works":
            ys = np.abs(np.sin((xs - 0.5)*math.pi))**0.35
        else:
            ys = 0.62 + 0.18*np.sin(xs*21 + t*2) + 0.12*rnd.random(160)
        cur = (ang/math.pi) % 1.0
        ctx.set_source_rgb(0.62, 0.82, 1); ctx.set_line_width(3)
        for i, (x, y) in enumerate(zip(xs, ys)):
            if x > cur: break
            px, py = gx + x*gw, gy + gh - y*gh*0.9
            ctx.move_to(px, py) if i == 0 else ctx.line_to(px, py)
        ctx.stroke()
        a = clamp((t - dur*0.55)/0.6)
        if mode == "works":
            txt(ctx, "sharp minimum = direction of the beacon", gx + gw/2, gy + gh + 50, _fs(26), "#ffd35c", SANS, True, "center", a)
        else:
            txt(ctx, "no clear minimum = no direction", gx + gw/2, gy + gh + 50, _fs(26), "#ff9a6a", SANS, True, "center", a)
    return fn

# ---------------------------------------------------------------- how small Howland is
def howland_scale():
    """From the island itself (about 2 km by 500 m, 3 m high) out to the empty ocean around it."""
    def fn(ctx, t, dur):
        VW, VH = docu.VW, docu.VH
        k = ease(clamp((t - 1.2)/max(1.0, dur - 2.2)))
        ppm = math.exp(lerp(math.log(VH*0.8/2000), math.log(VH*0.8/600000), k))   # pixels per metre
        g = cairo.RadialGradient(VW/2, VH/2, 0, VW/2, VH/2, VW*0.7)
        g.add_color_stop_rgb(0, 0.08, 0.3, 0.45); g.add_color_stop_rgb(1, 0.03, 0.12, 0.2)
        ctx.set_source(g); ctx.rectangle(0, 0, VW, VH); ctx.fill()
        rnd = np.random.default_rng(2)
        for x, y, s in rnd.random((90, 3)):
            ctx.set_source_rgba(1, 1, 1, 0.05); ctx.rectangle(x*VW, y*VH, 30*s, 1.5); ctx.fill()
        L, Wd = 2000*ppm, 500*ppm
        ctx.save(); ctx.translate(VW/2, VH/2); ctx.rotate(math.radians(-8))
        if L > 3:
            puff(ctx, 0, 0, L*0.9, 0.45, (0.4, 0.85, 0.85))
            ctx.save(); ctx.scale(Wd/2, L/2); ctx.arc(0, 0, 1, 0, 2*math.pi); ctx.restore()
            ctx.set_source_rgb(0.86, 0.8, 0.62); ctx.fill()
            if L > 200:
                ctx.set_source_rgba(0.5, 0.45, 0.35, 0.8); ctx.set_line_width(max(1, 30*ppm))
                ctx.move_to(0, -L*0.38); ctx.line_to(0, L*0.38); ctx.stroke()
                ctx.move_to(-Wd*0.3, -L*0.1); ctx.line_to(Wd*0.3, L*0.1); ctx.stroke()
        else:
            _dot(ctx, 0, 0, 1, 2.5, (0.95, 0.9, 0.7))
        ctx.restore()
        if k > 0.6:
            a = clamp((k - 0.6)/0.2)
            ctx.set_source_rgba(1, 0.85, 0.5, 0.8*a); ctx.set_line_width(2); ctx.arc(VW/2, VH/2, 22 + 6*math.sin(t*4), 0, 2*math.pi); ctx.stroke()
        a0 = clamp((t - 0.3)/0.6)*clamp((1.6 - k*2))
        txt(ctx, "HOWLAND ISLAND", VW/2, 90, _fs(30), "#f4efe4", SANS, True, "center", a0, 6)
        txt(ctx, "about 2 km long · 500 m wide · 3 m high", VW/2, 140, _fs(26), "#c9a86a", SANS, True, "center", a0, 2)
        a1 = clamp((k - 0.55)/0.2)
        txt(ctx, "From the air, after 2,556 miles of open ocean", VW/2, VH - 110, _fs(32), "#f4efe4", SERIF, False, "center", a1)
        bar = 100*1000*ppm   # a 100 km scale bar
        if bar < VW*0.5 and bar > 20:
            ctx.set_source_rgba(1, 1, 1, 0.7); ctx.rectangle(60, VH - 60, bar, 4); ctx.fill()
            txt(ctx, "100 km", 60, VH - 72, 18, "#c7ccd2", SANS, True, "left")
        else:
            bar = 1000*ppm
            if 20 < bar < VW*0.6:
                ctx.set_source_rgba(1, 1, 1, 0.7); ctx.rectangle(60, VH - 60, bar, 4); ctx.fill()
                txt(ctx, "1 km", 60, VH - 72, 18, "#c7ccd2", SANS, True, "left")
    return fn

# ---------------------------------------------------------------- two clocks half an hour apart
def two_clocks():
    def fn(ctx, t, dur):
        VW, VH = docu.VW, docu.VH
        ctx.set_source_rgb(0.04, 0.05, 0.07); ctx.rectangle(0, 0, VW, VH); ctx.fill()
        big = VW > 1500
        r = (190 if big else 120)*_u()
        base = 7*60 + 10 + t*6       # minutes, ticking forward
        for i, (lbl, sub, off, x) in enumerate((("EARHART", "Greenwich Civil Time", 0, 0.3), ("ITASCA", "a Navy time-zone system", 30, 0.7))):
            cx, cy = VW*x, VH*0.46
            ctx.set_source_rgb(0.92, 0.9, 0.84); ctx.arc(cx, cy, r, 0, 2*math.pi); ctx.fill()
            ctx.set_source_rgb(0.15, 0.15, 0.17); ctx.set_line_width(6); ctx.arc(cx, cy, r, 0, 2*math.pi); ctx.stroke()
            for h in range(12):
                a = h/12*2*math.pi; ctx.move_to(cx + math.sin(a)*r*0.82, cy - math.cos(a)*r*0.82); ctx.line_to(cx + math.sin(a)*r*0.93, cy - math.cos(a)*r*0.93); ctx.set_line_width(4); ctx.stroke()
            m = base + (off if t > 1.2 else off*clamp((t - 0.2)/1.0))
            am, ah = (m % 60)/60*2*math.pi, (m/60 % 12)/12*2*math.pi
            ctx.set_line_width(10); ctx.move_to(cx, cy); ctx.line_to(cx + math.sin(ah)*r*0.5, cy - math.cos(ah)*r*0.5); ctx.stroke()
            ctx.set_line_width(6); ctx.move_to(cx, cy); ctx.line_to(cx + math.sin(am)*r*0.78, cy - math.cos(am)*r*0.78); ctx.stroke()
            txt(ctx, lbl, cx, cy + r + 60*_u(), _fs(30), "#f4efe4", SANS, True, "center", 1, 6)
            txt(ctx, sub, cx, cy + r + 100*_u(), _fs(22), "#c9a86a", SANS, False, "center")
        txt(ctx, "Their radio schedules were planned half an hour apart", VW/2, 90, _fs(30), "#f4efe4", SERIF, False, "center", clamp((t - 1.0)/0.6))
    return fn
