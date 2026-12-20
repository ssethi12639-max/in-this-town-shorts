import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine")); sys.path.insert(0, HERE)
from engine import *
from cast import *
from part1 import GY, runaway, lamp, night_street, sunny_street   # same look as Parts 1-3

HILL_Y = 1240   # where the crest of the hill meets the bottom of the frame

# ---------------------------------------------------------------- sets
def dawn_sky(ctx, t, k):
    """k = 0: deep night, k = 1: full sunrise."""
    sky(ctx, mix("#1a2356", "#f5a25d", k), mix("#4a4f8a", "#ffe2a8", k))
    if k < 1: stars(ctx, t, n=50, seed=12, alpha=1 - k)

def hilltop(ctx, t, k=0.0, sun_k=None):
    dawn_sky(ctx, t, k)
    if sun_k is not None:   # the sun climbing out of the far hills, on the left
        sun(ctx, 230, lerp(1080, 760, ease(sun_k)), 95, "#ffcf4a")
    town(ctx, 1080, base=mix("#343d72", "#d39a7a", k), window="#ffd97a", roof=mix("#283060", "#a6604e", k), lit=0.12*(1 - k), seed=31, scale=0.55)
    hill(ctx, mix("#2b3a4a", "#6f9a58", k), 1000, H)
    ground(ctx, HILL_Y + 40, mix("#24303e", "#5e8a4b", k))

def grass(ctx, t, k=0.0):
    """Tall grass in front, so the two of them look like they're sitting in it."""
    col(ctx, mix("#1e2a36", "#4f7a3d", k)); ctx.rectangle(0, HILL_Y - 70, W, H); ctx.fill()
    col(ctx, mix("#2a3a48", "#6a9a50", k))
    for i in range(40):
        x = i*28 + 6; sway = 10*math.sin(t*2 + i*0.7)
        ctx.move_to(x - 9, HILL_Y - 65); ctx.line_to(x + sway, HILL_Y - 130 - (i*37 % 40)); ctx.line_to(x + 9, HILL_Y - 65); ctx.close_path(); ctx.fill()

def painted_wall(ctx, t, k=1.0):
    """The town's walls, covered in bright murals."""
    sunny_street(ctx, t)
    murals = [("#ff6b6b", 110, 1060), ("#ffd35c", 330, 1030), ("#4aa3a0", 560, 1070), ("#8c5fb8", 790, 1040), ("#5b6fb0", 980, 1075)]
    for i, (c, x, y) in enumerate(murals):
        a = clamp(k*len(murals) - i)
        if a <= 0: continue
        ctx.set_source_rgba(*hexc(c)[:3], 0.85*a)
        ctx.arc(x, y, 72, 0, 6.3); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.8*a); ctx.set_line_width(10)
        ctx.arc(x, y, 40, 0.4, 4.2); ctx.stroke()
        heart(ctx, x + 34, y + 44, 22, "#ffffff")

def future_shadow(ctx, x, y, h, t, alpha=0.55, kid=True, off=170, brush=True):
    """Maya's future, cast as her shadow: grown up, a paintbrush raised, holding a small kid's hand."""
    H_ = h*1.3
    ctx.save(); ctx.push_group()
    ctx.translate(x + off, y - 6); ctx.transform(cairo.Matrix(1, 0, -0.12, 1, 0, 0))
    def paintbrush(c, px, py, ph, hy, hr, b):
        if not brush: return
        bw = ph*0.34; sy = py - ph*0.18 - ph*0.42*0.8
        hx, hy2 = px - bw*0.8, sy - ph*0.25          # the raised left hand
        col(c, SHADOW["body"]); c.set_line_width(ph*0.035)
        c.move_to(hx, hy2); c.line_to(hx - ph*0.07, hy2 - ph*0.16); c.stroke()
        rrect(c, hx - ph*0.11, hy2 - ph*0.25, ph*0.07, ph*0.1, ph*0.02); c.fill()
    person(ctx, 0, 0, H_, t=t, seed=3, expr="closed", bob=False, hair_style="long", arms=("up" if brush else "down", "down"), prop=paintbrush,
           body=SHADOW["body"], skin=SHADOW["skin"], hair=SHADOW["hair"], legs=SHADOW["legs"])
    if kid:
        kh = H_*0.55
        person(ctx, H_*0.3, 0, kh, t=t, seed=9, expr="closed", bob=False, hair_style="short", arms=("up", "down"),
               body=SHADOW["body"], skin=SHADOW["skin"], hair=SHADOW["hair"], legs=SHADOW["legs"])
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()

