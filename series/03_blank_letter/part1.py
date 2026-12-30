"""Series 03 (The Blank Letter), Part 1: "Mine was blank". Original 2D style (engine.py), soft pad music, narrator af_heart."""
import os, sys, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine")); sys.path.insert(0, HERE)
from engine import *
from cast import *

GY = 1180
SERIF_F = "Playfair Display"

# ---------------------------------------------------------------- series helpers
def envelope(ctx, x, y, w, rot=0.0, open_k=0.0, seal="#c0392b", paper="#f6eedc", alpha=1.0):
    """A cream envelope centred at (x, y); open_k lifts the flap."""
    h = w*0.62
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    ctx.set_source_rgba(0, 0, 0, 0.18*alpha); rrect(ctx, -w/2 + 6, -h/2 + 10, w, h, 10); ctx.fill()
    ctx.set_source_rgba(*hexc(paper, alpha)); rrect(ctx, -w/2, -h/2, w, h, 10); ctx.fill()
    ctx.set_source_rgba(*hexc("#e2d5b8", alpha)); ctx.set_line_width(4)
    ctx.move_to(-w/2, h/2); ctx.line_to(0, h*0.02); ctx.line_to(w/2, h/2); ctx.stroke()
    fy = -h/2 - (h*0.9)*open_k
    ctx.set_source_rgba(*hexc("#ece1c8", alpha)); ctx.move_to(-w/2, -h/2); ctx.line_to(0, lerp(h*0.12, fy, open_k)); ctx.line_to(w/2, -h/2); ctx.close_path(); ctx.fill()
    if open_k < 0.3:
        ctx.set_source_rgba(*hexc(seal, alpha)); ctx.arc(0, h*0.1, w*0.08, 0, 6.3); ctx.fill()
    ctx.restore()

def letter_page(ctx, x, y, w, rot=0.0, lines=(), ink_n=None, back=False, size=60, glow=0.0):
    """A sheet of writing paper. lines: handwritten text; ink_n: how many characters have appeared so far."""
    h = w*1.32
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    if glow > 0:
        g = cairo.RadialGradient(0, 0, 20, 0, 0, w*1.1); g.add_color_stop_rgba(0, 1, 0.9, 0.6, 0.55*glow); g.add_color_stop_rgba(1, 1, 0.9, 0.6, 0)
        ctx.set_source(g); ctx.arc(0, 0, w*1.1, 0, 6.3); ctx.fill()
    ctx.set_source_rgba(0, 0, 0, 0.2); rrect(ctx, -w/2 + 8, -h/2 + 12, w, h, 8); ctx.fill()
    col(ctx, "#f2ead6" if back else "#fbf6ea"); rrect(ctx, -w/2, -h/2, w, h, 8); ctx.fill()
    ctx.set_source_rgba(0.55, 0.65, 0.85, 0.35); ctx.set_line_width(2)
    for i in range(1, 12):
        yy = -h/2 + i*h/12; ctx.move_to(-w/2 + 30, yy); ctx.line_to(w/2 - 30, yy); ctx.stroke()
    n = 10**9 if ink_n is None else int(ink_n)
    yy = -h/2 + h/12*2.6
    for L in lines:
        shown = L[:max(0, n)]; n -= len(L)
        if shown:
            ctx.save(); ctx.rotate(-0.03)
            ctx.select_font_face(SERIF_F, cairo.FONT_SLANT_ITALIC, cairo.FONT_WEIGHT_NORMAL); ctx.set_font_size(size)
            ctx.move_to(-w/2 + 50, yy); ctx.text_path(shown); col(ctx, "#1d2a55"); ctx.fill()
            ctx.restore()
        yy += h/12*1.6
    ctx.restore()

def sunny_street(ctx, t):
    sky(ctx, "#8fd0f5", "#fde8c8"); sun(ctx, 880, 330, 75)
    town(ctx, GY, base="#9fc4b8", window="#fff1c4", roof="#4f7f78", lit=0.3, seed=41)
    ground(ctx, GY, "#d8cbb5", "#e8dcc6")

