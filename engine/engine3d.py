"""Blocky 3D renderer for 'In This Town' Shorts.

Draws chunky, game-style block characters and simple 3D sets with a perspective
camera, flat shading, depth fog and painter's-algorithm sorting, on top of the
2D engine (captions, narration, music and tags still come from engine.py).

World units: y is up, the ground is y = 0, a grown-up character is about 5.4 tall.
A character with yaw = 0 faces +z, i.e. toward a camera placed at +z.
"""
import math, random
import numpy as np
import cairo
from engine import (Scene, W, H, hexc, mix, col, clamp, ease, lerp, ease_out_back, text, text_w, tag, speech,
                    sky, stars, sun, moon, rrect, ellipse, heart)

# ---------------------------------------------------------------- matrices
def T(x, y, z):
    m = np.eye(4); m[:3, 3] = (x, y, z); return m
def S(x, y=None, z=None):
    y = x if y is None else y; z = x if z is None else z
    return np.diag([x, y, z, 1.0])
def Rx(a):
    c, s = math.cos(a), math.sin(a); m = np.eye(4); m[1, 1] = c; m[1, 2] = -s; m[2, 1] = s; m[2, 2] = c; return m
def Ry(a):
    c, s = math.cos(a), math.sin(a); m = np.eye(4); m[0, 0] = c; m[0, 2] = s; m[2, 0] = -s; m[2, 2] = c; return m
def Rz(a):
    c, s = math.cos(a), math.sin(a); m = np.eye(4); m[0, 0] = c; m[0, 1] = -s; m[1, 0] = s; m[1, 1] = c; return m

CORNERS = np.array([[(i & 1) - 0.5, ((i >> 1) & 1) - 0.5, ((i >> 2) & 1) - 0.5, 1.0] for i in range(8)]).T
FACES = {"-x": [0, 2, 6, 4], "+x": [1, 5, 7, 3], "-y": [0, 4, 5, 1], "+y": [2, 3, 7, 6], "-z": [0, 1, 3, 2], "+z": [4, 6, 7, 5]}
_E = 0.503   # decals sit just in front of the face
FACE_UV = {
    "+z": lambda u, v: (u, v, _E), "-z": lambda u, v: (-u, v, -_E),
    "+x": lambda u, v: (_E, v, -u), "-x": lambda u, v: (-_E, v, u),
    "+y": lambda u, v: (u, _E, -v), "-y": lambda u, v: (u, -_E, v),
}

def rgba(c):
    c = hexc(c) if isinstance(c, str) else tuple(c)
    return c if len(c) == 4 else (*c, 1.0)

# ---------------------------------------------------------------- shapes in face (u, v) space
def ell(cx, cy, rx, ry, n=14):
    return [(cx + math.cos(i*2*math.pi/n)*rx, cy + math.sin(i*2*math.pi/n)*ry) for i in range(n)]
def rect(cx, cy, w, h, a=0.0):
    c, s = math.cos(a), math.sin(a)
    return [(cx + x*c - y*s, cy + x*s + y*c) for x, y in ((-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2))]
def arc_strip(cx, cy, r, a0, a1, th, n=12):
    outer = [(cx + math.cos(a0 + (a1 - a0)*i/n)*(r + th/2), cy + math.sin(a0 + (a1 - a0)*i/n)*(r + th/2)) for i in range(n + 1)]
    inner = [(cx + math.cos(a0 + (a1 - a0)*i/n)*(r - th/2), cy + math.sin(a0 + (a1 - a0)*i/n)*(r - th/2)) for i in range(n + 1)]
    return outer + inner[::-1]

