import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine")); sys.path.insert(0, HERE)
from engine import *
from cast import *

GY = 1180

# ---------------------------------------------------------------- series helpers
def ground_shadow(ctx, x, y, h, kind=None, alpha=0.5, t=0, seed=0, hair_style="short", off=150):
    """The 'future' shadow: a taller, grown-up silhouette cast on the wall behind and beside the person."""
    H = h*1.4
    ctx.save(); ctx.push_group()
    ctx.translate(x + off, y - 6); ctx.transform(cairo.Matrix(1, 0, -0.12, 1, 0, 0))
    def extra(c, px, py, ph, hy, hr, b):
        col(c, SHADOW["body"])
        if kind == "astronaut":
            c.arc(px, hy, hr*1.5, 0, 6.3); c.fill()                                  # helmet
            rrect(c, px - ph*0.24, py - ph*0.66, ph*0.12, ph*0.3, 10); c.fill()       # backpack
            c.set_line_width(6); c.move_to(px + hr*0.6, hy - hr*1.4); c.line_to(px + hr*0.9, hy - hr*2.1); c.stroke()  # antenna
            c.arc(px + hr*0.9, hy - hr*2.15, hr*0.15, 0, 6.3); c.fill()
        elif kind == "chef":
            rrect(c, px - hr*0.8, hy - hr*1.9, hr*1.6, hr*1.1, 12); c.fill()
            for dx in (-0.55, 0, 0.55): c.arc(px + dx*hr, hy - hr*1.95, hr*0.5, 0, 6.3); c.fill()
            c.set_line_width(ph*0.05); c.move_to(px + ph*0.17, py - ph*0.62); c.line_to(px + ph*0.36, py - ph*0.8); c.stroke()  # spoon
            c.arc(px + ph*0.38, py - ph*0.83, ph*0.04, 0, 6.3); c.fill()
    person(ctx, 0, 0, H, t=t, seed=seed, expr="closed", bob=False, hair_style=hair_style, arms=("down", "up") if kind == "chef" else "down",
           body=SHADOW["body"], skin=SHADOW["skin"], hair=SHADOW["hair"], legs=SHADOW["legs"], prop=extra)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()

def runaway(ctx, x, y, h, t, look=(0, 0), walk=0.0, eyes=1.0, alpha=1.0):
    """Maya's runaway shadow standing upright: all dark, two small white eyes, with a faint cold glow so it reads at night."""
    g = cairo.RadialGradient(x, y - h*0.5, h*0.1, x, y - h*0.5, h*0.75)
    g.add_color_stop_rgba(0, 0.65, 0.7, 1, 0.38*alpha); g.add_color_stop_rgba(1, 0.65, 0.7, 1, 0)
    ctx.set_source(g); ctx.arc(x, y - h*0.5, h*0.75, 0, 6.3); ctx.fill()
    hy, hr = person(ctx, x, y, h, t=t, seed=7, expr="closed", walk=walk, alpha=alpha, **SHADOW)
    if eyes > 0:
        ctx.set_source_rgba(1, 1, 1, eyes*alpha)
        for s in (-1, 1): ellipse(ctx, x + s*hr*0.34 + look[0]*hr*0.15, hy - hr*0.05 + look[1]*hr*0.15, hr*0.1, hr*0.13); ctx.fill()
    return hy, hr

def party_hat(ctx, x, y, h, hy, hr, b):
    col(ctx, "#ff4f8b"); ctx.move_to(x - hr*0.45, hy - hr*0.85); ctx.line_to(x + hr*0.1, hy - hr*1.9); ctx.line_to(x + hr*0.55, hy - hr*0.8); ctx.close_path(); ctx.fill()
    col(ctx, "#ffe14d"); ctx.arc(x + hr*0.1, hy - hr*1.92, hr*0.14, 0, 6.3); ctx.fill()

def sunny_street(ctx, t):
    sky(ctx, "#8fd0f5", "#fde8c8"); sun(ctx, 900, 330, 75)
    town(ctx, GY, base="#e0a27a", window="#fff1c4", roof="#b0644e", lit=0.3, seed=31)
    ground(ctx, GY, "#d8cbb5", "#e8dcc6")

