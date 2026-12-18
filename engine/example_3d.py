"""Short example of the blocky 3D style: three scenes (day street, close-up, night). Copy its patterns for new parts."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import *
from engine3d import *

GIRL = dict(body="#f08a2c", skin="#c98d68", hair="#1c1410", hair_style="long", legs="#2e3a5c")
BOY = dict(body="#4a7fd4", skin="#f2c9a0", hair="#6b4226", hair_style="spiky", legs="#30343f")
GRAN = dict(body="#8c5fb8", skin="#c48a64", hair="#e6e6e6", hair_style="bun", legs="#4a3a5a")

def street(world, night=False):
    baseplate(world, "#7cbf5a", "#74b554") if not night else baseplate(world, "#3d5a48", "#39543f")
    road(world, 3.0, color="#5b5f6b" if not night else "#383b48")
    for i, x in enumerate(range(-30, 31, 11)):
        house(world, x, -9, w=9, h=7 + (i % 3)*2, d=6, wall=["#e0a27a", "#d9c27a", "#9fc0dd", "#e6b5b5", "#b8d99a", "#e0a27a"][i % 6],
              roof=["#a8574a", "#8a6a3a", "#4f7397", "#a86a6a", "#5f8a4a", "#a8574a"][i % 6], lit=0.9 if night else 0.3, seed=i)
    for x in (-14, 14): tree(world, x, -2)

def S1(ctx, t, S):
    scene_bg(ctx, "day", t)
    cam = lerp_cam(((0, 5, 22), (0, 3.2, 0)), ((3, 4, 16), (0, 3.4, 0)), t/S.dur)
    w = world_for("day", cam); street(w)
    blocky(w, -3, 2, t, yaw=0.3, expr="happy", arms=("down", "wave"), **GIRL)
    blocky(w, 3, 1.5, t, yaw=-0.3, expr="smile", seed=2, **BOY)
    blocky(w, lerp(-12, -6, t/S.dur), 5, t, yaw=1.2, walk=t, expr="neutral", seed=3, scale=1.05, **GRAN)
    w.render(ctx)

def S2(ctx, t, S):
    scene_bg(ctx, "day", t)
    cam = lerp_cam(((1.5, 5.2, 9), (0, 4.6, 0)), ((0.8, 5.0, 7.5), (0, 4.6, 0)), t/S.dur, fov=50)
    w = world_for("day", cam); street(w)
    talking = any(a <= t < b for _, a, b in S.wt)
    top = blocky(w, 0, 0, t, expr="surprised" if t < 1.2 else "worried", talking=talking, arms=("down", "face") if t > 1.8 else "down", **GIRL)
    w.render(ctx)

def S3(ctx, t, S):
    scene_bg(ctx, "night", t)
    cam = lerp_cam(((-6, 6, 20), (0, 3, 0)), ((4, 5, 18), (0, 3, 0)), t/S.dur)
    w = world_for("night", cam); street(w, night=True)
    for x in (-10, 0, 10): lamp_post(w, x, 0.5)
    top = blocky(w, lerp(-8, 6, t/S.dur), 3, t, yaw=math.pi/2, walk=t, expr="worried", **BOY)
    tag3d(w, top, "???", 48)
    w.render(ctx)

scenes = [
    Scene3D("In this town, every street has a secret.", S1),
    Scene3D("And today, I found out mine.", S2),
    Scene3D("It only comes out at night.", S3, pad=0.8),
]
print(build(scenes, "/tmp/example_3d.mp4", "af_heart",
            chords=[[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]], bpm=100, mood="upbeat"))