# ---------------------------------------------------------------- camera
class Camera:
    def __init__(self, eye, target, fov=56, cy=0.47):
        self.E = np.array(eye, float); t = np.array(target, float)
        f = t - self.E; f /= np.linalg.norm(f)
        r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f)
        self.R = np.stack([r, u, f])
        self.F = (H/2)/math.tan(math.radians(fov)/2); self.cy = H*cy
    def to_cam(self, P):
        return (np.asarray(P, float) - self.E) @ self.R.T
    def screen(self, Pc):
        return W/2 + Pc[..., 0]/Pc[..., 2]*self.F, self.cy - Pc[..., 1]/Pc[..., 2]*self.F
    def project(self, p):
        """World point -> (x, y, depth) on screen; depth <= 0 means behind the camera."""
        pc = self.to_cam(np.array([p], float))[0]
        if pc[2] <= 0.05: return (W/2, -9999, pc[2])
        x, y = self.screen(pc); return (float(x), float(y), float(pc[2]))
    def scale_at(self, p, size):
        """How many pixels a world length `size` covers at point p."""
        pc = self.to_cam(np.array([p], float))[0]
        return size*self.F/max(0.05, pc[2])

def lerp_cam(a, b, k, fov=56):
    """Blend two camera setups ((eye), (target)) with easing; use for dolly / pan moves."""
    k = ease(k)
    return Camera([lerp(a[0][i], b[0][i], k) for i in range(3)], [lerp(a[1][i], b[1][i], k) for i in range(3)], fov=fov)

def clip_near(P, near=0.15):
    out = []; n = len(P)
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        ia, ib = a[2] >= near, b[2] >= near
        if ia: out.append(a)
        if ia != ib:
            k = (near - a[2])/(b[2] - a[2]); out.append(a + (b - a)*k)
    return out

# ---------------------------------------------------------------- world
class World:
    def __init__(self, cam, light=(-0.45, -1.0, -0.55), ambient=0.58, diffuse=0.5, light_col="#ffffff",
                 fog="#bcd8f0", fog_range=(28, 95), fog_amt=0.75, outline=0.72):
        self.cam = cam
        L = np.array(light, float); self.L = -L/np.linalg.norm(L)
        self.amb, self.dif, self.lc = ambient, diffuse, rgba(light_col)
        self.fog, self.fr, self.fa, self.outline = rgba(fog), fog_range, fog_amt, outline
        self.objs, self.ground, self.post = [], [], []

    def _shade(self, c, n, z, emissive=False):
        c = rgba(c)
        if emissive: k = (1, 1, 1)
        else:
            d = max(0.0, float(np.dot(n, self.L)))
            k = tuple(self.amb + self.dif*d*self.lc[i] for i in range(3))
        out = [min(1, c[i]*k[i]) for i in range(3)]
        f = clamp((z - self.fr[0])/(self.fr[1] - self.fr[0]))*self.fa
        out = [lerp(out[i], self.fog[i], f) for i in range(3)]
        return (*out, c[3])

    def add_poly(self, pts, color, layer="obj", key=None, n=None, emissive=False, stroke=True, alpha=1.0):
        pts = np.asarray(pts, float); Pc = self.cam.to_cam(pts)
        if (Pc[:, 2] < 0.15).all(): return
        z = float(Pc[:, 2].mean())
        if n is None:
            n = np.cross(pts[1] - pts[0], pts[2] - pts[0]); nn = np.linalg.norm(n); n = n/nn if nn > 1e-9 else np.array([0, 1, 0.0])
        c = self._shade(color, n, z, emissive); c = (*c[:3], c[3]*alpha)
        (self.ground if layer == "ground" else self.objs).append((z if key is None else key, Pc, c, stroke))

    def add_box(self, M, color, decals=None, emissive=False, stroke=True, alpha=1.0, faces=None):
        P = (M @ CORNERS)[:3].T; ctr = P.mean(0); E = self.cam.E
        for name, idx in FACES.items():
            if faces and name not in faces: continue
            pts = P[idx]; fc = pts.mean(0); n = fc - ctr; nn = np.linalg.norm(n)
            if nn < 1e-9: continue
            n /= nn
            if np.dot(n, E - fc) <= 0: continue
            Pc = self.cam.to_cam(pts)
            if (Pc[:, 2] < 0.15).all(): continue
            key = float(Pc[:, 2].mean())
            c = self._shade(color, n, key, emissive); c = (*c[:3], c[3]*alpha)
            self.objs.append((key, Pc, c, stroke))
            if decals:
                k = 0
                for d in decals:
                    if d[0] != name: continue
                    fn = FACE_UV[name]; opts = d[3] if len(d) > 3 else {}
                    loc = np.array([[*fn(u, v), 1.0] for u, v in d[1]]).T
                    wp = (M @ loc)[:3].T; k += 1
                    dc = self._shade(d[2], n, key, opts.get("emissive", emissive))
                    dc = (*dc[:3], rgba(d[2])[3]*opts.get("alpha", 1.0)*alpha)
                    self.objs.append((key - 1e-3*k, self.cam.to_cam(wp), dc, False))

    def add_ground_poly(self, pts, color, alpha=1.0, emissive=False):
        self.add_poly(pts, color, layer="ground", n=np.array([0, 1, 0.0]), alpha=alpha, emissive=emissive, stroke=False)

    def after(self, fn):
        """Run a 2D drawing callback after the 3D pass (glows, tags, bubbles)."""
        self.post.append(fn)

    def _draw(self, ctx, Pc, c, stroke):
        pts = clip_near(list(Pc))
        if len(pts) < 3: return
        P = np.array(pts); xs, ys = self.cam.screen(P)
        ctx.move_to(xs[0], ys[0])
        for x, y in zip(xs[1:], ys[1:]): ctx.line_to(x, y)
        ctx.close_path(); ctx.set_source_rgba(*c)
        if stroke and self.outline:
            ctx.fill_preserve(); ctx.set_source_rgba(c[0]*self.outline, c[1]*self.outline, c[2]*self.outline, c[3])
            ctx.set_line_width(1.6); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()
        else:
            ctx.fill_preserve(); ctx.set_line_width(0.8); ctx.stroke()   # hairline seals gaps between tiles

    def render(self, ctx):
        for z, Pc, c, s in sorted(self.ground, key=lambda p: -p[0]): self._draw(ctx, Pc, c, s)
        for z, Pc, c, s in sorted(self.objs, key=lambda p: -p[0]): self._draw(ctx, Pc, c, s)
        for fn in self.post: fn(ctx)

