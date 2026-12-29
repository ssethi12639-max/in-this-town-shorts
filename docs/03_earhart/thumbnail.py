"""YouTube thumbnail (1280x720) for documentary #3 (Amelia Earhart)."""
import sys, os  # noqa
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "engine"))
import cairo, docu
from docu import load_image, txt, SERIF, SANS
W, H = 1280, 720
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, "assets")
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
c.set_source_rgb(0, 0, 0); c.paint()
img, _ = load_image(os.path.join(A, "electra_nose.jpg"))
sc = H/img.get_height()*1.05
c.push_group()
c.save(); c.translate(W*0.74, H*0.5); c.scale(sc, sc); c.translate(-img.get_width()*0.5, -img.get_height()*0.5)
c.set_source_surface(img, 0, 0); c.paint(); c.restore()
c.pop_group_to_source()
x0 = W*0.74 - img.get_width()*sc*0.5
m = cairo.LinearGradient(x0, 0, x0 + 170, 0); m.add_color_stop_rgba(0, 0, 0, 0, 0); m.add_color_stop_rgba(1, 0, 0, 0, 1); c.mask(m)
g = cairo.LinearGradient(0, 0, W*0.8, 0); g.add_color_stop_rgba(0, 0, 0, 0, 0.97); g.add_color_stop_rgba(0.6, 0, 0, 0, 0.8); g.add_color_stop_rgba(1, 0, 0, 0, 0)
c.set_source(g); c.paint()
txt(c, "AMELIA EARHART", 70, 190, 50, "#c9a86a", SANS, True, spacing=8)
txt(c, "THE LAST", 62, 330, 140, "#ffffff", SERIF, True)
txt(c, "SIGNAL", 62, 470, 140, "#ffffff", SERIF, True)
txt(c, "2 JULY 1937 · 7:58 A.M.", 70, 560, 44, "#ff6b4a", SANS, True, spacing=4)
s.write_to_png(os.path.join(HERE, "thumbnail.png"))
