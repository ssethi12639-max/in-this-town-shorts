import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine")); sys.path.insert(0, HERE)
from engine import *
from cast import *
from part1 import GY, runaway, lamp, night_street   # same look as Parts 1-2
from part2 import tower

NANI_V = "bf_emma"

def nani_room(ctx, t, lamp_on=True):
    room(ctx, wall="#3b3358", floor="#5a4636", floor_y=GY + 10, window=True, night=True)
    # a small bedside lamp makes a warm pool of light
    col(ctx, "#2b2438"); rrect(ctx, 820, GY - 160, 150, 170, 10); ctx.fill()
    col(ctx, "#e8c37a"); ctx.move_to(845, GY - 270); ctx.line_to(945, GY - 270); ctx.line_to(925, GY - 190); ctx.line_to(865, GY - 190); ctx.close_path(); ctx.fill()
    if lamp_on:
        g = cairo.RadialGradient(895, GY - 230, 10, 895, GY - 230, 520)
        g.add_color_stop_rgba(0, 1, 0.85, 0.5, 0.45); g.add_color_stop_rgba(1, 1, 0.85, 0.5, 0)
        ctx.set_source(g); ctx.paint()

def picture(ctx, t, clear=0.0, item_reveal=0.0):
    """The picture behind the tower glass: grown-up Maya crying, holding something blurry, with clapping hands around her."""
    ctx.save(); rrect(ctx, 395, GY - 545, 290, 390, 8); ctx.clip()
    col(ctx, "#cdbfa6"); ctx.paint()
    if item_reveal > 0:   # a crowd's applause: little raised hands at the bottom
        for i in range(9):
            x = 410 + i*33; y = GY - 170 + 12*math.sin(t*9 + i)
            ctx.set_source_rgba(0.45, 0.35, 0.3, 0.7*item_reveal); ellipse(ctx, x, y, 11, 15); ctx.fill()
    person(ctx, 540, GY - 150, 360, t=t, expr="cry" if clear < 0.5 else "happy", arms=("face", "up") if item_reveal > 0 else "face", **MAYA)
    if item_reveal > 0:   # something held up high: too blurry to tell what
        for r, a in ((46, 0.25), (34, 0.35), (22, 0.5)):
            ctx.set_source_rgba(1, 0.85, 0.35, a*item_reveal); ctx.arc(612, GY - 470, r, 0, 6.3); ctx.fill()
    ctx.restore()

def thought_lines(ctx, t, n_max, start=0.4, every=0.35):
    """The same sentence, repeated and piling up around Maya."""
    spots = [(540, 300), (540, 440), (540, 580), (540, 720)]
    for i, (x, y) in enumerate(spots[:n_max]):
        p = ease_out_back((t - start - i*every)/0.3)
        if p > 0: speech(ctx, x, y, "I'll never be good at anything", 48 if i == 0 else 42, pop=p)

# ---------------------------------------------------------------- scenes
def S_open(ctx, t, S):
    tower(ctx, t, glass_dust=0)
    picture(ctx, t)
    person(ctx, 170, GY + 30, 440, t=t, expr="worried", look=0.8, **MAYA)
    runaway(ctx, 900, GY + 30, 300, t, look=(-1, -0.3), eyes=1.0)

def S_home(ctx, t, S):
    nani_room(ctx, t, lamp_on=t > 1.0)
    x = lerp(-120, 330, ease(t/(S.dur*0.7)))
    person(ctx, x, GY + 20, 480, t=t, expr="worried", walk=t if t < S.dur*0.7 else 0, look=0.7, **MAYA)
    person(ctx, 720, GY + 20, 620, t=t, expr="surprised" if t > 1.0 else "closed", look=-0.6, **NANI)

def S_nani_says(ctx, t, S):
    nani_room(ctx, t)
    talking = any(w[1] <= t < w[2] for w in S.wt)
    person(ctx, 330, GY + 20, 480, t=t, expr="worried", look=0.7, **MAYA)
    person(ctx, 720, GY + 20, 620, t=t, expr="neutral", talking=talking, look=-0.6, arms=("out", "down"), **NANI)

def S_froze(ctx, t, S):
    nani_room(ctx, t)
    person(ctx, 540, GY + 20, 560, t=t, expr="surprised", look=0.0, **MAYA)

def S_fear(ctx, t, S):
    nani_room(ctx, t)
    ctx.set_source_rgba(0.05, 0.04, 0.1, 0.45*clamp(t/0.8)); ctx.paint()
    person(ctx, 540, GY + 20, 560, t=t, expr="sad", arms="face", **MAYA)
    thought_lines(ctx, t, 4, start=0.3, every=0.45)

def S_showing(ctx, t, S):
    nani_room(ctx, t)
    person(ctx, 330, GY + 20, 480, t=t, expr="worried", look=0.7, **MAYA)
    # the runaway shadow, outside the window, looking in
    ctx.save(); rrect(ctx, 660, 380, 260, 320, 10); ctx.clip()
    runaway(ctx, 790, 760, 300, t, look=(-1, 0), eyes=1.0)
    ctx.restore()
    if t > S.dur*0.5: tag(ctx, 790, 300, "FEAR", 56, bg="#1d1d28", fg="#ffffff", pop=ease_out_back((t - S.dur*0.5)/0.3))

