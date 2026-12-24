"""Series 02, Part 2 in the channel's original 2D style (24 Dec 2026 switch: the 2D Shorts far outperformed the blocky one).
Same story and lines as the blocky part2.py; original look (engine.py), soft pad music, same character voices."""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine")); sys.path.insert(0, HERE)
from engine import *

NARR = "am_puck"                      # Alex
VILLAIN_V = ("am_onyx", "deep+echo")  # the Ruler
NOAH_V = "am_liam"                    # Noah (only heard in this part)
GY = 1180

ALEX = dict(body="#24242d", skin="#f2c9a0", hair="#121014", hair_style="short", legs="#2c2c35")
RULER = dict(body="#1d1b24", skin="#2a2633", hair="#1d1b24", hair_style="short", legs="#17161d")
PURPLE = "#c45cff"

# ---------------------------------------------------------------- sets
def red_sky(ctx, t, k=1.0):
    sky(ctx, mix_hex("#2a1240", "#3a0a10", k), mix_hex("#6a2a6a", "#b0301e", k))

def mix_hex(a, b, k):
    ca, cb = hexc(a), hexc(b)
    return "#%02x%02x%02x" % tuple(int(255*(ca[i] + (cb[i] - ca[i])*k)) for i in range(3))

def eyes_in_sky(ctx, t, open_k, y=330, glow=1.0):
    """Two giant purple eyes opening in the sky."""
    for s in (-1, 1):
        cx = 540 + s*190
        ctx.save(); ctx.translate(cx, y); ctx.scale(1, max(0.02, open_k))
        g = cairo.RadialGradient(0, 0, 10, 0, 0, 170)
        g.add_color_stop_rgba(0, 0.95, 0.75, 1, 0.95*glow); g.add_color_stop_rgba(0.35, 0.77, 0.36, 1, 0.8*glow); g.add_color_stop_rgba(1, 0.4, 0.1, 0.6, 0)
        ctx.set_source(g); ellipse(ctx, 0, 0, 170, 80); ctx.fill()
        ctx.set_source_rgba(0.12, 0.02, 0.18, 0.95); ellipse(ctx, 0, 0, 22, 66); ctx.fill()   # slit pupil
        ctx.restore()

def floating_island(ctx, x, y, w, top="#4a4458", rock="#2c2836"):
    col(ctx, rock); ctx.move_to(x - w/2, y); ctx.line_to(x + w/2, y); ctx.line_to(x + w*0.18, y + w*0.45); ctx.line_to(x - w*0.12, y + w*0.6); ctx.close_path(); ctx.fill()
    col(ctx, top); rrect(ctx, x - w/2, y - 18, w, 30, 10); ctx.fill()

def ruins(ctx, t, base_y=GY - 40):
    rnd = random.Random(11)
    for i in range(7):
        x = 40 + i*160 + rnd.uniform(-30, 30); h = rnd.uniform(260, 560); w = rnd.uniform(90, 140)
        col(ctx, "#2a1418")
        ctx.move_to(x, base_y); ctx.line_to(x, base_y - h)
        for j in range(4):   # broken, jagged top
            ctx.line_to(x + w*(j + 0.5)/4, base_y - h + rnd.uniform(-40, 50)); ctx.line_to(x + w*(j + 1)/4, base_y - h + rnd.uniform(0, 70))
        ctx.line_to(x + w, base_y); ctx.close_path(); ctx.fill()
        for k in range(2):   # empty, glowing windows
            ctx.set_source_rgba(1, 0.35, 0.15, 0.35 + 0.15*math.sin(t*3 + i + k)); rrect(ctx, x + w*0.35, base_y - h*0.5 + k*90, w*0.3, 50, 6); ctx.fill()

