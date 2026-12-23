"""Animated reconstructions for polar / sea stories (first used by docs/02_endurance).

Every scene is fn(ctx, t, dur) drawing into docu.VW x docu.VH, so it works full screen or inside split(...).
They are illustrations based on the written sources, not footage; docu.anim(...) labels them on screen.
"""
import math
import numpy as np
import cairo
import docu
from docu import txt, SANS, MONO, SERIF, clamp, lerp, ease, hexc
from docu_anim import Part, box, render, fit_view, rot, puff

def _u():
    return min(docu.VW, docu.VH)/1080

def _fs(big=24):
    return big - 4 if docu.VW < 1500 else big

def _label(ctx, s, x, y, size, col="#efe7d6", font=SANS, bold=True, align="center", a=1.0, spacing=0.0):
    txt(ctx, s, x, y, size, col, font, bold, align, a, spacing)

# ---------------------------------------------------------------- a three-masted barquentine (rough proportions, metres)
SHIP_L, SHIP_B = 44.0, 7.6
def _hull_part():
    hull = Part("hull"); rig = Part("rig")
    # deck outline: pointed bow at +x, rounded-square stern at -x
    xs = [-22, -21, -16, -6, 6, 14, 19, 23]
    hw = [2.6, 3.4, 3.8, 3.8, 3.8, 3.2, 2.0, 0.0]
    top, bot, tuck = 3.2, -1.8, 0.55            # deck height above water, keel depth, how much narrower at the waterline
    L = [(x, top, w) for x, w in zip(xs, hw)]
    for i in range(len(xs) - 1):
        x0, x1, w0, w1 = xs[i], xs[i + 1], hw[i], hw[i + 1]
        for s in (1, -1):
            p = [(x0, top, s*w0), (x1, top, s*w1), (x1, bot, s*w1*tuck), (x0, bot, s*w0*tuck)]
            n = np.cross(np.subtract(p[1], p[0]), np.subtract(p[3], p[0])); n = n if n[2]*s > 0 else -n
            n = n + np.array([0, 0, 0.0])
            hull.add(p if s > 0 else p[::-1], n, "#2a2420" if i % 2 else "#2f2924", 0.25)
            # a white band (the ship's name stripe) just below the deck line
            q = [(x0, top, s*(w0 + 0.02)), (x1, top, s*(w1 + 0.02)), (x1, top - 0.45, s*(w1*0.97 + 0.02)), (x0, top - 0.45, s*(w0*0.97 + 0.02))]
            hull.add(q if s > 0 else q[::-1], n, "#d8d2c4", 0.2)
    # transom
    hull.add([(-22, top, -2.6), (-22, top, 2.6), (-22, bot, 2.6*tuck), (-22, bot, -2.6*tuck)], (-1, 0, 0), "#26201c")
    # deck
    pts = [(x, top, w) for x, w in zip(xs, hw)] + [(x, top, -w) for x, w in zip(xs[::-1], hw[::-1])]
    hull.add(pts, (0, 1, 0), "#8a7a62", 0.1)
    box(hull, (-14, top + 1.1, 0), (6, 2.2, 5.2), "#5a4c3e")       # after deckhouse
    box(hull, (2, top + 0.8, 0), (4, 1.6, 3.4), "#5a4c3e")         # midships house
    box(hull, (-4.5, top + 2.4, 0), (1.3, 4.8, 1.3), "#2a2522")     # funnel (she had a steam engine)
    # masts and yards (foremast square-rigged, main and mizzen fore-and-aft)
    for mx, h in ((13, 30), (1, 31), (-11, 27)):
        box(rig, (mx, top + h/2, 0), (0.55, h, 0.55), "#6b5a45", 0.1)
    for y, w in ((14, 16), (19, 14), (23.5, 11), (27.5, 8)):
        box(rig, (13, top + y, 0), (0.45, 0.45, w), "#5a4a38", 0.1)
    box(rig, (17.5, top + 1.2, 0), (9, 0.4, 0.4), "#5a4a38", 0.1)  # bowsprit
    return [hull, rig]
SHIP = _hull_part()

