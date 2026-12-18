"""Short example of the blocky 3D style: a day street, an indoor close-up and a night street.
Copy its patterns for new parts."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import *
from engine3d import *

GIRL = dict(body="#f08a2c", skin="#c98d68", hair="#1c1410", hair_style="long", legs="#2e3a5c")
BOY = dict(body="#4a7fd4", skin="#f2c9a0", hair="#6b4226", hair_style="spiky", legs="#30343f", hat="cap", hat_col="#e04a4a")
GRAN = dict(body="#8c5fb8", skin="#c48a64", hair="#e6e6e6", hair_style="bun", legs="#4a3a5a", sleeves="long", glasses=True)

def street(world, night=False):
    baseplate(world, "#7cbf5a", "#74b554") if not night else baseplate(world, "#3d5a48", "#39543f")
    road(world, 4.5, color="#5b5f6b" if not night else "#383b48", walk_col="#c9c4ba" if not night else "#6a6c7a")
    walls = ["#e8b48a", "#efd9a0", "#a9c9e6", "#f0c0c0", "#c4e0a6"]; roofs = ["#a8574a", "#8a6a3a", "#4f7397", "#a86a6a", "#5f8a4a"]
    for i, x in enumerate((-26, -14, 14, 26)):
        house(world, x, -6, w=9, h=6, d=7, wall=walls[i], roof=roofs[i], lit=0.9 if night else 0.2, seed=i)
        fence(world, x - 4, x + 4, -1.2)
    shop(world, 0, -7, w=11, h=7, d=7, wall="#a9c9e6", awning="#e05a5a", sign="BAKERY", lit=0.9 if night else 0.3)
    for x in (-8, 8): tree(world, x, -2.5)
    bush(world, -20, -1.8); bush(world, 20, -1.8); mailbox(world, 5.5, 1.6)

def S1(ctx, t, S):
    scene_bg(ctx, "day", t)
    cam = lerp_cam(((0, 5.5, 22), (0, 3.4, 0)), ((2.5, 4.8, 17), (0, 3.6, 0)), t/S.dur)
    w = world_for("day", cam); street(w)
    blocky(w, -2.6, 3, t, yaw=0.3, expr="happy", arms=("down", "wave"), **GIRL)
    blocky(w, 2.6, 2.6, t, yaw=-0.3, expr="smile", seed=2, backpack="#3a8a5a", **BOY)
    blocky(w, lerp(-11, -6, t/S.dur), 6.5, t, yaw=1.3, walk=t, expr="neutral", seed=3, **GRAN)
    w.render(ctx)

def S2(ctx, t, S):
    scene_bg(ctx, "indoor", t)
    cam = lerp_cam(((2.0, 5.6, 10), (0, 4.4, 0)), ((1.0, 5.3, 8.2), (0, 4.6, 0)), t/S.dur, fov=50)
    w = world_for("indoor", cam)
    room(w, w=18, d=12, wall="#f3dcc0", floor="#b9835a")
    bed(w, -5.5, -2.5, color="#e07a9a"); table(w, 5.5, -3.5); sofa(w, 6, 2, yaw=-1.2)
    talking = any(a <= t < b for _, a, b in S.wt)
    blocky(w, 0, 0, t, expr="surprised" if t < 1.2 else "worried", talking=talking, arms=("down", "face") if t > 1.8 else "down", look=0.2, **GIRL)
    w.render(ctx)

def S3(ctx, t, S):
    scene_bg(ctx, "night", t)
    cam = lerp_cam(((-6, 6, 22), (0, 3.4, 0)), ((4, 5.2, 19), (0, 3.4, 0)), t/S.dur)
    w = world_for("night", cam); street(w, night=True)
    for x in (-10, 0, 10): lamp_post(w, x, 1.8)
    top = blocky(w, lerp(-7, 5, t/S.dur), 4.5, t, yaw=math.pi/2, walk=t, expr="worried", **BOY)
    tag3d(w, top, "???", 48)
    w.render(ctx)

scenes = [
    Scene3D("In this town, every street has a secret.", S1),
    Scene3D("And today, I found out mine.", S2),
    Scene3D("It only comes out at night.", S3, pad=0.8),
]

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/example_3d.mp4"
    print(build(scenes, out, "af_heart", chords=[[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]], bpm=104, mood="upbeat"))
