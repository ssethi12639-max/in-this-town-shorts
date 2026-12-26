"""Series 02, Part 3 in the original 2D style (same story and lines as the blocky part3.py). Reuses Part 2's 2D looks."""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine")); sys.path.insert(0, HERE)
from engine import *
from part2_2d import (ALEX, GY, NARR, VILLAIN_V, NOAH_V, red_sky, eyes_in_sky, floating_island, embers, ruler, portal)

GUIDE_V = ("bm_fable", "echo")
NOAH = dict(body="#c39a68", skin="#e8b98f", hair="#7a4b2a", hair_style="short", legs="#4a6fa5")
GUIDE = dict(body="#9fd6ff", skin="#c6ebff", hair="#c6ebff", hair_style="short", legs="#8ccaf8")

# ---------------------------------------------------------------- sets
def dusk(ctx, t):
    sky(ctx, "#1a1430", "#3a2a5a"); stars(ctx, t, 40, alpha=0.5)
    col(ctx, "#241e34"); rrect(ctx, 0, GY - 10, 1080, 760, 0); ctx.fill()

def cage(ctx, x, y, t, open_k=0.0):
    """A cage of dark bars, bottom-centre (x, y). open_k lifts the front bars away."""
    w, h = 360, 560
    col(ctx, "#2a2230"); rrect(ctx, x - w/2 - 20, y - 20, w + 40, 40, 10); ctx.fill()           # base
    rrect(ctx, x - w/2 - 20, y - h - 20, w + 40, 40, 10); ctx.fill()                            # top
    ctx.set_line_width(16); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(7):
        bx = x - w/2 + i*w/6
        lift = open_k*(h + 60) if 1 <= i <= 5 else 0
        ctx.set_source_rgba(*hexc("#3e3348", 1 - 0.8*open_k if lift else 1))
        ctx.move_to(bx, y - 20 - lift); ctx.line_to(bx, y - h + 20 - lift); ctx.stroke()
    ctx.set_source_rgba(*hexc(PURPLE_GLOW, 0.5 + 0.3*math.sin(t*3))); ctx.arc(x, y - h - 20, 18, 0, 6.3); ctx.fill()   # lock gem

PURPLE_GLOW = "#c45cff"

def glow_figure(ctx, x, y, h, t, a=1.0, talking=False):
    """The Guide: a glowing light-blue figure."""
    g = cairo.RadialGradient(x, y - h*0.6, 10, x, y - h*0.6, h*0.9)
    g.add_color_stop_rgba(0, 0.55, 0.8, 1, 0.5*a); g.add_color_stop_rgba(1, 0.55, 0.8, 1, 0)
    ctx.set_source(g); ctx.paint()
    person(ctx, x, y - 20 + 12*math.sin(t*2), h, t=t, expr="smile", talking=talking, alpha=0.9*a, **GUIDE)

def rain(ctx, t, k=1.0):
    rnd = random.Random(8)
    ctx.set_line_width(3)
    for i in range(90):
        x0 = rnd.uniform(-100, 1180); sp = rnd.uniform(1400, 2000); ph = rnd.random()*1920
        y = (t*sp + ph) % 2000 - 80; x = x0 - 0.25*y*0.3
        ctx.set_source_rgba(0.75, 0.8, 1, 0.35*k); ctx.move_to(x, y); ctx.line_to(x - 12, y + 46); ctx.stroke()

def crumbling_islands(ctx, t):
    for i, (x, y, w) in enumerate(((210, 520, 260), (860, 420, 220), (560, 300, 170))):
        f = clamp((t - 0.4 - i*0.5)/2.5)
        floating_island(ctx, x, y + f*f*900, w*(1 - 0.3*f), top="#4a4458", rock="#2c2836")
        rnd = random.Random(i)
        for k in range(6):   # falling chunks
            ph = clamp(f*1.5 - k*0.1)
            if ph > 0:
                col(ctx, "#2c2836"); rrect(ctx, x + rnd.uniform(-w/2, w/2), y + 40 + ph*ph*1100, 34, 34, 6); ctx.fill()

# ---------------------------------------------------------------- scenes
def S_fork(ctx, t, S):
    dusk(ctx, t)
    ctx.set_source_rgba(0.5, 0.05, 0.05, 0.75)
    ctx.move_to(420, GY - 10); ctx.line_to(0, GY - 260); ctx.line_to(0, GY + 120); ctx.line_to(470, GY + 40); ctx.close_path(); ctx.fill()
    portal(ctx, 850, GY - 10, t)
    ctx.save(); ctx.translate(150, GY - 120); ctx.scale(0.45, 0.45); cage(ctx, 0, 0, t); ctx.restore()   # small cage, far down the red path
    look = math.sin(t*1.3)
    person(ctx, 520, GY + 10, 440, t=t, expr="worried", look=look, **ALEX)

def S_noah(ctx, t, S):
    red_sky(ctx, t, 0.85)
    col(ctx, "#3a2228"); rrect(ctx, 0, GY - 10, 1080, 760, 0); ctx.fill()
    talking = any(w[1] <= t < w[2] for w in S.wt)
    person(ctx, 680, GY - 30, 420, t=t, expr="sad", talking=talking, look=-0.7, arms=("hold", "hold"), **NOAH)
    cage(ctx, 680, GY, t)
    person(ctx, 210, GY + 20, 440, t=t, expr="worried", look=0.8, **ALEX)

