import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine")); sys.path.insert(0, HERE)
from engine import *
from cast import *
from part1 import GY, runaway, lamp, night_street   # same look as Part 1

OKAFOR_V = "bm_george"

def pole(ctx, x, y, h, hy, hr, b):
    """Mr. Okafor's lamplighter pole with a small flame."""
    ctx.set_source_rgba(0.35, 0.25, 0.15, 1); ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x + h*0.22, y - h*0.15); ctx.line_to(x + h*0.32, y - h*1.15); ctx.stroke()
    g = cairo.RadialGradient(x + h*0.32, y - h*1.18, 2, x + h*0.32, y - h*1.18, 60)
    g.add_color_stop_rgba(0, 1, 0.85, 0.4, 0.95); g.add_color_stop_rgba(1, 1, 0.6, 0.2, 0)
    ctx.set_source(g); ctx.arc(x + h*0.32, y - h*1.18, 60, 0, 6.3); ctx.fill()
    col(ctx, "#ffcf4a"); ellipse(ctx, x + h*0.32, y - h*1.19, 9, 16); ctx.fill()

def window_house(ctx, t, maya_expr="worried"):
    col(ctx, "#2a3160"); ctx.rectangle(0, 120, 360, 700); ctx.fill()
    col(ctx, "#ffd97a"); rrect(ctx, 90, 300, 200, 230, 8); ctx.fill()
    person(ctx, 190, 560, 300, t=t, expr=maya_expr, look=0.6, **MAYA)
    col(ctx, "#2a3160"); ctx.rectangle(80, 530, 220, 290); ctx.fill()

def tower(ctx, t, glass_dust=1.0):
    sky(ctx, "#1a2356", "#4a4f8a"); stars(ctx, t, n=50, seed=12); moon(ctx, 880, 240, 50, "#1f2a5e")
    town(ctx, GY, base="#343d72", window="#ffd97a", roof="#283060", lit=0.1, seed=44, scale=0.8)
    col(ctx, "#5a4e6e"); ctx.rectangle(330, -200, 420, GY + 200); ctx.fill()                 # tower
    col(ctx, "#4a405c"); ctx.move_to(300, -200); ctx.line_to(540, -420); ctx.line_to(780, -200); ctx.close_path(); ctx.fill()
    col(ctx, "#f3ecd8"); ctx.arc(540, 160, 140, 0, 6.3); ctx.fill()                          # clock face
    ctx.set_source_rgb(0.15, 0.12, 0.2); ctx.set_line_width(12); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(12):
        a = i*math.pi/6; ctx.set_line_width(6); ctx.move_to(540 + math.cos(a)*112, 160 + math.sin(a)*112); ctx.line_to(540 + math.cos(a)*128, 160 + math.sin(a)*128); ctx.stroke()
    ctx.set_line_width(12); ctx.move_to(540, 160); ctx.line_to(540, 75); ctx.stroke()
    ctx.set_line_width(9); ctx.move_to(540, 160); ctx.line_to(600, 195); ctx.stroke()
    ground(ctx, GY, "#4a4e6e", "#5a5e80")
    # dusty glass panel at the base
    col(ctx, "#2b2438"); rrect(ctx, 380, GY - 560, 320, 420, 14); ctx.fill()
    ctx.set_source_rgba(0.75, 0.72, 0.8, 0.55*glass_dust); rrect(ctx, 395, GY - 545, 290, 390, 8); ctx.fill()
    lamp(ctx, 170, GY + 30); lamp(ctx, 930, GY + 30)

def mirrored_text(ctx, s, x, y, size, reveal=1.0, alpha=1.0):
    """Text written backwards (mirror image), revealed from right to left as it's 'written'."""
    ctx.save(); ctx.translate(x, y); ctx.scale(-1, 1)
    w = text_w(ctx, s, size)
    ctx.rectangle(-w/2 - 10 + (1 - reveal)*0, -size*1.2, (w + 20)*reveal, size*1.6); ctx.clip()
    text(ctx, s, 0, 0, size, (0.15, 0.12, 0.2, alpha))
    ctx.restore()

# ---------------------------------------------------------------- scenes
def S_open(ctx, t, S):
    night_street(ctx, t)
    x = 600 + t*110
    runaway(ctx, x, GY + 30, 360, t*2, look=(1, 0), walk=t*2, eyes=1.0)
    window_house(ctx, t, "surprised")

def S_follow(ctx, t, S):
    night_street(ctx, t)
    runaway(ctx, 860, GY + 30, 330, t, look=(-1, 0), eyes=1.0)
    x = lerp(120, 420, ease(t/S.dur))
    person(ctx, x, GY + 30, 480, t=t, expr="worried", walk=t, look=0.7, **MAYA)