def _floes(seed=3, n=46, spread=70.0, gap=10.0):
    """Flat ice floes around the ship (centres outside the ship's footprint)."""
    rnd = np.random.default_rng(seed); out = []
    while len(out) < n:
        x, z = rnd.uniform(-spread, spread), rnd.uniform(-spread*0.8, spread*0.8)
        if abs(x) < SHIP_L/2 + gap and abs(z) < SHIP_B/2 + gap*0.6: continue
        out.append((x, z, rnd.uniform(7, 17), rnd.uniform(6, 14), rnd.uniform(0.6, 1.4), rnd.uniform(-0.6, 0.6)))
    return out
FLOES = _floes()

def _floe_part(name, x, z, sx, sz, th, ang, col="#e9eef2", lift=0.0, tilt=0.0):
    p = Part(name)
    R = rot(0, ang, tilt)
    hx, hz = sx/2, sz/2
    # an irregular hexagon slab
    corners = [(-hx, -hz*0.6), (-hx*0.4, -hz), (hx*0.5, -hz*0.9), (hx, -hz*0.2), (hx*0.6, hz), (-hx*0.7, hz*0.8)]
    top = [R @ np.array([cx, th/2, cz]) + np.array([x, lift, z]) for cx, cz in corners]
    bot = [R @ np.array([cx, -th/2, cz]) + np.array([x, lift, z]) for cx, cz in corners]
    up = R @ np.array([0, 1.0, 0])
    p.add(top[::-1], up, col, 0.25)
    for i in range(len(corners)):
        j = (i + 1) % len(corners)
        a, b, c = top[i], top[j], bot[j]
        n = np.cross(b - a, c - a); mid = (a + b)/2 - np.array([x, lift, z])
        if n @ mid < 0: n = -n
        p.add([top[i], top[j], bot[j], bot[i]], n, "#b9c7d3", 0.2)
    return p

def ship_in_ice(mode="beset", caption_text=None, sub=None):
    """mode: sail (moving through loose pack), beset (the floes close in), crush (pressure: she heels and her timbers give).
    """
    def fn(ctx, t, dur):
        VW, VH = docu.VW, docu.VH
        night = mode == "beset_winter"
        g = cairo.LinearGradient(0, 0, 0, VH)
        if night:
            g.add_color_stop_rgb(0, 0.03, 0.05, 0.1); g.add_color_stop_rgb(0.55, 0.12, 0.13, 0.2); g.add_color_stop_rgb(1, 0.07, 0.08, 0.11)
        else:
            g.add_color_stop_rgb(0, 0.42, 0.52, 0.64); g.add_color_stop_rgb(0.5, 0.78, 0.82, 0.86); g.add_color_stop_rgb(1, 0.5, 0.56, 0.62)
        ctx.set_source(g); ctx.rectangle(0, 0, VW, VH); ctx.fill()
        k = clamp(t/max(1.0, dur))
        yaw = -0.75 + 0.35*k + (0.0 if mode != "sail" else 0.1*math.sin(t*0.3))
        R = rot(0.33, yaw, 0)
        center, sc = fit_view(SHIP, R, (VW*0.5, VH*0.5), 0.62 if VW > 1500 else 0.9, 0.62, VW, VH, dist=160)
        # sea plane (dark water between floes)
        horizon_y = VH*0.33
        ctx.set_source_rgb(*((0.06, 0.08, 0.12) if night else (0.13, 0.19, 0.25)))
        ctx.rectangle(0, horizon_y, VW, VH - horizon_y); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.08); ctx.rectangle(0, horizon_y - 2, VW, 3); ctx.fill()
        parts = []
        xf = {}
        close = {"sail": 0.0, "beset": ease(clamp(k*1.4)), "beset_winter": 1.0, "crush": 1.0}[mode]
        for i, (x, z, sx, sz, th, ang) in enumerate(FLOES):
            # floes slide in towards the ship as the pack closes
            d = math.hypot(x, z); f = 1 - 0.32*close*min(1.0, 40/max(d, 1))
            fx, fz = x*f, z*f
            if mode == "sail": fx = ((x + 60 - t*2.2) % 140) - 70
            lift = tilt = 0.0
            if mode == "crush" and abs(fz) < 22 and abs(fx) < 30:
                pk = ease(clamp((t - 0.6)/max(1, dur*0.6)))
                lift = 2.5*pk*(1 + (i % 3)); tilt = 0.5*pk*(1 if fz > 0 else -1)*(1 + (i % 2))
            parts.append(_floe_part(f"floe{i}", fx, fz, sx, sz, th, ang, "#dfe8ef" if not night else "#9aa8b8", lift, tilt))
        heel = 0.0; sink = 0.0; shake = 0.0
        if mode == "crush":
            pk = ease(clamp((t - 0.6)/max(1, dur*0.7)))
            heel = -0.32*pk; shake = 0.012*math.sin(t*37)*pk
        Rs = rot(heel + shake, 0, 0.03*pk if mode == "crush" else 0)
        bob = 0.35*math.sin(t*0.9) if mode == "sail" else 0.0
        for p in SHIP: xf[p.name] = (Rs, np.array([0, bob - sink, 0]))
        render(ctx, SHIP + parts, R, center, sc, dist=160, xforms=xf,
               glow={"rig": ((0.9, 0.95, 1.0), 0.25)} if night else None)
        if night:   # Hurley's floodlit-ship look: a cold glow and frost
            puff(ctx, center[0], center[1] - 60*sc, 420*sc, 0.18, (0.8, 0.88, 1.0))
        if mode == "crush":
            pk = clamp((t - 1.0)/max(1, dur*0.6))
            rnd = np.random.default_rng(int(t*6))
            for _ in range(int(10*pk)):     # flying ice chips
                x, y = center[0] + rnd.normal(0, 160*sc), center[1] + rnd.normal(40*sc, 60*sc)
                ctx.set_source_rgba(0.95, 0.97, 1, 0.8); ctx.rectangle(x, y, 5, 5); ctx.fill()
        if caption_text:
            a = clamp((t - 0.4)/0.6)*clamp((dur - t)/0.5)
            _label(ctx, caption_text, VW/2, VH - 112, _fs(34), "#f4efe4", SERIF, False, "center", a)
            if sub: _label(ctx, sub, VW/2, VH - 72, _fs(22), "#3b3326" if not night else "#c9a86a", SANS, True, "center", a, 3)
    return fn

