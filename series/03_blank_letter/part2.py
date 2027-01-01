"""Series 03 (The Blank Letter), Part 2: "The post office". Original 2D style (engine.py), soft pad music, narrator af_heart."""
import os, sys, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine")); sys.path.insert(0, HERE)
from engine import *
from cast import *
from part1 import GY, envelope, letter_page, sunny_street, bedroom, door, sfx_knock, WARN

GOOD = ("Good. Now go to", "the post office", "before six.")

# ---------------------------------------------------------------- sets
def doorstep(ctx, t, morning=1.0):
    sky(ctx, "#ffd9b0", "#fff1dc"); sun(ctx, 860, 420, 70)
    col(ctx, "#e9d3b4"); ctx.rectangle(0, 0, W, GY); ctx.fill()                           # house wall
    col(ctx, "#4b3a2c"); rrect(ctx, 330, GY - 700, 420, 720, 12); ctx.fill()
    col(ctx, "#7a5a3e"); rrect(ctx, 350, GY - 680, 380, 680, 8); ctx.fill()
    col(ctx, "#ffd35c"); ctx.arc(690, GY - 340, 14, 0, 6.3); ctx.fill()
    col(ctx, "#b98b5e"); ctx.rectangle(0, GY, W, H - GY); ctx.fill()
    col(ctx, "#8e6844"); rrect(ctx, 300, GY - 6, 480, 60, 10); ctx.fill()                 # step
    col(ctx, "#6a9c5b"); ellipse(ctx, 120, GY - 40, 120, 90); ctx.fill(); ellipse(ctx, 960, GY - 40, 120, 90); ctx.fill()

def post_office(ctx, t, lamp=1.0):
    col(ctx, "#c9a27a"); ctx.paint()
    # pigeonhole shelves full of envelopes
    col(ctx, "#6b4a30"); rrect(ctx, 60, 260, 960, 760, 14); ctx.fill()
    rnd = np.random.default_rng(8)
    for r in range(7):
        for c in range(8):
            x, y = 80 + c*118, 280 + r*104
            col(ctx, "#4e3421"); ctx.rectangle(x, y, 108, 94); ctx.fill()
            if rnd.random() < 0.85:
                tilt = (rnd.random() - 0.5)*0.2; seal = ["#c0392b", "#2a9d8f", "#8e44ad", "#d4a017"][int(rnd.integers(0, 4))]
                envelope(ctx, x + 54, y + 60, 84, rot=tilt, seal=seal)
    col(ctx, "#a07850"); ctx.rectangle(0, GY - 300, W, H); ctx.fill()               # floor behind the counter
    # hanging lamp
    col(ctx, "#2a2433"); ctx.rectangle(537, 0, 6, 140); ctx.fill()
    col(ctx, "#e9b44c"); ctx.move_to(470, 200); ctx.line_to(610, 200); ctx.line_to(570, 140); ctx.line_to(510, 140); ctx.close_path(); ctx.fill()
    g = cairo.RadialGradient(540, 230, 10, 540, 230, 620); g.add_color_stop_rgba(0, 1, 0.9, 0.6, 0.35*lamp); g.add_color_stop_rgba(1, 1, 0.9, 0.6, 0)
    ctx.set_source(g); ctx.paint()
    # sign
    col(ctx, "#2c2433"); rrect(ctx, 330, 160, 420, 80, 12); ctx.fill()
    text(ctx, "POST OFFICE", 540, 214, 46, "#f6eedc")

def counter(ctx):
    col(ctx, "#8a5a3c"); rrect(ctx, 0, GY - 300, W, 60, 8); ctx.fill()
    col(ctx, "#6a442c"); ctx.rectangle(0, GY - 240, W, H); ctx.fill()
    col(ctx, "#5a3a24"); ctx.rectangle(0, GY - 240, W, 14); ctx.fill()

def clock_tag(ctx, t, s, x=880, y=380):
    tag(ctx, x, y, s, 50, bg="#1d1d28", fg="#ffffff", pop=ease_out_back(clamp(t/0.3)))

