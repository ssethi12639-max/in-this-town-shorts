"""YouTube thumbnail (1280x720) for documentary #1."""
import sys, os  # noqa
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "engine"))
import cairo, docu
from docu import load_image, txt, SERIF, SANS
W, H = 1280, 720
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
c.set_source_rgb(0, 0, 0); c.paint()
img, _ = load_image(os.path.join(A, "as13-60-8588.jpg"))
sc = H/img.get_height()*1.55
c.save(); c.translate(W*0.78, H*0.47); c.scale(sc, sc); c.translate(-img.get_width()*0.5, -img.get_height()*0.45)
c.set_source_surface(img, 0, 0); c.paint(); c.restore()
g = cairo.LinearGradient(0, 0, W*0.75, 0); g.add_color_stop_rgba(0, 0, 0, 0, 0.95); g.add_color_stop_rgba(0.6, 0, 0, 0, 0.75); g.add_color_stop_rgba(1, 0, 0, 0, 0)
c.set_source(g); c.paint()
txt(c, "APOLLO 13", 70, 190, 52, "#c9a86a", SANS, True, spacing=10)
txt(c, "87 HOURS", 62, 370, 190, "#ffffff", SERIF, True)
txt(c, "TO GET HOME", 70, 470, 64, "#ff6b4a", SANS, True, spacing=6)
txt(c, "330,000 km from Earth. Oxygen leaking.", 72, 560, 34, "#e8e2d4", SANS)
s.write_to_png(os.path.join(os.path.dirname(os.path.abspath(__file__)), "thumbnail.png"))
