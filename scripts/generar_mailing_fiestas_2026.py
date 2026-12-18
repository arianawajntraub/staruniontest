#!/usr/bin/env python3
"""
Generador del banner horizontal 1200x500 (PACK 2 · Cero Alcohol) para el mailing
de Fiestas 2026-2027 de Star Union S.R.L. en Perfit.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = "/Users/arianawajntraub/Documents/antigravity/star-union"
CLEANY_PATH = os.path.join(ROOT, "comunicacion-interna/almuerzo-2026/assets/cleany-navidad-2.png")
FONT_BOLD = os.path.join(ROOT, "assets/fonts/OpenSans-Bold.ttf")
FONT_EXTRABOLD = os.path.join(ROOT, "assets/fonts/OpenSans-ExtraBold.ttf")
OUT_DIR = os.path.join(ROOT, "redes-sociales/piezas")
OUT_PNG = os.path.join(OUT_DIR, "banner-email-fiestas-2026-cleany.png")
OUT_JPG = os.path.join(OUT_DIR, "banner-email-fiestas-2026-cleany.jpg")

W, H = 1200, 500
SCALE = 2
SW, SH = W * SCALE, H * SCALE

BG_IVORY = (252, 251, 247, 255)      # #FCFBF7
GREEN_SU = (3, 88, 45, 255)          # #03582D
GREEN_DARK = (2, 65, 33, 255)        # #024121
GOLD_LINE = (230, 180, 34, 255)      # #E6B422
YELLOW_STAR = (255, 204, 41, 255)    # #FFCC29
WHITE = (255, 255, 255, 255)


def star_points(cx, cy, r_outer, r_inner, points=5, rotation_deg=-90):
    pts = []
    for i in range(points * 2):
        r = r_outer if i % 2 == 0 else r_inner
        ang = math.radians(rotation_deg + i * (180.0 / points))
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


def diamond_sparkle(cx, cy, r_outer, r_inner):
    return star_points(cx, cy, r_outer, r_inner, points=4, rotation_deg=-90)


def draw_gold_bubble(canvas: Image.Image, cx: int, cy: int, radius: int, alpha: int = 230):
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # Soft outer rim
    d.ellipse([cx - radius, cy - radius, cx + radius, cy + radius],
              fill=(235, 190, 60, alpha), outline=(210, 160, 28, alpha), width=2)
    # Inner lighter core
    ir = max(2, int(radius * 0.72))
    d.ellipse([cx - ir - int(radius * 0.12), cy - ir - int(radius * 0.12),
               cx + ir - int(radius * 0.12), cy + ir - int(radius * 0.12)],
              fill=(255, 224, 115, alpha))
    # Tiny white specular dot
    sr = max(2, int(radius * 0.25))
    sx = cx - int(radius * 0.34)
    sy = cy - int(radius * 0.34)
    d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(255, 255, 255, min(245, alpha + 15)))
    canvas.alpha_composite(layer)


def draw_pino_emblem(canvas: Image.Image, cx: int, cy: int, radius: int):
    d = ImageDraw.Draw(canvas)
    # White circular badge with double gold/green subtle border
    d.ellipse([cx - radius, cy - radius, cx + radius, cy + radius],
              fill=WHITE, outline=GOLD_LINE, width=6)
    inner_r = radius - 10
    d.ellipse([cx - inner_r, cy - inner_r, cx + inner_r, cy + inner_r],
              outline=(230, 180, 34, 130), width=2)

    # Trunk
    tw = int(radius * 0.16)
    th = int(radius * 0.18)
    trunk_top = cy + int(radius * 0.34)
    d.rectangle([cx - tw // 2, trunk_top, cx + tw // 2, trunk_top + th], fill=GOLD_LINE)

    # Three layered pine tiers in #03582D
    tiers = [
        (cy - int(radius * 0.36), cy - int(radius * 0.04), int(radius * 0.28)),
        (cy - int(radius * 0.16), cy + int(radius * 0.17), int(radius * 0.40)),
        (cy + int(radius * 0.03), cy + int(radius * 0.38), int(radius * 0.50)),
    ]
    for top_y, bot_y, half_w in tiers:
        d.polygon([(cx, top_y), (cx - half_w, bot_y), (cx + half_w, bot_y)], fill=GREEN_SU)

    # Top gold star
    star_y = cy - int(radius * 0.44)
    d.polygon(star_points(cx, star_y, radius * 0.19, radius * 0.085, 5, -90), fill=YELLOW_STAR)

    # Small gold ornaments inside pine
    for ox, oy in [(-0.12, 0.04), (0.10, 0.10), (-0.18, 0.26), (0.16, 0.29), (0.0, 0.20)]:
        br = max(4, int(radius * 0.048))
        px = cx + int(radius * ox)
        py = cy + int(radius * oy)
        d.ellipse([px - br, py - br, px + br, py + br], fill=YELLOW_STAR)


def draw_2027_emblem(canvas: Image.Image, cx: int, cy: int, radius: int, font_num):
    d = ImageDraw.Draw(canvas)
    # Dark green badge with gold border
    d.ellipse([cx - radius, cy - radius, cx + radius, cy + radius],
              fill=GREEN_DARK, outline=GOLD_LINE, width=6)

    # Dashed inner gold ring
    ring_r = radius - 16
    segments = 24
    for i in range(segments):
        a1 = i * (360.0 / segments)
        a2 = a1 + (360.0 / segments) * 0.52
        d.arc([cx - ring_r, cy - ring_r, cx + ring_r, cy + ring_r],
              start=a1, end=a2, fill=GOLD_LINE, width=3)

    # Small star at top
    d.polygon(star_points(cx, cy - int(radius * 0.45), radius * 0.13, radius * 0.055, 5, -90),
              fill=YELLOW_STAR)

    # Crisp "2027" centered
    text = "2027"
    bbox = d.textbbox((0, 0), text, font=font_num)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = cx - tw // 2 - bbox[0]
    ty = cy - th // 2 - bbox[1] + int(radius * 0.02)
    d.text((tx, ty), text, font=font_num, fill=WHITE)

    # Three 4-point sparkles below 2027
    for sx_off, sr in [(-0.26, 0.06), (0.0, 0.08), (0.26, 0.06)]:
        d.polygon(diamond_sparkle(cx + radius * sx_off, cy + radius * 0.43, radius * sr, radius * sr * 0.35),
                  fill=YELLOW_STAR)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    canvas = Image.new("RGBA", (SW, SH), BG_IVORY)
    d = ImageDraw.Draw(canvas)

    # Double rounded frame matching PACK 2
    outer_pad = 14 * SCALE
    inner_pad = 24 * SCALE
    d.rounded_rectangle(
        [outer_pad, outer_pad, SW - outer_pad, SH - outer_pad],
        radius=26 * SCALE,
        fill=BG_IVORY,
        outline=GREEN_SU,
        width=5 * SCALE,
    )
    d.rounded_rectangle(
        [inner_pad, inner_pad, SW - inner_pad, SH - inner_pad],
        radius=20 * SCALE,
        fill=BG_IVORY,
        outline=GOLD_LINE,
        width=2 * SCALE,
    )

    # Subtle golden ascending bubbles in clear zones (left/right background, never overlapping Cleany)
    bubbles = [
        (110, 120, 12, 210),
        (165, 395, 16, 200),
        (365, 108, 10, 195),
        (405, 415, 11, 185),
        (795, 410, 11, 185),
        (835, 108, 10, 195),
        (1040, 392, 16, 200),
        (1090, 118, 12, 210),
    ]
    for bx, by, br, ba in bubbles:
        draw_gold_bubble(canvas, bx * SCALE, by * SCALE, br * SCALE, ba)

    # Flanking emblems
    font_2027 = ImageFont.truetype(FONT_EXTRABOLD, 42 * SCALE)
    draw_pino_emblem(canvas, 250 * SCALE, 250 * SCALE, 86 * SCALE)
    draw_2027_emblem(canvas, 950 * SCALE, 250 * SCALE, 86 * SCALE, font_2027)

    # Load and trim Cleany Navidad official asset cleanly
    cleany_raw = Image.open(CLEANY_PATH).convert("RGBA")
    bbox = cleany_raw.getbbox()
    cleany_crop = cleany_raw.crop(bbox)

    target_h = 376 * SCALE
    cw, ch = cleany_crop.size
    target_w = int(round(cw * (target_h / ch)))
    cleany_resized = cleany_crop.resize((target_w, target_h), Image.Resampling.LANCZOS)

    cleany_x = (SW - target_w) // 2
    cleany_y = 54 * SCALE
    sole_y = cleany_y + target_h

    # ONLY floor shadow directly beneath boot soles (no shadow behind body)
    shadow_layer = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow_layer)
    sh_rx = int(target_w * 0.30)
    sh_ry = 11 * SCALE
    sh_cy = sole_y + 2 * SCALE
    sd.ellipse(
        [SW // 2 - sh_rx, sh_cy - sh_ry, SW // 2 + sh_rx, sh_cy + sh_ry],
        fill=(22, 40, 28, 62),
    )
    shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(radius=9 * SCALE))
    canvas.alpha_composite(shadow_layer)

    # Composite Cleany on top of floor shadow
    canvas.alpha_composite(cleany_resized, (cleany_x, cleany_y))

    # Downsample crisp 2x -> 1200x500
    final_rgba = canvas.resize((W, H), Image.Resampling.LANCZOS)
    final_rgba.save(OUT_PNG, "PNG", optimize=True)

    final_rgb = Image.new("RGB", (W, H), (252, 251, 247))
    final_rgb.paste(final_rgba, (0, 0), final_rgba)
    final_rgb.save(OUT_JPG, "JPEG", quality=92, optimize=True, progressive=True)

    print("PNG:", OUT_PNG, os.path.getsize(OUT_PNG), "bytes")
    print("JPG:", OUT_JPG, os.path.getsize(OUT_JPG), "bytes")


if __name__ == "__main__":
    main()
