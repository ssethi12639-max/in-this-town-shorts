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

    def add_mesh(self, M, verts, faces, color, decal_face=None, decals=None, emissive=False, stroke=True, alpha=1.0, colors=None):
        """Any convex shape: verts are local points, faces are index lists.
        decals (uv shapes like add_box's '+z' decals) go on face number decal_face, which must face +z."""
        V = np.c_[np.asarray(verts, float), np.ones(len(verts))].T
        P = (M @ V)[:3].T; ctr = P.mean(0); E = self.cam.E
        for fi, idx in enumerate(faces):
            pts = P[idx]; fc = pts.mean(0)
            n = np.cross(pts[1] - pts[0], pts[2] - pts[0]); nn = np.linalg.norm(n)
            if nn < 1e-9: continue
            n /= nn
            if np.dot(n, fc - ctr) < 0: n = -n
            if np.dot(n, E - fc) <= 0: continue
            Pc = self.cam.to_cam(pts)
            if (Pc[:, 2] < 0.15).all(): continue
            key = float(Pc[:, 2].mean())
            fcol = colors[fi] if colors and colors.get(fi) else color
            c = self._shade(fcol, n, key, emissive); c = (*c[:3], c[3]*alpha)
            self.objs.append((key, Pc, c, stroke))
            if decals and fi == decal_face:
                for k, d in enumerate(decals, 1):
                    opts = d[3] if len(d) > 3 else {}
                    loc = np.array([[*FACE_UV["+z"](u, v), 1.0] for u, v in d[1]]).T
                    wp = (M @ loc)[:3].T
                    dc = self._shade(d[2], n, key, opts.get("emissive", emissive))
                    dc = (*dc[:3], rgba(d[2])[3]*opts.get("alpha", 1.0)*alpha)
                    self.objs.append((key - 1e-3*k, self.cam.to_cam(wp), dc, False))

    def add_ground_poly(self, pts, color, alpha=1.0, emissive=False):
        self.add_poly(pts, color, layer="ground", n=np.array([0, 1, 0.0]), alpha=alpha, emissive=emissive, stroke=False)

    def add_custom(self, p, fn):
        """Draw a 2D callback in depth order at world point p (e.g. a sign's text), so nearer things cover it."""
        pc = self.cam.to_cam(np.array([p], float))[0]
        if pc[2] > 0.15: self.objs.append((float(pc[2]), fn, None, None))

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
        for z, Pc, c, s in sorted(self.objs, key=lambda p: -p[0]):
            if callable(Pc): Pc(ctx)
            else: self._draw(ctx, Pc, c, s)
        for fn in self.post: fn(ctx)

# ---------------------------------------------------------------- sets
# ---- shared meshes
_C = 0.17
_OCT = [(-0.5 + _C, 0.5), (0.5 - _C, 0.5), (0.5, 0.5 - _C), (0.5, -0.5 + _C), (0.5 - _C, -0.5), (-0.5 + _C, -0.5), (-0.5, -0.5 + _C), (-0.5, 0.5 - _C)]
HEAD_V = [(x, -0.5, z) for x, z in _OCT] + [(x, 0.34, z) for x, z in _OCT] + [(x*0.82, 0.5, z*0.82) for x, z in _OCT]
HEAD_F = ([[i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i] for i in range(8)] +
          [[8 + i, 8 + (i + 1) % 8, 16 + (i + 1) % 8, 16 + i] for i in range(8)] +
          [list(range(16, 24)), list(range(0, 8))])
ROOF_V = [(-0.5, -0.5, -0.5), (0.5, -0.5, -0.5), (0.5, -0.5, 0.5), (-0.5, -0.5, 0.5), (-0.5, 0.5, 0), (0.5, 0.5, 0)]
ROOF_F = [[0, 1, 2, 3], [0, 1, 5, 4], [3, 2, 5, 4], [0, 3, 4], [1, 2, 5]]

