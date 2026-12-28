"""Series 02, Part 4 (the payoff) in the original 2D style (same story and lines as the blocky part4.py)."""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine")); sys.path.insert(0, HERE)
from engine import *
from part2_2d import ALEX, GY, NARR, VILLAIN_V, NOAH_V, floating_island, ruler, portal
from part3_2d import NOAH, GUIDE_V, glow_figure, crumbling_islands

def sunset_sky(ctx, t):
    sky(ctx, "#3a2a5a", "#f08a4b")
    sun(ctx, 540, 900, 150, "#ffb35c", glow=True)

def ground_dark(ctx, c="#241e34"):
    col(ctx, c); rrect(ctx, 0, GY - 10, 1080, 760, 0); ctx.fill()

def core(ctx, x, y, t, k=1.0, r=90):
    """The golden light at the heart of the world."""
    g = cairo.RadialGradient(x, y, 5, x, y, r*4)
    g.add_color_stop_rgba(0, 1, 0.92, 0.55, 0.9*k); g.add_color_stop_rgba(0.25, 1, 0.8, 0.3, 0.45*k); g.add_color_stop_rgba(1, 1, 0.8, 0.3, 0)
    ctx.set_source(g); ctx.paint()
    ctx.save(); ctx.translate(x, y); ctx.rotate(t*0.8)
    ctx.set_source_rgba(1, 0.86, 0.35, k)
    ctx.move_to(0, -r); ctx.line_to(r*0.7, 0); ctx.line_to(0, r); ctx.line_to(-r*0.7, 0); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(1, 1, 0.85, k); ctx.move_to(0, -r*0.55); ctx.line_to(r*0.35, 0); ctx.line_to(0, r*0.55); ctx.line_to(-r*0.35, 0); ctx.close_path(); ctx.fill()
    ctx.restore()

def city(ctx, t, k=1.0):
    """The restored city on its floating islands."""
    for i, (x, y, w) in enumerate(((200, 560, 300), (850, 470, 280), (540, 330, 220))):
        yy = y + (1 - k)*500
        floating_island(ctx, x, yy, w, top="#6fbf73", rock="#6a5a4a")
        rnd = random.Random(i)
        for j in range(4):
            bx = x - w/2 + 30 + j*(w - 60)/3; bh = rnd.uniform(60, 130)
            col(ctx, rnd.choice(["#f2d5a0", "#e8a87c", "#a8d0e6", "#f6e3b4"])); rrect(ctx, bx - 22, yy - 18 - bh, 44, bh, 6); ctx.fill()
            col(ctx, "#b5523f"); ctx.move_to(bx - 28, yy - 18 - bh); ctx.line_to(bx, yy - 48 - bh); ctx.line_to(bx + 28, yy - 18 - bh); ctx.close_path(); ctx.fill()

# ---------------------------------------------------------------- scenes
def S_sunset(ctx, t, S):
    sunset_sky(ctx, t)
    crumbling_islands(ctx, t*0.5 + 1.5)
    ground_dark(ctx, "#2a2238")
    person(ctx, 400, GY + 20, 440, t=t, expr="sad", look=0.3, **ALEX)
    person(ctx, 640, GY + 20, 400, t=t, expr="worried", look=-0.6, **NOAH)

def S_talk(ctx, t, S):
    sunset_sky(ctx, t)
    ground_dark(ctx, "#2a2238")
    noah_talk = S.lt and S.lt[0][0] <= t < S.lt[0][1]
    realise = len(S.lt) > 1 and t >= S.lt[1][0]
    person(ctx, 400, GY + 20, 440, t=t, expr="smile" if realise else "sad", look=0.6, **ALEX)
    person(ctx, 640, GY + 20, 400, t=t, expr="smile", talking=noah_talk, look=-0.6, arms=("down", "out") if noah_talk else "down", **NOAH)
    if realise:
        sh = clamp((t - S.lt[1][0])/0.8)
        ctx.set_source_rgba(1, 0.9, 0.6, 0.25*sh); ctx.arc(400, GY - 330, 160 + 30*math.sin(t*3), 0, 6.3); ctx.fill()

