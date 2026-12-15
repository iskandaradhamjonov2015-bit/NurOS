"""NurOS rasmlari: logotip, fon rasmlari, yuklanish ekrani. Yig'ish vaqtida chiziladi."""
import math, os, sys
try:
    import cairo
except ImportError:
    import cairocffi as cairo

OUT = sys.argv[1]
NAME = sys.argv[2] if len(sys.argv) > 2 else "NurOS"
VERSION = sys.argv[3] if len(sys.argv) > 3 else ""
os.makedirs(OUT, exist_ok=True)

TILES = [  # (rang1, rang2) har bir oyna-plitka uchun
    ((1.00, 0.55, 0.15), (1.00, 0.36, 0.30)),   # to'q sariq
    ((1.00, 0.27, 0.55), (0.93, 0.20, 0.75)),   # pushti
    ((0.20, 0.70, 1.00), (0.25, 0.45, 1.00)),   # moviy
    ((0.55, 0.35, 1.00), (0.40, 0.25, 0.95)),   # binafsha
]

def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()

def logo(ctx, s):
    """NurOS 1.1 logotipi: to'rtta yumaloq rangli plitka (oyna) va markazda oq quyosh."""
    gap = s * 0.06
    t = (s - gap) / 2
    for i, (a, b) in enumerate(TILES):
        x = (i % 2) * (t + gap)
        y = (i // 2) * (t + gap)
        g = cairo.LinearGradient(x, y, x + t, y + t)
        g.add_color_stop_rgb(0, *a); g.add_color_stop_rgb(1, *b)
        rrect(ctx, x, y, t, t, t * 0.32)
        ctx.set_source(g); ctx.fill()
    cx = cy = s / 2
    # quyosh atrofidagi oq halqa (plitkalarni ajratadi)
    ctx.arc(cx, cy, s * 0.215, 0, 2 * math.pi)
    ctx.set_source_rgb(1, 1, 1); ctx.fill()
    g = cairo.RadialGradient(cx - s * 0.04, cy - s * 0.04, s * 0.02, cx, cy, s * 0.17)
    g.add_color_stop_rgb(0, 1.00, 0.93, 0.45)
    g.add_color_stop_rgb(1, 1.00, 0.70, 0.10)
    ctx.arc(cx, cy, s * 0.16, 0, 2 * math.pi)
    ctx.set_source(g); ctx.fill()

for size in (512, 256, 128, 64, 48):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size)
    logo(cairo.Context(surf), size)
    surf.write_to_png(f"{OUT}/logo-{size}.png")
svg = cairo.SVGSurface(f"{OUT}/logo.svg", 512, 512)
logo(cairo.Context(svg), 512); svg.finish()

def text_center(c, txt, size, y, weight=cairo.FONT_WEIGHT_BOLD, W=600):
    c.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, weight)
    c.set_font_size(size)
    xb, yb, tw, th, _, _ = c.text_extents(txt)
    c.move_to(W / 2 - tw / 2 - xb, y); c.show_text(txt)

# Plymouth (yuklanish) belgisi: logo + nom, shaffof fonda
W, H = 600, 260
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
c = cairo.Context(surf)
c.save(); c.translate(W / 2 - 80, 0); logo(c, 160); c.restore()
c.set_source_rgb(1, 1, 1)
text_center(c, NAME, 54, 235, W=W)
surf.write_to_png(f"{OUT}/boot-logo.png")

# ISO yuklanish menyusi foni (640x480): SVG va PNG
def splash(c):
    W, H = 640, 480
    bg = cairo.LinearGradient(0, 0, W, H)
    bg.add_color_stop_rgb(0, 0.10, 0.07, 0.22); bg.add_color_stop_rgb(1, 0.20, 0.08, 0.30)
    c.rectangle(0, 0, W, H); c.set_source(bg); c.fill()
    c.save(); c.translate(40, 40); logo(c, 110); c.restore()
    c.set_source_rgb(1, 1, 1)
    c.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(40); c.move_to(175, 95); c.show_text(NAME)
    c.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(18); c.set_source_rgb(0.85, 0.82, 0.95)
    c.move_to(177, 125); c.show_text(f"Versiya {VERSION}".strip())
s = cairo.SVGSurface(f"{OUT}/splash.svg", 640, 480); splash(cairo.Context(s)); s.finish()
s = cairo.ImageSurface(cairo.FORMAT_RGB24, 640, 480); splash(cairo.Context(s)); s.write_to_png(f"{OUT}/splash.png")

def wallpaper(path, dark):
    W, H = 3840, 2160
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(surf)
    bg = cairo.LinearGradient(0, 0, W, H)
    if dark:
        bg.add_color_stop_rgb(0, 0.05, 0.05, 0.16); bg.add_color_stop_rgb(1, 0.10, 0.04, 0.18)
    else:
        bg.add_color_stop_rgb(0, 1.00, 0.88, 0.72); bg.add_color_stop_rgb(1, 0.78, 0.86, 1.00)
    c.set_source(bg); c.paint()
    waves = [
        ((1.00, 0.62, 0.20), (1.00, 0.35, 0.45), 0.60, 260, 0.0),
        ((1.00, 0.30, 0.60), (0.60, 0.35, 1.00), 0.71, 220, 1.3),
        ((0.30, 0.62, 1.00), (0.45, 0.30, 0.98), 0.82, 180, 2.4),
    ]
    for (a, b, base, amp, ph) in waves:
        c.new_path(); c.move_to(0, H)
        for x in range(0, W + 1, 16):
            y = H * base - amp * math.sin(x / W * 2.2 * math.pi + ph) - 120 * math.sin(x / W * 5 * math.pi + ph * 2)
            c.line_to(x, y)
        c.line_to(W, H); c.close_path()
        g = cairo.LinearGradient(0, H * base - amp, W, H)
        alpha = 0.75 if dark else 0.88
        if dark:
            a = tuple(v * 0.75 for v in a); b = tuple(v * 0.75 for v in b)
        g.add_color_stop_rgba(0, *a, alpha); g.add_color_stop_rgba(1, *b, alpha)
        c.set_source(g); c.fill()
    surf.write_to_png(path)

wallpaper(f"{OUT}/wallpaper.png", False)
wallpaper(f"{OUT}/wallpaper-dark.png", True)
print("ok")
