import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
from engine import *

GY = 1180
NIGHT_T, NIGHT_B = "#0d1330", "#2a2f5c"
DAWN_T, DAWN_B = "#ff9a5a", "#ffd78a"
PIP = dict(body="#e84a5f", skin="#f6d2b4", hair="#ff7b2e", hair_style="spiky", legs="#3b5bdb")
JUNE = dict(body="#ffcf3f", skin="#c98d68", hair="#2a1a12", hair_style="bun", legs="#3a4a8a")

def night_town(ctx, t, glow=0.0, snow=True):
    top = mix(NIGHT_T, DAWN_T, glow); bot = mix(NIGHT_B, DAWN_B, glow)
    sky(ctx, top, bot); stars(ctx, t, alpha=1 - glow)
    town(ctx, GY, base=mix("#1f2547", "#8a5a6a", glow), window="#ffd97a", roof=mix("#161a36", "#6a4050", glow), lit=0.25, seed=5)
    ground(ctx, GY, mix("#c9d3e8", "#fff1e6", glow) if snow else "#3a4a3a")
    if snow: falling_snow(ctx, t)

def falling_snow(ctx, t, n=50):
    rnd = random.Random(1)
    for i in range(n):
        x0, sp, r = rnd.random()*W, rnd.uniform(60, 140), rnd.uniform(3, 7)
        y = (rnd.random()*H + t*sp) % H; x = x0 + math.sin(t + i)*20
        ctx.set_source_rgba(1, 1, 1, 0.8); ctx.arc(x, y - 200, r, 0, 6.3); ctx.fill()

def hill_scene(ctx, t, glow=0.0, sun_y=None):
    top = mix(NIGHT_T, DAWN_T, glow); bot = mix(NIGHT_B, DAWN_B, glow)
    sky(ctx, top, bot); stars(ctx, t, alpha=1 - glow)
    if sun_y is not None: sun(ctx, 540, sun_y, 120, "#ffcf4a")
    col(ctx, mix("#3a4370", "#c77a6a", glow)); hill(ctx, mix("#3a4370", "#c77a6a", glow), GY - 260, H)
    hill(ctx, mix("#dfe6f5", "#fff3ea", glow), GY - 60, H)
    falling_snow(ctx, t, 35)

def clown_nose(ctx, x, y, h, hy, hr, b):
    col(ctx, "#ff2d2d"); ctx.arc(x, hy + hr*0.12, hr*0.16, 0, 6.3); ctx.fill()

def haha(ctx, x, y, t, start, n=3, size=60, color="#ffe14d"):
    for i in range(n):
        k = t - start - i*0.25
        if k > 0:
            a = clamp(1 - k/1.6)
            if a > 0:
                ctx.save(); ctx.translate(x + (i - 1)*110, y - k*120); ctx.rotate((i - 1)*0.2)
                text(ctx, "HA", 0, 0, size, (*hexc(color)[:3], a), stroke=(0, 0, 0, a*0.8), stroke_w=8); ctx.restore()

def S_rule(ctx, t, S):
    g = ease((t - 2.0)/2.0)
    hill_scene(ctx, t, glow=g, sun_y=lerp(GY + 60, GY - 420, g))
    person(ctx, 540, GY - 60, 420, t=t, expr="laugh" if t > 1.4 else "smile", arms="face" if t > 1.4 else "down", **PIP, prop=clown_nose)
    haha(ctx, 540, GY - 560, t, 1.4)

def S_pip(ctx, t, S):
    hill_scene(ctx, t, 0.0)
    person(ctx, 540, GY - 60, 520, t=t, expr="happy", talking=True, arms=("wave", "out"), **PIP, prop=clown_nose)
    tag(ctx, 540, head_top(GY - 60, 520) - 60, "MR. PIP", 46, bg="#ffe14d")
    k = t % 2
    tag(ctx, 860, 560, "5:00 AM", 40, bg="#1d1d28", fg="#ffffff")