def roof_prism(world, M, color):
    world.add_mesh(M, ROOF_V, ROOF_F, color, colors={3: mix(color, "#000000", 0.15), 4: mix(color, "#000000", 0.15)})

# ---- ground, streets, nature
def baseplate(world, c1="#7cbf5a", c2="#72b352", x0=-40, x1=40, z0=-70, z1=24, tile=4.0, seed=1):
    """Tiled grass/ground with gentle per-tile colour variation."""
    rnd = random.Random(seed)
    zs = np.arange(z0, z1, tile); xs = np.arange(x0, x1, tile)
    for i, z in enumerate(zs):
        for j, x in enumerate(xs):
            base = c1 if (i + j) % 2 == 0 else c2
            c = mix(base, "#ffffff" if rnd.random() < 0.5 else "#000000", rnd.random()*0.05)
            world.add_ground_poly([(x, 0, z), (x + tile, 0, z), (x + tile, 0, z + tile), (x, 0, z + tile)], c)

def road(world, z, width=6, color="#5b5f6b", line="#e8e0c0", x0=-40, x1=40, sidewalks=True, walk_col="#c9c4ba"):
    world.add_ground_poly([(x0, 0.01, z - width/2), (x1, 0.01, z - width/2), (x1, 0.01, z + width/2), (x0, 0.01, z + width/2)], color)
    for x in np.arange(x0, x1, 4):
        world.add_ground_poly([(x, 0.02, z - 0.12), (x + 2, 0.02, z - 0.12), (x + 2, 0.02, z + 0.12), (x, 0.02, z + 0.12)], line)
    if sidewalks:
        for s in (-1, 1):
            zc = z + s*(width/2 + 1.1)
            for x in np.arange(x0, x1, 4):   # slabs, so the camera sees joints
                world.add_box(T(x + 2, 0.12, zc) @ S(3.92, 0.24, 2.2), walk_col, stroke=True)

def blob_shadow(world, x, z, r=1.4, alpha=0.28):
    world.add_ground_poly([(x + math.cos(a)*r, 0.03, z + math.sin(a)*r*0.75) for a in np.linspace(0, 2*math.pi, 16, endpoint=False)], "#000000", alpha=alpha)

def tree(world, x, z, s=1.0, leaf="#3f8f4a", trunk="#7a5236"):
    world.add_box(T(x, 1.5*s, z) @ S(0.8*s, 3*s, 0.8*s), trunk)
    world.add_box(T(x, 3.8*s, z) @ S(3.4*s, 2.4*s, 3.4*s), leaf)
    world.add_box(T(x + 0.3*s, 5.3*s, z - 0.2*s) @ S(2.2*s, 1.5*s, 2.2*s), mix(leaf, "#ffffff", 0.08))
    world.add_box(T(x - 1.2*s, 3.4*s, z + 0.8*s) @ S(1.4*s, 1.2*s, 1.4*s), mix(leaf, "#000000", 0.08))

def bush(world, x, z, s=1.0, leaf="#4c9a4f"):
    world.add_box(T(x, 0.6*s, z) @ S(2.2*s, 1.2*s, 1.6*s), leaf)
    world.add_box(T(x + 0.6*s, 1.2*s, z) @ S(1.2*s, 0.9*s, 1.2*s), mix(leaf, "#ffffff", 0.07))

def fence(world, x0, x1, z, color="#f4efe4", h=1.4):
    for x in np.arange(x0, x1 + 0.01, 1.2):
        world.add_box(T(x, h/2, z) @ S(0.25, h, 0.25), color)
    world.add_box(T((x0 + x1)/2, h*0.75, z) @ S(x1 - x0, 0.22, 0.12), color)
    world.add_box(T((x0 + x1)/2, h*0.35, z) @ S(x1 - x0, 0.22, 0.12), color)

def mailbox(world, x, z, color="#c94a4a"):
    world.add_box(T(x, 0.6, z) @ S(0.25, 1.2, 0.25), "#5a4636")
    world.add_box(T(x, 1.45, z) @ S(0.7, 0.55, 1.0), color)