# ---------------------------------------------------------------- scenes
def S_open(ctx, t, S):
    bedroom(ctx, t, 0.6)
    ctx.set_source_rgba(0, 0, 0, 0.45); ctx.paint()
    z = 1 + 0.05*t
    ctx.save(); ctx.translate(540, 860); ctx.scale(z, z)
    letter_page(ctx, 0, 0, 620, rot=-0.03, lines=WARN, ink_n=1 + 18*clamp((t - S.dur*0.55)/1.2), size=86, glow=0.8)
    ctx.restore()

def S_hold(ctx, t, S):
    room(ctx, wall="#24213a", floor="#1a1729", floor_y=GY, window=False)
    knock = clamp(1 - abs((t % 1.6) - 0.3)/0.5) if t < S.dur*0.7 else 0
    door(ctx, 700, GY, knock_k=knock, light_under=clamp(1.2 - t/max(1, S.dur)))
    person(ctx, 260, GY + 10, 560, t=t, expr="worried", look=0.8, arms=("down", "up"), **RIYA)
    letter_page(ctx, 345, GY - 300, 110, rot=0.3, lines=WARN, size=16)
    if knock > 0.6: text(ctx, "KNOCK", 700, 420, 72, "#ffffff", stroke="#1d1d28", stroke_w=10)

def S_stopped(ctx, t, S):
    room(ctx, wall="#24213a", floor="#1a1729", floor_y=GY, window=False)
    door(ctx, 700, GY, light_under=clamp(0.4 - t/2))
    person(ctx, 260, GY + 10, 560, t=t, expr="worried" if t < S.dur*0.6 else "neutral", look=0.8, **RIYA)
    if t > S.dur*0.4:
        a = clamp((t - S.dur*0.4)/0.4); ctx.save(); ctx.push_group(); text(ctx, "silence", 700, 460, 54, "#b8b3d6"); ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def S_morning(ctx, t, S):
    doorstep(ctx, t)
    envelope(ctx, 540, GY + 14, 190, rot=0.08)
    x = lerp(140, 300, ease(clamp(t/1.2)))
    person(ctx, x, GY + 10, 600, t=t, expr="surprised" if t > 1.0 else "neutral", look=0.6, walk=t if t < 1.2 else 0, **RIYA)
    clock_tag(ctx, t, "7:00 AM")

def S_older(ctx, t, S):
    doorstep(ctx, t); ctx.set_source_rgba(0, 0, 0, 0.35); ctx.paint()
    letter_page(ctx, 540, 860, 620, rot=0.02, lines=GOOD, ink_n=None if t > 0.2 else 0, size=68)
    if t > S.dur*0.5: tag(ctx, 540, 1370, "my handwriting, but older", 46, pop=ease_out_back((t - S.dur*0.5)/0.3))

def S_good(ctx, t, S):
    doorstep(ctx, t); ctx.set_source_rgba(0, 0, 0, 0.45); ctx.paint()
    z = 1 + 0.06*t
    ctx.save(); ctx.translate(540, 860); ctx.scale(z, z)
    letter_page(ctx, 0, 0, 660, rot=0.02, lines=GOOD, size=72, glow=0.5)
    ctx.restore()

def S_run(ctx, t, S):
    sunny_street(ctx, t)
    x = lerp(-100, 1180, t/max(1, S.dur))
    person(ctx, x, GY + 10, 560, t=t, expr="worried", walk=t*1.8, arms=("up", "down"), **RIYA)
    clock_tag(ctx, t, "5:52 PM")

def S_office(ctx, t, S):
    post_office(ctx, t)
    person(ctx, 700, GY - 250, 560, t=t, expr="smile", look=-0.5, **MRS_LIN)
    counter(ctx)
    person(ctx, 300, GY + 10, 540, t=t, expr="neutral", look=0.6, **RIYA)
    if t > S.dur*0.55: tag(ctx, 860, 520, "Mrs. Lin", 46, pop=ease_out_back((t - S.dur*0.55)/0.3))