def living_room(ctx, t, night=False):
    room(ctx, wall="#e9d3b4" if not night else "#3a3656", floor="#a9774f" if not night else "#2b2740", floor_y=GY, window=True, night=night)
    # bunting
    if not night:
        for i in range(9):
            x = 60 + i*120; col(ctx, ["#ff6b6b", "#ffd35c", "#5fc9a8"][i % 3])
            ctx.move_to(x, 230); ctx.line_to(x + 100, 230); ctx.line_to(x + 50, 300); ctx.close_path(); ctx.fill()

def bedroom(ctx, t, lamp_k=1.0):
    room(ctx, wall="#2e2b4a", floor="#221f36", floor_y=GY, window=False)
    col(ctx, "#d9d2c0"); rrect(ctx, 600, 300, 380, 440, 18); ctx.fill()
    col(ctx, "#0b1030"); rrect(ctx, 620, 320, 340, 400, 10); ctx.fill()
    ctx.save(); rrect(ctx, 620, 320, 340, 400, 10); ctx.clip(); stars(ctx, t, n=14, seed=8); moon(ctx, 880, 400, 40, "#0b1030"); ctx.restore()
    col(ctx, "#d9d2c0"); ctx.rectangle(785, 320, 10, 400); ctx.fill()
    # bed and desk lamp
    col(ctx, "#4a3f6e"); rrect(ctx, 30, GY - 170, 330, 170, 20); ctx.fill(); col(ctx, "#ece6f5"); rrect(ctx, 50, GY - 210, 130, 60, 22); ctx.fill()
    g = cairo.RadialGradient(470, 760, 10, 470, 760, 620); g.add_color_stop_rgba(0, 1, 0.86, 0.55, 0.55*lamp_k); g.add_color_stop_rgba(1, 1, 0.86, 0.55, 0)
    ctx.set_source(g); ctx.paint()
    col(ctx, "#3a3346"); ctx.rectangle(440, 760, 14, 300); ctx.fill(); col(ctx, "#ffcf7a"); ctx.move_to(380, 770); ctx.line_to(520, 770); ctx.line_to(480, 690); ctx.line_to(420, 690); ctx.close_path(); ctx.fill()

def wall_clock(ctx, x, y, r, minutes):
    col(ctx, "#f3ecdc"); ctx.arc(x, y, r, 0, 6.3); ctx.fill(); col(ctx, "#2a2433"); ctx.set_line_width(8); ctx.arc(x, y, r, 0, 6.3); ctx.stroke()
    for i in range(12):
        a = i/12*6.283; ctx.set_line_width(5); ctx.move_to(x + math.sin(a)*r*0.8, y - math.cos(a)*r*0.8); ctx.line_to(x + math.sin(a)*r*0.92, y - math.cos(a)*r*0.92); ctx.stroke()
    am, ah = (minutes % 60)/60*6.283, (minutes/60 % 12)/12*6.283
    ctx.set_line_width(12); ctx.move_to(x, y); ctx.line_to(x + math.sin(ah)*r*0.5, y - math.cos(ah)*r*0.5); ctx.stroke()
    ctx.set_line_width(7); ctx.move_to(x, y); ctx.line_to(x + math.sin(am)*r*0.8, y - math.cos(am)*r*0.8); ctx.stroke()