def lamp_post(world, x, z, on=True, h=7.0):
    world.add_box(T(x, 0.25, z) @ S(0.7, 0.5, 0.7), "#2a2d3a")
    world.add_box(T(x, h/2, z) @ S(0.32, h, 0.32), "#2a2d3a")
    world.add_box(T(x, h + 0.4, z) @ S(1.0, 0.8, 1.0), "#ffe9a8" if on else "#8a8a8a", emissive=on)
    world.add_box(T(x, h + 0.95, z) @ S(1.3, 0.3, 1.3), "#2a2d3a")
    if on:
        def glow(ctx, p=(x, h + 0.4, z)):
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

# ---- buildings
def house(world, x, z, w=8, h=6, d=6, wall="#e0a27a", roof="#a8574a", window="#fff1c4", lit=0.5, seed=0,
          door="#7a4f33", yaw=0.0, frame="#ffffff", chimney=True, storeys=None):
    """A house with a pitched roof, framed windows, a door with a step, and a chimney."""
    rnd = random.Random(seed)
    M0 = T(x, 0, z) @ Ry(yaw)
    dec = []
    cols = max(1, int((w - 1.5)/2.6)); rows = storeys or max(1, int((h - 1.5)/2.8))
    for r in range(rows):
        for c in range(cols):
            u = (c + 0.5)/cols - 0.5; v = 0.5 - (r + 0.55)/(rows + 0.35)
            if r == rows - 1 and abs(u) < 0.6/cols and door: continue     # door goes here
            on = rnd.random() < lit
            dec.append(("+z", rect(u, v, 1.55/w, 1.75/h), frame))
            dec.append(("+z", rect(u, v, 1.25/w, 1.45/h), window if on else mix(wall, "#000000", 0.45), {"emissive": on}))
            dec.append(("+z", rect(u, v, 1.25/w, 0.1/h), frame)); dec.append(("+z", rect(u, v, 0.1/w, 1.45/h), frame))
    if door:
        dec.append(("+z", rect(0.0, -0.5 + 1.5/h, 1.75/w, 3.1/h), frame))
        dec.append(("+z", rect(0.0, -0.5 + 1.45/h, 1.45/w, 2.9/h), door))
        dec.append(("+z", ell(0.45/w, -0.5 + 1.35/h, 0.1/w, 0.1/h, 8), "#e8c25a"))
    world.add_box(M0 @ T(0, h/2, 0) @ S(w, h, d), wall, decals=dec)
    roof_prism(world, M0 @ T(0, h + 1.3, 0) @ S(w + 1.0, 2.6, d + 1.2), roof)
    if door: world.add_box(M0 @ T(0, 0.15, d/2 + 0.6) @ S(2.4, 0.3, 1.2), "#b9b2a6")
    if chimney: world.add_box(M0 @ T(w*0.28, h + 2.2, -d*0.15) @ S(0.9, 2.0, 0.9), mix(wall, "#5a3a30", 0.5))

def shop(world, x, z, w=10, h=7, d=6, wall="#9fc0dd", awning="#e05a5a", sign="SHOP", lit=0.6, seed=0):
    """A flat-roofed shop with a big window, an awning and a sign."""
    dec = [("+z", rect(-0.18, -0.12, 0.5, 0.42), "#ffffff"), ("+z", rect(-0.18, -0.12, 0.46, 0.38), "#cfe8ff" if lit < 0.5 else "#fff1c4", {"emissive": lit >= 0.5}),
           ("+z", rect(0.3, -0.25, 0.2, 0.5), "#ffffff"), ("+z", rect(0.3, -0.25, 0.16, 0.46), "#6b4a35")]
    world.add_box(T(x, h/2, z) @ S(w, h, d), wall, decals=dec)
    world.add_box(T(x, h + 0.2, z) @ S(w + 0.4, 0.4, d + 0.4), mix(wall, "#000000", 0.2))
    world.add_mesh(T(x, h*0.62, z + d/2 + 0.8) @ Rx(0.35) @ S(w*0.9, 0.2, 1.8), [(a, b, c) for a in (-0.5, 0.5) for b in (-0.5, 0.5) for c in (-0.5, 0.5)],
                   [[0, 1, 3, 2], [4, 5, 7, 6], [0, 1, 5, 4], [2, 3, 7, 6], [0, 2, 6, 4], [1, 3, 7, 5]], awning)
    def label(ctx):
        sx, sy, dd = world.cam.project((x, h*0.86, z + d/2 + 0.05))
        if dd > 0:
            size = world.cam.scale_at((x, h, z), 0.9)
            if size > 10: text(ctx, sign, sx, sy + size*0.35, size, "#ffffff", stroke="#2a2a2a", stroke_w=max(2, size*0.12))
    world.add_custom((x, h*0.86, z + d/2 - 0.2), label)