def lamp(ctx, x, y, glow=1.0, h=520):
    col(ctx, "#2a2d3a"); ctx.rectangle(x - 9, y - h, 18, h); ctx.fill(); rrect(ctx, x - 40, y - h - 50, 80, 60, 12); ctx.fill()
    g = cairo.RadialGradient(x, y - h - 20, 5, x, y - h - 20, 130); g.add_color_stop_rgba(0, 1, 0.9, 0.6, 0.9*glow); g.add_color_stop_rgba(1, 1, 0.9, 0.6, 0)
    ctx.set_source(g); ctx.arc(x, y - h - 20, 130, 0, 6.3); ctx.fill()
    g = cairo.RadialGradient(x, y + 20, 10, x, y + 20, 230); g.add_color_stop_rgba(0, 1, 0.88, 0.55, 0.45*glow); g.add_color_stop_rgba(1, 1, 0.88, 0.55, 0)
    ctx.set_source(g); ctx.save(); ctx.translate(x, y + 20); ctx.scale(1, 0.3); ctx.arc(0, 0, 230, 0, 6.3); ctx.restore(); ctx.fill()

def night_street(ctx, t, lamps=(170, 540, 910)):
    sky(ctx, "#1a2356", "#4a4f8a"); stars(ctx, t, n=50, seed=12); moon(ctx, 860, 260, 55, "#1f2a5e")
    town(ctx, GY, base="#343d72", window="#ffd97a", roof="#283060", lit=0.12, seed=31)
    ground(ctx, GY, "#4a4e6e", "#5a5e80")
    for lx in lamps: lamp(ctx, lx, GY + 30)

# ---------------------------------------------------------------- scenes
def S_rule(ctx, t, S):
    sunny_street(ctx, t)
    ground_shadow(ctx, 330, GY + 10, 470, "astronaut", t=t, seed=1)
    person(ctx, 330, GY + 10, 470, t=t, seed=1, expr="happy", body="#5b6fb0", hair="#3a2618", hair_style="spiky")
    ground_shadow(ctx, 700, GY + 10, 450, "chef", t=t, seed=2, hair_style="bun", off=150)
    person(ctx, 700, GY + 10, 450, t=t, seed=2, expr="smile", body="#c9a23a", hair="#6b4a2a", hair_style="bun")
    if t > 0.5: tag(ctx, 480, head_top(GY + 10, 470*1.4) - 40, "astronaut", 40, pop=ease_out_back((t - 0.5)/0.3))
    if t > 0.9: tag(ctx, 850, head_top(GY + 10, 450*1.4) - 40, "chef", 40, pop=ease_out_back((t - 0.9)/0.3))

def S_kids(ctx, t, S):
    sunny_street(ctx, t)
    k = ease(t/1.0)
    ground_shadow(ctx, 300, GY + 10, 500, "astronaut", t=t, seed=1, alpha=0.5)
    person(ctx, 300, GY + 10, 500, t=t, seed=1, expr="happy", arms=("down", "up"), body="#5b6fb0", hair="#3a2618", hair_style="spiky")
    ground_shadow(ctx, 700, GY + 10, 470, "chef", t=t, seed=2, alpha=0.5, hair_style="bun")
    person(ctx, 700, GY + 10, 470, t=t, seed=2, expr="happy", body="#c9a23a", hair="#6b4a2a", hair_style="bun")

def S_nani(ctx, t, S):
    sunny_street(ctx, t)
    ground_shadow(ctx, 420, GY + 10, 760, None, t=t, hair_style="bun", alpha=0.45, off=200)
    person(ctx, 420, GY + 10, 760, t=t, expr="happy", talking=t > S.dur*0.45, **NANI)
    if t > 0.6: tag(ctx, 700, head_top(GY + 10, 760*1.4) + 10, "just Nani", 44, pop=ease_out_back((t - 0.6)/0.3))

def S_birthday(ctx, t, S):
    sunny_street(ctx, t)
    # front door
    col(ctx, "#7a4f33"); rrect(ctx, 120, GY - 560, 280, 560, 20); ctx.fill(); col(ctx, "#ffd35c"); ctx.arc(360, GY - 280, 14, 0, 6.3); ctx.fill()
    person(ctx, lerp(260, 560, ease(t/2.0)), GY + 10, 560, t=t, expr="happy", walk=t if t < 2 else 0, prop=party_hat, **MAYA)
    if t > 1.0: tag(ctx, 760, 640, "12 TODAY", 48, bg="#ffe14d", pop=ease_out_back((t - 1.0)/0.3))