# ---------------------------------------------------------------- map of the Weddell Sea and the Scotia Sea
LON0, LON1, LAT0, LAT1 = -72.0, -14.0, -50.0, -80.0
def _proj(lon, lat):
    VW, VH = docu.VW, docu.VH
    mlat = math.radians(-64)
    w = (LON1 - LON0)*math.cos(mlat); h = LAT0 - LAT1
    s = min(VW*0.92/w, VH*0.9/h)
    x0 = VW/2 - s*w/2; y0 = VH/2 - s*h/2
    return x0 + (lon - LON0)*math.cos(mlat)*s, y0 + (LAT0 - lat)*s

# A rough coastline (lon, lat): the Antarctic Peninsula, the ice shelves at the head of the Weddell Sea, and Coats Land.
COAST = [(-57.0, -63.2), (-57.9, -63.6), (-59.5, -64.3), (-60.5, -65.0), (-61.5, -66.5), (-63.0, -67.5), (-64.5, -68.6),
         (-62.5, -70.0), (-61.0, -71.5), (-61.0, -73.0), (-61.5, -74.5), (-62.0, -75.5), (-58.0, -76.5), (-52.0, -77.5),
         (-45.0, -78.0), (-38.0, -77.9), (-35.0, -77.8), (-30.0, -76.3), (-24.0, -75.0), (-18.0, -73.5), (-14.0, -72.8)]
SOUTH_AMERICA = [(-72.0, -50.0), (-72.0, -52.5), (-71.0, -53.6), (-69.5, -54.6), (-67.5, -55.4), (-66.0, -55.0), (-65.0, -54.7),
                 (-66.5, -53.8), (-68.3, -52.5), (-68.5, -51.3), (-69.0, -50.0)]
FALKLANDS = [(-61.3, -51.3), (-59.0, -51.2), (-57.7, -51.6), (-58.3, -52.3), (-60.4, -52.3), (-61.2, -51.9)]
SOUTH_GEORGIA = [(-38.0, -54.0), (-37.0, -54.0), (-36.0, -54.3), (-35.8, -54.8), (-36.6, -54.7), (-37.6, -54.4)]
ELEPHANT = [(-55.5, -61.05), (-55.0, -61.0), (-54.6, -61.1), (-55.1, -61.25), (-55.45, -61.2)]
PLACES = {"South Georgia": (-36.6, -54.3), "Elephant Island": (-55.1, -61.1), "Falkland Islands": (-59.5, -51.75),
          "Punta Arenas": (-70.9, -53.15), "Vahsel Bay": (-35.0, -77.8), "Paulet Island": (-55.8, -63.6)}