def S_face(ctx, t, S):
    sky(ctx, "#121018", "#2c2a3a")
    ctx.set_source_rgba(0.45, 0.12, 0.6, 0.45); ctx.paint()
    ground_dark(ctx, "#1e1428")
    talking = any(w[1] <= t < w[2] for w in S.wt) and any(a <= t < b for a, b in (S.lt[1], S.lt[3]))
    ruler(ctx, 720, GY - 20, 900, t, talking=talking)
    walk = clamp(t/2.0)
    person(ctx, lerp(120, 290, ease(walk)), GY + 40, 460, t=t, expr="angry" if t > S.lt[2][0] else "neutral",
           walk=t if walk < 1 else 0, look=0.8, arms=("down", "out") if S.lt[2][0] <= t < S.lt[2][1] else "down", **ALEX)

def S_core(ctx, t, S):
    sky(ctx, "#121018", "#2c2a3a")
    ground_dark(ctx, "#1e1428")
    give = len(S.lt) > 2 and t >= S.lt[2][0]
    gk = clamp((t - S.lt[2][0])/1.5) if give else 0.0
    portal(ctx, 860, GY - 10, t, k=1 - gk)                       # the way home fades
    core(ctx, 470, GY - 520, t, k=0.6 + 0.4*gk, r=80 + 40*gk)
    person(ctx, 380, GY + 30, 460, t=t, expr="smile" if give else "worried", look=0.4, arms="up" if give else "down", **ALEX)
    if gk > 0:   # golden light spreads over everything
        ctx.set_source_rgba(1, 0.85, 0.4, 0.35*gk); ctx.paint()

def S_dawn(ctx, t, S):
    sky(ctx, "#7ec8f0", "#ffe2a8")
    sun(ctx, 540, 1000, 170, "#ffd35c", glow=True)
    city(ctx, t, k=ease(clamp(t/2.5)))
    col(ctx, "#6fbf73"); rrect(ctx, 0, GY - 10, 1080, 760, 0); ctx.fill()
    col(ctx, "#5aa35e"); rrect(ctx, 0, GY - 10, 1080, 30, 0); ctx.fill()
    guide_talk = len(S.lt) > 1 and S.lt[1][0] <= t < S.lt[1][1]
    glow_figure(ctx, 820, GY - 30, 400, t, a=clamp((t - 1.0)/1.5), talking=guide_talk)
    person(ctx, 320, GY + 30, 460, t=t, expr="happy", look=0.3, arms=("down", "wave") if t > S.dur - 3 else "down", **ALEX)
    person(ctx, 540, GY + 30, 420, t=t, expr="laugh" if t > S.dur - 3 else "happy", look=-0.4, **NOAH)

scenes = [
    Scene(["In this world, every choice matters.", "And mine had broken everything.", "The islands were falling. The Guide was gone."], S_sunset, zoom=1.0),
    Scene([("Hey. You saved me. That wasn't wrong.", NOAH_V), "Then I finally understood.",
           "This world isn't about escaping. It's about making a difference."], S_talk, zoom=1.0),
    Scene(["So I walked straight up to him.", ("This world belongs to me.", *VILLAIN_V), "You don't get to decide what this world becomes.",
           ("Then what will you give up for it?", *VILLAIN_V)], S_face, zoom=1.0, sfx=[(0.0, sfx_boom(), 0.6)]),
    Scene(["The light at the heart of this world could fix everything.", "But to heal it, I had to give up my way home.", "If this is my world now... I'll protect it."],
          S_core, zoom=1.0, pad=0.7, sfx=[(0.5, sfx_shimmer(2.5), 0.4)]),
    Scene(["The islands rose. The city came back to life.", ("You chose well.", *GUIDE_V), "In this world... I finally found my purpose.", "And I thought it was just another game."],
          S_dawn, zoom=1.0, fade_in="white", pad=2.4, sfx=[(0.0, sfx_shimmer(2.0), 0.3)]),
]

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(VIDEOS, "s02_in_this_world_p4_2d.mp4")
    print(build(scenes, out, NARR, chords=[[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]], bpm=68))