def S_lamps(ctx, t, S):
    night_street(ctx, t)
    # the shadow hops from lamp pool to lamp pool, never touching the dark
    pools = [170, 540, 910]; seg = S.dur/3
    i = min(2, int(t/seg)); k = (t - i*seg)/seg
    x0 = pools[i] if k < 0.6 else lerp(pools[i], pools[min(2, i + 1)], ease((k - 0.6)/0.4))
    hop = math.sin(clamp((k - 0.6)/0.4)*math.pi)*140 if k > 0.6 and i < 2 else 0
    runaway(ctx, x0, GY + 30 - hop, 300, t, look=(1, 0), eyes=1.0)
    person(ctx, max(60, x0 - 330), GY + 30, 440, t=t, expr="worried", walk=t, look=0.7, **MAYA)
    # dark gaps look darker
    for gx in (355, 725):
        ctx.set_source_rgba(0, 0, 0.05, 0.35); ctx.save(); ctx.translate(gx, GY + 50); ctx.scale(1, 0.3); ctx.arc(0, 0, 150, 0, 6.3); ctx.restore(); ctx.fill()

def S_grab(ctx, t, S):
    night_street(ctx, t)
    grab = 0.35
    person(ctx, 520, GY + 30, 560, t=t, expr="surprised" if t > grab else "worried", arms="up" if t > grab else "down", **MAYA)
    k = ease((t - grab*0.2)/0.25)
    person(ctx, lerp(1200, 860, k), GY + 30, 760, t=t, expr="worried", arms=("out", "hold"), prop=pole, look=-0.6, **OKAFOR)
    if t > grab + 0.6: tag(ctx, 860, head_top(GY + 30, 760) - 40, "Mr. Okafor", 44, bg="#ffe14d", pop=ease_out_back((t - grab - 0.6)/0.3))

def S_warn(ctx, t, S):
    night_street(ctx, t, lamps=(540,))
    talking = any(w[1] <= t < w[2] for w in S.wt)
    person(ctx, 330, GY + 30, 480, t=t, expr="worried", look=0.7, **MAYA)
    person(ctx, 720, GY + 30, 760, t=t, expr="worried", talking=talking, look=-0.6, prop=pole, **OKAFOR)

def S_sunrises(ctx, t, S):
    night_street(ctx, t, lamps=(540,))
    talking = any(w[1] <= t < w[2] for w in S.wt)
    person(ctx, 330, GY + 30, 480, t=t, expr="surprised" if t > S.dur*0.6 else "worried", look=0.7, **MAYA)
    person(ctx, 720, GY + 30, 760, t=t, expr="worried", talking=talking, look=-0.6, prop=pole, **OKAFOR)
    # four little suns; one already gone
    for i in range(4):
        p = ease_out_back((t - 0.3 - i*0.25)/0.3)
        if p > 0:
            x = 300 + i*160; gone = i == 0 and t > S.dur*0.5
            ctx.save(); ctx.translate(x, 150); ctx.scale(p, p)
            sun(ctx, 0, 0, 42, "#8a8aa0" if gone else "#ffcf4a", glow=not gone)
            if gone:
                ctx.set_source_rgba(0.9, 0.2, 0.2, 1); ctx.set_line_width(10); ctx.move_to(-45, -45); ctx.line_to(45, 45); ctx.stroke()
            ctx.restore()
    if t > S.dur*0.75: tag(ctx, 540, 290, "FOREVER", 60, bg="#1d1d28", fg="#ffffff", pop=ease_out_back((t - S.dur*0.75)/0.3))

def S_waiting(ctx, t, S):
    night_street(ctx, t)
    person(ctx, 260, GY + 30, 500, t=t, expr="neutral", look=0.7, **MAYA)
    beck = (math.sin(t*5) > 0) and t > 1.2
    runaway(ctx, 900, GY + 30, 300, t, look=(-1, 0), eyes=1.0)
    if beck: speech(ctx, 900, GY - 430, "…", 50)

def S_tower(ctx, t, S):
    tower(ctx, t)
    runaway(ctx, 760, GY + 30, 300, t, look=(-1, -0.5), eyes=1.0)
    person(ctx, lerp(100, 260, ease(t/S.dur)), GY + 30, 460, t=t, expr="worried", walk=t, look=0.7, **MAYA)