def S_step(ctx, t, S):
    sunny_street(ctx, t)
    for i, (x, h) in enumerate(((130, 420), (950, 430))):
        ground_shadow(ctx, x, GY + 10, h, None, t=t, seed=i)
        person(ctx, x, GY + 10, h, t=t, seed=i, expr="surprised" if t > 1.2 else "neutral", look=0.7 if i == 0 else -0.7, body=TOWNSFOLK[i], hair="#333")
    ground_shadow(ctx, 760, GY + 10, 640, None, t=t, hair_style="bun", alpha=0.45)
    person(ctx, 760, GY + 10, 640, t=t, expr="surprised" if t > 1.2 else "smile", look=-0.6, **NANI)
    person(ctx, 450, GY + 10, 560, t=t, expr="smile" if t < 1.2 else "worried", prop=party_hat, **MAYA)

def S_none(ctx, t, S):
    sunny_street(ctx, t)
    # bright empty spot where her shadow should be
    g = cairo.RadialGradient(540, GY + 120, 10, 540, GY + 120, 300); g.add_color_stop_rgba(0, 1, 1, 0.9, 0.55); g.add_color_stop_rgba(1, 1, 1, 0.9, 0)
    ctx.set_source(g); ctx.save(); ctx.translate(540, GY + 120); ctx.scale(1, 0.4); ctx.arc(0, 0, 300, 0, 6.3); ctx.restore(); ctx.fill()
    person(ctx, 540, GY + 10, 700, t=t, expr="surprised", look=0, arms="out", prop=party_hat, **MAYA)
    if t > 0.9:
        ctx.set_source_rgba(0.9, 0.2, 0.2, 0.9); ctx.set_line_width(10); ctx.set_dash([24, 16])
        ctx.save(); ctx.translate(500, GY + 150); ctx.scale(1, 0.35); ctx.arc(0, 0, 230, 0, 6.3); ctx.restore(); ctx.stroke(); ctx.set_dash([])
        tag(ctx, 540, GY + 330, "NO SHADOW", 56, bg="#1d1d28", fg="#ffffff", pop=ease_out_back((t - 0.9)/0.3))

def S_whisper(ctx, t, S):
    sunny_street(ctx, t)
    for i, x in enumerate((110, 960)):
        ground_shadow(ctx, x, GY + 10, 420, None, t=t, seed=i + 3)
        person(ctx, x, GY + 10, 420, t=t, seed=i + 3, expr="worried", talking=True, look=0.7 if i == 0 else -0.7, body=TOWNSFOLK[i + 2], hair="#333")
        if int(t*2 + i) % 2 == 0: speech(ctx, x + (90 if i == 0 else -90), GY - 520, "psst…", 36)
    ground_shadow(ctx, 640, GY + 10, 640, None, t=t, hair_style="bun", alpha=0.45)
    person(ctx, 640, GY + 10, 640, t=t, expr="smile", talking=t > S.dur*0.5, arms=("out", "down"), look=-0.6, **NANI)
    person(ctx, 420, GY + 10, 520, t=t, expr="sad", arms=("down", "out"), prop=party_hat, **MAYA)

def S_window(ctx, t, S):
    room(ctx, wall="#3c3a5a", floor="#2e2b44", floor_y=GY, window=False)
    # big window
    col(ctx, "#d9d2c0"); rrect(ctx, 320, 380, 540, 620, 20); ctx.fill()
    col(ctx, "#0b1030"); rrect(ctx, 345, 405, 490, 570, 10); ctx.fill()
    ctx.save(); rrect(ctx, 345, 405, 490, 570, 10); ctx.clip(); stars(ctx, t, n=12, seed=4); ctx.restore()
    col(ctx, "#d9d2c0"); ctx.rectangle(585, 405, 12, 570); ctx.fill()
    # bed
    col(ctx, "#5c4a7a"); rrect(ctx, 40, GY - 160, 300, 160, 20); ctx.fill(); col(ctx, "#ffffff"); rrect(ctx, 60, GY - 200, 120, 60, 20); ctx.fill()
    x = lerp(250, 560, ease((t - 0.6)/1.4))
    person(ctx, x, GY + 10, 520, t=t, expr="worried" if t < 1.5 else "neutral", look=0.3, walk=t if 0.6 < t < 2.0 else 0, **MAYA)