def S_explain(ctx, t, S):
    post_office(ctx, t)
    person(ctx, 640, GY - 250, 680, t=t, expr="smile", talking=True, arms=("out", "down"), look=-0.4, **MRS_LIN)
    counter(ctx)
    person(ctx, 230, GY + 10, 520, t=t, expr="surprised", look=0.6, **RIYA)
    letter_page(ctx, 470, GY - 330, 160, rot=-0.2)

def S_ask(ctx, t, S):
    post_office(ctx, t)
    person(ctx, 720, GY - 250, 620, t=t, expr="neutral", look=-0.4, **MRS_LIN)
    counter(ctx)
    person(ctx, 320, GY + 10, 600, t=t, expr="worried", talking=True, look=0.6, arms=("down", "up"), **RIYA)
    speech(ctx, 360, 520, "Who knocked?", 50, pop=ease_out_back(clamp(t/0.3)))

def S_quiet(ctx, t, S):
    post_office(ctx, t, lamp=0.6)
    ctx.set_source_rgba(0, 0, 0, 0.25*clamp(t/1.0)); ctx.paint()
    person(ctx, 480, GY - 250, 760, t=t, expr="sad", look=0.3, **MRS_LIN)
    counter(ctx)
    k = ease(clamp((t - S.dur*0.35)/0.6))
    if k > 0: envelope(ctx, 760, lerp(GY - 200, GY - 330, k), 240*k, rot=-0.12, paper="#e6d4a2", seal="#7a5a3e")

def S_reveal(ctx, t, S):
    post_office(ctx, t, lamp=0.5); counter(ctx)
    ctx.set_source_rgba(0, 0, 0, 0.35); ctx.paint()
    z = 1 + 0.07*t
    ctx.save(); ctx.translate(540, 900); ctx.scale(z, z); ctx.translate(-540, -900)
    person(ctx, 540, GY + 200, 1000, t=t, expr="sad", look=0.0, talking=t < S.dur - 1.6, **MRS_LIN)
    ctx.restore()
    letter_page(ctx, 830, 1380, 240, rot=0.18, back=True)    # her old blank letter, yellowed
    ctx.set_source_rgba(0.9, 0.8, 0.5, 0.18); ctx.rectangle(710, 1220, 240, 320); ctx.fill()

scenes = [
    Scene("In this town, your future self writes you a letter. Mine was blank, until midnight.", S_open, zoom=1.0, pad=0.3),
    Scene("Someone was knocking. I didn't open the door. I just held my breath.", S_hold, zoom=1.0, sfx=[(0.3, sfx_knock(), 0.35), (1.9, sfx_knock(2), 0.3)]),
    Scene("After a while, the knocking stopped.", S_stopped, zoom=1.0, pad=0.7),
    Scene("In the morning, there was a second envelope on the doorstep.", S_morning, zoom=1.0),
    Scene("It was my handwriting. But older. Shakier.", S_older, zoom=1.0, pad=0.5),
    Scene("It said: Good. Now go to the post office before six.", S_good, zoom=1.0, pad=0.4),
    Scene("So I ran.", S_run, zoom=1.0, pad=0.5),
    Scene("The post office is tiny. Shelves of envelopes, one for every kid in town. And Mrs. Lin, who has run it forever.", S_office, zoom=1.0),
    Scene([("Blank letters come when a future isn't decided yet.", LIN_V), ("Your future self didn't know what to tell you.", LIN_V)], S_explain, zoom=1.0),
    Scene("Then who knocked on my door last night?", S_ask, zoom=1.0, pad=0.5),
    Scene("Mrs. Lin went very quiet. Then she pulled out an old, yellow envelope.", S_quiet, zoom=1.0),
    Scene([("The last kid who got a blank letter, sixty years ago…", LIN_V), ("was me.", LIN_V)], S_reveal, zoom=1.0, pad=1.6, sfx=[(0.2, sfx_shimmer(2.0), 0.18)]),
]

if __name__ == "__main__":
    out = os.path.join(VIDEOS, "s03_blank_letter_p2.mp4")
    print(build(scenes, out, VOICE, chords=[[57, 60, 64], [53, 57, 60], [50, 53, 57], [52, 56, 59]], bpm=68))
