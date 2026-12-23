"""YouTube thumbnail (1280x720) for documentary #2."""
import sys, os  # noqa
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "engine"))
import cairo
from docu import load_image, txt, SERIF, SANS
from PIL import Image
W, H = 1280, 720
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, "assets")
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
c.set_source_rgb(0, 0, 0); c.paint()
img, _ = load_image(os.path.join(A, "finalsink.jpg"))          # Hurley: the crushed Endurance, 1915
sc = W*0.62/img.get_width()
c.save(); c.translate(W*0.70, H*0.5); c.scale(sc, sc); c.translate(-img.get_width()*0.5, -img.get_height()*0.40)
c.set_source_surface(img, 0, 0); c.paint(); c.restore()
g = cairo.LinearGradient(0, 0, W*0.72, 0); g.add_color_stop_rgba(0, 0, 0, 0, 0.96); g.add_color_stop_rgba(0.62, 0, 0, 0, 0.8); g.add_color_stop_rgba(1, 0, 0, 0, 0)
c.set_source(g); c.paint()
txt(c, "SHACKLETON · 1915", 70, 170, 44, "#c9a86a", SANS, True, spacing=8)
txt(c, "28 MEN", 60, 350, 180, "#ffffff", SERIF, True)
txt(c, "NO SHIP. NO RADIO.", 70, 450, 62, "#ff6b4a", SANS, True, spacing=4)
txt(c, "Stranded on the Antarctic ice.", 72, 540, 36, "#e8e2d4", SANS)
p = os.path.join(HERE, "thumbnail.png"); s.write_to_png(p)
Image.open(p).convert("RGB").save(os.path.join(HERE, "thumbnail.jpg"), quality=90); os.remove(p)
