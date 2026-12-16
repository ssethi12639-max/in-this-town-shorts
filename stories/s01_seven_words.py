import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
from engine import *

GY = 1180  # ground line
DAD = dict(body="#3f6fb5", skin="#e8b98f", hair="#2b211c", hair_style="short", legs="#2b3045")
MOM = dict(body="#c9577a", skin="#f1c7a2", hair="#5a3522", hair_style="long", legs="#3a3045")
GIRL = dict(body="#f0a73a", skin="#f2c9a0", hair="#221813", hair_style="long", legs="#334a6b")

def street(ctx, t):
    sky(ctx, "#8fc9f0", "#f6dcb5"); sun(ctx, 860, 420, 70)
    town(ctx, GY, base="#d98f6e", window="#fff1c4", roof="#a85d48", lit=0.3, seed=4)
    ground(ctx, GY, "#9a9a9a", "#b8b8b8")

def kitchen(ctx, t, night=False):
    room(ctx, wall="#f4dcb8", floor="#a8754f", floor_y=GY, night=night)
    col(ctx, "#7a4f33"); rrect(ctx, 80, GY-260, 420, 30, 8); ctx.fill()  # table top
    ctx.rectangle(110, GY-235, 24, 235); ctx.rectangle(446, GY-235, 24, 235); ctx.fill()

def hospital(ctx, t):
    room(ctx, wall="#d8ecea", floor="#a9bfc0", floor_y=GY, night=True)
    # monitor
    col(ctx, "#3a4a52"); rrect(ctx, 760, 760, 220, 160, 14); ctx.fill()
    col(ctx, "#0e1a1f"); rrect(ctx, 775, 775, 190, 130, 8); ctx.fill()
    ctx.set_source_rgb(0.3, 1, 0.6); ctx.set_line_width(4)
    for i in range(60):
        x = 780 + i*3; ph = (i*0.25 - t*4) % 6.28
        y = 840 - (35 if 3.0 < ph < 3.3 else 0)
        (ctx.move_to if i == 0 else ctx.line_to)(x, y)
    ctx.stroke()

def bed(ctx, x, y, w=560, sheet="#ffffff", blanket="#8fb7e0"):
    col(ctx, "#8d99a3"); ctx.rectangle(x-w/2, y-150, 18, 150); ctx.rectangle(x+w/2-18, y-150, 18, 150); ctx.fill()
    col(ctx, sheet); rrect(ctx, x-w/2, y-230, w, 110, 20); ctx.fill()

def patient(ctx, x, y, t, expr="closed", w=560, look=0.0):
    bed(ctx, x, y, w)
    col(ctx, "#ffffff"); rrect(ctx, x-w/2+20, y-330, 200, 110, 40); ctx.fill()  # pillow
    hx, hy, r = x-w/2+120, y-300, 82
    col(ctx, DAD["skin"]); ctx.arc(hx, hy, r, 0, 2*math.pi); ctx.fill()
    col(ctx, DAD["hair"]); ctx.arc(hx, hy-6, r*1.03, math.pi*1.05, math.pi*1.95); ctx.fill()
    face(ctx, hx, hy, r, expr, t, 2, look)
    col(ctx, "#8fb7e0"); rrect(ctx, x-w/2+150, y-265, w-160, 120, 40); ctx.fill()  # blanket
    return hx, hy, r

def S_intro(ctx, t, S):
    street(ctx, t)
    folks = [(230, 470, dict(body="#6a9c5b", hair="#2a2a2a"), "48,213"),
             (540, 520, dict(body="#b5523f", hair="#6b4a2a", hair_style="bun"), "112,904"),
             (850, 480, dict(body="#5b6fb0", hair="#c9a26a", hair_style="spiky"), "9,377")]
    for i, (x, h, kw, n) in enumerate(folks):
        x2 = x + math.sin(t*0.8 + i)*20
        person(ctx, x2, GY, h, t=t, seed=i, expr="neutral", walk=t*0.5, **kw)
        p = ease_out_back((t - 0.6 - i*0.35)/0.35)
        if p > 0: tag(ctx, x2, head_top(GY, h) - 70, n, 52, pop=p)

def S_words_left(ctx, t, S):
    street(ctx, t)
    h = 900; x = 540
    person(ctx, x, GY + 200, h, t=t, expr="worried", talking=(t < 1.6), body="#6a9c5b", hair="#2a2a2a")
    n = 48213 - int(min(t, 1.6)*6)
    tag(ctx, x, head_top(GY+200, h) - 80, f"{n:,}", 84, pop=1 + 0.06*math.sin(t*12) * (t < 1.6))