def S_protect(ctx, t, S):
    nani_room(ctx, t)
    person(ctx, 330, GY + 20, 480, t=t, expr="sad", look=0.7, **MAYA)
    person(ctx, 720, GY + 20, 620, t=t, expr="smile", look=-0.6, arms=("out", "down"), **NANI)
    ctx.save(); rrect(ctx, 660, 380, 260, 320, 10); ctx.clip()
    runaway(ctx, 790 + t*60, 760, 300, t, look=(1, 0), walk=t*2, eyes=1.0)
    ctx.restore()

def S_together(ctx, t, S):
    tower(ctx, t, glass_dust=0)
    picture(ctx, t)
    person(ctx, lerp(80, 170, ease(t/S.dur)), GY + 30, 440, t=t, expr="worried", walk=t if t < S.dur*0.8 else 0, look=0.8, **MAYA)
    person(ctx, lerp(820, 880, ease(t/S.dur)), GY + 30, 560, t=t, expr="neutral", look=-0.8, **NANI)

def S_not_sad(ctx, t, S):
    tower(ctx, t, glass_dust=0)
    picture(ctx, t, item_reveal=clamp((t - 0.6)/1.0))
    talking = any(w[1] <= t < w[2] for w in S.wt)
    person(ctx, 170, GY + 30, 440, t=t, expr="surprised", look=0.8, **MAYA)
    person(ctx, 880, GY + 30, 560, t=t, expr="smile", talking=talking, look=-0.8, arms=("out", "down"), **NANI)

def S_blurry(ctx, t, S):
    tower(ctx, t, glass_dust=0)
    picture(ctx, t, item_reveal=1.0)
    for i, word in enumerate(("A trophy?", "A paintbrush?", "A crowd?")):
        p = ease_out_back((t - 0.5 - i*0.8)/0.3)
        if p > 0: tag(ctx, 540, 330 + i*110, word, 46, pop=p)
    person(ctx, 170, GY + 30, 440, t=t, expr="happy" if t > S.dur*0.6 else "surprised", look=0.8, **MAYA)
    person(ctx, 880, GY + 30, 560, t=t, expr="smile", look=-0.8, **NANI)

def S_bell(ctx, t, S):
    tower(ctx, t, glass_dust=0)
    picture(ctx, t, item_reveal=1.0)
    ring = abs(math.sin(t*6))*clamp(1 - t/S.dur)
    for r in (180, 240, 300):
        ctx.set_source_rgba(1, 1, 1, 0.25*ring); ctx.set_line_width(6); ctx.arc(540, 160, r + 30*ring, 0, 6.3); ctx.stroke()
    person(ctx, 170, GY + 30, 440, t=t, expr="surprised", look=0.8, **MAYA)
    person(ctx, 880, GY + 30, 560, t=t, expr="worried", look=-0.8, **NANI)
    if t > 0.8: tag(ctx, 540, 420, "NIGHT 3", 60, bg="#1d1d28", fg="#ffffff", pop=ease_out_back((t - 0.8)/0.3))

def S_fading(ctx, t, S):
    night_street(ctx, t, lamps=(540,))
    fade = lerp(0.85, 0.25, ease(t/S.dur))
    runaway(ctx, 540, GY + 30, 360, t, look=(0, 0.2), eyes=fade, alpha=fade)
    # three suns gone, one left
    for i in range(4):
        x = 300 + i*160; gone = i < 3
        ctx.save(); ctx.translate(x, 150)
        sun(ctx, 0, 0, 42, "#8a8aa0" if gone else "#ffcf4a", glow=not gone)
        if gone:
            ctx.set_source_rgba(0.9, 0.2, 0.2, 1); ctx.set_line_width(10); ctx.move_to(-45, -45); ctx.line_to(45, 45); ctx.stroke()
        ctx.restore()

V = VOICE
scenes = [
    Scene("In this town, your shadow shows your future. Mine ran away, and I saw why.", S_open, zoom=1.0),
    Scene("I ran all the way home and woke up Nani.", S_home, zoom=1.0),
    Scene([("Shadows only run from one thing, Maya. When you decide your future before you've lived it.", NANI_V)], S_nani_says, zoom=1.0),
    Scene("And I froze. Because every single day, I told myself the same thing.", S_froze, cam=(1.0, 1.1)),
    Scene("I'll never be good at anything.", S_fear, zoom=1.0, pad=0.5),
    Scene("My shadow wasn't showing my future. It was showing my fear.", S_showing, zoom=1.0),
    Scene("And it ran away, so I'd stop believing it.", S_protect, zoom=1.0),
    Scene("So I took Nani to the clock tower. She looked at the picture. Really looked.", S_together, zoom=1.0),
    Scene([("Those aren't sad tears, sweetheart.", NANI_V)], S_not_sad, zoom=1.0, cam=(1.0, 1.1), pad=0.5),
    Scene("Future me was holding something up. A trophy? A paintbrush? It was too blurry to tell.", S_blurry, zoom=1.0),
    Scene("Then the clock struck. It was the third night.", S_bell, zoom=1.0),
    Scene("At sunrise, my shadow would be gone forever. And it was already fading.", S_fading, zoom=1.0, cam=(1.0, 1.12), pad=1.0),
]

if __name__ == "__main__":
    out = os.path.join(VIDEOS, "s01_lost_shadow_p3.mp4")
    print(build(scenes, out, V, chords=[[57, 60, 64], [53, 57, 60], [50, 53, 57], [52, 56, 59]], bpm=68))