# ---------------------------------------------------------------- sets
def baseplate(world, c1="#7cbf5a", c2="#72b352", x0=-40, x1=40, z0=-70, z1=24, tile=4.0):
    """A tiled ground plane (checker of two close colours), like a game baseplate."""
    zs = np.arange(z0, z1, tile); xs = np.arange(x0, x1, tile)
    for i, z in enumerate(zs):
        for j, x in enumerate(xs):
            world.add_ground_poly([(x, 0, z), (x + tile, 0, z), (x + tile, 0, z + tile), (x, 0, z + tile)], c1 if (i + j) % 2 == 0 else c2)

def road(world, z, width=6, color="#5b5f6b", line="#e8e0c0", x0=-40, x1=40):
    world.add_ground_poly([(x0, 0.01, z - width/2), (x1, 0.01, z - width/2), (x1, 0.01, z + width/2), (x0, 0.01, z + width/2)], color)
    for x in np.arange(x0, x1, 4):
        world.add_ground_poly([(x, 0.02, z - 0.12), (x + 2, 0.02, z - 0.12), (x + 2, 0.02, z + 0.12), (x, 0.02, z + 0.12)], line)

def blob_shadow(world, x, z, r=1.4, alpha=0.28):
    world.add_ground_poly([(x + math.cos(a)*r, 0.03, z + math.sin(a)*r*0.75) for a in np.linspace(0, 2*math.pi, 16, endpoint=False)], "#000000", alpha=alpha)