def S_writes(ctx, t, S):
    tower(ctx, t)
    reveal = clamp((t - 0.8)/(S.dur - 1.2))
    mirrored_text(ctx, "DON'T", 540, GY - 400, 74, reveal=min(1, reveal*2))
    mirrored_text(ctx, "LOOK", 540, GY - 290, 74, reveal=clamp(reveal*2 - 1))
    # the shadow's finger moves along the glass
    fx = lerp(660, 420, (reveal*2) % 1 if reveal < 1 else 1); fy = GY - 440 if reveal < 0.5 else GY - 320
    runaway(ctx, 860, GY + 30, 360, t, look=(-1, -0.3), eyes=1.0)
    if reveal < 1:
        ctx.set_source_rgba(0.08, 0.07, 0.12, 1); ctx.set_line_width(22); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(800, GY - 230); ctx.line_to(fx, fy); ctx.stroke()
    person(ctx, 180, GY + 30, 440, t=t, expr="surprised", look=0.7, **MAYA)

def S_dontlook(ctx, t, S):
    tower(ctx, t)
    mirrored_text(ctx, "DON'T", 540, GY - 400, 74); mirrored_text(ctx, "LOOK", 540, GY - 290, 74)
    runaway(ctx, 860, GY + 30, 360, t, look=(-1, 0), eyes=1.0)
    person(ctx, 180, GY + 30, 440, t=t, expr="worried", look=0.7, **MAYA)

def S_looked(ctx, t, S):
    wipe = ease((t - 0.4)/0.9)
    tower(ctx, t, glass_dust=1 - wipe)
    if wipe < 1:
        mirrored_text(ctx, "DON'T", 540, GY - 400, 74, alpha=1 - wipe); mirrored_text(ctx, "LOOK", 540, GY - 290, 74, alpha=1 - wipe)
    person(ctx, 470, GY + 30, 520, t=t, expr="neutral", arms=("down", "up") if t < 1.4 else "down", look=0.3, **MAYA)

def S_future(ctx, t, S):
    tower(ctx, t, glass_dust=0)
    # the picture behind the glass: grown-up Maya, crying
    ctx.save(); rrect(ctx, 395, GY - 545, 290, 390, 8); ctx.clip()
    col(ctx, "#cdbfa6"); ctx.paint()
    person(ctx, 540, GY - 150, 360, t=t, expr="cry", arms="face", **MAYA)
    ctx.restore()
    g = cairo.RadialGradient(540, GY - 350, 20, 540, GY - 350, 400); g.add_color_stop_rgba(0, 1, 0.95, 0.8, 0.25); g.add_color_stop_rgba(1, 1, 0.95, 0.8, 0)
    ctx.set_source(g); ctx.paint()
    if t > S.dur*0.35: tag(ctx, 540, GY - 620, "10 YEARS FROM NOW", 44, bg="#1d1d28", fg="#ffffff", pop=ease_out_back((t - S.dur*0.35)/0.3))
    person(ctx, 170, GY + 30, 440, t=t, expr="surprised", look=0.8, **MAYA)

V = VOICE
scenes = [
    Scene("In this town, your shadow shows your future. Last night, mine ran away.", S_open, zoom=1.0),
    Scene("So I grabbed my coat and followed it.", S_follow),
    Scene("It only ran through the light. Lamp to lamp. Like it was scared of the dark.", S_lamps),
    Scene("Then someone grabbed my shoulder. Mr. Okafor, the lamplighter.", S_grab, zoom=1.0),
    Scene([("A shadow that runs away has seen something that frightened it.", OKAFOR_V)], S_warn, zoom=1.0),
    Scene([("If it isn't back by the fourth sunrise, it's gone. Forever.", OKAFOR_V)], S_sunrises, zoom=1.0, pad=0.6),
    Scene("When I turned around, my shadow was waiting at the end of the street. Like it wanted me to follow.", S_waiting),
    Scene("It led me all the way to the old clock tower.", S_tower, zoom=1.0),
    Scene("And on the dusty glass, it wrote something. Backwards.", S_writes, zoom=1.0, pad=0.8),
    Scene("Don't look.", S_dontlook, zoom=1.0, cam=(1.0, 1.1), pad=0.5),
    Scene("So of course, I looked.", S_looked, zoom=1.0, pad=0.6),
    Scene("Behind the glass was a picture of me, ten years from now. And I was crying.", S_future, zoom=1.0, cam=(1.0, 1.12), pad=1.0),
]

if __name__ == "__main__":
    out = os.path.join(VIDEOS, "s01_lost_shadow_p2.mp4")
    print(build(scenes, out, V, chords=[[57, 60, 64], [53, 57, 60], [50, 53, 57], [52, 56, 59]], bpm=68))