def S_torn(ctx, t, S):
    dusk(ctx, t)
    flick = 0.55 + 0.45*abs(math.sin(t*7 + math.sin(t*3)*2))
    portal(ctx, 860, GY - 10, t, k=flick)
    ctx.save(); ctx.translate(200, GY - 10); ctx.scale(0.6, 0.6); cage(ctx, 0, 0, t); ctx.restore()
    person(ctx, 200, GY - 60, 250, t=t, expr="sad", look=0.6, **NOAH)
    decided = t > S.dur*0.68
    person(ctx, 540, GY + 20, 460, t=t, expr="smile" if decided else "worried", look=-0.8 if decided else 0.8*math.sin(t*1.2), **ALEX)

def S_free(ctx, t, S):
    red_sky(ctx, t, 0.6)
    col(ctx, "#3a2228"); rrect(ctx, 0, GY - 10, 1080, 760, 0); ctx.fill()
    op = ease(clamp((t - 0.6)/1.0))
    out = ease(clamp((t - 1.8)/1.4))
    person(ctx, lerp(680, 560, out), GY - 30 + out*40, 420, t=t, expr="surprised" if t < 2.2 else "happy",
           walk=t if 0 < out < 1 else 0, look=-0.7, **NOAH)
    cage(ctx, 680, GY, t, open_k=op)
    if 0.6 < t < 3.0:
        for r in (120, 200, 280):
            ctx.set_source_rgba(1, 0.9, 0.6, 0.35*(1 - clamp((t - 0.6)/2.4))); ctx.set_line_width(6); ctx.arc(680, GY - 300, r*(0.6 + op), 0, 6.3); ctx.stroke()
    person(ctx, 250, GY + 20, 440, t=t, expr="happy", look=0.8, arms=("down", "out") if t > 2.5 else "down", **ALEX)

def S_break(ctx, t, S):
    sky(ctx, "#121018", "#2c2a3a")
    if int(t*3) % 5 == 0: flash(ctx, 0.25)   # lightning
    crumbling_islands(ctx, t)
    col(ctx, "#241e34"); rrect(ctx, 0, GY - 10, 1080, 760, 0); ctx.fill()
    glow_figure(ctx, 820, GY - 40, 420, t, a=lerp(1.0, 0.25, ease(t/S.dur)))
    person(ctx, 300, GY + 20, 430, t=t, expr="surprised", look=0.5, **ALEX)
    person(ctx, 470, GY + 20, 400, t=t, expr="surprised", look=0.6, **NOAH)

def S_done(ctx, t, S):
    sky(ctx, "#121018", "#2c2a3a")
    col(ctx, "#241e34"); rrect(ctx, 0, GY - 10, 1080, 760, 0); ctx.fill()
    talking = S.lt and S.lt[0][0] <= t < S.lt[0][1]
    glow_figure(ctx, 800, GY - 40, 420, t, a=0.3 if talking else max(0.0, 0.3 - (t - S.lt[0][1])*0.3), talking=talking)
    person(ctx, 330, GY + 20, 460, t=t, expr="cry" if t > S.lt[0][1] else "sad", arms="face" if t > S.lt[0][1] + 0.3 else "down", **ALEX)
    person(ctx, 520, GY + 20, 400, t=t, expr="worried", look=-0.7, **NOAH)

def S_ruler(ctx, t, S):
    purple = ease(clamp(t/1.5))
    sky(ctx, "#121018", "#2c2a3a")
    ctx.set_source_rgba(0.45, 0.12, 0.6, 0.55*purple); ctx.paint()
    col(ctx, "#1e1428"); rrect(ctx, 0, GY + 60, 1080, 700, 0); ctx.fill()
    on = S.lt[1][0] if len(S.lt) > 1 else 2.4
    if t > on - 0.4:
        talking = any(w[1] <= t < w[2] for w in S.wt) and t >= on
        ruler(ctx, 560, GY - 40, 1060, t, rise=clamp((t - on + 0.4)/1.2), talking=talking)
    person(ctx, 250, GY + 200, 300, t=t, expr="surprised" if t > on else "worried", look=0.7, **ALEX)
    person(ctx, 380, GY + 200, 280, t=t, expr="surprised" if t > on else "worried", look=0.7, **NOAH)

scenes = [
    Scene(["In this world, every choice matters.", "And now I had to make one.",
           "One path led home. The other... to a boy in a cage."], S_fork, zoom=1.0),
    Scene([("My name's Noah. I've been stuck here for days.", NOAH_V), ("Every player before you... just walked away.", NOAH_V)], S_noah, zoom=1.0),
    Scene(["Behind me, the door began to flicker.", "If I helped him... the door home might close forever.", "Maybe getting out isn't the most important thing."],
          S_torn, zoom=1.0),
    Scene([("You... came back for me?", NOAH_V), "Come on. We're getting out of here... together."], S_free, zoom=1.0, lead=1.0, pad=0.6,
          sfx=[(0.6, sfx_shimmer(2.0), 0.45)]),
    Scene(["But the moment the cage opened...", "the whole world started to break.", "Even the Guide was fading away."], S_break, zoom=1.0,
          fx=lambda c, t, S_: rain(c, t), sfx=[(0.0, sfx_boom(), 0.5), (0.0, sfx_rumble(6.0), 0.4)]),
    Scene([("Choose wrong... and it breaks.", *GUIDE_V), "What have I done?"], S_done, zoom=1.0, fade_in=None, pad=0.6,
          fx=lambda c, t, S_: rain(c, t + 5)),
    Scene(["Then the storm stopped. And everything went purple.", ("You broke the rules.", *VILLAIN_V), ("Now this world is mine.", *VILLAIN_V)],
          S_ruler, zoom=1.0, pad=1.1, sfx=[(2.4, sfx_boom(), 0.7), (2.4, sfx_rumble(4.0), 0.35)]),
]

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(VIDEOS, "s02_in_this_world_p3_2d.mp4")
    print(build(scenes, out, NARR, chords=[[57, 60, 64], [53, 57, 60], [50, 53, 57], [52, 56, 59]], bpm=68))