def lava(ctx, t, top):
    g = cairo.LinearGradient(0, top, 0, 1920)
    g.add_color_stop_rgb(0, 1.0, 0.55, 0.1); g.add_color_stop_rgb(0.25, 0.9, 0.25, 0.05); g.add_color_stop_rgb(1, 0.4, 0.05, 0.02)
    ctx.set_source(g); ctx.rectangle(0, top, 1080, 1920 - top); ctx.fill()
    rnd = random.Random(5)
    for i in range(16):   # bubbles
        x = rnd.uniform(0, 1080); y = top + rnd.uniform(30, 700); ph = (t*0.7 + rnd.random()) % 1
        ctx.set_source_rgba(1, 0.85, 0.3, 0.6*(1 - ph)); ctx.arc(x, y, 8 + 22*ph, 0, 6.3); ctx.fill()
    g2 = cairo.LinearGradient(0, top - 300, 0, top)
    g2.add_color_stop_rgba(0, 1, 0.4, 0.1, 0); g2.add_color_stop_rgba(1, 1, 0.4, 0.1, 0.45)
    ctx.set_source(g2); ctx.rectangle(0, top - 300, 1080, 300); ctx.fill()

def embers(ctx, t, n=40, seed=2):
    rnd = random.Random(seed)
    for i in range(n):
        x0 = rnd.uniform(0, 1080); sp = rnd.uniform(60, 160); ph = rnd.random()*1900
        y = 1900 - ((t*sp + ph) % 1900); x = x0 + 30*math.sin(t*1.5 + i)
        ctx.set_source_rgba(1, rnd.uniform(0.4, 0.8), 0.15, 0.75); ctx.arc(x, y, rnd.uniform(3, 7), 0, 6.3); ctx.fill()

