"""Series 02 cast: exact looks and voices. Import in every part so the characters match day to day."""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine")); sys.path.insert(0, HERE)
from engine import *
from engine3d import *

VOICE = NARR = "am_puck"                 # Alex, the narrator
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

