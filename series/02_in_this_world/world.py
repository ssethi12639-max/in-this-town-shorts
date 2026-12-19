"""Series 02 shared sets, skies and effects (floating islands, red kingdom, portals, cage, city)."""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine")); sys.path.insert(0, HERE)
from engine import *
from engine3d import *
from cast import *

# ---------------------------------------------------------------- skies and light
SKIES = {
    "room":   ("#070912", "#141a33"),
    "mystic": ("#25307e", "#c7a2e6"),
    "blood":  ("#1a0406", "#9c1d17"),
    "split":  ("#0b0d24", "#2a1638"),
    "storm":  ("#141a26", "#465166"),
    "sunset": ("#ff7f55", "#ffd78e"),
    "violet": ("#0d0418", "#4e1a7c"),
    "golden": ("#23314f", "#e3a955"),
    "dawn":   ("#5a5bb2", "#ffb27c"),
}
WORLDS = {
    "room":   dict(ambient=0.32, diffuse=0.25, light_col="#7fa6ff", fog="#141a33", fog_range=(30, 90), fog_amt=0.4),
    "mystic": dict(ambient=0.6, diffuse=0.5, light_col="#ffeefa", fog="#c7a2e6", fog_range=(30, 110), fog_amt=0.85),
    "blood":  dict(ambient=0.38, diffuse=0.5, light_col="#ff6a4a", fog="#7a1712", fog_range=(18, 70), fog_amt=0.8),
    "split":  dict(ambient=0.42, diffuse=0.4, light_col="#d9c2ff", fog="#2a1638", fog_range=(25, 80), fog_amt=0.75),
    "storm":  dict(ambient=0.4, diffuse=0.35, light_col="#a9b8d6", fog="#465166", fog_range=(15, 60), fog_amt=0.85),
    "sunset": dict(ambient=0.22, diffuse=0.18, light_col="#ff9a6a", fog="#ffc98a", fog_range=(25, 90), fog_amt=0.8),
    "violet": dict(ambient=0.36, diffuse=0.45, light_col="#c08cff", fog="#3c1462", fog_range=(20, 80), fog_amt=0.75),
    "golden": dict(ambient=0.55, diffuse=0.5, light_col="#ffd27a", fog="#c99a5a", fog_range=(25, 90), fog_amt=0.7),
    "dawn":   dict(ambient=0.58, diffuse=0.5, light_col="#ffd8b0", fog="#f3b38c", fog_range=(30, 120), fog_amt=0.85),
}

def clouds(ctx, t, tint=(1, 1, 1), a=0.55, y0=150, y1=700, n=6, seed=3):
    rnd = random.Random(seed)
    for i in range(n):
        cx = (rnd.uniform(-200, W + 200) + t*rnd.uniform(10, 24)) % (W + 400) - 200; cy = rnd.uniform(y0, y1); s_ = rnd.uniform(0.7, 1.4)
        ctx.set_source_rgba(*tint, a)
        for dx, dy, r in ((0, 0, 60), (55, -20, 70), (115, 0, 55), (55, 15, 60)):
            ctx.arc(cx + dx*s_, cy + dy*s_, r*s_, 0, 2*math.pi); ctx.fill()

def rays(ctx, x, y, color, a=0.25, n=12, t=0.0, length=2400, width=0.09):
    c = rgba(color); ctx.save(); ctx.set_operator(cairo.OPERATOR_ADD)
    for i in range(n):
        ang = i*2*math.pi/n + t*0.08
        g = cairo.RadialGradient(x, y, 0, x, y, length)
        g.add_color_stop_rgba(0, c[0], c[1], c[2], a); g.add_color_stop_rgba(1, c[0], c[1], c[2], 0)
        ctx.move_to(x, y); ctx.arc(x, y, length, ang - width/2, ang + width/2); ctx.close_path(); ctx.set_source(g); ctx.fill()
    ctx.restore()