ROUTES = {
    # outbound: South Georgia (5 Dec 1914) south-east of the pack, then south to 76°34'S 31°30'W where she stopped
    "voyage": [(-36.5, -54.3), (-30.0, -57.5), (-24.0, -62.0), (-20.0, -67.0), (-21.5, -71.0), (-26.0, -74.5), (-31.5, -76.57)],
    # the drift: farthest south 76°58'S, then north-west to 69°05'S 51°30'W (abandoned) and 68°39'S 52°26'W (sank)
    "drift": [(-31.5, -76.57), (-33.5, -76.97), (-38.0, -76.4), (-42.2, -75.4), (-45.5, -73.6), (-48.5, -71.5), (-51.5, -69.08), (-52.44, -68.66)],
    # on the floes: north, past Paulet Island's latitude 111 km to its east (17 Mar 1916), towards Elephant Island
    "camps": [(-52.44, -68.66), (-52.6, -67.5), (-52.2, -66.0), (-53.0, -64.6), (-53.5, -63.6), (-53.6, -62.4)],
    "boats": [(-53.6, -62.4), (-54.4, -61.8), (-54.2, -61.35), (-54.9, -61.1)],
    "caird": [(-54.9, -61.1), (-50.5, -59.8), (-46.0, -58.2), (-42.0, -56.7), (-38.6, -55.0), (-37.4, -54.15)],
}
ROUTE_COL = {"voyage": "#e8d7a8", "drift": "#ff9a6a", "camps": "#9fd0ff", "boats": "#9fd0ff", "caird": "#ffd35c"}

def _poly(ctx, pts, fill=None, stroke=None, lw=2.0, close=True):
    for i, (lo, la) in enumerate(pts):
        x, y = _proj(lo, la); ctx.move_to(x, y) if i == 0 else ctx.line_to(x, y)
    if close: ctx.close_path()
    if fill: ctx.set_source_rgba(*fill); ctx.fill_preserve() if stroke else ctx.fill()
    if stroke: ctx.set_source_rgba(*stroke); ctx.set_line_width(lw); ctx.stroke()