def door(ctx, x, y, w=330, h=640, knock_k=0.0, light_under=0.0):
    sh = math.sin(knock_k*60)*6*knock_k
    col(ctx, "#4b3a2c"); rrect(ctx, x - w/2 - 18, y - h - 18, w + 36, h + 18, 10); ctx.fill()
    col(ctx, "#7a5a3e"); rrect(ctx, x - w/2 + sh, y - h, w, h, 8); ctx.fill()
    col(ctx, "#6a4c33")
    for (px, py) in ((-w/4, -h*0.75), (w/4, -h*0.75), (-w/4, -h*0.32), (w/4, -h*0.32)):
        rrect(ctx, x + px - w*0.18 + sh, y + py - h*0.17, w*0.36, h*0.34, 8); ctx.fill()
    col(ctx, "#ffd35c"); ctx.arc(x + w*0.36 + sh, y - h*0.48, 13, 0, 6.3); ctx.fill()
    if light_under > 0:
        g = cairo.LinearGradient(0, y - 4, 0, y + 90); g.add_color_stop_rgba(0, 1, 0.9, 0.7, 0.7*light_under); g.add_color_stop_rgba(1, 1, 0.9, 0.7, 0)
        ctx.set_source(g); ctx.rectangle(x - w/2, y - 4, w, 94); ctx.fill()
        ctx.set_source_rgba(0.02, 0.02, 0.05, 0.9*light_under)
        for dx in (-50, 40): ctx.rectangle(x + dx, y - 4, 36, 22); ctx.fill()     # two feet blocking the light

def sfx_knock(n=3, gap=0.42):
    out = np.zeros(int(SR*(gap*n + 0.4)))
    rnd = np.random.default_rng(3)
    for i in range(n):
        k = int(SR*0.18); tt = np.arange(k)/SR
        s = (np.sin(2*np.pi*95*tt) + 0.6*np.sin(2*np.pi*180*tt) + 0.35*rnd.normal(0, 1, k))*np.exp(-tt*38)
        o = int(SR*gap*i); out[o:o + k] += s*0.9
    return out

# ---------------------------------------------------------------- scenes
def S_rule(ctx, t, S):
    sunny_street(ctx, t)
    person(ctx, 540, GY + 10, 620, t=t, expr="happy", look=-0.2, arms=("down", "up"), **DEV)
    k = ease_out_back(clamp((t - 0.3)/0.9))
    envelope(ctx, lerp(980, 700, k), lerp(380, 700, k), 220*max(0.2, k), rot=lerp(0.6, -0.12, k))
    if t > 1.4: tag(ctx, 540, 360, "From: YOU, years from now", 44, pop=ease_out_back((t - 1.4)/0.3))

def S_dev(ctx, t, S):
    sunny_street(ctx, t)
    person(ctx, 360, GY + 10, 640, t=t, expr="laugh" if t > 1.2 else "happy", arms=("down", "up"), **DEV)
    letter_page(ctx, 760, 760, 330, rot=0.06, lines=("Say yes", "to the", "drums."), size=58)
    # drumsticks
    if t > 1.0:
        for s in (-1, 1):
            ctx.save(); ctx.translate(250 + s*60, 360); ctx.rotate(s*0.5 + math.sin(t*12)*0.2)
            col(ctx, "#d9a35a"); rrect(ctx, -8, -90, 16, 180, 8); ctx.fill(); ctx.restore()

def S_lake(ctx, t, S):
    sky(ctx, "#a8dcf2", "#fdf0d8"); hill(ctx, "#7fbf8a", 950)
    col(ctx, "#4f9fcf"); ellipse(ctx, 540, GY + 80, 620, 120); ctx.fill()
    ground(ctx, GY + 150, "#7fbf8a")
    person(ctx, 360, GY + 10, 600, t=t, expr="worried" if t < 1.2 else "smile", look=0.5, body=TOWNSFOLK[1], hair="#2a1a12", hair_style="long", legs="#3a3a4a")
    letter_page(ctx, 770, 700, 300, rot=-0.05, lines=("Don't be", "scared of", "the lake."), size=52)

def S_envelopes(ctx, t, S):
    sky(ctx, "#f7c9a8", "#fde8c8")
    rnd = np.random.default_rng(4)
    for i, (x, y, s, r) in enumerate(rnd.random((14, 4))):
        yy = (y*1700 - t*120*(0.5 + s)) % 1700 - 100
        envelope(ctx, 80 + x*920, yy, 140 + 120*s, rot=(r - 0.5)*0.8 + math.sin(t + i)*0.1, seal=["#c0392b", "#2a9d8f", "#8e44ad", "#d4a017"][i % 4])
    if t > 0.6: tag(ctx, 540, 900, "everyone's future", 60, pop=ease_out_back((t - 0.6)/0.3))

