"""Series 02, Part 4: "My purpose". Alex faces the Ruler, gives up his way home to heal the world, and finds his purpose."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from world import *

def sunset_island(w, t):
    island(w, 0, 0, 0, 16, seed=7, trees=0, grass="#3c4a36", dirt="#3a2a22", stone="#2e2a30")
    for i, (x, y, z, s) in enumerate(FAR_ISLANDS[:5]):
        island(w, x*1.4, y - 4, z - 30, s, seed=i + 2, trees=1, grass="#4a5a40")

def p4_sunset(ctx, t, S_):
    bg(ctx, "sunset", t)
    cam = lerp_cam(((-2, 4.2, 14), (0, 5.5, -20)), ((0.5, 4.1, 12), (0, 6.0, -20)), t/S_.dur)
    w = world("sunset", cam); sunset_island(w, t)
    blocky(w, -1.3, 2, t, yaw=math.pi + 0.1, **ALEX)
    blocky(w, 1.6, 2.4, t, yaw=math.pi - 0.15, seed=5, **NOAH)
    w.render(ctx)

def p4_talk(ctx, t, S_):
    bg(ctx, "sunset", t + 4)
    cam = lerp_cam(((3.5, 5.4, -10), (0, 4.6, 2)), ((2.6, 5.2, -8.2), (0, 4.7, 2)), t/S_.dur, fov=52)
    w = World(cam, **{**WORLDS["sunset"], "ambient": 0.5, "diffuse": 0.3})
    sunset_island(w, t)
    noah = line_on(S_, 0, t)
    blocky(w, -1.3, 2, t, yaw=math.pi - 0.35 if not noah else math.pi - 0.8, look=0.5 if noah else 0.0, talking=line_on(S_, 2, t),
           expr="sad" if not after_line(S_, 1, t) else "smile", **ALEX)
    blocky(w, 1.6, 2.4, t, yaw=math.pi + 0.8 if noah else math.pi + 0.3, talking=noah, expr="smile", seed=5, **NOAH)
    w.render(ctx)

def p4_face(ctx, t, S_):
    bg(ctx, "violet", t)
    rays(ctx, W/2, 520, "#b04aff", 0.22, 16, t*3)
    cam = lerp_cam((shake((2.0, 3.4, 19), t, 0.04*(t < 1)), (0, 10, -12)), ((0.6, 3.2, 15), (0, 9.5, -12)), t/S_.dur, fov=60)
    w = world("violet", cam)
    stone_floor(w, "#24183a", "#2a1c44", crack="#b04aff", seed=8)
    castle(w, col="#241238", win="#c45cff")
    glow3d(w, (0, 12, -13.5), 13, "#9a3cff", 0.45, depth=True)
    vt = line_on(S_, 1, t) or line_on(S_, 3, t)
    blocky(w, 0, -12, t, scale=2.8, talking=vt, arms=("spread", "spread") if not after_line(S_, 3, t) else ("down", "out"), **VILLAIN)
    step = line_k(S_, 0, t)
    blocky(w, -2.0, lerp(7, 3, step), t, yaw=math.pi + 0.2, expr="angry", walk=t if 0 < step < 1 else 0,
           talking=line_on(S_, 2, t), arms=("down", "out") if line_on(S_, 2, t) else "down", **ALEX)
    blocky(w, 4.0, 5.0, t, yaw=math.pi - 0.3, expr="worried", seed=5, **NOAH)
    w.render(ctx)

def p4_core(ctx, t, S_):
    bg(ctx, "golden", t)
    cam = lerp_cam(((5, 6, 15), (0, 4.5, -2)), ((2.5, 5.5, 10.5), (0, 4.8, -2)), t/S_.dur)
    w = world("golden", cam); home_ground(w, "#7aa05a")
    fade = line_k(S_, 2, t) if after_line(S_, 2, t) else 0.0
    portal(w, -7, -10, "#4a90ff", t, a=1 - fade, label="EXIT" if fade < 0.5 else None)
    w.add_box(T(3, 1.2, -4) @ S(2.4, 2.4, 2.4), "#d8c9a6")
    power = clamp((t - S_.lt[2][0])/(S_.dur - S_.lt[2][0]))
    glow_cube(w, (3, 4.4 + math.sin(t*2)*0.2, -4), 1.4, t, color=mix("#ffe08a", "#ffffff", power))
    glow3d(w, (3, 4.4, -4), 4 + 14*power, "#ffd36a", 0.4 + 0.4*power)
    reach = after_line(S_, 2, t)
    blocky(w, 0.6, -1.2, t, yaw=2.2 if reach else 3.6, look=-0.6 if line_on(S_, 1, t) else (0.5 if line_on(S_, 0, t) else 0),
           expr="closed" if power > 0.5 else ("neutral" if reach else "sad"), arms=("out", "out") if reach else "down", **ALEX)
    w.render(ctx)

def p4_core_fx(ctx, t, S_): flash(ctx, (t - (S_.dur - 0.5))/0.5*0.95, (1, 0.95, 0.8))

def p4_dawn(ctx, t, S_):
    bg(ctx, "dawn", t)
    cam = lerp_cam(((6, 5.4, 16), (0, 4.6, 0)), ((3, 7.2, 21), (0, 5.6, -4)), t/S_.dur)
    w = world("dawn", cam)
    city(w); home_ground(w, "#66c44e")
    mini_tree(w, -8, 0, -5, 1.0); mini_tree(w, 9, 0, -7, 1.1)
    sky_islands(w, t)
    blocky(w, 0, 1.5, t, yaw=0.25, expr="smile" if not after_line(S_, 3, t) else "laugh", talking=line_on(S_, 2, t), **ALEX)
    blocky(w, -2.7, 1.0, t, yaw=0.4, expr="happy", arms=("down", "wave") if after_line(S_, 2, t) else "down", seed=5, **NOAH)
    guide(w, 2.9, 0.2, t, a=clamp((t - S_.lt[1][0] + 0.8)/0.8), yaw=-0.3, talking=line_on(S_, 1, t))
    w.render(ctx)

def p4_dawn_fx(ctx, t, S_): title_card(ctx, (t - (S_.dur - 2.2))/0.6, y=360, size=140)

scenes = [
    Scene3D(["In this world, every choice matters.", "And mine had broken everything.", "The islands were falling. The Guide was gone."], p4_sunset, mood="emotional"),
    Scene3D([("Hey. You saved me. That wasn't wrong.", NOAH_V), "Then I finally understood.",
             "This world isn't about escaping. It's about making a difference."], p4_talk, mood="emotional"),
    Scene3D(["So I walked straight up to him.", ("This world belongs to me.", *VILLAIN_V), "You don't get to decide what this world becomes.",
             ("Then what will you give up for it?", *VILLAIN_V)], p4_face, mood="upbeat", sfx=[(0.0, sfx_boom(), 0.6)]),
    Scene3D(["The light at the heart of this world could fix everything.", "But to heal it, I had to give up my way home.", "If this is my world now... I'll protect it."], p4_core, mood="emotional",
            fx=p4_core_fx, pad=0.7, sfx=[(0.5, sfx_shimmer(2.5), 0.4)]),
    Scene3D(["The islands rose. The city came back to life.", ("You chose well.", *GUIDE_V), "In this world... I finally found my purpose.", "And I thought it was just another game."],
            p4_dawn, mood="emotional", fade_in="white", fx=p4_dawn_fx, pad=2.4, sfx=[(0.0, sfx_shimmer(2.0), 0.3)]),
]

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "..", "videos", "s02_in_this_world_p4.mp4")
    print(build(scenes, out, VOICE, speed=1.08, chords=CHORDS, bpm=106))
