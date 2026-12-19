"""Series 02, Part 1: "Just another game". Alex presses Play, wakes in a floating world, meets the Guide, and the sky turns red."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from world import *

# ---- the bedroom
def p1_room(ctx, t, S_):
    bg(ctx, "room", t)
    cam = lerp_cam(((2.6, 8.2, 10.5), (0, 4.2, -3.6)), ((1.8, 7.6, 8.6), (0, 4.4, -3.8)), t/S_.dur, fov=54)
    w = world("room", cam); room_set(w, t)
    blocky(w, 0, -0.3, t, yaw=math.pi, y=-0.8, arms="hold", expr="neutral", shadow=False, **ALEX)
    desk_chair(w); w.render(ctx)

def p1_room_fx(ctx, t, S_): flash(ctx, 1 - t/0.4, (0, 0, 0))

def p1_press(ctx, t, S_):
    bg(ctx, "room", t)
    cam = lerp_cam(((1.4, 7.0, 6.5), (0, 4.8, -4.2)), ((0.5, 6.0, 2.6), (0, 5.0, -4.4)), t/S_.dur, fov=54)
    white = clamp((t - (S_.lt[0][1] + 0.1))/1.0)
    w = world("room", cam); room_set(w, t, white)
    blocky(w, 0, -0.3, t, yaw=math.pi, y=-0.8, arms=("hold", "out") if t > S_.lt[0][1] - 0.4 else "hold", shadow=False, **ALEX)
    desk_chair(w); w.render(ctx)

def p1_press_fx(ctx, t, S_):
    glitch(ctx, clamp((t - (S_.lt[0][1] + 0.1))/0.8), seed=int(t*15))
    flash(ctx, (t - (S_.dur - 0.35))/0.35)

# ---- the floating world
def p1_wake(ctx, t, S_):
    bg(ctx, "mystic", t)
    cam = lerp_cam(((4, 7.5, 18), (0, 6, -20)), ((-2, 6.5, 13), (0, 7, -20)), t/S_.dur)
    w = world("mystic", cam)
    home_ground(w); mini_tree(w, -9, 0, -6, 1.0); mini_tree(w, 10, 0, -9, 1.2)
    sky_islands(w, t)
    look = math.sin(t*1.1)*0.8
    blocky(w, 0, 3, t, yaw=math.pi + look*0.5, expr="worried", look=look, **ALEX)
    w.render(ctx)

def p1_wake_fx(ctx, t, S_): title_card(ctx, min((t - 0.3)/0.4, (S_.dur - 0.2 - t)/0.5))

def p1_explore(ctx, t, S_):
    bg(ctx, "mystic", t + 4)
    k = t/S_.dur; ax = lerp(-7, 5, k)
    cam = Camera((ax + 1.5, 6.2, 13.5), (ax - 0.5, 4.6, -6))
    w = world("mystic", cam)
    home_ground(w); mini_tree(w, -14, 0, -7, 1.0); mini_tree(w, 2, 0, -10, 1.3); mini_tree(w, 14, 0, -6, 0.9)
    sky_islands(w, t + 4)
    blocky(w, ax, 2, t, yaw=math.pi/2, walk=t, expr="worried", look=0.8 if after_line(S_, 1, t) else -0.6, **ALEX)
    w.render(ctx)

def p1_light(ctx, t, S_):
    bg(ctx, "mystic", t + 8)
    k = t/S_.dur
    cam = lerp_cam(((0, 5.5, 16), (0, 7.5, -4)), ((0.5, 5.2, 14.5), (0.5, 6.0, -4)), k)
    w = world("mystic", cam)
    home_ground(w); mini_tree(w, -9, 0, -8, 1.0); mini_tree(w, 10, 0, -10, 1.2)
    sky_islands(w, t + 8)
    land = S_.lt[0][1] - 0.6
    d = clamp(t/land)
    if t < land:
        glow_cube(w, (lerp(10, 2.2, d), lerp(26, 3.5, ease(d)), lerp(-30, -1, d)), lerp(2.4, 1.3, d), t*2)
    else:
        guide(w, 2.2, -1, t, a=clamp((t - land)/0.6), yaw=-0.5)
    blocky(w, -2.0, 2, t, yaw=0.5, expr="surprised", arms=("face", "down") if t > land else "down", look=0.3, **ALEX)
    w.render(ctx)

def p1_light_fx(ctx, t, S_):
    land = S_.lt[0][1] - 0.6
    flash(ctx, (1 - abs(t - land)/0.25)*0.8)

def p1_guide(ctx, t, S_):
    bg(ctx, "mystic", t + 12)
    if after_line(S_, 2, t):   # close-up on the Guide for the warning
        k = clamp((t - S_.lt[2][0])/(S_.dur - S_.lt[2][0]))
        cam = lerp_cam(((-1.5, 5.6, 9.5), (2.0, 5.0, 0)), ((-0.8, 5.4, 7.8), (2.1, 5.1, 0)), k, fov=50)
    else:
        cam = lerp_cam(((0, 5.8, 16), (0.2, 4.6, 0)), ((0.4, 5.4, 13.0), (0.3, 4.7, 0)), t/S_.lt[2][0])
    w = world("mystic", cam)
    home_ground(w); mini_tree(w, -10, 0, -8, 1.0); mini_tree(w, 11, 0, -10, 1.2)
    sky_islands(w, t + 12)
    gt = line_on(S_, 0, t) or after_line(S_, 2, t)
    guide(w, 2.2, 0.5, t, yaw=-0.6, talking=gt, arms=("down", "out") if line_on(S_, 2, t) else "down")
    blocky(w, -2.1, 1, t, yaw=0.65, talking=line_on(S_, 1, t), expr="worried" if after_line(S_, 2, t) else "surprised",
           arms=("down", "spread") if line_on(S_, 1, t) else "down", look=-0.9 if after_line(S_, 3, t) else 0.3, **ALEX)
    w.render(ctx)

def p1_red(ctx, t, S_):
    k = clamp(t/1.0)
    bg_blend(ctx, "mystic", "blood", k, t + 16)
    eyes = clamp((t - S_.lt[1][0] + 0.6)/0.8)
    sky_eyes(ctx, W/2, 360, 150, eyes)
    cam = lerp_cam((shake((0, 3.0, 15), t, 0.05), (0, 8.5, -6)), (shake((0.4, 2.6, 12.5), t, 0.07), (0.4, 9.0, -6)), t/S_.dur)
    w = World(cam, **(WORLDS["blood"] if k > 0.5 else WORLDS["mystic"]))
    home_ground(w, mix("#5fbf4a", "#5a2a24", k)); sky_islands(w, t + 16, grass=mix("#5fbf4a", "#5a2a24", k))
    guide(w, 2.4, -0.5, t, yaw=-0.2, a=1 - 0.5*k)
    blocky(w, -1.6, 1.5, t, yaw=0.1, expr="surprised", arms=("face", "face") if eyes > 0.3 else "down", **ALEX)
    w.render(ctx)

def p1_red_fx(ctx, t, S_): embers(ctx, t, n=25)

scenes = [
    Scene3D(["I thought it was just another game.", "No name. No reviews. Just one glowing button.", "And a warning: one player only."], p1_room, mood="suspense",
            lead=0.25, fx=p1_room_fx, sfx=[(0.05, sfx_chime(), 0.5)]),
    Scene3D("So I pressed Play.", p1_press, mood="suspense", fade_in=None, pad=1.5, fx=p1_press_fx,
            sfx=[(0.9, sfx_click(), 0.7), (1.0, sfx_glitch(1.0), 0.35), (1.6, sfx_whoosh(1.0), 0.5)]),
    Scene3D(["Where... am I?", "My room was gone. My computer was gone."], p1_wake, mood="suspense", fade_in="white", lead=0.5, pad=0.6, fx=p1_wake_fx,
            sfx=[(0.0, sfx_whoosh(0.9, up=False), 0.4)]),
    Scene3D(["Floating islands, everywhere.", "But no players. No sound. Nobody at all.", "Just me... and the wind."], p1_explore, mood="suspense"),
    Scene3D("Then a light fell out of the sky... and walked toward me.", p1_light, mood="suspense", pad=0.8, fx=p1_light_fx,
            sfx=[(0.0, sfx_shimmer(2.2), 0.35)]),
    Scene3D([("Welcome, traveler. In this world, your choices matter.", *GUIDE_V), "Who are you? How do I get home?",
             ("Every choice changes this world. Choose wrong... and it breaks.", *GUIDE_V), ("And he is already watching you.", *GUIDE_V)], p1_guide, mood="suspense"),
    Scene3D(["Then the whole sky turned red.", ("Finally... a new player.", *VILLAIN_V)], p1_red, mood="suspense", fade_in=None,
            pad=1.1, fx=p1_red_fx, sfx=[(0.0, sfx_boom(), 0.6), (0.2, sfx_rumble(4.0), 0.35)]),
]

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "..", "videos", "s02_in_this_world_p1.mp4")
    print(build(scenes, out, VOICE, speed=1.08, chords=CHORDS, bpm=106))