def house(world, x, z, w=8, h=7, d=6, wall="#e0a27a", roof="#a8574a", window="#fff1c4", lit=0.5, seed=0, door="#7a4f33", yaw=0.0):
    rnd = random.Random(seed)
    M0 = T(x, 0, z) @ Ry(yaw)
    wins = []
    cols = max(1, int((w - 1.5)/2.2)); rows = max(1, int((h - 2.5)/2.4))
    for r in range(rows):
        for c in range(cols):
            u = (c + 0.5)/cols - 0.5; v = 0.5 - (r + 0.6)/(rows + 0.6)
            on = rnd.random() < lit
            wins.append(("+z", rect(u, v, 0.9/w*1.4, 0.9/h*1.6), window if on else mix(wall, "#000000", 0.35), {"emissive": on}))
    if door: wins.append(("+z", rect(0.0, -0.5 + 1.4/h, 1.3/w, 2.8/h), door))
    world.add_box(M0 @ T(0, h/2, 0) @ S(w, h, d), wall, decals=wins)
    world.add_box(M0 @ T(0, h + 0.35, 0) @ S(w + 0.8, 0.7, d + 0.8), roof)
    world.add_box(M0 @ T(0, h + 1.1, 0) @ S(w*0.7, 0.8, d*0.7), roof)

def tree(world, x, z, s=1.0, leaf="#3f8f4a", trunk="#7a5236"):
    world.add_box(T(x, 1.5*s, z) @ S(0.8*s, 3*s, 0.8*s), trunk)
    world.add_box(T(x, 3.8*s, z) @ S(3.2*s, 2.4*s, 3.2*s), leaf)
    world.add_box(T(x, 5.4*s, z) @ S(2.0*s, 1.4*s, 2.0*s), mix(leaf, "#ffffff", 0.08))

def lamp_post(world, x, z, on=True, h=7.0):
    world.add_box(T(x, h/2, z) @ S(0.35, h, 0.35), "#2a2d3a")
    world.add_box(T(x, h + 0.4, z) @ S(1.0, 0.8, 1.0), "#ffe9a8" if on else "#8a8a8a", emissive=on)
    if on:
        def glow(ctx, p=(x, h + 0.4, z), q=(x, 0.0, z)):
            sx, sy, d = world.cam.project(p)
            if d <= 0: return
            r = world.cam.scale_at(p, 3.2)
            g = cairo.RadialGradient(sx, sy, 2, sx, sy, r); g.add_color_stop_rgba(0, 1, 0.92, 0.6, 0.85); g.add_color_stop_rgba(1, 1, 0.9, 0.6, 0)
            ctx.set_source(g); ctx.arc(sx, sy, r, 0, 2*math.pi); ctx.fill()
        world.after(glow)
        world.add_ground_poly([(x + math.cos(a)*4, 0.025, z + math.sin(a)*4) for a in np.linspace(0, 2*math.pi, 20, endpoint=False)], "#ffd98a", alpha=0.35, emissive=True)

def block(world, x, y, z, sx, sy, sz, color, yaw=0.0, **kw):
    """Any plain box: a table, a podium, a wall, a sign."""
    world.add_box(T(x, y + sy/2, z) @ Ry(yaw) @ S(sx, sy, sz), color, **kw)