# ---------------------------------------------------------------- scenes
def S_open(ctx, t, S):
    night_street(ctx, t)
    x = lerp(-100, 1180, t/S.dur)
    person(ctx, x, GY + 30, 470, t=t*1.6, expr="worried", walk=t*1.6, look=0.8, **MAYA)
    # the last moon before sunrise, already sinking
    if t > 0.4: tag(ctx, 540, 300, "LAST NIGHT", 56, bg="#1d1d28", fg="#ffffff", pop=ease_out_back((t - 0.4)/0.3))

def S_climb(ctx, t, S):
    hilltop(ctx, t, 0.04)
    p = ease(t/S.dur)
    person(ctx, lerp(80, 360, p), HILL_Y - 20 + 80*(1 - p), 470, t=t*1.5, expr="worried", walk=t*1.5 if t < S.dur*0.9 else 0, look=0.8, **MAYA)

def S_edge(ctx, t, S):
    hilltop(ctx, t, 0.08)
    runaway(ctx, 760, HILL_Y + 20, 420, t, look=(-0.6, -0.2), eyes=0.6, alpha=0.32)
    grass(ctx, t, 0.08)
    person(ctx, 250, HILL_Y + 10, 470, t=t, expr="surprised", look=0.8, **MAYA)

def S_didnt(ctx, t, S):
    hilltop(ctx, t, 0.1)
    runaway(ctx, 760, HILL_Y + 20, 420, t, look=(-0.6, -0.2), eyes=0.6, alpha=0.3)
    grass(ctx, t, 0.1)
    reach = t < S.dur*0.45
    person(ctx, 300, HILL_Y + 10, 470, t=t, expr="worried" if reach else "neutral", arms=("down", "out") if reach else "down", look=0.8, **MAYA)
    if not reach: tag(ctx, 300, 520, "no more chasing", 44, pop=ease_out_back((t - S.dur*0.45)/0.3))

def S_sit(ctx, t, S):
    hilltop(ctx, t, 0.14)
    sink = 50*ease(t/0.8)
    x = lerp(300, 560, ease(t/0.8))
    runaway(ctx, 760, HILL_Y + 20, 420, t, look=(-1, 0.1), eyes=0.7, alpha=0.32)
    person(ctx, x, HILL_Y - 30 + sink, 420, t=t, expr="neutral", walk=t if t < 0.8 else 0, look=0.8, **MAYA)
    grass(ctx, t, 0.14)

def sitting_pair(ctx, t, k, shadow_alpha, maya_expr="smile", look=0.8, eyes=0.8, shadow_look=(-1, 0)):
    runaway(ctx, 760, HILL_Y + 20, 420, t, look=shadow_look, eyes=eyes, alpha=shadow_alpha)
    person(ctx, 560, HILL_Y + 20, 420, t=t, expr=maya_expr, look=look, **MAYA)

def S_says(ctx, t, S):
    hilltop(ctx, t, 0.18)
    sitting_pair(ctx, t, 0.18, 0.34 + 0.1*ease(t/S.dur), maya_expr="neutral")
    grass(ctx, t, 0.18)
    p = ease_out_back((t - 0.3)/0.3)
    if p > 0: speech(ctx, 540, 330, "I don't know who I'll be.", 50, pop=p)
    p = ease_out_back((t - S.dur*0.5)/0.3)
    if p > 0: speech(ctx, 540, 480, "But I'm not scared to find out.", 50, pop=p)

def S_sunrise(ctx, t, S):
    k = ease(t/S.dur)
    hilltop(ctx, t, 0.2 + 0.8*k, sun_k=k)
    sitting_pair(ctx, t, k, 0.45 + 0.4*k, maya_expr="surprised" if t > S.dur*0.4 else "neutral", look=-0.6)
    grass(ctx, t, 0.2 + 0.8*k)
    # sunrays sweeping across
    ctx.set_source_rgba(1, 0.9, 0.6, 0.12*k)
    for i in range(6):
        a = -0.6 + i*0.25 + 0.03*math.sin(t)
        ctx.move_to(230, 800); ctx.line_to(230 + 1600*math.cos(a), 800 + 1600*math.sin(a))
        ctx.line_to(230 + 1600*math.cos(a + 0.08), 800 + 1600*math.sin(a + 0.08)); ctx.close_path(); ctx.fill()

def S_return(ctx, t, S):
    hilltop(ctx, t, 1.0, sun_k=1.0)
    turn, slide = S.dur*0.25, S.dur*0.55
    if t < slide:
        runaway(ctx, 760, HILL_Y + 20, 420, t, look=(-1, 0) if t > turn else (0.3, -0.2), eyes=1.0, alpha=0.85)
    else:   # it slides down into the ground and back to her feet
        p = ease((t - slide)/0.7)
        runaway(ctx, lerp(760, 600, p), HILL_Y + 20 + 200*p, 420*(1 - 0.6*p), t, look=(-1, 0), eyes=1 - p, alpha=0.85*(1 - p))
        ctx.set_source_rgba(0.08, 0.07, 0.11, 0.55*p); ellipse(ctx, 640, HILL_Y - 50, 170*p, 26*p); ctx.fill()
    person(ctx, 560, HILL_Y + 20, 420, t=t, expr="surprised" if t < slide else "happy", look=0.8, **MAYA)
    grass(ctx, t, 1.0)

