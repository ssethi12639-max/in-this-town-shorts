import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
from engine import *

GY = 1180
ME = dict(body="#4bb38a", skin="#f2c9a0", hair="#3a2618", hair_style="spiky", legs="#2e3550")
GRAN = dict(body="#9b6bc4", skin="#efc8a6", hair="#e8e8e8", hair_style="bun", legs="#4a3a5a")
BRO = dict(body="#e86a4f", skin="#f2c9a0", hair="#3a2618", hair_style="short")
DOC = dict(body="#ffffff", skin="#c98d68", hair="#222222", hair_style="short", legs="#4aa3a0")

def street(ctx, t, lit=0.3):
    sky(ctx, "#9fd3f2", "#fde4c4"); sun(ctx, 180, 360, 60)
    town(ctx, GY, base="#7fa7c9", window="#fff1c4", roof="#4f7397", lit=lit, seed=21)
    ground(ctx, GY, "#8fbf6a", "#a7d182")

def livingroom(ctx, t, night=False):
    room(ctx, wall="#f3e0c4" if not night else "#cbb9a4", floor="#9a6b4a", floor_y=GY, night=night)
    # rug
    col(ctx, "#c45b5b"); ellipse(ctx, 540, GY + 70, 420, 50); ctx.fill()

def poof(ctx, x, y, k, color=(1, 1, 1)):
    if not 0 <= k <= 1: return
    for i in range(8):
        a = i*math.pi/4; d = 40 + k*120
        ctx.set_source_rgba(*color, 0.8*(1-k)); ctx.arc(x + math.cos(a)*d, y + math.sin(a)*d*0.6, 26*(1-k*0.5), 0, 6.3); ctx.fill()

def shrink_label(ctx, x, y, k):
    if 0 <= k <= 1.2: tag(ctx, x, y - k*60, "-1 inch", 46, bg="#ff5a5a", fg="#ffffff", pop=ease_out_back(k/0.3))

def podium(ctx, x, y):
    col(ctx, "#6b4a35"); rrect(ctx, x-150, y-300, 300, 300, 12); ctx.fill()
    col(ctx, "#ffd35c"); ctx.arc(x, y-170, 50, 0, 6.3); ctx.fill()
    col(ctx, "#6b4a35"); text(ctx, "★", x, y-148, 60, "#6b4a35")

def cat(ctx, x, y, s, t, color="#f0a050"):
    b = math.sin(t*12)*s*0.03
    col(ctx, color); ellipse(ctx, x, y - s*0.35 + b, s*0.55, s*0.25); ctx.fill()
    for dx in (-0.35, -0.15, 0.2, 0.4):
        ph = math.sin(t*14 + dx*10)*s*0.06
        ctx.set_line_width(s*0.09); ctx.set_line_cap(cairo.LINE_CAP_ROUND); col(ctx, color)
        ctx.move_to(x + dx*s, y - s*0.25); ctx.line_to(x + dx*s + ph, y); ctx.stroke()
    ctx.arc(x + s*0.55, y - s*0.5 + b, s*0.22, 0, 6.3); ctx.fill()
    for e in (-1, 1):
        ctx.move_to(x + s*0.55 + e*s*0.17, y - s*0.62 + b); ctx.line_to(x + s*0.55 + e*s*0.2, y - s*0.82 + b)
        ctx.line_to(x + s*0.55 + e*s*0.02, y - s*0.68 + b); ctx.fill()
    ctx.set_line_width(s*0.08); ctx.move_to(x - s*0.5, y - s*0.4); ctx.curve_to(x - s*0.9, y - s*0.5, x - s*0.8, y - s*0.9 + math.sin(t*6)*s*0.1, x - s*0.7, y - s*0.95); ctx.stroke()
    ctx.set_source_rgb(0.1, 0.1, 0.1)
    for e in (-1, 1): ctx.arc(x + s*0.55 + e*s*0.08, y - s*0.52 + b, s*0.03, 0, 6.3); ctx.fill()

def armchair(ctx, x, y, w=520):
    col(ctx, "#5c7fa8"); rrect(ctx, x - w/2, y - w*1.15, w, w*1.15, 50); ctx.fill()
    col(ctx, "#4a6b91"); rrect(ctx, x - w/2 - 40, y - w*0.6, 110, w*0.6, 40); ctx.fill(); rrect(ctx, x + w/2 - 70, y - w*0.6, 110, w*0.6, 40); ctx.fill()

# ------------------------------------------------------------------ scenes
def S_rule(ctx, t, S):
    street(ctx, t)
    lie = 1.4
    h = 620 if t < lie else lerp(620, 560, ease((t - lie)/0.3))
    person(ctx, 540, GY, h, t=t, expr="smile" if t < lie else "surprised", talking=t < lie, body="#e0614f", hair="#3a2a22")
    if t < lie: speech(ctx, 690, 520, "I love your haircut!", 44, pop=ease_out_back(t/0.3))
    poof(ctx, 540, GY - 300, (t - lie)/0.6); shrink_label(ctx, 760, 700, (t - lie)/0.6)