def S_notes(ctx, t, S):
    street(ctx, t)
    person(ctx, 300, GY, 500, t=t, seed=1, body="#b5523f", hair="#6b4a2a", hair_style="bun", arms=("down", "out"), expr="smile")
    person(ctx, 780, GY, 520, t=t, seed=2, body="#5b6fb0", hair="#2a2a2a", expr="smile", look=-0.6)
    # note flying between them
    k = (t % 2.2)/2.2
    nx, ny = lerp(420, 680, ease(k)), 840 - math.sin(k*math.pi)*120
    ctx.save(); ctx.translate(nx, ny); ctx.rotate(math.sin(t*3)*0.2)
    col(ctx, "#fff7a8"); ctx.rectangle(-55, -45, 110, 90); ctx.fill()
    ctx.set_source_rgba(0, 0, 0, 0.35); ctx.set_line_width(4)
    for i in range(3): ctx.move_to(-35, -20 + i*20); ctx.line_to(35, -20 + i*20); ctx.stroke()
    ctx.restore()
    if t > 1.6:  # nods
        tag(ctx, 300, head_top(GY, 500) - 60, "21,004", 44); tag(ctx, 780, head_top(GY, 520) - 60, "30,551", 44)

def S_dad_love(ctx, t, S):
    kitchen(ctx, t)
    said = S.wt[-1][1] if S.wt else 99  # "Love." start time
    person(ctx, 360, GY, 620, t=t, seed=3, expr="happy" if t > said else "smile", talking=said <= t < said + 0.5, **DAD)
    person(ctx, 760, GY, 380, t=t, seed=4, expr="happy" if t > said else "neutral", look=-0.6, **GIRL)
    n = 899 if t > said else 900
    tag(ctx, 360, head_top(GY, 620) - 70, str(n), 60, pop=1 + 0.25*clamp(1 - abs(t - said)*4))
    if t > said:
        p = ease_out_back((t - said)/0.35)
        speech(ctx, 520, 470, "Love.", 64, pop=p)
        for i in range(3):
            k = ((t - said)*0.6 + i*0.33) % 1
            heart(ctx, 600 + i*80, 700 - k*250, 22, (1, 0.35, 0.5, 1 - k))

def S_born7(ctx, t, S):
    room(ctx, wall="#f6e3e8", floor="#c49a7a", floor_y=GY)
    # crib
    col(ctx, "#ffffff"); rrect(ctx, 290, GY-340, 500, 40, 14); ctx.fill(); rrect(ctx, 290, GY-140, 500, 40, 14); ctx.fill()
    for i in range(9): ctx.rectangle(305 + i*58, GY-320, 14, 200); ctx.fill()
    ctx.rectangle(300, GY-340, 24, 340); ctx.rectangle(756, GY-340, 24, 340); ctx.fill()
    # baby head peeking
    col(ctx, "#f2c9a0"); ctx.arc(540, GY-390, 90, 0, 2*math.pi); ctx.fill()
    col(ctx, "#221813"); ctx.arc(540, GY-470, 16, 0, 2*math.pi); ctx.fill()
    face(ctx, 540, GY-390, 90, "smile", t, 5)
    p = ease_out_back((t - 0.3)/0.4)
    if p > 0: tag(ctx, 540, GY-580, "7", 110, pop=p, bg="#ffe14d")

def S_mom_cry(ctx, t, S):
    room(ctx, wall="#d9cbe3", floor="#8f7aa0", floor_y=GY, night=True)
    def bundle(ctx, x, y, h, hy, hr, b):
        col(ctx, "#ffffff"); ellipse(ctx, x, y - h*0.45 + b, h*0.2, h*0.12); ctx.fill()
        col(ctx, "#f2c9a0"); ctx.arc(x - h*0.1, y - h*0.47 + b, h*0.07, 0, 2*math.pi); ctx.fill()
    person(ctx, 380, GY, 720, t=t, expr="cry", arms="hold", prop=bundle, **MOM)
    person(ctx, 800, GY, 640, t=t, seed=3, expr="sad", body="#ffffff", hair="#777777", hair_style="bald", alpha=0.95,
           prop=lambda c, x, y, h, hy, hr, b: (col(c, "#4aa3a0"), c.arc(x, y - h*0.5, 14, 0, 6.3), c.fill()))

def S_teen(ctx, t, S):
    sky(ctx, "#9ec4e8", "#f4d9c2"); town(ctx, GY, base="#c98b72", window="#fff1c4", roof="#9a5a48", lit=0.2, seed=11)
    ground(ctx, GY, "#9a9a9a", "#b8b8b8")
    for i, x in enumerate((140, 940)):
        person(ctx, x, GY, 460, t=t, seed=i+5, expr="neutral", look=0.6 if i == 0 else -0.6, body=["#6a9c5b", "#5b6fb0"][i], hair="#333")
    person(ctx, 540, GY + 120, 820, t=t, expr="neutral", **GIRL)
    tag(ctx, 540, head_top(GY+120, 820) - 70, "7", 100, bg="#ffe14d")
    # zipped lips hint
    if t > 1.5:
        p = ease_out_back((t-1.5)/0.3)
        tag(ctx, 840, 520, "0 words used", 44, pop=p, bg="#1d1d28", fg="#ffffff")