def S_clear(ctx, t, S):
    sunny_street(ctx, t)
    future_shadow(ctx, 380, GY + 10, 560, t, alpha=0.5*ease(t/0.6) + 0.05, kid=False, brush=False)
    person(ctx, 380, GY + 10, 560, t=t, expr="happy", look=0.7, **MAYA)
    if t > 0.6:
        ctx.set_source_rgba(1, 1, 1, 0.25*clamp(1 - (t - 0.6)/0.6)); ctx.paint()

def S_painting(ctx, t, S):
    painted_wall(ctx, t, k=ease(t/S.dur))
    future_shadow(ctx, 330, GY + 10, 560, t, alpha=0.55, kid=False)
    person(ctx, 330, GY + 10, 560, t=t, expr="happy", look=0.7, **MAYA)
    if t > 0.5: tag(ctx, 760, 520, "an artist", 48, pop=ease_out_back((t - 0.5)/0.3))

def S_kid(ctx, t, S):
    painted_wall(ctx, t, k=1.0)
    future_shadow(ctx, 250, GY + 10, 560, t, alpha=0.72, kid=t > 0.3, off=140)
    person(ctx, 250, GY + 10, 560, t=t, expr="happy" if t < S.dur*0.6 else "cry", arms="face" if t > S.dur*0.6 else "down", look=0.7, **MAYA)
    if t > S.dur*0.55:
        p = ease((t - S.dur*0.55)/0.6)
        person(ctx, lerp(1250, 930, p), GY + 10, 640, t=t, expr="smile", walk=t if p < 1 else 0, look=-0.6, **NANI)

def S_point(ctx, t, S):
    sunny_street(ctx, t)
    for i, x in enumerate((110, 960)):
        person(ctx, x, GY + 10, 420, t=t, seed=i + 3, expr="surprised", look=0.7 if i == 0 else -0.7, body=TOWNSFOLK[i + 2], hair="#333")
    future_shadow(ctx, 400, GY + 10, 560, t, alpha=0.55, off=140)
    person(ctx, 400, GY + 10, 560, t=t, expr="happy", arms=("down", "hold") if t > S.dur*0.35 else "down", look=0.0, **MAYA)
    if t > S.dur*0.35:   # pointing down at her shadow
        p = ease_out_back((t - S.dur*0.35)/0.3)
        ctx.save(); ctx.translate(600, GY + 120); ctx.scale(p, p)
        col(ctx, "#ffe14d"); ctx.move_to(0, 40); ctx.line_to(-34, -10); ctx.line_to(-12, -10); ctx.line_to(-12, -60)
        ctx.line_to(12, -60); ctx.line_to(12, -10); ctx.line_to(34, -10); ctx.close_path(); ctx.fill(); ctx.restore()

V = VOICE
scenes = [
    Scene("In this town, your shadow shows your future. I had until sunrise to get mine back.", S_open, zoom=1.0),
    Scene("I ran past every lamp, all the way up the hill above town.", S_climb, zoom=1.0),
    Scene("My shadow was sitting at the very edge. So faint, I could almost see through it.", S_edge, zoom=1.0),
    Scene("Every night, I'd chased it. This time, I didn't.", S_didnt, zoom=1.0),
    Scene("I just sat down next to it.", S_sit, zoom=1.0, pad=0.4),
    Scene("And I said it out loud. I don't know who I'll be. But I'm not scared to find out.", S_says, zoom=1.0, cam=(1.0, 1.08), pad=0.5),
    Scene("Then the sun came up behind us.", S_sunrise, zoom=1.0, pad=1.0, sfx=[(0.2, sfx_shimmer(2.0), 0.5)]),
    Scene("My shadow turned. It looked at me. And it slid right back to my feet.", S_return, zoom=1.0, sfx=[(2.4, sfx_chime(), 0.5)]),
    Scene("And for the first time, it showed my future clearly.", S_clear, zoom=1.0, fade_in="white"),
    Scene("Grown-up me, painting the walls of this whole town.", S_painting, zoom=1.0),
    Scene("And holding my hand, a little kid, looking up at me… the way I look up at Nani.", S_kid, zoom=1.0, cam=(1.0, 1.08), pad=0.5),
    Scene("So now, when people ask who I'll be, I just point at the ground. Because…", S_point, zoom=1.0, pad=0.3),
]

if __name__ == "__main__":
    out = os.path.join(VIDEOS, "s01_lost_shadow_p4.mp4")
    # The payoff turns major: C - G - Am - F
    print(build(scenes, out, V, chords=[[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]], bpm=68))