# ---- interiors
def room(world, w=18, d=14, h=16, wall="#f1ddbf", floor="#b9835a", window=True, night=False, wall_side=None):
    """A room open toward the camera (+z): floor planks, back wall with a window, two side walls."""
    for i, x in enumerate(np.arange(-w/2, w/2, 1.5)):
        c = mix(floor, "#000000" if i % 2 else "#ffffff", 0.05)
        world.add_ground_poly([(x, 0, -d/2), (x + 1.5, 0, -d/2), (x + 1.5, 0, d/2 + 8), (x, 0, d/2 + 8)], c)
    dec = []
    if window:
        dec += [("+z", rect(0.18, 0.12, 0.3, 0.42), "#ffffff"), ("+z", rect(0.18, 0.12, 0.26, 0.38), "#1b2448" if night else "#9fd4f5", {"emissive": True}),
                ("+z", rect(0.18, 0.12, 0.26, 0.02), "#ffffff"), ("+z", rect(0.18, 0.12, 0.015, 0.38), "#ffffff")]
    world.add_box(T(0, h/2, -d/2 - 0.25) @ S(w, h, 0.5), wall, decals=dec)
    ws = wall_side or mix(wall, "#000000", 0.06)
    for s in (-1, 1): world.add_box(T(s*(w/2 + 0.25), h/2, 0) @ S(0.5, h, d), ws)
    world.add_box(T(0, 0.3, -d/2 + 0.1) @ S(w, 0.6, 0.2), mix(wall, "#000000", 0.25))      # skirting

def bed(world, x, z, color="#6b8fd4", yaw=0.0, w=4.2, l=7.0):
    M = T(x, 0, z) @ Ry(yaw)
    world.add_box(M @ T(0, 0.6, 0) @ S(w, 1.2, l), "#8a5a3a")
    world.add_box(M @ T(0, 1.45, 0.6) @ S(w - 0.2, 0.5, l - 1.4), color)
    world.add_box(M @ T(0, 1.5, -l/2 + 0.9) @ S(w - 0.6, 0.6, 1.3), "#ffffff")
    world.add_box(M @ T(0, 1.9, -l/2 + 0.2) @ S(w, 2.6, 0.4), "#7a4a2e")

def table(world, x, z, w=4, d=2.6, h=2.6, color="#8a5a3a"):
    world.add_box(T(x, h - 0.15, z) @ S(w, 0.3, d), color)
    for sx in (-1, 1):
        for sz in (-1, 1): world.add_box(T(x + sx*(w/2 - 0.3), (h - 0.3)/2, z + sz*(d/2 - 0.3)) @ S(0.3, h - 0.3, 0.3), mix(color, "#000000", 0.15))

def sofa(world, x, z, color="#c45b5b", w=6, yaw=0.0):
    M = T(x, 0, z) @ Ry(yaw)
    world.add_box(M @ T(0, 0.8, 0) @ S(w, 1.6, 2.4), color)
    world.add_box(M @ T(0, 2.0, -0.9) @ S(w, 1.6, 0.6), mix(color, "#000000", 0.1))
    for s in (-1, 1): world.add_box(M @ T(s*(w/2 - 0.35), 1.7, 0) @ S(0.7, 1.0, 2.4), mix(color, "#000000", 0.15))

