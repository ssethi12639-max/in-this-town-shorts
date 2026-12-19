"""Series 02, Part 3: "The choice". Alex frees Noah instead of going home, the world breaks, and the Ruler claims it."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from world import *

CX, CZ = 7.5, -12          # the cage

def p3_fork(ctx, t, S_):
    bg(ctx, "split", t)
    cam = lerp_cam(((0, 9.5, 21), (0, 3.5, -10)), ((0.4, 8.8, 18.5), (0.4, 3.5, -10)), t/S_.dur)
    w = world("split", cam); split_paths(w, t)
    blocky(w, CX, CZ, t, yaw=-0.3, expr="worried", arms=("out", "out"), seed=5, **NOAH)
    yaw = math.pi + 0.65 if not after_line(S_, 2, t) else (math.pi + 0.65 if line_k(S_, 2, t) < 0.45 else math.pi - 0.7)
    blocky(w, 0, 3, t, yaw=yaw, expr="worried", **ALEX)
    w.render(ctx)

def p3_noah(ctx, t, S_):
    bg(ctx, "split", t + 3)
    cam = lerp_cam(((5.6, 6.0, 1.5), (7.5, 4.6, -12)), ((6.0, 5.8, -0.5), (7.5, 4.7, -12)), t/S_.dur, fov=56)
    w = world("split", cam); split_paths(w, t)
    blocky(w, CX, CZ, t, yaw=-0.15, expr="cry" if line_on(S_, 1, t, post=0.4) else "worried", talking=line_on(S_, 0, t) or line_on(S_, 1, t),
           arms=("out", "out"), seed=5, **NOAH)
    blocky(w, 3.6, -5.2, t, yaw=2.62, expr="worried", **ALEX)
    w.render(ctx)

def p3_torn(ctx, t, S_):
    bg(ctx, "split", t + 6)
    cam = lerp_cam(((0, 7.5, 13), (0, 3.5, -12)), ((0.3, 7.0, 11.5), (0.3, 3.6, -12)), t/S_.dur, fov=60)
    w = world("split", cam)
    flick = 0.55 + 0.45*abs(math.sin(t*9)) if not after_line(S_, 2, t) else 1.0
    split_paths(w, t, portal_a=flick)
    blocky(w, CX, CZ, t, yaw=-0.3, expr="worried", arms=("out", "out"), seed=5, **NOAH)
    if not after_line(S_, 2, t):
        turn = clamp((t - (S_.lt[1][0] + S_.lt[1][1])/2)/0.6)
        yaw, walk, pos = math.pi + 0.65 - 1.35*turn, 0, (0, 3)
    else:
        wk = line_k(S_, 2, t); yaw = math.pi - 0.7
        pos = (lerp(0, 2.4, wk), lerp(3, -0.4, wk)); walk = t
    blocky(w, pos[0], pos[1], t, yaw=yaw, walk=walk, expr="worried", **ALEX)
    w.render(ctx)

def p3_free(ctx, t, S_):
    bg(ctx, "split", t + 9)
    cam = lerp_cam(((4.8, 6.0, 2.5), (6.6, 4.6, -12)), ((5.2, 6.2, 1.0), (6.6, 4.8, -12)), t/S_.dur, fov=56)
    w = world("split", cam)
    ok = clamp((t - 0.6)/1.4)
    split_paths(w, t, open_k=ok)
    if ok > 0: glow3d(w, (CX, 4, CZ), 5 + 4*ok, "#ffd27a", 0.5*(1 - abs(ok - 0.5)*1.6))
    blocky(w, CX, CZ, t, yaw=-0.2, expr="happy" if ok > 0.7 else "surprised", talking=line_on(S_, 0, t),
           arms=("up", "up") if ok > 0.9 and not line_on(S_, 0, t) else "down", seed=5, **NOAH)
    blocky(w, 3.8, -8.6, t, yaw=2.2, arms=("out", "out") if ok < 0.6 else "down", expr="smile", talking=line_on(S_, 1, t), **ALEX)
    w.render(ctx)

def p3_break(ctx, t, S_):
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
    fade = 1 - line_k(S_, 2, t) if after_line(S_, 2, t) else 1.0
    guide(w, 4.8, -6, t, a=fade, yaw=-0.4, expr="simple")
    blocky(w, -1.2, 1, t, yaw=0.15 if not after_line(S_, 2, t) else 0.6, expr="worried", look=0.5 if after_line(S_, 2, t) else 0, **ALEX)
    blocky(w, 2.0, 0.2, t, yaw=-0.3, expr="worried", look=-0.5, seed=5, **NOAH)
    w.render(ctx)

def p3_done(ctx, t, S_):
    bg(ctx, "storm", t + 5)
    cam = lerp_cam((shake((-0.8, 5.4, 9), t, 0.05), (-1.2, 4.9, 1)), (shake((-1.0, 5.2, 7.5), t, 0.05), (-1.2, 4.9, 1)), t/S_.dur, fov=50)
    w = world("storm", cam); home_ground(w, "#4a7a48"); sky_islands(w, t + 5, broken=1.0, grass="#4a7a48")
    blocky(w, -1.2, 1, t, yaw=0.05, expr="cry" if after_line(S_, 1, t) else "worried", talking=line_on(S_, 1, t), look=-0.5 if line_on(S_, 0, t) else 0, **ALEX)
    w.render(ctx)

def p3_ruler(ctx, t, S_):
    bg(ctx, "violet", t)
    rays(ctx, W/2, 520, "#b04aff", 0.22*clamp(t/0.8), 16, t*3)
    cam = lerp_cam((shake((2.0, 3.2, 19), t, 0.06*(t < 1.2)), (0, 9.5, -12)), ((0.8, 3.0, 16), (0, 10, -12)), t/S_.dur, fov=60)
    w = world("violet", cam)
    stone_floor(w, "#24183a", "#2a1c44", crack="#b04aff", seed=8)
    castle(w, col="#241238", win="#c45cff")
    glow3d(w, (0, 12, -13.5), 13, "#9a3cff", 0.45*clamp(t/0.8), depth=True)
    rise = ease((t - S_.lt[1][0] + 0.4)/1.0)
    blocky(w, 0, -12, t, scale=2.8, y=-15*(1 - rise), talking=line_on(S_, 1, t) or line_on(S_, 2, t),
           arms=("spread", "spread") if after_line(S_, 2, t) else "down", **VILLAIN)
    blocky(w, -3.2, 2.5, t, yaw=math.pi + 0.25, expr="surprised", **ALEX)
    blocky(w, 3.4, 2.8, t, yaw=math.pi - 0.25, expr="surprised", seed=5, **NOAH)
    w.render(ctx)

scenes = [
    Scene3D(["In this world, every choice matters.", "And now I had to make one.",
             "One path led home. The other... to a boy in a cage."], p3_fork, mood="suspense"),
    Scene3D([("My name's Noah. I've been stuck here for days.", NOAH_V), ("Every player before you... just walked away.", NOAH_V)],
            p3_noah, mood="emotional"),
    Scene3D(["Behind me, the door began to flicker.", "If I helped him... the door home might close forever.", "Maybe getting out isn't the most important thing."],
            p3_torn, mood="emotional"),
    Scene3D([("You... came back for me?", NOAH_V), "Come on. We're getting out of here... together."], p3_free, mood="emotional", lead=1.0, pad=0.6,
            sfx=[(0.6, sfx_shimmer(2.0), 0.45)]),
    Scene3D(["But the moment the cage opened...", "the whole world started to break.", "Even the Guide was fading away."],
            p3_break, mood="suspense", fx=lambda c, t, S_: rain(c, t), sfx=[(0.0, sfx_boom(), 0.5), (0.0, sfx_rumble(6.0), 0.4)]),
    Scene3D([("Choose wrong... and it breaks.", *GUIDE_V), "What have I done?"], p3_done, mood="suspense", fade_in=None, pad=0.6, fx=lambda c, t, S_: rain(c, t + 5)),
    Scene3D(["Then the storm stopped. And everything went purple.", ("You broke the rules.", *VILLAIN_V), ("Now this world is mine.", *VILLAIN_V)],
            p3_ruler, mood="suspense", pad=1.1, sfx=[(2.4, sfx_boom(), 0.7), (2.4, sfx_rumble(4.0), 0.35)]),
]

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "..", "videos", "s02_in_this_world_p3.mp4")
    print(build(scenes, out, VOICE, speed=1.08, chords=CHORDS, bpm=106))