# ---------------------------------------------------------------- characters
def face_decals(expr, t, seed=0, talking=False, skin="#f2c9a0"):
    ink = (0.12, 0.11, 0.15, 1.0); D = []
    blink = ((t + seed*1.37) % 3.4) < 0.12
    for s in (-1, 1):
        ex, ey = s*0.21, 0.06
        if expr in ("closed",) or (blink and expr not in ("laugh",)):
            D.append(("+z", rect(ex, ey, 0.15, 0.03), ink))
        elif expr == "laugh":
            D.append(("+z", arc_strip(ex, ey - 0.03, 0.07, 0.15*math.pi, 0.85*math.pi, 0.035), ink))
        else:
            ry = 0.13 if expr == "surprised" else 0.105
            D.append(("+z", ell(ex, ey, 0.07, ry), ink))
            D.append(("+z", ell(ex + 0.025, ey + 0.04, 0.022, 0.03, 8), (1, 1, 1, 1)))
        if expr in ("sad", "cry", "worried"):
            D.append(("+z", rect(ex, ey + 0.19, 0.16, 0.035, -s*0.35), ink))
        elif expr == "angry":
            D.append(("+z", rect(ex, ey + 0.17, 0.16, 0.035, s*0.4), ink))
    mx, my = 0.0, -0.24
    if talking and int(t*9) % 2 == 0 and expr != "laugh":
        D.append(("+z", ell(mx, my, 0.09, 0.06), ink))
    elif expr in ("happy", "smile"):
        D.append(("+z", arc_strip(mx, my + 0.1, 0.13, 1.15*math.pi, 1.85*math.pi, 0.04), ink))
    elif expr == "laugh":
        D.append(("+z", [(mx - 0.15, my + 0.04)] + [(mx + math.cos(a)*0.15, my + 0.04 + math.sin(a)*0.15) for a in np.linspace(math.pi, 2*math.pi, 12)], ink))
        D.append(("+z", ell(mx, my - 0.06, 0.07, 0.03), (0.9, 0.4, 0.45, 1)))
    elif expr in ("sad", "cry"):
        D.append(("+z", arc_strip(mx, my - 0.1, 0.12, 0.2*math.pi, 0.8*math.pi, 0.04), ink))
    elif expr == "surprised":
        D.append(("+z", ell(mx, my - 0.02, 0.06, 0.08), ink))
    elif expr == "worried":
        D.append(("+z", [(mx - 0.13, my), (mx - 0.04, my + 0.03), (mx + 0.04, my - 0.02), (mx + 0.13, my + 0.01), (mx + 0.13, my - 0.03), (mx + 0.04, my - 0.06), (mx - 0.04, my - 0.01), (mx - 0.13, my - 0.04)], ink))
    else:
        D.append(("+z", rect(mx, my, 0.18, 0.035), ink))
    if expr in ("happy", "laugh", "smile"):
        for s in (-1, 1): D.append(("+z", ell(s*0.33, -0.1, 0.08, 0.045), (1, 0.45, 0.45, 0.45)))
    if expr == "cry":
        for s in (-1, 1):
            k = (t*1.3 + (0.5 if s > 0 else 0)) % 1
            D.append(("+z", ell(s*0.21, -0.08 - k*0.32, 0.03, 0.045, 8), (0.45, 0.75, 1, 0.95)))
    return D

def hair_boxes(world, Hm, style, hair):
    if style == "bald": return
    world.add_box(Hm @ T(0, 0.73, -0.02) @ S(1.42, 0.32, 1.3), hair)                  # top
    world.add_box(Hm @ T(0, 0.15, -0.63) @ S(1.42, 1.15, 0.2), hair)                  # back
    world.add_box(Hm @ T(0, 0.52, 0.6) @ S(1.42, 0.26, 0.14), hair)                    # fringe
    if style == "long":
        world.add_box(Hm @ T(0, -0.55, -0.63) @ S(1.45, 1.6, 0.22), hair)
        for s in (-1, 1): world.add_box(Hm @ T(s*0.72, -0.05, -0.12) @ S(0.16, 1.5, 1.0), hair)
    elif style == "bun":
        world.add_box(Hm @ T(0, 1.08, -0.15) @ S(0.62, 0.5, 0.62), hair)
    elif style == "spiky":
        for i, (x, z) in enumerate(((-0.45, 0.2), (0, 0.25), (0.45, 0.2), (-0.25, -0.3), (0.25, -0.3))):
            world.add_box(Hm @ T(x, 0.98, z) @ Rz((i - 2)*0.25) @ Rx(0.3) @ S(0.36, 0.55, 0.36), hair)