def S_dad_zero(ctx, t, S):
    kitchen(ctx, t, night=True)
    ctx.set_source_rgba(0.05, 0.05, 0.2, 0.25); ctx.paint()
    person(ctx, 400, GY, 640, t=t, expr="smile", **DAD)
    person(ctx, 800, GY, 400, t=t, seed=4, expr="worried", look=-0.6, **GIRL)
    p = ease_out_back((t - 0.2)/0.4)
    tag(ctx, 400, head_top(GY, 640) - 70, "0", 70, pop=p, bg="#e0e0e0", fg="#8a8a8a")

def S_hospital(ctx, t, S):
    hospital(ctx, t); patient(ctx, 400, GY, t, "closed")
    person(ctx, 790, GY, 600, t=t, expr="sad", body="#ffffff", skin="#c98d68", hair="#222", legs="#4aa3a0")

def S_sit(ctx, t, S):
    hospital(ctx, t); patient(ctx, 400, GY, t, "closed")
    person(ctx, 790, GY, 420, t=t, expr="sad", look=-0.7, **GIRL)
    tag(ctx, 790, head_top(GY, 420) - 60, "7", 80, bg="#ffe14d")

def S_seven(ctx, t, S):
    hospital(ctx, t); patient(ctx, 400, GY, t, "closed")
    spoken = sum(1 for w in S.wt if w[1] <= t)
    talking = any(w[1] <= t < w[2] for w in S.wt)
    person(ctx, 790, GY, 420, t=t, expr="cry", look=-0.7, talking=talking, **GIRL)
    n = 7 - spoken
    last = max([w[1] for w in S.wt if w[1] <= t], default=-9)
    tag(ctx, 790, head_top(GY, 420) - 60, str(n), 80, bg="#ffe14d" if n else "#e0e0e0",
        fg="#1d1d28" if n else "#8a8a8a", pop=1 + 0.3*clamp(1 - (t - last)*5))

def S_eyes(ctx, t, S):
    hospital(ctx, t); open_ = t > 0.5
    patient(ctx, 400, GY, t, "smile" if open_ else "closed", look=0.6)
    person(ctx, 790, GY, 420, t=t, expr="surprised", look=-0.7, **GIRL)
    tag(ctx, 790, head_top(GY, 420) - 60, "0", 80, bg="#e0e0e0", fg="#8a8a8a")
    if t > S.dur*0.6:
        k = (t - S.dur*0.6)
        ctx.set_source_rgba(1, 0.9, 0.5, 0.5*clamp(k*2)); ctx.arc(240, 780, 60 + k*20, 0, 6.3); ctx.fill()

def S_final(ctx, t, S):
    hospital(ctx, t)
    g = cairo.RadialGradient(320, 760, 10, 320, 760, 700); g.add_color_stop_rgba(0, 1, 0.9, 0.5, 0.45); g.add_color_stop_rgba(1, 1, 0.9, 0.5, 0)
    ctx.set_source(g); ctx.paint()
    patient(ctx, 400, GY, t, "happy", look=0.6)
    person(ctx, 790, GY, 420, t=t, expr="happy", look=-0.7, **GIRL)
    tag(ctx, 240, 740, "7", 110, bg="#ffe14d", pop=ease_out_back(t/0.45), glow="#ffd35c")
    for i in range(4):
        k = (t*0.5 + i*0.25) % 1; heart(ctx, 560 + i*70, 900 - k*400, 24, (1, 0.35, 0.5, 1 - k))

V = "af_heart"
scenes = [
    Scene("In this town, everyone is born with a number above their head.", S_intro),
    Scene("It's how many words you have left. For your whole life.", S_words_left, cam=(1.0, 1.1)),
    Scene("So nobody here talks much. We write notes. We nod. We point.", S_notes),
    Scene(["My dad had nine hundred words left. He spent one every single morning.", ("Love.", "am_michael")], S_dad_love),
    Scene("I was born with seven.", S_born7, cam=(1.0, 1.15), pad=0.6),
    Scene("The doctors said sorry. My mom cried for a week.", S_mom_cry),
    Scene("I'm seventeen now. I have never said a single word.", S_teen),
    Scene("Last night, Dad's number hit zero. He didn't say anything. He just smiled at me.", S_dad_zero),
    Scene("This morning, he didn't wake up. The doctors don't think he will.", S_hospital),
    Scene("So I sat down by his bed. And for the first time in my life, I spoke.", S_sit, pad=0.6),
    Scene([("Dad. Thank you. I love you. Goodbye.", "af_heart")], S_seven, cam=(1.05, 1.2), pad=0.9),
    Scene("His eyes opened. And above his head, a brand new number appeared.", S_eyes),
    Scene("Seven.", S_final, pad=2.2, cam=(1.0, 1.08)),
]

if __name__ == "__main__":
    out = os.path.join(VIDEOS, "01_seven_words.mp4")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    # A minor-key, slow, emotional progression: Am - F - C - G
    print(build(scenes, out, V, chords=[[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]], bpm=66))