def S_birthday(ctx, t, S):
    living_room(ctx, t)
    col(ctx, "#8a5a3c"); rrect(ctx, 300, GY - 260, 480, 40, 10); ctx.fill(); col(ctx, "#6a442c"); ctx.rectangle(330, GY - 220, 30, 220); ctx.rectangle(720, GY - 220, 30, 220); ctx.fill()
    col(ctx, "#f5d1e0"); rrect(ctx, 470, GY - 360, 150, 100, 14); ctx.fill()           # cake
    for i in range(3):
        col(ctx, "#ffd35c"); ctx.rectangle(500 + i*40, GY - 400, 8, 40); ctx.fill()
        ctx.set_source_rgba(1, 0.7, 0.2, 0.8); ellipse(ctx, 504 + i*40, GY - 410 + math.sin(t*9 + i)*2, 7, 12); ctx.fill()
    person(ctx, 850, GY + 10, 700, t=t, expr="happy", look=-0.6, **MUM)
    person(ctx, 160, GY + 10, 560, t=t, expr="happy", look=0.6, **DEV)
    person(ctx, 520, GY + 10, 600, t=t, expr="smile", arms=("down", "up"), **RIYA)
    envelope(ctx, 620, GY - 520, 170, rot=-0.15, open_k=clamp((t - S.dur*0.6)/0.6))
    if t > 0.5: tag(ctx, 540, 380, "12 TODAY", 56, bg="#ffe14d", pop=ease_out_back((t - 0.5)/0.3))

def S_blank(ctx, t, S):
    living_room(ctx, t)
    ctx.set_source_rgba(0, 0, 0, 0.35); ctx.paint()
    flip = t > S.dur*0.4
    sx = abs(math.cos(clamp((t - S.dur*0.3)/0.5)*math.pi)) if S.dur*0.3 < t < S.dur*0.3 + 0.5 else 1
    ctx.save(); ctx.translate(540, 820); ctx.scale(max(0.05, sx), 1)
    letter_page(ctx, 0, 0, 560, back=flip, lines=())
    ctx.restore()
    if t > S.dur*0.75: tag(ctx, 540, 1330, "NOTHING", 70, bg="#1d1d28", fg="#ffffff", pop=ease_out_back((t - S.dur*0.75)/0.3))

def S_whisper(ctx, t, S):
    living_room(ctx, t)
    mum_talk = S.lt and S.lt[0][0] <= t < S.lt[0][1]
    for i, x in enumerate((110, 970)):
        person(ctx, x, GY + 10, 470, t=t, seed=i + 3, expr="worried", talking=t > S.lt[1][0] if len(S.lt) > 1 else False, look=0.7 if i == 0 else -0.7, body=TOWNSFOLK[i + 2], hair="#333")
        if len(S.lt) > 1 and t > S.lt[1][0] and int(t*2 + i) % 2 == 0: speech(ctx, x + (110 if i == 0 else -110), GY - 600, "psst…", 36)
    person(ctx, 720, GY + 10, 680, t=t, expr="worried", talking=mum_talk, arms=("out", "down"), look=-0.6, **MUM)
    person(ctx, 420, GY + 10, 600, t=t, expr="sad", **RIYA)
    letter_page(ctx, 545, GY - 210, 120, rot=0.25)

def S_lamp(ctx, t, S):
    bedroom(ctx, t)
    person(ctx, 330, GY + 10, 560, t=t, expr="sad" if t < S.dur*0.6 else "neutral", look=0.5, **RIYA)
    letter_page(ctx, 560, 900, 260, rot=-0.08)