def S_forty(ctx, t, S):
    years = 1 + int(clamp(t/(S.dur*0.85))*39)
    g = 0.5 + 0.5*math.sin(t*5)
    hill_scene(ctx, t, glow=g, sun_y=lerp(GY + 80, GY - 400, g))
    person(ctx, 540, GY - 60, 420, t=t, expr="laugh", arms="up", **PIP, prop=clown_nose)
    tag(ctx, 540, 380, f"YEAR {years}", 72, bg="#ffffff")

def S_retire(ctx, t, S):
    sky(ctx, "#7fd3f0", "#ffe7b8"); sun(ctx, 820, 380, 80)
    col(ctx, "#3fa3d6"); ctx.rectangle(0, GY - 120, W, 120); ctx.fill()
    col(ctx, "#f3d9a0"); ctx.rectangle(0, GY, W, H - GY); ctx.fill()
    # umbrella
    col(ctx, "#7a5a3a"); ctx.rectangle(225, GY - 520, 14, 520); ctx.fill()
    for i in range(4):
        col(ctx, ["#ff5a5a", "#ffffff"][i % 2]); ctx.move_to(232, GY - 560)
        ctx.arc(232, GY - 470, 210, math.pi + i*math.pi/4, math.pi + (i + 1)*math.pi/4); ctx.close_path(); ctx.fill()
    def suitcase(ctx, x, y, h, hy, hr, b):
        col(ctx, "#7a4f33"); rrect(ctx, x + h*0.2, y - h*0.35, h*0.3, h*0.22, 10); ctx.fill()
    person(ctx, 620, GY, 480, t=t, expr="happy", arms=("wave", "down"), prop=lambda *a: (clown_nose(*a), suitcase(*a)),
           body="#ffffff", skin=PIP["skin"], hair=PIP["hair"], hair_style="spiky", legs="#f0a73a")
    tag(ctx, 620, head_top(GY, 480) - 60, "RETIRED", 44, bg="#ffe14d")

def S_dark(ctx, t, S):
    night_town(ctx, t)
    day = 1 + int(clamp(t/(S.dur*0.9))*8)
    tag(ctx, 540, 360, f"DAY {day}", 80, bg="#1d1d28", fg="#ffffff")
    for i, x in enumerate((220, 540, 860)):
        person(ctx, x, GY, 420, t=t, seed=i, expr="sad", body=["#4b5d8a", "#6a4b8a", "#3d6b6a"][i], hair="#222")
    for i, x in enumerate((220, 540, 860)):  # scarves
        col(ctx, "#c94a4a"); rrect(ctx, x - 70, head_top(GY, 420) + 175, 140, 30, 12); ctx.fill()

def S_comedians(ctx, t, S):
    night_town(ctx, t, snow=False)
    col(ctx, "#5a3a2a"); ctx.rectangle(260, GY - 80, 560, 80); ctx.fill()
    ctx.set_source_rgba(1, 1, 0.8, 0.18); ctx.move_to(440, -200); ctx.line_to(640, -200); ctx.line_to(760, GY - 80); ctx.line_to(320, GY - 80); ctx.fill()
    def mic(ctx, x, y, h, hy, hr, b):
        col(ctx, "#222"); ctx.set_line_width(8); ctx.move_to(x + h*0.18, y - h*0.4); ctx.line_to(x + h*0.1, hy + hr*0.6); ctx.stroke()
        ctx.arc(x + h*0.1, hy + hr*0.55, 16, 0, 6.3); ctx.fill()
    person(ctx, 540, GY - 80, 460, t=t, expr="worried" if t > 2 else "happy", talking=True, arms=("down", "hold"), prop=mic,
           body="#2d2d3a", hair="#c9a26a", hair_style="short")
    for i, x in enumerate((140, 300, 780, 940)):
        person(ctx, x, GY + 260, 380, t=t, seed=i, expr=["sad", "closed", "sad", "worried"][i], look=0.6 if x < 540 else -0.6,
               body=["#4b5d8a", "#6a4b8a", "#3d6b6a", "#6a6a4b"][i], hair="#222")
    if t > 2.6: text(ctx, "*cricket*", 820, 720, 40, (1, 1, 1, 0.7))