def block(ctx, x, y, s, rot=0.0, alpha=1.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    ctx.set_source_rgba(*hexc("#6b5a52", alpha)); rrect(ctx, -s/2, -s/2, s, s, 8); ctx.fill()
    ctx.set_source_rgba(*hexc("#8d7a6e", alpha)); rrect(ctx, -s/2, -s/2, s, s*0.28, 8); ctx.fill()
    ctx.set_source_rgba(0, 0, 0, 0.25*alpha); ctx.set_line_width(4); rrect(ctx, -s/2, -s/2, s, s, 8); ctx.stroke()
    ctx.restore()

def ruler(ctx, x, y, h, t, rise=1.0, talking=False):
    """The Ruler: dark armour, horns, glowing purple eyes. Feet at (x, y)."""
    y = y + (1 - ease(rise))*h*0.9
    g = cairo.RadialGradient(x, y - h*0.75, 20, x, y - h*0.75, h*0.9)
    g.add_color_stop_rgba(0, 0.77, 0.36, 1, 0.35); g.add_color_stop_rgba(1, 0.77, 0.36, 1, 0)
    ctx.set_source(g); ctx.paint()
    person(ctx, x, y, h, t=t, expr="angry", arms=("out", "out"), talking=talking, bob=True, **RULER)
    hy = y - h*0.18 - h*0.42 - h*0.22*0.85; r = h*0.22
    col(ctx, "#2b2833")
    for s in (-1, 1):   # horns
        ctx.move_to(x + s*r*0.45, hy - r*0.7); ctx.line_to(x + s*r*1.15, hy - r*1.75); ctx.line_to(x + s*r*0.85, hy - r*0.45); ctx.close_path(); ctx.fill()
    for s in (-1, 1):   # shoulder plates
        rrect(ctx, x + (s - 1)*h*0.13 + s*h*0.06, hy + r*1.05, h*0.26, h*0.07, 10); ctx.fill()
    for s in (-1, 1):   # glowing eyes, over the drawn face
        ex, ey = x + s*r*0.38, hy - r*0.02
        ge = cairo.RadialGradient(ex, ey, 2, ex, ey, r*0.45)
        ge.add_color_stop_rgba(0, 1, 0.85, 1, 1); ge.add_color_stop_rgba(0.3, 0.77, 0.36, 1, 0.9); ge.add_color_stop_rgba(1, 0.77, 0.36, 1, 0)
        ctx.set_source(ge); ctx.arc(ex, ey, r*0.45, 0, 6.3); ctx.fill()
    ctx.set_source_rgba(*hexc(PURPLE, 0.9 + 0.1*math.sin(t*4))); rrect(ctx, x - h*0.035, hy + r*1.6, h*0.07, h*0.07, 8); ctx.fill()   # chest gem

def portal(ctx, x, y, t, k=1.0):
    """A glowing doorway. Bottom-centre at (x, y)."""
    w, h = 230, 400
    g = cairo.RadialGradient(x, y - h/2, 20, x, y - h/2, 420)
    g.add_color_stop_rgba(0, 0.7, 0.95, 1, 0.55*k); g.add_color_stop_rgba(1, 0.7, 0.95, 1, 0)
    ctx.set_source(g); ctx.paint()
    ctx.set_source_rgba(0.85, 0.97, 1, 0.95*k); rrect(ctx, x - w/2, y - h, w, h, 110); ctx.fill()
    for i in range(3):
        p = (t*0.6 + i/3) % 1
        ctx.set_source_rgba(1, 1, 1, 0.6*(1 - p)*k); ctx.set_line_width(5)
        rrect(ctx, x - w/2 - p*60, y - h - p*60, w + p*120, h + p*60, 110 + p*30); ctx.stroke()
    if k > 0.5: tag(ctx, x, y - h - 70, "EXIT", 54, bg="#e8f8ff", fg="#1d3a50", pop=1.0)

def heartbeat(ctx, x, y, t):
    p = 1 + 0.18*max(0, math.sin(t*9))
    ctx.save(); ctx.translate(x, y); ctx.scale(p, p); heart(ctx, 0, 0, 90, "#ff4a6a"); ctx.restore()

# ---------------------------------------------------------------- scenes
def S_found(ctx, t, S):
    red_sky(ctx, t, clamp(t/S.dur)*0.6); stars(ctx, t, 50, alpha=0.6)
    eyes_in_sky(ctx, t, ease(clamp((t - 0.4)/1.6)), y=340)
    floating_island(ctx, 540, GY - 20, 760)
    person(ctx, 540, GY - 30, 430, t=t, expr="surprised", look=0.0, **ALEX)
    if t > S.dur*0.65:   # the eyes track him
        ctx.set_source_rgba(0.5, 0.1, 0.6, 0.15*math.sin(t*3)**2); ctx.paint()

def S_ruler(ctx, t, S):
    red_sky(ctx, t, 1.0); ruins(ctx, t); lava(ctx, t, GY - 40)
    talking = any(w[1] <= t < w[2] for w in S.wt)
    ruler(ctx, 620, GY - 60, 980, t, rise=clamp(t/1.6), talking=talking)
    person(ctx, 170, GY + 150, 300, t=t, expr="worried", look=0.7, **ALEX)

def S_bridge(ctx, t, S):
    red_sky(ctx, t, 1.0); lava(ctx, t, 820)
    for i in range(9):   # a bridge of floating blocks, into the distance
        s = 150 - i*12; x = 160 + i*110; y = GY - 40 - i*38 + 6*math.sin(t*2 + i)
        block(ctx, x, y, s)
    floating_island(ctx, 120, GY + 70, 300, top="#5a2a22", rock="#2a1418")
    person(ctx, 120, GY + 55, 380, t=t, expr="worried", look=0.8, **ALEX)
    embers(ctx, t)

def S_run(ctx, t, S):
    red_sky(ctx, t, 1.0); lava(ctx, t, GY + 80)
    run_x = lerp(-60, 1000, ease(clamp(t/(S.dur*0.92))))
    for i in range(9):
        x = 60 + i*120; behind = run_x - x
        if behind > 120:   # crumbles once he's past it
            f = clamp((behind - 120)/260)
            block(ctx, x, GY + f*f*700, 120, rot=f*1.2*(1 if i % 2 else -1), alpha=1 - f*0.7)
        else:
            block(ctx, x, GY + 4*math.sin(t*5 + i), 120)
    person(ctx, run_x, GY - 60, 380, t=t, expr="worried", walk=t*1.6, look=1.0, arms=("out", "out"), **ALEX)
    embers(ctx, t + 9)

def S_land(ctx, t, S):
    red_sky(ctx, t, 0.8); lava(ctx, t, GY + 160)
    col(ctx, "#3a2228"); rrect(ctx, 0, GY - 10, 1080, 200, 0); ctx.fill()
    col(ctx, "#5a3a34"); rrect(ctx, 0, GY - 20, 1080, 30, 10); ctx.fill()
    person(ctx, 540, GY - 10, 520, t=t*2.5, expr="surprised" if t < 1.2 else "worried", arms=("out", "out"), **ALEX)
    heartbeat(ctx, 760, 520, t)

def S_fork(ctx, t, S):
    sky(ctx, "#1a1430", "#3a2a5a"); stars(ctx, t, 40, alpha=0.5)
    col(ctx, "#241e34"); rrect(ctx, 0, GY - 10, 1080, 760, 0); ctx.fill()
    ctx.set_source_rgba(0.5, 0.05, 0.05, 0.75)   # the dark red path, to the left
    ctx.move_to(420, GY - 10); ctx.line_to(0, GY - 260); ctx.line_to(0, GY + 120); ctx.line_to(470, GY + 40); ctx.close_path(); ctx.fill()
    portal(ctx, 800, GY - 10, t, k=ease(clamp(t/1.2)))
    person(ctx, 480, GY + 10, 440, t=t, expr="happy" if t > S.dur*0.45 else "surprised", look=0.9, **ALEX)

def S_voice(ctx, t, S):
    sky(ctx, "#1a1430", "#3a2a5a")
    col(ctx, "#241e34"); rrect(ctx, 0, GY - 10, 1080, 760, 0); ctx.fill()
    portal(ctx, 800, GY - 10, t)
    g = cairo.LinearGradient(-200, 0, 560, 0); g.add_color_stop_rgba(0, 0, 0, 0, 0.95); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.set_source(g); ctx.paint()   # the dark, on the left
    reach = clamp(t/1.0)
    turned = t > 1.3
    person(ctx, lerp(560, 600, reach), GY + 10, 440, t=t, expr="surprised" if turned else "happy",
           look=-1.0 if turned else 1.0, arms=("down", "up") if not turned else "down", **ALEX)
    talking = any(w[1] <= t < w[2] for w in S.wt)
    if talking or t > 1.3:
        speech(ctx, 300, 640, "Wait! Please…", 56, pop=ease_out_back((t - 0.9)/0.3))

V = NARR
scenes = [
    Scene(["In this world, every choice matters.", "And something had just found me.", "Its eyes were watching me from the dark."], S_found, zoom=1.0,
          sfx=[(0.0, sfx_rumble(3.0), 0.3)]),
    Scene([("You wanted to explore this world? Then prove you're worthy.", *VILLAIN_V), ("Cross my bridge... if you can.", *VILLAIN_V)], S_ruler,
          zoom=1.0, fade_in=None, fx=lambda c, t, S_: embers(c, t), sfx=[(0.0, sfx_boom(), 0.7), (0.0, sfx_rumble(2.5), 0.35)]),
    Scene(["The only way forward... was a bridge of floating blocks.", "Over a sea of lava.",
           "If I fell, would I wake up at home? Or not at all?"], S_bridge, zoom=1.0),
    Scene(["So I ran.", "The blocks crumbled behind me, one by one.", "One wrong step, and I'd fall forever."], S_run, zoom=1.0, fade_in=None, pad=1.0,
          sfx=[(0.3, sfx_rumble(3.0), 0.35)]),
    Scene(["I barely made it.", "My heart was pounding so hard I could hear it."], S_land, zoom=1.0, fade_in=None, pad=0.6, sfx=[(0.0, sfx_boom(1.5), 0.35)]),
    Scene(["Then I found it.", "A glowing door. A way home.", "All I had to do was walk through."], S_fork, zoom=1.0, pad=0.3,
          sfx=[(0.3, sfx_shimmer(2.0), 0.3)]),
    Scene([("Wait! Please... don't leave me here!", NOAH_V)], S_voice, zoom=1.0, fade_in=None, lead=0.9, pad=1.1),
]

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(VIDEOS, "s02_in_this_world_p2_2d.mp4")
    print(build(scenes, out, V, chords=[[57, 60, 64], [53, 57, 60], [55, 59, 62], [52, 55, 59]], bpm=68))