# ---------------------------------------------------------------- characters
def face_decals(expr, t, seed=0, talking=False, skin="#f2c9a0", look=0.0, glasses=False):
    """Big expressive cartoon eyes (white, pupil, shine), brows and mouth on the head's front."""
    ink = (0.12, 0.11, 0.15, 1.0); D = []
    blink = ((t + seed*1.37) % 3.4) < 0.12
    if expr == "simple":   # a plain, friendly face: two dark ovals and a smile
        for s in (-1, 1): D.append(("+z", ell(s*0.17, 0.06, 0.05, 0.085) if not blink else rect(s*0.17, 0.05, 0.1, 0.03), ink))
        D.append(("+z", arc_strip(0, -0.06, 0.16, 1.15*math.pi, 1.85*math.pi, 0.04), ink))
        return D
    if expr.startswith("glow"):   # menacing glowing slit eyes; "glow:#hex" picks the colour
        c = expr.split(":")[1] if ":" in expr else "#c45cff"
        for s in (-1, 1):
            D.append(("+z", [(s*0.06, 0.02), (s*0.34, 0.12), (s*0.32, 0.0), (s*0.08, -0.06)], c, {"emissive": True}))
        return D
    px = look*0.03
    for s in (-1, 1):
        ex, ey = s*0.19, 0.05
        if expr == "closed" or (blink and expr != "laugh"):
            D.append(("+z", rect(ex, ey - 0.01, 0.17, 0.035), ink))
        elif expr == "laugh":
            D.append(("+z", arc_strip(ex, ey - 0.04, 0.075, 0.15*math.pi, 0.85*math.pi, 0.04), ink))
        else:
            big = 1.18 if expr == "surprised" else 1.0
            D.append(("+z", ell(ex, ey, 0.085*big, 0.115*big), (1, 1, 1, 1)))
            D.append(("+z", ell(ex + px, ey - 0.01, 0.055*big, 0.08*big), ink))
            D.append(("+z", ell(ex + px + 0.022, ey + 0.03, 0.02, 0.026, 8), (1, 1, 1, 1)))
        bw = 0.17; by = ey + 0.17
        if expr in ("sad", "cry", "worried"): D.append(("+z", rect(ex, by, bw, 0.04, -s*0.35), ink))
        elif expr == "angry": D.append(("+z", rect(ex, by - 0.02, bw, 0.045, s*0.45), ink))
        elif expr == "surprised": D.append(("+z", rect(ex, by + 0.04, bw, 0.035, s*0.1), ink))
        else: D.append(("+z", rect(ex, by, bw, 0.035, s*0.06), ink))
    if glasses:
        for s in (-1, 1):
            D.append(("+z", arc_strip(s*0.19, 0.05, 0.12, 0, 2*math.pi, 0.025, 16), (0.1, 0.1, 0.12, 1)))
        D.append(("+z", rect(0, 0.07, 0.1, 0.025), (0.1, 0.1, 0.12, 1)))
    mx, my = 0.0, -0.25
    mouth_open = talking and int(t*9) % 2 == 0 and expr != "laugh"
    if mouth_open:
        D.append(("+z", ell(mx, my, 0.1, 0.07), ink)); D.append(("+z", ell(mx, my - 0.03, 0.06, 0.025), (0.85, 0.4, 0.45, 1)))
    elif expr in ("happy", "smile"):
        D.append(("+z", arc_strip(mx, my + 0.11, 0.14, 1.15*math.pi, 1.85*math.pi, 0.045), ink))
    elif expr == "laugh":
        D.append(("+z", [(mx - 0.16, my + 0.05)] + [(mx + math.cos(a)*0.16, my + 0.05 + math.sin(a)*0.16) for a in np.linspace(math.pi, 2*math.pi, 12)], ink))
        D.append(("+z", ell(mx, my - 0.06, 0.08, 0.035), (0.9, 0.4, 0.45, 1)))
    elif expr in ("sad", "cry"):
        D.append(("+z", arc_strip(mx, my - 0.11, 0.13, 0.2*math.pi, 0.8*math.pi, 0.045), ink))
    elif expr == "surprised":
        D.append(("+z", ell(mx, my - 0.02, 0.065, 0.09), ink))
    elif expr == "worried":
        D.append(("+z", [(mx - 0.14, my), (mx - 0.05, my + 0.035), (mx + 0.04, my - 0.02), (mx + 0.14, my + 0.01), (mx + 0.14, my - 0.035), (mx + 0.04, my - 0.065), (mx - 0.05, my - 0.01), (mx - 0.14, my - 0.045)], ink))
    elif expr == "angry":
        D.append(("+z", arc_strip(mx, my - 0.12, 0.13, 0.25*math.pi, 0.75*math.pi, 0.045), ink))
    else:
        D.append(("+z", rect(mx, my, 0.2, 0.04), ink))
    if expr in ("happy", "laugh", "smile"):
        for s in (-1, 1): D.append(("+z", ell(s*0.31, -0.12, 0.075, 0.042), (1, 0.45, 0.45, 0.45)))
    if expr == "cry":
        for s in (-1, 1):
            k = (t*1.3 + (0.5 if s > 0 else 0)) % 1
            D.append(("+z", ell(s*0.19, -0.1 - k*0.3, 0.032, 0.05, 8), (0.45, 0.75, 1, 0.95)))
    return D