def S_mayor(ctx, t, S):
    night_town(ctx, t)
    def sign(ctx, x, y, h, hy, hr, b):
        col(ctx, "#7a5a3a"); ctx.rectangle(x + h*0.28, y - h*0.95, 12, h*0.6); ctx.fill()
        col(ctx, "#ffffff"); rrect(ctx, x + h*0.05, y - h*1.25, h*0.55, h*0.32, 10); ctx.fill()
        text(ctx, "$1,000,000", x + h*0.325, y - h*1.11, h*0.065, "#1d7a3a")
        text(ctx, "MAKE US LAUGH", x + h*0.325, y - h*1.02, h*0.045, "#1d1d28")
    person(ctx, 380, GY, 640, t=t, expr="worried", talking=True, arms=("down", "up"), prop=sign, body="#2d2d3a", hair="#999999", hair_style="bald")
    col(ctx, "#111"); rrect(ctx, 300, head_top(GY, 640) - 110, 160, 120, 10); ctx.fill(); rrect(ctx, 260, head_top(GY, 640) + 2, 240, 20, 8); ctx.fill()

def S_june(ctx, t, S):
    hill_scene(ctx, t, 0.0)
    k = clamp(t/S.dur)
    x = lerp(160, 520, k); y = lerp(GY + 180, GY - 40, k)
    def paper(ctx, x, y, h, hy, hr, b):
        col(ctx, "#ffffff"); ctx.save(); ctx.translate(x + h*0.28, y - h*0.5); ctx.rotate(0.2); ctx.rectangle(-30, -40, 60, 80); ctx.fill(); ctx.restore()
    person(ctx, x, y, 380, t=t, expr="worried", walk=t, arms=("down", "hold"), prop=paper, **JUNE)
    tag(ctx, x, head_top(y, 380) - 50, "JUNE", 44, bg="#ffe14d")
    for i, xx in enumerate((760, 880, 980)):
        person(ctx, xx, GY + 220, 360, t=t, seed=i, expr="sad", look=-0.6, body=["#4b5d8a", "#6a4b8a", "#3d6b6a"][i], hair="#222")

def S_trip(ctx, t, S):
    hill_scene(ctx, t, 0.0)
    tr = S.wt[6][1]  # "tripped."
    a = 0 if t < tr else ease((t - tr)/0.35)*math.pi/2*0.95
    ctx.save(); ctx.translate(540, GY - 50); ctx.rotate(a); ctx.translate(-540, -(GY - 50))
    person(ctx, 540, GY - 50, 420, t=t, expr="surprised" if t > tr else "worried", arms="up" if t > tr else "down", **JUNE)
    ctx.restore()
    if t > tr:
        k = (t - tr)/0.5
        for i in range(10):
            ang = -math.pi*i/9
            ctx.set_source_rgba(1, 1, 1, clamp(1 - k*0.6)); ctx.arc(820 + math.cos(ang)*120*min(k, 1.5), GY - 60 + math.sin(ang)*90*min(k, 1.5), 20, 0, 6.3); ctx.fill()
        if t > tr + 0.3: text(ctx, "POOF", 820, GY - 260, 70, "#ffffff", stroke="#1d1d28", stroke_w=10)

def S_laugh(ctx, t, S):
    hill_scene(ctx, t, 0.0)
    lstart = S.wt[-3][1]
    def snow(ctx, x, y, h, hy, hr, b):
        col(ctx, "#ffffff"); ctx.arc(x, hy + hr*0.12, hr*0.2, 0, 6.3); ctx.fill()
        for dx in (-0.6, -0.1, 0.5): ctx.arc(x + dx*hr, hy - hr*0.95, hr*0.25, 0, 6.3); ctx.fill()
    person(ctx, 540, GY - 50, 480, t=t*(2 if t > lstart else 1), expr="laugh" if t > lstart else "surprised",
           arms="face" if t > lstart else "down", prop=snow, **JUNE)
    haha(ctx, 540, GY - 600, t, lstart, n=3)
    if t > lstart + 0.6: haha(ctx, 540, GY - 600, t, lstart + 1.0, n=3)