def blocky(world, x, z, t=0.0, yaw=0.0, scale=1.0, y=0.0, body="#e0614f", skin="#f2c9a0", hair="#3a2a22",
           hair_style="short", legs="#2e3550", expr="neutral", walk=0.0, arms="down", look=0.0, talking=False,
           seed=0, bob=True, extra=None, shadow=True, alpha=1.0, lie=0.0):
    """A blocky character standing at (x, z). Returns the world point just above its head.

    arms: "down", "up", "wave", "out" (pointing forward), "spread", "face" (hands to face), "hold",
          or a (left, right) pair.  walk: pass t (or t*speed) while walking to swing legs and arms.
    lie:  0..1 tips the character over backwards (fainting, lying in bed).
    """
    if shadow: blob_shadow(world, x, z, 1.4*scale)
    R = T(x, y, z) @ Ry(yaw) @ S(scale) @ Rx(-lie*math.pi/2)
    b = abs(math.sin(walk*5))*0.12 if walk else (math.sin(t*2.5 + seed)*0.04 if bob else 0.0)
    sw = math.sin(walk*5)*0.6 if walk else 0.0
    for s in (-1, 1):
        world.add_box(R @ T(s*0.5, 2.0, 0) @ Rx(s*sw) @ T(0, -1.0, 0) @ S(0.95, 2.0, 1.0), legs, alpha=alpha)
    world.add_box(R @ T(0, 3.0 + b, 0) @ S(2.0, 2.0, 1.0), body, alpha=alpha)
    for s in (-1, 1):
        mode = arms if isinstance(arms, str) else arms[0 if s < 0 else 1]
        rx, rz = (-s*sw*0.8, 0.0)
        if mode == "up": rx, rz = -math.pi*0.92, s*0.25
        elif mode == "wave":
            if s > 0: rx, rz = 0.0, 2.6 + 0.3*math.sin(t*10)
        elif mode == "out": rx = -math.pi/2
        elif mode == "spread": rz = s*1.25
        elif mode == "face": rx, rz = -2.45, -s*0.45
        elif mode == "hold": rx = -1.1
        A = R @ T(s*1.5, 3.85 + b, 0) @ Rz(rz) @ Rx(rx)
        world.add_box(A @ T(0, -0.8, 0) @ S(0.9, 1.8, 0.95), body, alpha=alpha)
        world.add_box(A @ T(0, -1.9, 0) @ S(0.86, 0.45, 0.9), skin, alpha=alpha)
    Hm = R @ T(0, 4.68 + b, 0) @ Ry(look*0.6)
    world.add_box(Hm @ S(1.3, 1.3, 1.2), skin, decals=face_decals(expr, t, seed, talking, skin), alpha=alpha)
    hair_boxes(world, Hm, hair_style, hair)
    if extra: extra(world, R, Hm, b)
    top = R @ np.array([0, 5.7 + b, 0, 1.0])
    return tuple(top[:3])

# ---------------------------------------------------------------- 2D overlays anchored to 3D points
def tag3d(world, p, s, size=56, **kw):
    def f(ctx):
        x, y, d = world.cam.project(p)
        if d > 0: tag(ctx, x, y - size*0.6, s, size, **kw)
    world.after(f)

def speech3d(world, p, s, size=50, pop=1.0):
    def f(ctx):
        x, y, d = world.cam.project(p)
        if d > 0: speech(ctx, x, y - size*1.6, s, size, pop=pop)
    world.after(f)

def scene_bg(ctx, mood="day", t=0.0):
    """Sky for a 3D scene. mood: day, sunset, night."""
    if mood == "night":
        sky(ctx, "#141c48", "#3c4380"); stars(ctx, t, n=60, seed=5); moon(ctx, 860, 240, 55, "#1a2254")
    elif mood == "sunset":
        sky(ctx, "#ff9a6a", "#ffe0a0"); sun(ctx, 760, 560, 90, "#ffcf6a")
    else:
        sky(ctx, "#7ec8f2", "#d9effa"); sun(ctx, 880, 260, 70)

def world_for(mood, cam):
    """A World with lighting and fog that match the mood."""
    if mood == "night":
        return World(cam, ambient=0.42, diffuse=0.35, light_col="#9fb0ff", fog="#3c4380", fog_range=(20, 80), fog_amt=0.8)
    if mood == "sunset":
        return World(cam, ambient=0.55, diffuse=0.55, light_col="#ffc890", fog="#ffd8a8", fog_range=(25, 90))
    return World(cam)


def Scene3D(lines, draw, **kw):
    """A Scene for 3D drawing: no 2D zoom or pan (move the 3D camera instead)."""
    kw.setdefault("gy", 1330); kw.setdefault("zoom", 1.0); kw.setdefault("cam", (1.0, 1.0))
    return Scene(lines, draw, **kw)