def S_mayor(ctx, t, S):
    street(ctx, t)
    for i, x in enumerate((110, 290, 790, 970)):
        person(ctx, x, GY + 40, 460, t=t, seed=i, expr="neutral", look=0.6 if x < 540 else -0.6,
               body=["#6a9c5b", "#b5523f", "#5b6fb0", "#c9a23a"][i], hair="#333")
    podium(ctx, 540, GY)
    person(ctx, 540, GY - 300, 120, t=t, expr="smile", talking=True, body="#2d2d3a", hair="#999", arms="wave")
    # coffee cup for scale
    col(ctx, "#ffffff"); rrect(ctx, 610, GY - 400, 80, 100, 10); ctx.fill(); ctx.set_line_width(12); ctx.arc(700, GY - 355, 22, -1.4, 1.4); ctx.stroke()
    tag(ctx, 540, GY - 500, "MAYOR", 40, bg="#1d1d28", fg="#ffe14d")

def S_salesman(ctx, t, S):
    street(ctx, t)
    x = lerp(-150, 1250, (t / S.dur))
    cat(ctx, x, GY + 30, 260, t)
    person(ctx, x + 10, GY - 80, 150, t=t*3, expr="happy", body="#3a3a4a", hair="#c9a26a", arms=("out", "wave"), bob=True)
    tag(ctx, x + 10, GY - 280, "SALESMAN", 34, bg="#ffe14d")

def S_brother(ctx, t, S):
    livingroom(ctx, t)
    # cookie jar on table
    col(ctx, "#7a4f33"); rrect(ctx, 600, GY - 300, 380, 26, 8); ctx.fill(); ctx.rectangle(630, GY - 280, 22, 280); ctx.rectangle(928, GY - 280, 22, 280); ctx.fill()
    col(ctx, (0.8, 0.9, 1, 0.8)); rrect(ctx, 720, GY - 470, 140, 170, 30); ctx.fill()
    col(ctx, "#b5523f"); rrect(ctx, 735, GY - 495, 110, 30, 10); ctx.fill()
    def crumbs(ctx, x, y, h, hy, hr, b):
        col(ctx, "#a86b32")
        for dx, dy in ((-0.4, 0.5), (0.3, 0.6), (0.1, 0.75)): ctx.arc(x + dx*hr, hy + dy*hr, hr*0.07, 0, 6.3); ctx.fill()
    person(ctx, 330, GY, 230, t=t, expr="smile", talking=t > 1.8, prop=crumbs, **BRO)
    if t > 1.8: speech(ctx, 360, GY - 340, "Wasn't me!", 44, pop=ease_out_back((t-1.8)/0.3))
    # measuring mark
    ctx.set_source_rgba(0, 0, 0, 0.5); ctx.set_line_width(4); ctx.move_to(200, GY - 230); ctx.line_to(460, GY - 230); ctx.stroke()

def S_gran_tall(ctx, t, S):
    street(ctx, t)
    p = ease(t/1.2)
    person(ctx, 420, GY, lerp(500, 1000, p), t=t, expr="happy", **GRAN)
    person(ctx, 800, GY, 420, t=t, seed=2, expr="surprised", look=-0.7, **ME)
    if t > 1.4: tag(ctx, 420, head_top(GY, 1000) - 60, "9 FT", 54, bg="#ffe14d", pop=ease_out_back((t-1.4)/0.3))

def S_advice(ctx, t, S):
    street(ctx, t)
    person(ctx, 260, GY, 1000, t=t, expr="smile", look=0.7, arms=("down", "out"), **GRAN)
    for i in range(4):
        x = 560 + i*150
        person(ctx, x, GY, 400, t=t, seed=i, expr="neutral", look=-0.7, talking=(i == 0 and int(t) % 2 == 0),
               body=["#6a9c5b", "#b5523f", "#5b6fb0", "#c9a23a"][i], hair="#333")
    if t > 1.0: speech(ctx, 560, 640, "What should I do?", 40, pop=ease_out_back((t-1)/0.3))

def S_doctor(ctx, t, S):
    livingroom(ctx, t)
    col(ctx, "#ffffff"); rrect(ctx, 120, 520, 260, GY - 520, 10); ctx.fill()     # door
    col(ctx, "#d7c3a5"); rrect(ctx, 140, 540, 220, GY - 540, 6); ctx.fill()
    said = S.wt[-3][1] if len(S.wt) >= 3 else 99
    person(ctx, 520, GY, 620, t=t, expr="worried" if t > said else "neutral", talking=said <= t < S.wt[-1][2], arms=("down", "hold"), **DOC)
    person(ctx, 860, GY, 440, t=t, seed=2, expr="worried", look=-0.7, **ME)
    if t > said: speech(ctx, 560, 360, "She'll be fine.", 52, pop=ease_out_back((t - said)/0.3))

def S_doc_shrink(ctx, t, S):
    livingroom(ctx, t)
    col(ctx, "#ffffff"); rrect(ctx, 120, 520, 260, GY - 520, 10); ctx.fill()
    col(ctx, "#d7c3a5"); rrect(ctx, 140, 540, 220, GY - 540, 6); ctx.fill()
    k = (t - 0.5)
    h = 620 if k < 0 else lerp(620, 590, ease(k/0.3))
    person(ctx, 520, GY, h, t=t, expr="worried", look=0.4, **DOC)
    person(ctx, 860, GY, 440, t=t, seed=2, expr="sad", look=-0.7, **ME)
    poof(ctx, 520, GY - 320, k/0.6); shrink_label(ctx, 720, 560, k/0.6)