def _partial(pts, f):
    """The first fraction f of a polyline, by length."""
    P = np.array([_proj(*p) for p in pts]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    if f >= 1: return P
    L = d[-1]*max(0.0, f); i = int(np.searchsorted(d, L)) - 1; i = max(0, min(i, len(P) - 2))
    q = P[i] + (P[i + 1] - P[i])*((L - d[i])/max(1e-9, d[i + 1] - d[i]))
    return np.vstack([P[:i + 1], q])

def drift_map(show=("voyage",), animate="voyage", marks=(), title="", note="Approximate routes"):
    """Animated map. show: routes already drawn; animate: the route drawn during this shot; marks: place names to label."""
    def fn(ctx, t, dur):
        VW, VH = docu.VW, docu.VH
        ctx.set_source_rgb(0.05, 0.09, 0.14); ctx.rectangle(0, 0, VW, VH); ctx.fill()
        # graticule
        ctx.set_source_rgba(1, 1, 1, 0.06); ctx.set_line_width(1)
        for lat in range(-55, -80, -5):
            x0, y = _proj(LON0, lat); x1, _ = _proj(LON1, lat); ctx.move_to(x0, y); ctx.line_to(x1, y); ctx.stroke()
            if VW > 1500: txt(ctx, f"{-lat}°S", x0 + 8, y - 6, 15, "#6f7d8c", SANS)
        for lon in range(-70, -10, 10):
            x, y0 = _proj(lon, LAT0); _, y1 = _proj(lon, LAT1); ctx.move_to(x, y0); ctx.line_to(x, y1); ctx.stroke()
        # land and ice shelves
        land = (0.86, 0.89, 0.92, 1)
        coast = COAST + [(-14.0, -80.0), (-72.0, -80.0), (-72.0, -71.0), (-69.0, -68.8), (-66.5, -66.8), (-64.0, -65.0), (-61.0, -63.9), (-58.5, -63.3)]
        _poly(ctx, coast, land, (0.6, 0.66, 0.72, 1), 1.5)
        for shape in (SOUTH_AMERICA, FALKLANDS, SOUTH_GEORGIA, ELEPHANT):
            _poly(ctx, shape, (0.55, 0.52, 0.46, 1) if shape in (SOUTH_AMERICA, FALKLANDS) else land, (0.7, 0.72, 0.75, 1), 1.2)
        fs = _fs(22)
        txt(ctx, "WEDDELL SEA", *_proj(-42, -70.5), fs + 6, "#7f93a8", SANS, True, "center", 1, 6)
        txt(ctx, "ANTARCTICA", *_proj(-50, -79.0), fs + 2, "#7d8894", SANS, True, "center", 1, 6)
        if VW > 1500: txt(ctx, "SOUTHERN OCEAN", *_proj(-30, -58.5), fs, "#5f7286", SANS, True, "center", 1, 6)
        # routes
        for name in show:
            P = _partial(ROUTES[name], 1.0); ctx.set_source_rgba(*hexc(ROUTE_COL[name])[:3], 0.55); ctx.set_line_width(3.5 if VW > 1500 else 3)
            ctx.set_dash([10, 7] if name in ("camps",) else [])
            ctx.move_to(*P[0]); [ctx.line_to(*p) for p in P[1:]]; ctx.stroke()
        ctx.set_dash([])
        if animate:
            f = ease(clamp((t - 0.4)/max(1.0, dur*0.8)))
            P = _partial(ROUTES[animate], f)
            ctx.set_source_rgba(*hexc(ROUTE_COL[animate])[:3], 1); ctx.set_line_width(5 if VW > 1500 else 4)
            ctx.set_dash([10, 7] if animate == "camps" else [])
            ctx.move_to(*P[0]); [ctx.line_to(*p) for p in P[1:]]; ctx.stroke(); ctx.set_dash([])
            x, y = P[-1]
            puff(ctx, x, y, 26, 0.7, (1, 0.9, 0.6)); ctx.set_source_rgb(1, 1, 1); ctx.arc(x, y, 6, 0, 2*math.pi); ctx.fill()
        for m in marks:
            a = clamp((t - 0.3)/0.6)
            label, (lo, la) = (m, PLACES[m]) if isinstance(m, str) else (m[0], m[1])
            x, y = _proj(lo, la)
            ctx.set_source_rgba(1, 0.85, 0.5, a); ctx.arc(x, y, 6, 0, 2*math.pi); ctx.fill()
            right = x < VW*0.72
            txt(ctx, label, x + (14 if right else -14), y - 10, fs, "#f4efe4", SANS, True, "left" if right else "right", a)
        if title:
            txt(ctx, title, 40 if VW > 1500 else 26, 62, fs + 8, "#f4efe4", SERIF, False, "left", clamp(t/0.6))
        txt(ctx, note, VW - 24, VH - 22, 14 if VW < 1500 else 16, "#7f8c99", SANS, False, "right")
    return fn

# ---------------------------------------------------------------- the James Caird in the Southern Ocean
def caird_voyage(show_days=True):
    """A 6.9-metre boat climbing huge grey swells; a day counter runs to 16."""
    def fn(ctx, t, dur):
        VW, VH = docu.VW, docu.VH; u = _u()
        g = cairo.LinearGradient(0, 0, 0, VH)
        g.add_color_stop_rgb(0, 0.16, 0.19, 0.23); g.add_color_stop_rgb(0.6, 0.30, 0.34, 0.38); g.add_color_stop_rgb(1, 0.1, 0.13, 0.16)
        ctx.set_source(g); ctx.rectangle(0, 0, VW, VH); ctx.fill()
        rnd = np.random.default_rng(int(t*12))
        for _ in range(int(80*u)):   # spray / sleet
            x, y = rnd.random()*VW, rnd.random()*VH
            ctx.set_source_rgba(1, 1, 1, 0.18); ctx.move_to(x, y); ctx.line_to(x - 14*u, y + 10*u); ctx.set_line_width(1.2); ctx.stroke()
        def wave(x, layer):
            A = (60 + 50*layer)*u; L = (520 + 260*layer)*u
            return VH*(0.48 + 0.14*layer) + A*math.sin(2*math.pi*(x/L) - t*(0.9 - 0.2*layer)) + 0.3*A*math.sin(2*math.pi*(x/(L*0.37)) + t*1.7)
        for layer, colr in ((0, (0.22, 0.27, 0.31)), (1, (0.15, 0.19, 0.23))):
            ctx.move_to(0, VH)
            for i in range(0, int(VW) + 9, 8): ctx.line_to(i, wave(i, layer))
            ctx.line_to(VW, VH); ctx.close_path(); ctx.set_source_rgb(*colr); ctx.fill()
            if layer == 0:
                # the boat rides the back wave
                bx = VW*0.5; by = wave(bx, 0) - 6*u
                slope = (wave(bx + 20, 0) - wave(bx - 20, 0))/40
                ctx.save(); ctx.translate(bx, by); ctx.rotate(math.atan(slope)); s = 1.0*u*(1.0 if VW > 1500 else 0.8)
                ctx.move_to(-110*s, -18*s); ctx.line_to(120*s, -22*s); ctx.line_to(90*s, 22*s); ctx.line_to(-95*s, 20*s); ctx.close_path()
                ctx.set_source_rgb(0.32, 0.25, 0.2); ctx.fill()
                ctx.set_source_rgb(0.55, 0.5, 0.45); ctx.rectangle(-108*s, -24*s, 226*s, 7*s); ctx.fill()    # canvas decking
                ctx.set_source_rgb(0.25, 0.2, 0.17); ctx.rectangle(-6*s, -150*s, 8*s, 128*s); ctx.fill()        # mainmast
                ctx.rectangle(-78*s, -110*s, 6*s, 88*s); ctx.fill()                                              # mizzen
                ctx.move_to(-2*s, -148*s); ctx.line_to(70*s, -32*s); ctx.line_to(-2*s, -32*s); ctx.close_path()
                ctx.set_source_rgb(0.72, 0.68, 0.6); ctx.fill()
                ctx.move_to(-74*s, -108*s); ctx.line_to(-30*s, -34*s); ctx.line_to(-74*s, -34*s); ctx.close_path(); ctx.fill()
                ctx.restore()
                for i in range(6):   # spray off the crest
                    puff(ctx, bx + 120*u + rnd.normal(0, 30*u), by - 20*u + rnd.normal(0, 20*u), 40*u, 0.12, (0.9, 0.93, 0.95))
        if show_days:
            day = 1 + int(15*clamp(t/max(1, dur*0.9)))
            fs = _fs(26)
            txt(ctx, f"DAY {day} OF 16", VW/2, 80*u + 20, fs + 6, "#f4efe4", MONO, False, "center", clamp(t/0.5))
            txt(ctx, "James Caird · 6.9 m · six men", VW/2, 80*u + 60, fs - 4, "#c9c3b5", SANS, True, "center", clamp(t/0.5), 3)
            txt(ctx, "timer sped up", VW - 20, VH - 22, 14 if VW < 1500 else 16, "#9aa3ad", SANS, False, "right")
    return fn

# ---------------------------------------------------------------- the Elephant Island hut: two upturned boats on stone walls
def hut_cutaway():
    def fn(ctx, t, dur):
        VW, VH = docu.VW, docu.VH; u = _u()
        g = cairo.LinearGradient(0, 0, 0, VH)
        g.add_color_stop_rgb(0, 0.33, 0.37, 0.42); g.add_color_stop_rgb(1, 0.16, 0.17, 0.19)
        ctx.set_source(g); ctx.rectangle(0, 0, VW, VH); ctx.fill()
        rnd = np.random.default_rng(int(t*10))
        for _ in range(60):
            x, y = rnd.random()*VW, rnd.random()*VH; ctx.set_source_rgba(1, 1, 1, 0.35); ctx.arc(x, y, 1.6, 0, 6.3); ctx.fill()
        gy = VH*0.74; cx = VW/2; s = u*(1.0 if VW > 1500 else 0.78)
        ctx.set_source_rgb(0.24, 0.23, 0.22); ctx.rectangle(0, gy, VW, VH - gy); ctx.fill()     # shingle beach
        k1 = ease(clamp((t - 0.3)/1.2)); k2 = ease(clamp((t - 1.3)/1.2)); k3 = clamp((t - 2.4)/1.5)
        # low stone walls
        for wx in (-420, 380):
            for i in range(5):
                for j in range(3):
                    ctx.set_source_rgb(0.42 + 0.05*((i + j) % 2), 0.4, 0.37)
                    ctx.rectangle(cx + (wx + i*8 - 0*j)*s, gy - (j + 1)*34*s*k1, 40*s, 32*s*k1); ctx.fill()
        # two upturned boats side by side, seen end-on: each a dark arch on the walls
        for bx in (-205, 205):
            if k2 <= 0: continue
            ctx.save(); ctx.translate(cx + bx*s, gy - 100*s - (1 - k2)*200*s)
            ctx.move_to(-220*s, 0); ctx.curve_to(-210*s, -120*s, 210*s, -120*s, 220*s, 0); ctx.close_path()
            ctx.set_source_rgb(0.3, 0.24, 0.19); ctx.fill_preserve(); ctx.set_source_rgb(0.18, 0.14, 0.11); ctx.set_line_width(4); ctx.stroke()
            ctx.restore()
        # canvas walls and the people inside (22 small figures, packed tight)
        if k3 > 0:
            ctx.set_source_rgba(0.62, 0.58, 0.5, 0.65*k3); ctx.rectangle(cx - 430*s, gy - 100*s, 860*s, 100*s); ctx.fill()
            for i in range(22):
                a = clamp(k3*22 - i)
                px = cx + (-380 + i*36)*s; py = gy - 8*s
                ctx.set_source_rgba(0.1, 0.09, 0.08, a)
                ctx.arc(px, py - 62*s, 10*s, 0, 6.3); ctx.fill(); ctx.rectangle(px - 9*s, py - 52*s, 18*s, 52*s); ctx.fill()
        fs = _fs(24)
        txt(ctx, "Two upturned boats on low stone walls", cx, VH*0.16, fs + 6, "#f4efe4", SERIF, False, "center", clamp(t/0.6))
        if k3 > 0:
            txt(ctx, "22 men · headroom about 1.5 m", cx, gy + 70*s, fs, "#e8d7a8", SANS, True, "center", k3, 3)
    return fn

# ---------------------------------------------------------------- the floe at Patience Camp splits (8 April 1916)
def floe_split():
    def fn(ctx, t, dur):
        VW, VH = docu.VW, docu.VH; u = _u()
        ctx.set_source_rgb(0.08, 0.12, 0.16); ctx.rectangle(0, 0, VW, VH); ctx.fill()
        k = ease(clamp((t - 1.0)/max(1, dur*0.6)))
        cx, cy, s = VW/2, VH*0.5, u*(1.0 if VW > 1500 else 0.75)
        big = [(-380, -220), (-60, -300), (330, -230), (420, 40), (250, 290), (-180, 320), (-420, 120)]
        crack = [(-60, -300), (-20, -120), (40, 40), (0, 160), (-180, 320)]
        left = big[:1] + [big[1]] + crack[1:-1] + [big[5], big[6]]
        right = [big[1], big[2], big[3], big[4], big[5]] + crack[1:-1][::-1]
        for poly, dx, dy, rotn in ((left, -1, 0.2, -0.05), (right, 1, -0.1, 0.07)):
            ctx.save(); ctx.translate(cx + dx*140*s*k, cy + dy*80*s*k); ctx.rotate(rotn*k)
            ctx.move_to(poly[0][0]*s, poly[0][1]*s)
            for x, y in poly[1:]: ctx.line_to(x*s, y*s)
            ctx.close_path(); ctx.set_source_rgb(0.9, 0.93, 0.96); ctx.fill_preserve(); ctx.set_source_rgb(0.65, 0.72, 0.8); ctx.set_line_width(3); ctx.stroke()
            if dx > 0:   # the camp: tents and three boats
                for tx, ty in ((120, -60), (200, 10), (150, 90), (260, -120), (300, 60)):
                    ctx.move_to(tx*s - 20*s, ty*s + 14*s); ctx.line_to(tx*s, ty*s - 18*s); ctx.line_to(tx*s + 20*s, ty*s + 14*s); ctx.close_path()
                    ctx.set_source_rgb(0.45, 0.38, 0.3); ctx.fill()
                for bx, by in ((60, 190), (130, 220), (200, 180)):
                    ctx.save(); ctx.translate(bx*s, by*s); ctx.rotate(0.6); ctx.scale(1, 0.32); ctx.arc(0, 0, 34*s, 0, 6.3); ctx.restore()
                    ctx.set_source_rgb(0.32, 0.25, 0.2); ctx.fill()
            ctx.restore()
        fs = _fs(24)
        txt(ctx, "Patience Camp · 8 April 1916", cx, 70*u + 10, fs + 6, "#f4efe4", SERIF, False, "center", clamp(t/0.6))
        if k > 0.3: txt(ctx, "The floe splits beneath the camp", cx, VH - 90*u, fs, "#9fd0ff", SANS, True, "center", clamp((k - 0.3)/0.3), 3)
    return fn

# ---------------------------------------------------------------- the South Georgia crossing: an elevation-style profile
def crossing_profile():
    def fn(ctx, t, dur):
        VW, VH = docu.VW, docu.VH; u = _u()
        g = cairo.LinearGradient(0, 0, 0, VH)
        g.add_color_stop_rgb(0, 0.05, 0.07, 0.12); g.add_color_stop_rgb(1, 0.18, 0.2, 0.26)
        ctx.set_source(g); ctx.rectangle(0, 0, VW, VH); ctx.fill()
        ctx.set_source_rgba(0.95, 0.95, 0.85, 0.9); ctx.arc(VW*0.82, VH*0.2, 34*u, 0, 6.3); ctx.fill()    # the moon (they walked on by moonlight)
        x0, x1, base = VW*0.08, VW*0.92, VH*0.78
        prof = [(0, 0.0), (0.08, 0.2), (0.18, 0.55), (0.27, 0.8), (0.33, 0.62), (0.40, 0.85), (0.47, 0.5), (0.55, 0.78),
                (0.62, 0.95), (0.68, 0.45), (0.76, 0.7), (0.84, 0.35), (0.92, 0.2), (1.0, 0.0)]
        H_ = VH*0.42
        ctx.move_to(x0, base)
        for f, h in prof: ctx.line_to(lerp(x0, x1, f), base - h*H_)
        ctx.line_to(x1, base); ctx.close_path()
        ctx.set_source_rgb(0.82, 0.86, 0.9); ctx.fill()
        ctx.set_source_rgb(0.1, 0.12, 0.16); ctx.rectangle(0, base, VW, VH - base); ctx.fill()
        k = clamp((t - 0.4)/max(1, dur*0.85))
        # walkers' dot along the ridge line
        fpos = k; i = max(0, min(len(prof) - 2, int(np.searchsorted([p[0] for p in prof], fpos)) - 1))
        f0, h0 = prof[i]; f1, h1 = prof[i + 1]; hh = lerp(h0, h1, (fpos - f0)/max(1e-6, f1 - f0))
        ctx.set_source_rgba(1, 0.83, 0.36, 1); ctx.set_line_width(4)
        ctx.move_to(x0, base)
        for f, h in prof:
            if f > fpos: break
            ctx.line_to(lerp(x0, x1, f), base - h*H_ - 6)
        ctx.line_to(lerp(x0, x1, fpos), base - hh*H_ - 6); ctx.stroke()
        puff(ctx, lerp(x0, x1, fpos), base - hh*H_ - 6, 24*u, 0.8, (1, 0.85, 0.5))
        fs = _fs(24)
        txt(ctx, "King Haakon Bay", x0, base + 46*u, fs, "#f4efe4", SANS, True, "left")
        txt(ctx, "Stromness", x1, base + 46*u, fs, "#f4efe4", SANS, True, "right")
        txt(ctx, f"{36*k:4.0f} h", VW/2, base + 70*u, fs + 14, "#e8d7a8", MONO, False, "center")
        txt(ctx, "Across South Georgia's mountains, with no map", VW/2, 70*u + 14, fs + 4, "#f4efe4", SERIF, False, "center", clamp(t/0.6))
        txt(ctx, "Profile is illustrative · timer sped up", VW - 20, VH - 20, 14 if VW < 1500 else 16, "#7f8c99", SANS, False, "right")
    return fn