def bg(ctx, kind, t):
    sky(ctx, *SKIES[kind])
    if kind == "mystic":
        stars(ctx, t, n=50, seed=8, alpha=0.6); clouds(ctx, t, (1, 0.93, 1), 0.45)
    elif kind == "blood":
        glow2d(ctx, W/2, 900, 900, "#ff3b1f", 0.35)
    elif kind == "split":
        glow2d(ctx, 150, 900, 800, "#3a7bff", 0.45); glow2d(ctx, 930, 900, 800, "#ff3030", 0.45)
    elif kind == "storm":
        clouds(ctx, t*3, (0.32, 0.36, 0.45), 0.8, 80, 600, 9, seed=4)
        if (t % 2.7) < 0.08: flash(ctx, 0.35)
    elif kind == "sunset":
        sun(ctx, 640, 860, 150, "#ffe7a0"); clouds(ctx, t, (1, 0.8, 0.65), 0.4, 300, 700, 4)
    elif kind == "violet":
        stars(ctx, t, n=40, seed=9, alpha=0.5)
    elif kind == "golden":
        rays(ctx, W/2, 300, "#ffd98a", 0.18, 14, t)
    elif kind == "dawn":
        sun(ctx, 300, 900, 120, "#fff0b0"); clouds(ctx, t, (1, 0.9, 0.85), 0.5, 200, 650, 5)
    elif kind == "room":
        stars(ctx, t, n=12, seed=2, alpha=0.3)

def world(kind, cam): return World(cam, **WORLDS[kind])

def shake(eye, t, k):
    return (eye[0] + math.sin(t*37)*k, eye[1] + math.sin(t*53 + 1)*k, eye[2])

def rain(ctx, t, n=150, seed=1):
    rnd = random.Random(seed); ctx.set_source_rgba(0.75, 0.82, 1, 0.35); ctx.set_line_width(3)
    for i in range(n):
        x = rnd.uniform(0, W); sp = rnd.uniform(1800, 2600); y = (rnd.uniform(0, H) + t*sp) % (H + 200) - 100
        ctx.move_to(x, y); ctx.line_to(x - 14, y + 64); ctx.stroke()

def embers(ctx, t, color="#ff7a3a", n=40, seed=2):
    rnd = random.Random(seed)
    for i in range(n):
        x = (rnd.uniform(0, W) + math.sin(t + i)*30); sp = rnd.uniform(60, 160); y = H - (rnd.uniform(0, H) + t*sp) % H
        glow2d(ctx, x, y, rnd.uniform(6, 14), color, 0.9)

def title_card(ctx, a, y=330, size=128):
    if a <= 0: return
    ctx.save(); ctx.push_group()
    glow2d(ctx, W/2, y - size*0.35, 520, "#bfe0ff", 0.35)
    text(ctx, "IN THIS WORLD", W/2, y, size, "#ffffff", stroke="#0b0b18", stroke_w=14)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(clamp(a)); ctx.restore()

# ---------------------------------------------------------------- sets
def mini_tree(w, x, y, z, s=1.0, leaf="#3f9f4a"):
    w.add_box(T(x, y + 1.2*s, z) @ S(0.6*s, 2.4*s, 0.6*s), "#7a5236")
    w.add_box(T(x, y + 3.0*s, z) @ S(2.6*s, 2.0*s, 2.6*s), leaf)
    w.add_box(T(x + 0.2*s, y + 4.3*s, z) @ S(1.6*s, 1.2*s, 1.6*s), mix(leaf, "#ffffff", 0.1))