def gran_chair(ctx, t, expr="worried", talking=False, glow=0.0):
    livingroom(ctx, t, night=True)
    if glow:
        g = cairo.RadialGradient(360, 500, 20, 360, 500, 800); g.add_color_stop_rgba(0, 1, 0.9, 0.6, 0.5*glow); g.add_color_stop_rgba(1, 1, 0.9, 0.6, 0)
        ctx.set_source(g); ctx.paint()
    armchair(ctx, 360, GY, 560)
    person(ctx, 360, GY - 40, 960, t=t, expr=expr, talking=talking, look=0.5, **GRAN)

def S_gran_asks(ctx, t, S):
    q = S.wt[-6][1] if len(S.wt) >= 6 else 99
    gran_chair(ctx, t, "worried", talking=t > q)
    person(ctx, 840, GY, 430, t=t, seed=2, expr="sad", look=-0.7, **ME)
    if t > q: speech(ctx, 420, 140, "Am I going to be okay?", 44, pop=ease_out_back((t - q)/0.3))

def S_i_lie(ctx, t, S):
    gran_chair(ctx, t, "worried")
    lie_start = S.wt[-7][1]   # "Yes,"
    lie_end = S.wt[-1][2]
    k = t - lie_end - 0.1
    h = 430 if k < 0 else lerp(430, 405, ease(k/0.3))
    person(ctx, 840, GY, h, t=t, seed=2, expr="sad" if t < lie_start else "smile", look=-0.7, talking=lie_start <= t < lie_end, **ME)
    if t > lie_start: speech(ctx, 800, 600, "You'll be fine.", 44, pop=ease_out_back((t - lie_start)/0.3))
    poof(ctx, 840, GY - 220, k/0.6); shrink_label(ctx, 860, 520, k/0.6)

def S_gran_answer(ctx, t, S):
    q = S.wt[6][1]; q2 = S.wt[-3][1]
    gran_chair(ctx, t, "smile", talking=q < t < S.wt[-1][2], glow=clamp((t - q2)/2))
    person(ctx, 840, GY, 405, t=t, seed=2, expr="sad", look=-0.7, arms=("out", "down"), **ME)
    if t > q2: speech(ctx, 440, 140, "I'm not scared.", 50, pop=ease_out_back((t - q)/0.3))

def S_no_shrink(ctx, t, S):
    gran_chair(ctx, t, "happy", glow=1.0)
    person(ctx, 840, GY, 405, t=t, seed=2, expr="happy", look=-0.7, **ME)
    if t > 0.8: tag(ctx, 360, head_top(GY - 40, 960) - 50, "STILL 9 FT", 46, bg="#ffe14d", pop=ease_out_back((t - 0.8)/0.35), glow="#ffd35c")
    for i in range(4):
        k = (t*0.5 + i*0.25) % 1; heart(ctx, 620 + i*60, 800 - k*400, 22, (1, 0.35, 0.5, 1 - k))

V = "af_bella"; GV = "bf_emma"
scenes = [
    Scene("In this town, every time you tell a lie, you shrink one inch.", S_rule),
    Scene("Our mayor is the size of a coffee cup.", S_mayor, pad=0.6),
    Scene("Car salesmen ride to work on the neighbor's cat.", S_salesman, pad=0.5),
    Scene("My little brother is about this tall. He swears he didn't eat the cookies.", S_brother),
    Scene("But my grandma? Nine feet tall. She has never told a lie in her whole life.", S_gran_tall, zoom=1.0),
    Scene("People come from all over town for her advice. She has to kneel down just to hear them.", S_advice, zoom=1.0),
    Scene(["Last week, the doctor came out of her room and said,", ("She'll be fine.", "am_onyx")], S_doctor),
    Scene("And he shrank one inch.", S_doc_shrink, pad=1.0, cam=(1.0, 1.12)),
    Scene(["That night, Grandma asked me,", ("Am I going to be okay?", GV)], S_gran_asks, zoom=1.0),
    Scene(["I looked at her for a long time. Then I said,", ("Yes, Grandma. You're going to be fine.", V)], S_i_lie, pad=1.0, zoom=1.0),
    Scene(["She squeezed my hand and said,", ("I know you're lying, sweetheart. But that's okay. I'm not scared.", GV)], S_gran_answer, pad=0.5, zoom=1.0),
    Scene("And she didn't shrink at all.", S_no_shrink, pad=2.4, cam=(1.0, 1.1), zoom=1.0),
]

if __name__ == "__main__":
    out = os.path.join(VIDEOS, "02_one_inch.mp4")
    # Gentle major-ish: C - Am - F - G
    print(build(scenes, out, V, chords=[[48, 55, 64], [45, 52, 60], [41, 48, 57], [43, 50, 59]], bpm=72))