def hair_boxes(world, Hm, style, hair):
    """Hair pieces sized for the rounded head (head is 1.45 wide x 1.35 tall x 1.3 deep)."""
    if style == "bald": return
    world.add_box(Hm @ T(0, 0.76, -0.03) @ S(1.5, 0.3, 1.36), hair)                  # top
    world.add_box(Hm @ T(0, 0.18, -0.68) @ S(1.5, 1.2, 0.2), hair)                   # back
    world.add_box(Hm @ T(-0.18, 0.55, 0.64) @ S(1.15, 0.28, 0.14), hair)             # fringe, swept
    world.add_box(Hm @ T(0.5, 0.5, 0.64) @ Rz(-0.5) @ S(0.5, 0.22, 0.14), hair)
    for s in (-1, 1): world.add_box(Hm @ T(s*0.74, 0.32, -0.15) @ S(0.12, 0.55, 0.9), hair)   # sideburns
    if style == "long":
        world.add_box(Hm @ T(0, -0.6, -0.7) @ S(1.55, 1.7, 0.24), hair)
        for s in (-1, 1): world.add_box(Hm @ T(s*0.77, -0.15, -0.1) @ S(0.16, 1.55, 1.05), hair)
    elif style == "bun":
        world.add_box(Hm @ T(0, 1.12, -0.2) @ S(0.66, 0.52, 0.66), hair)
    elif style == "spiky":
        for i, (x, z) in enumerate(((-0.5, 0.25), (0, 0.32), (0.5, 0.25), (-0.3, -0.3), (0.3, -0.3))):
            world.add_box(Hm @ T(x, 1.0, z) @ Rz((i - 2)*0.25) @ Rx(0.3) @ S(0.38, 0.55, 0.38), hair)
    elif style == "ponytail":
        world.add_box(Hm @ T(0, 0.35, -0.95) @ Rx(0.4) @ S(0.45, 1.3, 0.45), hair)