def island(w, x, y, z, s, seed=0, grass="#5fbf4a", dirt="#8a5a3a", stone="#6b6f7a", trees=1, broken=0.0, t=0.0):
    rnd = random.Random(seed)
    w.add_box(T(x, y - 0.4, z) @ S(s, 0.8, s*0.9), grass)
    w.add_box(T(x, y - 1.5, z) @ S(s*0.97, 1.4, s*0.87), dirt)
    for k in range(3):
        f = 0.75 - 0.2*k; dy = -broken*(k + 1)*t*t*2
        w.add_box(T(x + rnd.uniform(-0.1, 0.1)*s, y - 2.8 - 1.3*k + dy, z + rnd.uniform(-0.1, 0.1)*s) @ S(s*f, 1.3, s*0.9*f),
                  mix(stone, "#000000", 0.1*k))
    for i in range(trees):
        mini_tree(w, x + rnd.uniform(-0.3, 0.3)*s, y, z + rnd.uniform(-0.3, 0.3)*s, s=rnd.uniform(0.5, 0.8)*s/8)

def home_ground(w, grass="#5fbf4a", half=24, z0=None, seed=1):
    """The island the characters stand on, as flat ground tiles (the camera never sees its underside)."""
    baseplate(w, grass, mix(grass, "#000000", 0.06), x0=-half, x1=half, z0=-half if z0 is None else z0, z1=half, tile=4.0, seed=seed)

FAR_ISLANDS = [(-22, 6, -30, 8), (18, 10, -40, 10), (-8, 16, -60, 7), (30, 12, -28, 6), (-35, 14, -55, 9), (6, 24, -85, 12), (40, 18, -70, 8)]

def sky_islands(w, t, broken=0.0, grass="#5fbf4a"):
    for i, (x, y, z, s) in enumerate(FAR_ISLANDS):
        drop = broken*max(0, t - i*0.25)**2*1.5
        island(w, x, y + math.sin(t*0.7 + i)*0.4 - drop, z, s, seed=i + 2, trees=1 + i % 2, grass=grass)

def glow_cube(w, p, s, t, color="#eef8ff", a=1.0):
    w.add_box(T(*p) @ Ry(t*0.9) @ Rx(0.62) @ Rz(0.5) @ S(s), color, emissive=True, alpha=a)
    glow3d(w, p, s*3.2, "#cfe8ff", 0.7*a)

def stone_floor(w, c1, c2, crack=None, size=80, seed=3):
    baseplate(w, c1, c2, x0=-size/2, x1=size/2, z0=-90, z1=20, tile=5.0, seed=seed)
    if crack:
        rnd = random.Random(seed)
        for i in range(10):
            x, z = rnd.uniform(-20, 20), rnd.uniform(-40, 8); L = rnd.uniform(3, 7); a = rnd.uniform(0, math.pi)
            dx, dz = math.cos(a)*L, math.sin(a)*L
            w.add_ground_poly([(x, 0.03, z), (x + dx, 0.03, z + dz), (x + dx + 0.25, 0.03, z + dz + 0.25), (x + 0.25, 0.03, z + 0.25)], crack, emissive=True)

def tower(w, x, z, tw, th, col, win="#ff4a2a"):
    dec = [("+z", rect(0, v, 0.16, 0.07), win, {"emissive": True}) for v in (0.3, 0.1, -0.1)]
    w.add_box(T(x, th/2, z) @ S(tw, th, tw), col, decals=dec)
    for i in range(3):
        for j in range(3):
            if (i + j) % 2 == 0: w.add_box(T(x + (i - 1)*tw/3, th + 0.6, z + (j - 1)*tw/3) @ S(tw/3.3, 1.2, tw/3.3), col)

def castle(w, col="#3a1518", win="#ff4a2a"):
    for x, z, tw, th in ((-14, -34, 6, 26), (14, -34, 6, 28), (-24, -26, 5, 18), (24, -26, 5, 20), (0, -44, 9, 34)):
        tower(w, x, z, tw, th, col, win)
    w.add_box(T(0, 7, -36) @ S(28, 14, 3), mix(col, "#000000", 0.15))

