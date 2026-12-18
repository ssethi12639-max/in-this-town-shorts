"""IN THIS WORLD: a standalone blocky-3D Short (about 55 s) in ten scenes.

A boy clicks Play on a strange game and wakes up in a floating world where every choice matters.
Original characters and sets; no real game, brand or logo is shown or named.
Render: python3 specials/in_this_world/short.py [out.mp4]
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "engine"))
from engine import *
from engine3d import *

NARR = "am_puck"                 # Alex, the narrator
GUIDE_V = ("bm_fable", "echo")
VILLAIN_V = ("am_onyx", "deep+echo")
NOAH_V = "am_liam"

# ---------------------------------------------------------------- cast
def hoodie(world, R, Hm, b):
    world.add_box(R @ T(0, 4.05 + b, -0.62) @ S(1.7, 0.75, 0.55), "#17171e")                    # hood
    for s in (-1, 1): world.add_box(R @ T(s*0.3, 3.45 + b, 0.53) @ S(0.09, 0.75, 0.05), "#e8e8e8")  # strings
    world.add_box(R @ T(0, 2.55 + b, 0.53) @ S(1.3, 0.55, 0.05), "#1a1a22")                     # pocket

def jacket(world, R, Hm, b):
    world.add_box(R @ T(0, 3.0 + b, 0.51) @ S(0.55, 1.95, 0.04), "#f1ede2")                     # shirt under the jacket

def armour(world, R, Hm, b):
    for s in (-1, 1):
        world.add_box(Hm @ T(s*0.55, 0.95, 0) @ Rz(-s*0.45) @ S(0.24, 0.95, 0.24), "#2b2833")   # horns
        world.add_box(R @ T(s*1.55, 4.15 + b, 0) @ S(1.35, 0.5, 1.35), "#26232e")               # shoulder plates
    world.add_box(R @ T(0, 3.35 + b, 0.53) @ S(0.55, 0.55, 0.05), "#c45cff", emissive=True)     # chest gem
    for s in (-1, 1):
        e = Hm @ S(1.45, 1.35, 1.3) @ np.array([s*0.2, 0.06, 0.52, 1.0])
        glow3d(world, tuple(e[:3]), 0.55*R[1, 1], "#c45cff", 0.9)

ALEX = dict(body="#24242d", skin="#f2c9a0", hair="#121014", hair_style="spiky", legs="#2c2c35", shoes="#f2f2f2",
            sleeves="long", collar=False, extra=hoodie)
NOAH = dict(body="#c39a68", skin="#e8b98f", hair="#7a4b2a", hair_style="short", legs="#4a6fa5", shoes="#3a3a3a",
            sleeves="long", collar=False, extra=jacket)
GUIDE = dict(body="#9fd6ff", skin="#c6ebff", hair_style="bald", legs="#8ccaf8", shoes="#8ccaf8", sleeves="long",
             collar=False, emissive=True, expr="simple")
VILLAIN = dict(body="#1d1b24", skin="#24212c", hair_style="bald", legs="#17161d", shoes="#0e0e12", sleeves="long",
               collar=False, expr="glow:#d07bff", extra=armour, shadow=False)

def guide(w, x, z, t, a=1.0, **kw):
    y = 0.35 + math.sin(t*2)*0.2
    glow3d(w, (x, 3.6 + y, z - 1.2), 5.5, "#7cc8ff", 0.55*a, depth=True)
    top = blocky(w, x, z, t, y=y, alpha=0.92*a, **{**GUIDE, **kw})
    glow3d(w, (x, 3.4 + y, z), 4.0, "#bfe6ff", 0.22*a)
    return top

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

FAR_ISLANDS = [(-22, 6, -30, 8), (18, 10, -40, 10), (-8, 16, -60, 7), (30, 2, -25, 6), (-35, 14, -55, 9), (6, 24, -85, 12), (40, 18, -70, 8)]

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

def cage(w, x, z, col="#d23a3a", t=0.0, open_k=0.0):
    for i in range(10):
        a = i*2*math.pi/10; lift = open_k*9
        w.add_box(T(x + math.cos(a)*2.3, 3.5 + lift, z + math.sin(a)*2.3) @ S(0.25, 7, 0.25), col, emissive=True)
    w.add_box(T(x, 7.1 + open_k*9, z) @ S(5.2, 0.4, 5.2), mix(col, "#000000", 0.4))
    w.add_box(T(x, 0.15, z) @ S(5.2, 0.3, 5.2), mix(col, "#000000", 0.5))
    if open_k < 1: glow3d(w, (x, 3.5, z), 4.5, col, 0.35*(1 - open_k), depth=True)

def city(w, lit="#ffe6a8"):
    rnd = random.Random(11)
    for i in range(16):
        x = -60 + i*8 + rnd.uniform(-2, 2); z = -95 - rnd.uniform(0, 25); hh = rnd.uniform(14, 46); ww = rnd.uniform(5, 8)
        dec = [("+z", rect(u, v, 0.14, 0.04), lit, {"emissive": True}) for u in (-0.25, 0.0, 0.25) for v in np.arange(-0.4, 0.45, 0.12) if rnd.random() < 0.5]
        w.add_box(T(x, hh/2 - 6, z) @ S(ww, hh, ww), mix("#6a5a9a", "#ffffff", rnd.uniform(0, 0.15)), decals=dec)

# ---------------------------------------------------------------- 1. the login
def s1(ctx, t, S_):
    bg(ctx, "room", t)
    k = t/S_.dur
    cam = lerp_cam(((2.6, 8.2, 10.5), (0, 4.2, -3.6)), ((1.2, 7.0, 7.2), (0, 4.4, -3.8)), k, fov=54)
    w = world("room", cam)
    room(w, w=18, d=12, wall="#1b2036", floor="#2a2433", night=True)
    table(w, 0, -3.8, w=8, d=3.2, h=2.8, color="#2c2c36")
    white = clamp((t - (S_.dur - 1.6))/1.3)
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
    blocky(w, 0, -0.3, t, yaw=math.pi, y=-0.8, arms="hold", expr="neutral", shadow=False, **ALEX)
    w.add_box(T(0, 1.4, 0.4) @ S(3.0, 0.5, 2.6), "#5a1e26")          # chair seat
    w.add_box(T(0, 2.5, 1.5) @ S(3.2, 2.2, 0.5), "#6a222c")          # chair back
    w.render(ctx)

def s1_fx(ctx, t, S_):
    flash(ctx, 1 - t/0.9, (0, 0, 0))
    g = clamp((t - (S_.dur - 1.3))/1.0)
    glitch(ctx, g, seed=int(t*15))
    flash(ctx, (t - (S_.dur - 0.35))/0.35)

# ---------------------------------------------------------------- 2. the strange world
def s2(ctx, t, S_):
    bg(ctx, "mystic", t)
    k = t/S_.dur
    cam = lerp_cam(((4, 7.5, 18), (0, 6, -20)), ((-2, 6.5, 13), (0, 7, -20)), k)
    w = world("mystic", cam)
    home_ground(w)
    mini_tree(w, -9, 0, -6, 1.0); mini_tree(w, 10, 0, -9, 1.2)
    sky_islands(w, t)
    glow_cube(w, (lerp(14, 8, k), 19, lerp(-48, -34, k)), 2.2, t, a=clamp((t - 2.0)/1.0))
    look = math.sin(t*1.1)*0.8
    blocky(w, 0, 3, t, yaw=math.pi + look*0.5, expr="worried", look=look, **ALEX)
    w.render(ctx)

def s2_fx(ctx, t, S_):
    title_card(ctx, min((t - 0.3)/0.4, (3.0 - t)/0.5))

# ---------------------------------------------------------------- 3. the guide
def s3(ctx, t, S_):
    bg(ctx, "mystic", t + 6)
    k = t/S_.dur
    cam = lerp_cam(((0, 5.8, 16), (0.2, 4.6, 0)), ((0.4, 5.4, 13.5), (0.3, 4.7, 0)), k)
    w = world("mystic", cam)
    home_ground(w); mini_tree(w, -10, 0, -8, 1.0); mini_tree(w, 11, 0, -10, 1.2)
    sky_islands(w, t + 6)
    talking = any(a <= t < b for _, a, b in S_.wt)
    gx = lerp(7, 2.2, ease(t/1.0))
    guide(w, gx, 0.5, t, yaw=-0.6, talking=talking, arms=("down", "out") if t > 1.4 else "down")
    blocky(w, -2.1, 1, t, yaw=0.65, expr="surprised" if t < 1.6 else "worried", look=0.3, **ALEX)
    w.render(ctx)

# ---------------------------------------------------------------- 4. the challenge
def s4a(ctx, t, S_):
    bg(ctx, "blood", t)
    k = t/S_.dur
    cam = lerp_cam((shake((2, 1.4, 13), t, 0.06*(t < 1.2)), (0, 9, -12)), ((-1, 1.2, 10), (0, 10, -12)), k, fov=60)
    w = world("blood", cam)
    stone_floor(w, "#3a2224", "#33201f", crack="#ff5a1f")
    castle(w)
    rise = ease(t/0.9)
    talking = any(a <= t < b for _, a, b in S_.wt)
    blocky(w, 0, -12, t, scale=2.6, y=-14*(1 - rise), talking=talking, arms=("down", "out") if t > 1.5 else "down", **VILLAIN)
    blocky(w, 4.6, 7.0, t, yaw=math.pi + 0.4, expr="surprised", **ALEX)
    w.render(ctx)

def s4a_fx(ctx, t, S_): embers(ctx, t)

def s4b(ctx, t, S_):
    bg(ctx, "blood", t + 3)
    k = clamp(t/(S_.dur - 0.6))
    ax = lerp(-12, 11, k)
    cam = Camera((ax*0.8 + 2, 6.5, 15), (ax*0.8, 2.5, 0), fov=58)
    w = world("blood", cam)
    w.add_ground_poly([(-40, -6, -30), (40, -6, -30), (40, -6, 20), (-40, -6, 20)], "#ff5a1f", emissive=True)
    glow3d(w, (ax, -6, 0), 14, "#ff7a2a", 0.35, depth=True)
    for x in np.arange(-12, 12.1, 3.0):
        passed = (x - (-12))/23; tp = passed*(S_.dur - 0.6)
        drop = max(0.0, t - tp - 0.25)**2*14 if x < 10 else 0
        w.add_box(T(x, -1.0 - drop, 0) @ S(2.4, 2.0, 3.2), "#4a2a2a")
    w.add_box(T(16, -3, 0) @ S(10, 6, 6), "#4a2a2a")
    w.add_box(T(-17, -3, 0) @ S(10, 6, 6), "#4a2a2a")
    hop = abs(math.sin(k*math.pi*7.7))*1.2 if k < 1 else 0
    blocky(w, ax, 0, t, yaw=math.pi/2, y=hop, walk=t*1.7 if k < 1 else 0, expr="worried", shadow=False,
           arms=("down", "down") if k < 1 else ("down", "down"), **ALEX)
    w.render(ctx)

def s4b_fx(ctx, t, S_): embers(ctx, t + 3)

# ---------------------------------------------------------------- 5. the decision
def s5(ctx, t, S_):
    bg(ctx, "split", t)
    k = t/S_.dur
    cam = lerp_cam(((0, 9.5, 21), (0, 3.5, -10)), ((0.6, 8.5, 17.5), (0.6, 3.5, -10)), k)
    w = world("split", cam)
    stone_floor(w, "#24263a", "#2a2440", seed=5)
    for side, c in ((-1, "#3a7bff"), (1, "#ff3a3a")):
        for z in np.arange(-14, 4, 2.4):
            x = side*(1.5 + (-z)*0.42)
            w.add_ground_poly([(x - 1.1, 0.04, z), (x + 1.1, 0.04, z), (x + 1.1, 0.04, z + 1.6), (x - 1.1, 0.04, z + 1.6)], c, alpha=0.55, emissive=True)
    portal(w, -6.5, -14, "#4a90ff", t, label="EXIT")
    cage(w, 7.5, -12)
    noah_talk = bool(S_.wt) and t < S_.wt[4][2] + 0.1
    blocky(w, 7.5, -12, t, yaw=-0.3, expr="cry" if t < 2.5 else "worried", arms=("out", "out"), talking=noah_talk, seed=5, **NOAH)
    if t < 1.6: yaw = math.pi + 0.65                     # looks to the exit
    elif t < 3.2: yaw = lerp(math.pi + 0.65, math.pi - 0.7, ease((t - 1.6)/0.8))
    else: yaw = math.pi - 0.7
    walk_k = clamp((t - (S_.dur - 1.4))/1.4)
    blocky(w, lerp(0, 2.2, walk_k), lerp(3, 0.2, walk_k), t, yaw=yaw, walk=t if walk_k > 0 else 0, expr="worried", **ALEX)
    w.render(ctx)

# ---------------------------------------------------------------- 6. the consequences
def s6(ctx, t, S_):
    bg(ctx, "storm", t)
    k = t/S_.dur
    cam = lerp_cam((shake((1, 6, 15), t, 0.08), (0.3, 4.4, 0)), (shake((0.3, 5.4, 12), t, 0.1), (0.3, 4.6, 0)), k)
    w = world("storm", cam)
    home_ground(w, "#4a7a48")
    sky_islands(w, t, broken=1.0, grass="#4a7a48")
    for i in range(9):   # chunks breaking off and falling
        rnd = random.Random(i); x = rnd.uniform(-20, 20); z = rnd.uniform(-30, -6); t0 = rnd.uniform(0, 3)
        y = 14 - max(0, t - t0)**2*6
        w.add_box(T(x, y, z) @ Ry(t + i) @ Rx(t*0.7 + i) @ S(rnd.uniform(1.2, 2.6)), rnd.choice(("#4a7a48", "#6a4a32", "#5a5e6a")))
    guide(w, 4.8, -6, t, a=clamp(1 - t/2.5), yaw=-0.4, expr="simple")
    second = len(S_.wt) and t >= S_.wt[-4][1] - 0.2
    blocky(w, -1.2, 1, t, yaw=0.15, expr="cry" if second else "worried", arms=("face", "face") if second else "down", **ALEX)
    blocky(w, 2.0, 0.2, t, yaw=-0.3, expr="worried", look=-0.5, seed=5, **NOAH)
    w.render(ctx)

def s6_fx(ctx, t, S_): rain(ctx, t)

# ---------------------------------------------------------------- 7. the realisation
def s7(ctx, t, S_):
    bg(ctx, "sunset", t)
    k = t/S_.dur
    cam = lerp_cam(((-2, 4.2, 14), (0, 5.5, -20)), ((0.5, 4.1, 12), (0, 6.0, -20)), k)
    w = world("sunset", cam)
    island(w, 0, 0, 0, 16, seed=7, trees=0, grass="#3c4a36", dirt="#3a2a22", stone="#2e2a30")
    for i, (x, y, z, s) in enumerate(FAR_ISLANDS[:5]):
        island(w, x*1.4, y - 4, z - 30, s, seed=i + 2, trees=1, grass="#4a5a40")
    blocky(w, -1.3, 2, t, yaw=math.pi + 0.1, expr="neutral", **ALEX)
    blocky(w, 1.6, 2.4, t, yaw=math.pi - 0.15, expr="neutral", seed=5, **NOAH)
    w.render(ctx)

# ---------------------------------------------------------------- 8. the final test
def s8(ctx, t, S_):
    bg(ctx, "violet", t)
    sx = W/2; rays(ctx, sx, 520, "#b04aff", 0.22, 16, t*3)
    k = t/S_.dur
    cam = lerp_cam((shake((3, 2.0, 16), t, 0.05*(t < 1)), (0, 10, -12)), ((0.3, 2.2, 12.5), (0, 9.5, -12)), k, fov=60)
    w = world("violet", cam)
    stone_floor(w, "#24183a", "#2a1c44", crack="#b04aff", seed=8)
    castle(w, col="#241238", win="#c45cff")
    talking = any(a <= t < b for _, a, b in S_.wt[:5])
    glow3d(w, (0, 12, -13.5), 13, "#9a3cff", 0.45, depth=True)
    blocky(w, 0, -12, t, scale=2.8, talking=talking, arms=("spread", "spread") if t > 1.2 else "down", **VILLAIN)
    alex_talk = any(a <= t < b for _, a, b in S_.wt[5:])
    blocky(w, -1.5, 4, t, yaw=math.pi + 0.25, expr="angry", talking=alex_talk, arms=("down", "out") if alex_talk else "down", **ALEX)
    w.render(ctx)

# ---------------------------------------------------------------- 9. the sacrifice
def s9(ctx, t, S_):
    bg(ctx, "golden", t)
    k = t/S_.dur
    cam = lerp_cam(((5, 6, 15), (0, 4.5, -2)), ((2.5, 5.5, 10.5), (0, 4.8, -2)), k)
    w = world("golden", cam)
    home_ground(w, "#7aa05a")
    fade = clamp((t - 2.0)/2.5)
    portal(w, -7, -10, "#4a90ff", t, a=1 - fade, label="EXIT" if fade < 0.5 else None)
    w.add_box(T(3, 1.2, -4) @ S(2.4, 2.4, 2.4), "#d8c9a6")                       # pedestal
    power = clamp((t - 3.5)/3.0)
    glow_cube(w, (3, 4.4 + math.sin(t*2)*0.2, -4), 1.4, t, color=mix("#ffe08a", "#ffffff", power))
    glow3d(w, (3, 4.4, -4), 4 + 14*power, "#ffd36a", 0.4 + 0.4*power)
    reach = t > 3.0
    blocky(w, 0.6, -1.2, t, yaw=2.2 if reach else 3.6, expr="sad" if not reach else "closed" if power > 0.4 else "neutral",
           arms=("out", "out") if reach else "down", **ALEX)
    w.render(ctx)

def s9_fx(ctx, t, S_):
    flash(ctx, (t - (S_.dur - 0.5))/0.5*0.9, (1, 0.95, 0.8))

# ---------------------------------------------------------------- 10. a new beginning
def s10(ctx, t, S_):
    bg(ctx, "dawn", t)
    k = t/S_.dur
    cam = lerp_cam(((6, 5.4, 16), (0, 4.6, 0)), ((3, 7.2, 21), (0, 5.6, -4)), k)
    w = world("dawn", cam)
    city(w)
    home_ground(w, "#66c44e")
    mini_tree(w, -8, 0, -5, 1.0); mini_tree(w, 9, 0, -7, 1.1)
    sky_islands(w, t)
    blocky(w, 0, 1.5, t, yaw=0.25, expr="smile", **ALEX)
    blocky(w, -2.7, 1.0, t, yaw=0.4, expr="happy", arms=("down", "wave") if t > 2.5 else "down", seed=5, **NOAH)
    guide(w, 2.9, 0.2, t, a=clamp((t - 0.8)/1.0), yaw=-0.3)
    w.render(ctx)

def s10_fx(ctx, t, S_):
    title_card(ctx, (t - (S_.dur - 2.4))/0.6, y=360, size=140)

# ---------------------------------------------------------------- scenes, sound and music
scenes = [
    Scene3D("I thought it was just another game.", s1, mood="suspense", lead=1.0, pad=1.4, fx=s1_fx,
            sfx=[(0.15, sfx_chime(), 0.5), (2.9, sfx_click(), 0.6), (3.1, sfx_glitch(1.1), 0.35), (3.7, sfx_whoosh(1.0), 0.5)]),
    Scene3D(["Where... am I?", "No players. No sound. Just a light in the sky."], s2, mood="suspense", fade_in="white",
            fx=s2_fx, lead=0.4, sfx=[(0.0, sfx_whoosh(0.9, up=False), 0.4), (2.0, sfx_shimmer(1.6), 0.35)]),
    Scene3D([("In this world, your choices matter.", *GUIDE_V), ("Remember that.", *GUIDE_V)], s3, mood="suspense",
            sfx=[(0.0, sfx_shimmer(2.0), 0.4)]),
    Scene3D([("You wanted to explore this world? Now prove you're worthy.", *VILLAIN_V)], s4a, mood="suspense", fx=s4a_fx,
            sfx=[(0.0, sfx_boom(), 0.7), (0.0, sfx_rumble(2.5), 0.35)]),
    Scene3D("So I ran... and barely made it through.", s4b, mood="upbeat", fade_in=None, fx=s4b_fx, pad=1.4,
            sfx=[(0.6, sfx_rumble(2.4), 0.3)]),
    Scene3D([("Help! Please, don't leave me!", NOAH_V), "Maybe getting out isn't the most important thing."], s5, mood="suspense"),
    Scene3D(["I freed Noah... and the whole world started to fall apart.", "What have I done?"], s6, mood="suspense", fx=s6_fx,
            sfx=[(0.0, sfx_rumble(5.0), 0.4), (2.2, sfx_boom(), 0.4)]),
    Scene3D(["This world isn't about escaping.", "It's about making a difference."], s7, mood="emotional"),
    Scene3D([("This world belongs to me.", *VILLAIN_V), "You don't get to decide what this world becomes."], s8, mood="upbeat",
            sfx=[(0.0, sfx_boom(), 0.6)]),
    Scene3D(["To heal it, I had to give up my way home.", "If this is my world now... I'll protect it."], s9, mood="emotional",
            fx=s9_fx, pad=0.5, sfx=[(3.3, sfx_shimmer(2.5), 0.45), (5.5, sfx_whoosh(1.2), 0.4)]),
    Scene3D("In this world... I finally found my purpose.", s10, mood="emotional", fade_in="white", fx=s10_fx, pad=2.6,
            sfx=[(0.0, sfx_shimmer(2.0), 0.3)]),
]

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "..", "videos", "special_in_this_world.mp4")
    print(build(scenes, out, NARR, speed=1.08, chords=[[57, 60, 64], [53, 57, 60], [50, 53, 57], [52, 56, 59]], bpm=106))
