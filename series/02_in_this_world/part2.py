"""Series 02, Part 2: "Prove you're worthy". The Ruler, the lava bridge, the EXIT portal, and a voice from the dark."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from world import *

def p2_found(ctx, t, S_):
    bg(ctx, "blood", t)
    k = t/S_.dur
    cam = lerp_cam(((1.5, 3.4, 22), (0, 7, -30)), ((0.8, 3.0, 18), (0, 7.5, -30)), k, fov=58)
    w = world("blood", cam); red_world(w)
    gate = clamp((t - S_.lt[1][0])/0.6)
    w.add_box(T(0, 5, -34.4) @ S(7, 10, 0.2), "#0a0505")                          # the dark gate
    if gate > 0:
        for s in (-1, 1): glow3d(w, (s*1.1, 7.6, -34), 1.4, "#d07bff", 0.95*gate, depth=True)
    blocky(w, 2.8, lerp(9, 6, clamp(t/S_.lt[1][0])), t, yaw=math.pi - 0.1, walk=t if not after_line(S_, 1, t) else 0, expr="worried", **ALEX)
    w.render(ctx)

def p2_villain(ctx, t, S_):
    bg(ctx, "blood", t + 3)
    cam = lerp_cam((shake((2, 1.4, 13), t, 0.06*(t < 1.2)), (0, 9, -12)), ((-1, 1.2, 10), (0, 10, -12)), t/S_.dur, fov=60)
    w = world("blood", cam); red_world(w)
    rise = ease(t/0.9)
    blocky(w, 0, -12, t, scale=2.6, y=-14*(1 - rise), talking=line_on(S_, 0, t), arms=("down", "out") if t > 1.5 else "down", **VILLAIN)
    blocky(w, 4.6, 7.0, t, yaw=math.pi + 0.4, expr="surprised", **ALEX)
    w.render(ctx)

BRIDGE = [4 - 4.2*i for i in range(8)]

def p2_bridge(ctx, t, S_):
    bg(ctx, "blood", t + 6)
    k = t/S_.dur
    cam = lerp_cam(((4, 10, 23), (0, 0, -14)), ((2.5, 9, 20), (0, -0.5, -14)), k)
    w = world("blood", cam)
    lava(w, glow_at=(0, -6, -6))
    castle(w)
    w.add_box(T(0, -3, 11) @ S(9, 6, 8), "#4a2a2a")
    for i, z in enumerate(BRIDGE):
        w.add_box(T(math.sin(i*1.7)*0.6, -1.0 + math.sin(t*1.5 + i)*0.15, z) @ S(2.6, 2.0, 2.6), "#4a2a2a")
    look = -0.7 if line_on(S_, 2, t) else 0.0
    blocky(w, -1.0, 9, t, yaw=math.pi + 0.3, look=look, expr="worried", **ALEX)
    w.render(ctx)

def p2_run(ctx, t, S_):
    bg(ctx, "blood", t + 9)
    run_end = S_.dur - 0.5
    k = clamp(t/run_end); ax = lerp(-12, 11, k)
    cam = Camera((ax*0.8 + 2, 6.5, 15), (ax*0.8, 2.5, 0), fov=58)
    w = world("blood", cam); lava(w, glow_at=(ax, -6, 0))
    for x in np.arange(-12, 12.1, 3.0):
        tp = (x + 12)/23*run_end
        drop = max(0.0, t - tp - 0.25)**2*14 if x < 10 else 0
        w.add_box(T(x, -1.0 - drop, 0) @ S(2.4, 2.0, 3.2), "#4a2a2a")
    w.add_box(T(16, -3, 0) @ S(10, 6, 6), "#4a2a2a"); w.add_box(T(-17, -3, 0) @ S(10, 6, 6), "#4a2a2a")
    hop = abs(math.sin(k*math.pi*7.7))*1.2 if k < 1 else 0
    blocky(w, ax, 0, t, yaw=math.pi/2, y=hop, walk=t*1.7 if k < 1 else 0, expr="worried", shadow=False, **ALEX)
    w.render(ctx)

def p2_land(ctx, t, S_):
    bg(ctx, "blood", t + 13)
    cam = lerp_cam(((3, 5.5, 12), (12, 3.6, 0)), ((5, 5.0, 10), (12, 3.8, 0)), t/S_.dur)
    w = world("blood", cam); lava(w, glow_at=(8, -6, 0))
    for i, x in enumerate((9.0, 6.0, 3.0)):
        drop = max(0.0, t - i*0.3)**2*14
        w.add_box(T(x, -1.0 - drop, 0) @ S(2.4, 2.0, 3.2), "#4a2a2a")
    w.add_box(T(16, -3, 0) @ S(10, 6, 6), "#4a2a2a")
    blocky(w, 13, 0.5, t, yaw=-math.pi/2 + 0.5, expr="worried", look=0.3, arms=("face", "down") if after_line(S_, 1, t) else "down", **ALEX)
    w.render(ctx)

def p2_fork(ctx, t, S_):
    bg(ctx, "split", t)
    k = t/S_.dur
    cam = lerp_cam(((0, 9.5, 21), (0, 3.5, -10)), ((-0.8, 8.5, 17.5), (-1.5, 3.5, -10)), k)
    w = world("split", cam); split_paths(w, t, cage_lit=False)
    wk = clamp((t - S_.lt[1][0])/(S_.dur - S_.lt[1][0]))
    blocky(w, lerp(0, -2.6, wk), lerp(3, -3.5, wk), t, yaw=math.pi + 0.36, walk=t if wk > 0 else 0,
           expr="surprised" if not after_line(S_, 1, t) else "smile", **ALEX)
    w.render(ctx)

def p2_voice(ctx, t, S_):
    bg(ctx, "split", t + 4)
    turn = clamp((t - S_.lt[0][0] - 0.2)/0.5)
    k = t/S_.dur
    cam = lerp_cam(((-0.5, 7.0, 4.5), (-5.5, 4.5, -14)), ((0.5, 6.6, 3.0), (-3.0, 4.3, -12)), ease(turn)*0.6 + 0.4*k)
    w = world("split", cam); split_paths(w, t, cage_lit=False)
    glow3d(w, (7.5, 3.5, -12), 4.0, "#ff2a2a", 0.25 + 0.25*math.sin(t*6)**2, depth=True)
    yaw = lerp(math.pi + 0.36, 0.9, ease(turn))
    blocky(w, -3.6, -6.5, t, yaw=yaw, expr="surprised" if turn > 0 else "smile",
           arms=("down", "out") if turn < 0.5 else "down", look=0.4*turn, **ALEX)
    w.render(ctx)

scenes = [
    Scene3D(["In this world, every choice matters.", "And something had just found me.", "Its eyes were watching me from the dark."], p2_found, mood="suspense",
            sfx=[(0.0, sfx_rumble(3.0), 0.3)]),
    Scene3D([("You wanted to explore this world? Then prove you're worthy.", *VILLAIN_V), ("Cross my bridge... if you can.", *VILLAIN_V)], p2_villain, mood="suspense",
            fade_in=None, fx=lambda c, t, S_: embers(c, t), sfx=[(0.0, sfx_boom(), 0.7), (0.0, sfx_rumble(2.5), 0.35)]),
    Scene3D(["The only way forward... was a bridge of floating blocks.", "Over a sea of lava.",
             "If I fell, would I wake up at home? Or not at all?"], p2_bridge, mood="suspense", fx=lambda c, t, S_: embers(c, t + 6)),
    Scene3D(["So I ran.", "The blocks crumbled behind me, one by one.", "One wrong step, and I'd fall forever."], p2_run, mood="upbeat", fade_in=None, pad=1.0,
            fx=lambda c, t, S_: embers(c, t + 9), sfx=[(0.3, sfx_rumble(3.0), 0.35)]),
    Scene3D(["I barely made it.", "My heart was pounding so hard I could hear it."], p2_land, mood="upbeat", fade_in=None, pad=0.6, sfx=[(0.0, sfx_boom(1.5), 0.35)]),
    Scene3D(["Then I found it.", "A glowing door. A way home.", "All I had to do was walk through."], p2_fork, mood="emotional", pad=0.3,
            sfx=[(0.3, sfx_shimmer(2.0), 0.3)]),
    Scene3D([("Wait! Please... don't leave me here!", NOAH_V)], p2_voice, mood="suspense", fade_in=None, lead=0.9, pad=1.1),
]

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "..", "videos", "s02_in_this_world_p2.mp4")
    print(build(scenes, out, VOICE, speed=1.08, chords=CHORDS, bpm=106))