def portal(w, x, z, color, t, a=1.0, label=None):
    if a <= 0.01: return
    frame = "#2b2f45"
    for s in (-1, 1): w.add_box(T(x + s*2.7, 4.3, z) @ S(1.0, 8.6, 1.0), frame)
    w.add_box(T(x, 8.9, z) @ S(6.4, 1.0, 1.0), frame); w.add_box(T(x, 0.25, z) @ S(6.4, 0.5, 1.6), frame)
    w.add_box(T(x, 4.4, z) @ S(4.4, 7.8, 0.2), color, emissive=True, alpha=0.85*a)
    glow3d(w, (x, 4.4, z + 0.5), 6.5, color, 0.55*a)
    if label:
        def f(ctx):
            sx, sy, d = w.cam.project((x, 10.6, z))
            if d > 0: text(ctx, label, sx, sy, int(w.cam.scale_at((x, 10.6, z), 1.6)), "#ffffff", stroke="#0b0b18", stroke_w=8)
        w.after(f)

def cage(w, x, z, col="#d23a3a", t=0.0, open_k=0.0, lit=True):
    if not lit: col = "#3a1418"
    for i in range(10):
        a = i*2*math.pi/10; lift = open_k*9
        w.add_box(T(x + math.cos(a)*2.3, 3.5 + lift, z + math.sin(a)*2.3) @ S(0.25, 7, 0.25), col, emissive=lit)
    w.add_box(T(x, 7.1 + open_k*9, z) @ S(5.2, 0.4, 5.2), mix(col, "#000000", 0.4))
    w.add_box(T(x, 0.15, z) @ S(5.2, 0.3, 5.2), mix(col, "#000000", 0.5))
    if open_k < 1 and lit: glow3d(w, (x, 3.5, z), 4.5, col, 0.35*(1 - open_k), depth=True)

def city(w, lit="#ffe6a8"):
    rnd = random.Random(11)
    for i in range(16):
        x = -60 + i*8 + rnd.uniform(-2, 2); z = -95 - rnd.uniform(0, 25); hh = rnd.uniform(14, 46); ww = rnd.uniform(5, 8)
        dec = [("+z", rect(u, v, 0.14, 0.04), lit, {"emissive": True}) for u in (-0.25, 0.0, 0.25) for v in np.arange(-0.4, 0.45, 0.12) if rnd.random() < 0.5]
        w.add_box(T(x, hh/2 - 6, z) @ S(ww, hh, ww), mix("#6a5a9a", "#ffffff", rnd.uniform(0, 0.15)), decals=dec)



# ---------------------------------------------------------------- timing helpers
def line_on(S_, i, t, pre=0.0, post=0.0):
    """True while line i of this scene is being spoken."""
    a, b = S_.lt[i]; return a - pre <= t < b + post
def after_line(S_, i, t, k=0.0):
    """True once line i has started (k = 0) or ended (k = 1)."""
    a, b = S_.lt[i]; return t >= a + (b - a)*k
def line_k(S_, i, t):
    """0..1 progress through line i."""
    a, b = S_.lt[i]; return clamp((t - a)/max(0.01, b - a))

# ---------------------------------------------------------------- extra effects and sets
def bg_blend(ctx, a, b, k, t):
    """Sky a cross-fading into sky b (k = 0..1)."""
    bg(ctx, a, t)
    if k > 0:
        ctx.push_group(); bg(ctx, b, t); ctx.pop_group_to_source(); ctx.paint_with_alpha(clamp(k))

def sky_eyes(ctx, x, y, s, a, color="#d07bff"):
    """Two huge glowing slit eyes opening in the sky."""
    if a <= 0: return
    glow2d(ctx, x, y, s*2.6, color, 0.35*a)
    c = rgba(color)
    for sgn in (-1, 1):
        ctx.save(); ctx.translate(x + sgn*s*0.75, y); ctx.scale(sgn, 1)
        ctx.move_to(-s*0.45, -s*0.02); ctx.line_to(s*0.5, -s*0.32); ctx.line_to(s*0.45, s*0.08); ctx.line_to(-s*0.4, s*0.18); ctx.close_path()
        ctx.set_source_rgba(c[0], c[1], c[2], a); ctx.fill_preserve()
        ctx.set_source_rgba(1, 0.92, 1, a*0.8); ctx.set_line_width(4); ctx.stroke()
        ctx.restore()

