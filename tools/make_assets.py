import math, os, sys
try:
    import cairo
except ImportError:
    import cairocffi as cairo

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

def logo(ctx, s):
    """NurOS logo: rounded squircle with warm gradient and a white rising-sun mark."""
    r = s * 0.225
    ctx.new_path()
    ctx.move_to(r, 0); ctx.line_to(s - r, 0)
    ctx.curve_to(s, 0, s, 0, s, r); ctx.line_to(s, s - r)
    ctx.curve_to(s, s, s, s, s - r, s); ctx.line_to(r, s)
    ctx.curve_to(0, s, 0, s, 0, s - r); ctx.line_to(0, r)
    ctx.curve_to(0, 0, 0, 0, r, 0); ctx.close_path()
    g = cairo.LinearGradient(0, 0, s, s)
    g.add_color_stop_rgb(0.0, 1.00, 0.72, 0.30)
    g.add_color_stop_rgb(0.5, 1.00, 0.42, 0.45)
    g.add_color_stop_rgb(1.0, 0.45, 0.30, 0.95)
    ctx.set_source(g); ctx.fill()
    # sun
    cx, cy = s * 0.5, s * 0.60
    ctx.set_source_rgba(1, 1, 1, 1)
    ctx.arc(cx, cy, s * 0.19, math.pi, 2 * math.pi); ctx.close_path(); ctx.fill()
    # rays
    ctx.set_line_width(s * 0.045); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for a in (-160, -125, -90, -55, -20):
        t = math.radians(a)
        ctx.move_to(cx + math.cos(t) * s * 0.26, cy + math.sin(t) * s * 0.26)
        ctx.line_to(cx + math.cos(t) * s * 0.34, cy + math.sin(t) * s * 0.34)
        ctx.stroke()
    # horizon
    ctx.set_line_width(s * 0.05)
    ctx.move_to(s * 0.22, s * 0.70); ctx.line_to(s * 0.78, s * 0.70); ctx.stroke()

for size in (512, 256, 128, 64, 48):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size)
    logo(cairo.Context(surf), size)
    surf.write_to_png(f"{OUT}/logo-{size}.png")
svg = cairo.SVGSurface(f"{OUT}/logo.svg", 512, 512)
logo(cairo.Context(svg), 512); svg.finish()

# Plymouth/boot watermark: logo + name text on transparent bg
W, H = 600, 260
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
c = cairo.Context(surf)
c.save(); c.translate(W / 2 - 80, 0); logo(c, 160); c.restore()
c.set_source_rgb(1, 1, 1)
c.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
c.set_font_size(54)
xb, yb, tw, th, _, _ = c.text_extents("NurOS")
c.move_to(W / 2 - tw / 2 - xb, 235); c.show_text("NurOS")
surf.write_to_png(f"{OUT}/boot-logo.png")

def wallpaper(path, dark):
    W, H = 3840, 2160
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(surf)
    bg = cairo.LinearGradient(0, 0, W, H)
    if dark:
        bg.add_color_stop_rgb(0, 0.05, 0.05, 0.16); bg.add_color_stop_rgb(1, 0.10, 0.04, 0.18)
    else:
        bg.add_color_stop_rgb(0, 1.00, 0.86, 0.70); bg.add_color_stop_rgb(1, 0.78, 0.74, 1.00)
    c.set_source(bg); c.paint()
    waves = [
        ((1.00, 0.70, 0.35), (1.00, 0.45, 0.50), 0.62, 260, 0.0),
        ((1.00, 0.45, 0.50), (0.60, 0.35, 0.95), 0.72, 220, 1.3),
        ((0.55, 0.35, 0.95), (0.25, 0.40, 0.95), 0.82, 180, 2.4),
    ]
    for (a, b, base, amp, ph) in waves:
        c.new_path(); c.move_to(0, H)
        for x in range(0, W + 1, 16):
            y = H * base - amp * math.sin(x / W * 2.2 * math.pi + ph) - 120 * math.sin(x / W * 5 * math.pi + ph * 2)
            c.line_to(x, y)
        c.line_to(W, H); c.close_path()
        g = cairo.LinearGradient(0, H * base - amp, W, H)
        alpha = 0.75 if dark else 0.85
        if dark:
            a = tuple(v * 0.75 for v in a); b = tuple(v * 0.75 for v in b)
        g.add_color_stop_rgba(0, *a, alpha); g.add_color_stop_rgba(1, *b, alpha)
        c.set_source(g); c.fill()
    surf.write_to_png(path)

wallpaper(f"{OUT}/wallpaper.png", False)
wallpaper(f"{OUT}/wallpaper-dark.png", True)
print("ok")