def S_walking(ctx, t, S):
    night_street(ctx, t)
    # the house window up-left, Maya watching
    x = lerp(100, 720, t/S.dur)
    runaway(ctx, x, GY + 30, 330, t, look=(1, 0), walk=t, eyes=0.0)

def S_stops(ctx, t, S):
    night_street(ctx, t)
    stop, turn, look_up = 0.4, S.dur*0.35, S.dur*0.62
    x = 720 if t > stop else lerp(640, 720, t/stop)
    eyes = clamp((t - turn)/0.3)
    look = (0, -1) if t > look_up else (0.4, 0)
    runaway(ctx, x, GY + 30, 360, t, look=look, walk=0 if t > stop else t, eyes=eyes)
    # her lit window, top-left
    col(ctx, "#1b2140"); ctx.rectangle(0, 120, 360, 700); ctx.fill()
    col(ctx, "#ffd97a"); rrect(ctx, 90, 300, 200, 230, 8); ctx.fill()
    person(ctx, 190, 560, 300, t=t, expr="worried" if t < look_up else "surprised", look=0.6, **MAYA)
    col(ctx, "#1b2140"); ctx.rectangle(80, 530, 220, 290); ctx.fill()

def S_hair(ctx, t, S):
    night_street(ctx, t, lamps=(540,))
    runaway(ctx, 540, GY + 260, 900, t, look=(0, -1), eyes=1.0)
    # wind in the hair
    ctx.set_source_rgba(1, 1, 1, 0.15)
    for i in range(3):
        k = (t*0.8 + i/3) % 1; ctx.set_line_width(4); ctx.move_to(100 + k*900, 400 + i*70); ctx.line_to(180 + k*900, 400 + i*70); ctx.stroke()

def S_runs(ctx, t, S):
    night_street(ctx, t)
    run = S.dur*0.45
    x = 700 if t < run else 700 + (t - run)**1.6*650
    runaway(ctx, x, GY + 30, 360, t*2, look=(1, 0) if t > run else (0, -1), walk=t*2 if t > run else 0, eyes=1.0)
    col(ctx, "#1b2140"); ctx.rectangle(0, 120, 360, 700); ctx.fill()
    col(ctx, "#ffd97a"); rrect(ctx, 90, 300, 200, 230, 8); ctx.fill()
    person(ctx, 190, 560, 300, t=t, expr="surprised", arms="up" if t > run else "down", look=0.8, **MAYA)
    col(ctx, "#1b2140"); ctx.rectangle(80, 530, 220, 290); ctx.fill()

V = VOICE
scenes = [
    Scene("In this town, your shadow shows who you'll be in ten years.", S_rule, pad=0.3),
    Scene("Tommy's shadow wears a space helmet. The baker's daughter's shadow wears a chef's hat.", S_kids),
    Scene("My Nani's shadow is just… Nani. She says that's because she already became who she wanted to be.", S_nani, zoom=1.0),
    Scene("Yesterday was my twelfth birthday. The day your shadow finally shows up clear.", S_birthday),
    Scene("I stepped into the sunlight, and the whole street went quiet.", S_step),
    Scene("Because I didn't have a shadow. At all.", S_none, cam=(1.0, 1.12), pad=0.6),
    Scene("People whispered. Nani squeezed my hand and said it was probably nothing.", S_whisper),
    Scene("But that night, I couldn't sleep. So I went to my window.", S_window),
    Scene("Down on the empty street, under the lamps, a small shadow was walking. With nobody attached to it.", S_walking),
    Scene("It stopped. It turned around. And it looked right up at my window.", S_stops, zoom=1.0),
    Scene("It had my hair.", S_hair, cam=(1.0, 1.1), pad=0.6, zoom=1.0),
    Scene("It was my shadow. And it was running away.", S_runs, pad=0.9, zoom=1.0),
]

if __name__ == "__main__":
    out = os.path.join(VIDEOS, "s01_lost_shadow_p1.mp4")
    # Mysterious minor progression: Am - F - Dm - E
    print(build(scenes, out, V, chords=[[57, 60, 64], [53, 57, 60], [50, 53, 57], [52, 56, 59]], bpm=68))