def blocky(world, x, z, t=0.0, yaw=0.0, scale=1.0, y=0.0, body="#e0614f", skin="#f2c9a0", hair="#3a2a22",
           hair_style="short", legs="#2e3550", shoes="#2b2b33", expr="neutral", walk=0.0, arms="down", look=0.0,
           talking=False, seed=0, bob=True, extra=None, shadow=True, alpha=1.0, lie=0.0,
           sleeves="short", hat=None, hat_col="#c94a4a", glasses=False, backpack=None, collar=True, emissive=False):
    """A blocky character standing at (x, z). Returns the world point just above its head.

    arms: "down", "up", "wave", "out" (pointing forward), "spread", "face" (hands to face), "hold",
          or a (left, right) pair.  walk: pass t (or t*speed) while walking to swing legs and arms.
    lie:  0..1 tips the character over backwards (fainting, lying in bed).
    sleeves: "short" (t-shirt, skin forearms) or "long".  hat: None, "cap" or "beanie".
    backpack: a colour, or None.  glasses: True/False.  emissive: True for a glowing, unshaded figure.
    expr also takes "simple" (plain dot-eyes and smile) and "glow" / "glow:#hex" (glowing slit eyes, no mouth).
    """
    if shadow: blob_shadow(world, x, z, 1.4*scale)
    R = T(x, y, z) @ Ry(yaw) @ S(scale) @ Rx(-lie*math.pi/2)
    b = abs(math.sin(walk*5))*0.12 if walk else (math.sin(t*2.5 + seed)*0.04 if bob else 0.0)
    sw = math.sin(walk*5)*0.6 if walk else 0.0
    for s in (-1, 1):
        Lg = R @ T(s*0.5, 2.0, 0) @ Rx(s*sw)
        world.add_box(Lg @ T(0, -0.9, 0) @ S(0.95, 1.8, 1.0), legs, alpha=alpha, emissive=emissive)
        world.add_box(Lg @ T(0, -1.85, 0.08) @ S(1.0, 0.32, 1.2), shoes, alpha=alpha, emissive=emissive)
    dec = []
    if collar: dec.append(("+z", [(-0.16, 0.5), (0.16, 0.5), (0.0, 0.3)], skin))
    world.add_box(R @ T(0, 3.0 + b, 0) @ S(2.0, 2.0, 1.0), body, decals=dec, alpha=alpha, emissive=emissive)
    world.add_box(R @ T(0, 2.06 + b, 0) @ S(2.03, 0.18, 1.03), mix(legs, "#000000", 0.35), alpha=alpha, emissive=emissive)   # belt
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
        if sleeves == "short":
            world.add_box(A @ T(0, -0.42, 0) @ S(0.92, 0.95, 0.97), body, alpha=alpha, emissive=emissive)
            world.add_box(A @ T(0, -1.3, 0) @ S(0.84, 0.85, 0.88), skin, alpha=alpha, emissive=emissive)
        else:
            world.add_box(A @ T(0, -0.85, 0) @ S(0.9, 1.8, 0.95), body, alpha=alpha, emissive=emissive)
        world.add_box(A @ T(0, -1.92, 0) @ S(0.86, 0.42, 0.9), skin, alpha=alpha, emissive=emissive)
    world.add_box(R @ T(0, 4.1 + b, 0) @ S(0.7, 0.3, 0.6), skin, alpha=alpha, emissive=emissive)      # neck
    Hm = R @ T(0, 4.85 + b, 0) @ Ry(look*0.6)
    world.add_mesh(Hm @ S(1.45, 1.35, 1.3), HEAD_V, HEAD_F, skin, decal_face=0,
                   decals=face_decals(expr, t, seed, talking, skin, look, glasses), alpha=alpha, emissive=emissive)
    if hat == "cap":
        world.add_box(Hm @ T(0, 0.78, -0.02) @ S(1.55, 0.42, 1.4), hat_col); world.add_box(Hm @ T(0, 0.62, 0.95) @ S(1.4, 0.12, 0.7), hat_col)
        if hair_style == "long": hair_boxes(world, Hm, "long", hair)
    elif hat == "beanie":
        world.add_box(Hm @ T(0, 0.8, -0.02) @ S(1.55, 0.55, 1.4), hat_col); world.add_box(Hm @ T(0, 1.15, 0) @ S(0.35, 0.3, 0.35), mix(hat_col, "#ffffff", 0.3))
    else:
        hair_boxes(world, Hm, hair_style, hair)
    if backpack:
        world.add_box(R @ T(0, 3.1 + b, -0.75) @ S(1.6, 1.7, 0.55), backpack, alpha=alpha, emissive=emissive)
    if extra: extra(world, R, Hm, b)
    top = R @ np.array([0, 6.0 + b, 0, 1.0])
    return tuple(top[:3])