def S_sunrise(ctx, t, S):
    g = ease((t - 1.2)/(S.dur - 1.5))
    hill_scene(ctx, t, g, sun_y=lerp(GY + 120, GY - 480, g))
    person(ctx, 540, GY - 50, 420, t=t*2, expr="laugh", arms="face", **JUNE)
    for i, (x, h) in enumerate(((150, 360), (300, 380), (780, 380), (930, 360))):
        on = t > 0.3 + i*0.4
        person(ctx, x, GY + 160, h, t=t*(2 if on else 1), seed=i, expr="laugh" if on else "surprised", arms="face" if on else "down",
               body=["#4b5d8a", "#6a4b8a", "#3d6b6a", "#e84a5f"][i], hair="#222")
        if on: haha(ctx, x, GY - 260, t, 0.3 + i*0.4, n=2, size=44)

def S_ending(ctx, t, S):
    hill_scene(ctx, t, 1.0, sun_y=GY - 520)
    people = [(130, 300, "#4b5d8a"), (260, 330, "#6a4b8a"), (420, 350, "#ffcf3f"), (600, 330, "#e84a5f"), (760, 340, "#3d6b6a"), (930, 310, "#c9a23a")]
    for i, (x, h, c) in enumerate(people):
        fall = (t + i*0.7) % 3.0
        a = ease((fall - 1.6)/0.3)*1.4 if fall > 1.6 else 0
        y = GY - 40 + abs(x - 540)*0.15
        ctx.save(); ctx.translate(x, y); ctx.rotate(a*(1 if i % 2 else -1)); ctx.translate(-x, -y)
        person(ctx, x, y, h, t=t*2, seed=i, expr="laugh", arms="up", body=c, hair="#222",
               skin=["#f2c9a0", "#c98d68", "#8d5a3b", "#f6d2b4", "#e8b98f", "#f2c9a0"][i])
        ctx.restore()
    haha(ctx, 540, GY - 640, t % 2.5, 0.0, n=3, size=70)

V = "am_michael"
scenes = [
    Scene("In this town, the sun only rises when somebody laughs.", S_rule, pad=0.6),
    Scene("So every morning at five a.m., old Mister Pip climbs the hill and tells a joke.", S_pip),
    Scene("For forty years, it worked. Every. Single. Day.", S_forty),
    Scene("Then one morning, Mister Pip retired, and moved to the beach.", S_retire),
    Scene("And the night just... kept going.", S_dark, pad=1.2),
    Scene("Comedians came from all over the world. Nobody laughed. We were too cold. Too tired. Too sad.", S_comedians),
    Scene("The mayor offered a million dollars to anyone who could make us laugh.", S_mayor),
    Scene("On day nine, a little girl named June climbed the hill, holding a joke she'd practiced all week.", S_june),
    Scene("She took a deep breath... and tripped. Face first. Into the snow.", S_trip, pad=0.6),
    Scene("She sat up. Snow on her nose. Snow in her hair. And she started laughing. At herself.", S_laugh, pad=0.8),
    Scene("Then someone else laughed. And someone else. And the sky turned orange.", S_sunrise, pad=1.2),
    Scene("Now, every morning, the whole town climbs the hill. Not to tell jokes. Just to fall in the snow. Together.", S_ending, pad=1.4),
]

if __name__ == "__main__":
    out = os.path.join(VIDEOS, "03_sunrise.mp4")
    # Bright and playful: C - G - Am - F
    print(build(scenes, out, V, chords=[[48, 55, 64], [43, 50, 59], [45, 52, 60], [41, 48, 57]], bpm=84, speed=1.1))