def room_set(w, t, white=0.0):
    """Alex's dark bedroom: desk, glowing monitor (a made-up game: a white diamond logo and a green Play button) and chair."""
    room(w, w=18, d=12, wall="#1b2036", floor="#2a2433", night=True)
    table(w, 0, -3.8, w=8, d=3.2, h=2.8, color="#2c2c36")
    scr = mix("#1f47b8", "#eaf4ff", white)
    dec = [("+z", [(0, 0.36), (0.07, 0.2), (0, 0.04), (-0.07, 0.2)], "#ffffff", {"emissive": True}),
           ("+z", rect(0, -0.22, 0.24, 0.14), "#38cf5a", {"emissive": True}),
           ("+z", [(-0.022, -0.265), (-0.022, -0.175), (0.03, -0.22)], "#ffffff", {"emissive": True})]
    dec += [("+z", ell(u, v, 0.008, 0.012, 6), "#bcd6ff", {"emissive": True}) for u, v in ((-0.4, 0.35), (-0.3, 0.05), (0.35, 0.3), (0.42, -0.1), (-0.38, -0.3), (0.25, 0.4))]
    w.add_box(T(0, 5.0, -4.6) @ S(6.0, 3.4, 0.3), scr, decals=dec if white < 0.6 else None, emissive=True)
    w.add_box(T(0, 5.0, -4.8) @ S(6.4, 3.8, 0.2), "#121218")
    w.add_box(T(0, 3.2, -4.7) @ S(0.5, 0.8, 0.4), "#121218")
    w.add_box(T(-0.4, 2.85, -2.9) @ S(3.4, 0.15, 1.0), "#1a1a22")
    w.add_box(T(2.3, 2.85, -2.8) @ S(0.5, 0.15, 0.8), "#1a1a22")
    glow3d(w, (0, 5.0, -4.3), 7 + 10*white, mix("#3f7bff", "#ffffff", white), 0.5 + 0.4*white, depth=True)

def desk_chair(w):
    w.add_box(T(0, 1.4, 0.4) @ S(3.0, 0.5, 2.6), "#5a1e26")
    w.add_box(T(0, 2.5, 1.5) @ S(3.2, 2.2, 0.5), "#6a222c")

def lava(w, glow_at=(0, -6, 0), y=-6):
    w.add_ground_poly([(-60, y, -60), (60, y, -60), (60, y, 30), (-60, y, 30)], "#ff5a1f", emissive=True)
    glow3d(w, glow_at, 14, "#ff7a2a", 0.35, depth=True)

def red_world(w):
    stone_floor(w, "#3a2224", "#33201f", crack="#ff5a1f")
    castle(w)

def split_paths(w, t, portal_a=1.0, cage_lit=True, open_k=0.0):
    """The fork: a blue path to the EXIT portal on the left, a red path to the cage on the right."""
    stone_floor(w, "#24263a", "#2a2440", seed=5)
    for side, c in ((-1, "#3a7bff"), (1, "#ff3a3a")):
        if side > 0 and not cage_lit: continue
        for z in np.arange(-14, 4, 2.4):
            x = side*(1.5 + (-z)*0.42)
            w.add_ground_poly([(x - 1.1, 0.04, z), (x + 1.1, 0.04, z), (x + 1.1, 0.04, z + 1.6), (x - 1.1, 0.04, z + 1.6)], c, alpha=0.55, emissive=True)
    portal(w, -6.5, -14, "#4a90ff", t, a=portal_a, label="EXIT" if portal_a > 0.5 else None)
    cage(w, 7.5, -12, t=t, open_k=open_k, lit=cage_lit)
CHORDS = [[57, 60, 64], [53, 57, 60], [50, 53, 57], [52, 56, 59]]   # A minor, F, D minor, E: mysterious