# ---------------------------------------------------------------- 2D overlays anchored to 3D points
def glow2d(ctx, x, y, r, color="#ffffff", a=0.8):
    """A soft additive light blob on screen."""
    c = rgba(color); g = cairo.RadialGradient(x, y, 0, x, y, max(1, r))
    g.add_color_stop_rgba(0, c[0], c[1], c[2], a); g.add_color_stop_rgba(0.35, c[0], c[1], c[2], a*0.45); g.add_color_stop_rgba(1, c[0], c[1], c[2], 0)
    ctx.save(); ctx.set_operator(cairo.OPERATOR_ADD); ctx.set_source(g); ctx.arc(x, y, r, 0, 2*math.pi); ctx.fill(); ctx.restore()

def glow3d(world, p, r, color="#ffffff", a=0.8, depth=False):
    """A light glow of world radius r at point p. depth=True sorts it among the 3D objects (nearer things cover it);
    otherwise it is drawn over everything."""
    def f(ctx):
        x, y, d = world.cam.project(p)
        if d > 0: glow2d(ctx, x, y, world.cam.scale_at(p, r), color, a)
    world.add_custom(p, f) if depth else world.after(f)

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
    if mood == "indoor":
        sky(ctx, "#e9d3b4", "#d9bf9c"); return
    if mood == "indoor_night":
        sky(ctx, "#3a3550", "#2c2840"); return
    if mood == "night":
        sky(ctx, "#141c48", "#3c4380"); stars(ctx, t, n=60, seed=5); moon(ctx, 860, 240, 55, "#1a2254")
    elif mood == "sunset":
        sky(ctx, "#ff9a6a", "#ffe0a0"); sun(ctx, 760, 560, 90, "#ffcf6a")
    else:
        sky(ctx, "#6fc0f0", "#d9effa"); sun(ctx, 880, 260, 70)
    if mood != "night":
        rnd = random.Random(3)
        for i in range(5):
            cx = (rnd.uniform(-200, W + 200) + t*rnd.uniform(8, 20)) % (W + 400) - 200; cy = rnd.uniform(120, 620); s_ = rnd.uniform(0.7, 1.3)
            ctx.set_source_rgba(1, 1, 1, 0.85)
            for dx, dy, r in ((0, 0, 60), (55, -20, 70), (115, 0, 55), (55, 15, 60)):
                ctx.arc(cx + dx*s_, cy + dy*s_, r*s_, 0, 2*math.pi); ctx.fill()

def world_for(mood, cam):
    """A World with lighting and fog that match the mood (day, sunset, night, indoor, indoor_night)."""
    if mood == "indoor":
        return World(cam, ambient=0.62, diffuse=0.42, light_col="#fff3dd", fog="#e9d3b4", fog_range=(40, 120), fog_amt=0.3)
    if mood == "indoor_night":
        return World(cam, ambient=0.45, diffuse=0.35, light_col="#ffd9a0", fog="#2c2840", fog_range=(40, 120), fog_amt=0.3)
    if mood == "night":
        return World(cam, ambient=0.42, diffuse=0.35, light_col="#9fb0ff", fog="#3c4380", fog_range=(20, 80), fog_amt=0.8)
    if mood == "sunset":
        return World(cam, ambient=0.55, diffuse=0.55, light_col="#ffc890", fog="#ffd8a8", fog_range=(25, 90))
    return World(cam)


def Scene3D(lines, draw, **kw):
    """A Scene for 3D drawing: no 2D zoom or pan (move the 3D camera instead)."""
    kw.setdefault("gy", 1330); kw.setdefault("zoom", 1.0); kw.setdefault("cam", (1.0, 1.0))
    return Scene(lines, draw, **kw)