def S_midnight(ctx, t, S):
    bedroom(ctx, t, 0.8)
    m = 23*60 + 59 + clamp((t - 0.3)/1.2)
    wall_clock(ctx, 230, 460, 130, m)
    if t > 1.5: tag(ctx, 230, 680, "12:00", 52, bg="#1d1d28", fg="#ffffff", pop=ease_out_back((t - 1.5)/0.3))
    letter_page(ctx, 640, 960, 420, rot=-0.05, lines=("D",), ink_n=1 if t > S.dur*0.7 else 0, size=78, glow=clamp((t - S.dur*0.6)/0.5))

WARN = ("Don't open", "the door.")
def S_ink(ctx, t, S):
    bedroom(ctx, t, 0.6)
    ctx.set_source_rgba(0, 0, 0, 0.4); ctx.paint()
    n = 1 + 18*clamp((t - 0.2)/max(0.5, S.dur - 0.5))
    letter_page(ctx, 540, 860, 620, rot=-0.03, lines=WARN, ink_n=n, size=86, glow=0.8)

def S_warning(ctx, t, S):
    bedroom(ctx, t, 0.5)
    ctx.set_source_rgba(0, 0, 0, 0.55); ctx.paint()
    z = 1 + 0.08*t
    ctx.save(); ctx.translate(540, 860); ctx.scale(z, z)
    letter_page(ctx, 0, 0, 640, rot=-0.03, lines=WARN, size=90, glow=0.9)
    ctx.restore()

def S_knock(ctx, t, S):
    room(ctx, wall="#24213a", floor="#1a1729", floor_y=GY, window=False)
    k0 = 0.5
    door(ctx, 680, GY, knock_k=clamp(1 - abs(t - k0 - 0.4)/0.7) if t > k0 else 0, light_under=clamp((t - 0.2)/0.5))
    person(ctx, 250, GY + 10, 560, t=t, expr="surprised" if t > k0 + 0.2 else "worried", look=0.8, **RIYA)
    letter_page(ctx, 370, GY - 190, 110, rot=0.3, lines=WARN, size=16)
    if t > k0:
        for i in range(3):
            a = clamp(1 - (t - k0 - i*0.42)/0.5)
            if t > k0 + i*0.42 and a > 0: text(ctx, "KNOCK", 680 + (i - 1)*120, 420 + i*70, 72, "#ffffff", stroke="#1d1d28", stroke_w=10)

scenes = [
    Scene("In this town, on your twelfth birthday, you get a letter from your future self.", S_rule, zoom=1.0, pad=0.3),
    Scene("Dev's said: Say yes to the drums.", S_dev, zoom=1.0),
    Scene("The girl next door got: Don't be scared of the lake.", S_lake, zoom=1.0),
    Scene("Everyone's future, waiting in an envelope.", S_envelopes, zoom=1.0),
    Scene("On my birthday, my whole family watched me open mine.", S_birthday, zoom=1.0),
    Scene("The page was blank. Front. Back. Nothing.", S_blank, zoom=1.0, pad=0.6),
    Scene([("Maybe it's just… a mistake?", MUM_V), "Nobody said anything. Then they started whispering."], S_whisper, zoom=1.0),
    Scene("That night, I couldn't sleep. I just sat under my lamp, staring at the empty page.", S_lamp, zoom=1.0),
    Scene("At midnight, something changed.", S_midnight, zoom=1.0, sfx=[(0.6, sfx_chime(), 0.35)]),
    Scene("Ink started to appear. One letter at a time. In my own handwriting.", S_ink, zoom=1.0, sfx=[(0.2, sfx_shimmer(2.0), 0.25)]),
    Scene("It said: Don't open the door.", S_warning, zoom=1.0, pad=0.5),
    Scene("And then… someone knocked.", S_knock, zoom=1.0, pad=1.6, sfx=[(0.5, sfx_knock(), 0.35)]),
]

if __name__ == "__main__":
    out = os.path.join(VIDEOS, "s03_blank_letter_p1.mp4")
    # mysterious minor pad, like Series 01: Am - F - Dm - E
    print(build(scenes, out, VOICE, chords=[[57, 60, 64], [53, 57, 60], [50, 53, 57], [52, 56, 59]], bpm=68))
