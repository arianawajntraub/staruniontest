#!/usr/bin/env python3
"""
Genera el especial de redes Fiestas 2026-2027 (24/12/2026) de Star Union S.R.L.
Estándar corregido de raíz:
  1. Full-bleed a sangre (1080x1920 y 1080x1350) sobre blanco puro #FFFFFF,
     sin tarjeta chica flotando sobre márgenes grises.
  2. Láminas 1 (portada) y 4 (cierre) preservan intacta a Cleany Navidad oficial,
     logo, QR limpio /iso9001 y copy aprobado.
  3. Láminas 2 y 3 son 100% editorial tipográficas (CERO fotos pixeladas,
     CERO fotos apiladas, CERO pastillas sobre fotos borrosas).
  4. Candado assert_hd_photo(): prohíbe usar fotos con lado menor < 1080 px.
  5. MP4 codificado desde PNG sin pérdida a 1080x1920 @ 30 fps, libx264,
     -crf 18, -maxrate 6M, -bufsize 12M, -pix_fmt yuv420p (PROHIBIDO yuvj420p),
     bt709 TV range, -movflags +faststart.
  6. Extrae 4 cuadros reales del MP4 (t=0.2, 3.5, 6.5, 9.5 s) para QA visual.

Audio OBLIGATORIO: audio/starunion_audio_oficial_12s_voz_inicio.wav (pista libre
de derechos del 13/12 + firma de voz). CERO audio en cuarentena ni MIDI viejo.
"""
import math
import os
import subprocess
import tempfile
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = "/Users/arianawajntraub/Documents/antigravity/star-union"
OUT_DIR = os.path.join(ROOT, "redes-sociales/piezas")
AUDIO_WAV = os.path.join(ROOT, "audio/starunion_audio_oficial_12s_voz_inicio.wav")
QA_DIR = "/Users/arianawajntraub/.gemini/antigravity/brain/828117d8-0890-4b6f-821a-4d25c1f60b73/scratch"

FONT_REG = os.path.join(ROOT, "assets/fonts/OpenSans-Regular.ttf")
FONT_SEMI = os.path.join(ROOT, "assets/fonts/OpenSans-SemiBold.ttf")
FONT_BOLD = os.path.join(ROOT, "assets/fonts/OpenSans-Bold.ttf")
FONT_EX = os.path.join(ROOT, "assets/fonts/OpenSans-ExtraBold.ttf")

LOGO_PATH = os.path.join(ROOT, "logo-horizontal-1200x300.png")
ISO_QR_PATH = os.path.join(ROOT, "assets/img/tuv-iso-9001-qr-starunion.png")
CLEANY_1 = os.path.join(ROOT, "comunicacion-interna/almuerzo-2026/assets/cleany-navidad-1.png")
CLEANY_2 = os.path.join(ROOT, "comunicacion-interna/almuerzo-2026/assets/cleany-navidad-2.png")

GREEN = (3, 88, 45, 255)         # #03582D
GREEN_DARK = (2, 65, 33, 255)    # #024121
GREEN_SOFT = (232, 241, 236, 255)
PANEL_SOFT = (244, 247, 245, 255) # #F4F7F5
DIVIDER = (214, 226, 219, 255)
GOLD = (255, 204, 41, 255)       # #FFCC29
GOLD_LINE = (230, 180, 34, 255)  # #E6B422
GRAY = (75, 85, 99, 255)
TEXT_DARK = (23, 35, 28, 255)
WHITE = (255, 255, 255, 255)

MIN_PHOTO_SIDE = 1080


def assert_hd_photo(path):
    """Candado obligatorio: prohíbe usar fotos menores a 1080 px en su lado menor."""
    with Image.open(path) as im:
        w, h = im.size
    if min(w, h) < MIN_PHOTO_SIDE:
        raise ValueError(
            f"Foto rechazada por baja resolución ({w}x{h} < {MIN_PHOTO_SIDE}px): {path}"
        )
    return w, h


def fnt(path, size):
    return ImageFont.truetype(path, size)


def wrap_text(draw, text, font, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        cand = f"{cur} {w}".strip()
        if draw.textbbox((0, 0), cand, font=font)[2] <= max_w:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_centered_text(draw, cx, y, text, font, fill, max_w=None, line_gap=10):
    lines = wrap_text(draw, text, font, max_w) if max_w else text.split("\n")
    cur_y = y
    for ln in lines:
        bb = draw.textbbox((0, 0), ln, font=font)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        draw.text((cx - tw / 2 - bb[0], cur_y - bb[1]), ln, font=font, fill=fill)
        cur_y += th + line_gap
    return cur_y


def draw_left_text(draw, x, y, text, font, fill, max_w=None, line_gap=10):
    lines = wrap_text(draw, text, font, max_w) if max_w else text.split("\n")
    cur_y = y
    for ln in lines:
        bb = draw.textbbox((0, 0), ln, font=font)
        th = bb[3] - bb[1]
        draw.text((x - bb[0], cur_y - bb[1]), ln, font=font, fill=fill)
        cur_y += th + line_gap
    return cur_y


def measure_lines_height(draw, text, font, max_w, line_gap=10):
    lines = wrap_text(draw, text, font, max_w) if max_w else text.split("\n")
    if not lines:
        return 0
    total = 0
    for i, ln in enumerate(lines):
        bb = draw.textbbox((0, 0), ln, font=font)
        total += (bb[3] - bb[1]) + (line_gap if i < len(lines) - 1 else 0)
    return total


def draw_sparkle(draw, cx, cy, r_out, r_in, fill):
    pts = []
    for i in range(8):
        r = r_out if i % 2 == 0 else r_in
        a = math.radians(-90 + i * 45)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    draw.polygon(pts, fill=fill)


def draw_pill(draw, cx, cy, text, font, bg, fg, pad_x=38, pad_y=14, outline=None, width=0):
    bb = draw.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x0 = cx - tw / 2 - pad_x
    x1 = cx + tw / 2 + pad_x
    y0 = cy - th / 2 - pad_y
    y1 = cy + th / 2 + pad_y
    r = (y1 - y0) / 2
    draw.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=bg, outline=outline, width=width)
    draw.text((cx - tw / 2 - bb[0], cy - th / 2 - bb[1]), text, font=font, fill=fg)
    return y0, y1


def paste_fit(canvas, path, max_w, max_h, cx, cy):
    im = Image.open(path).convert("RGBA")
    if im.getbbox():
        im = im.crop(im.getbbox())
    ratio = min(max_w / im.width, max_h / im.height)
    nw, nh = int(round(im.width * ratio)), int(round(im.height * ratio))
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas.alpha_composite(im, (int(round(cx - nw / 2)), int(round(cy - nh / 2))))
    return nw, nh


def paste_cleany_with_floor_shadow(canvas, path, target_h, cx, sole_y):
    """Sombra de piso estrictamente debajo de las suelas de los borcegos."""
    im = Image.open(path).convert("RGBA")
    im = im.crop(im.getbbox())
    nw = int(round(im.width * (target_h / im.height)))
    im = im.resize((nw, target_h), Image.Resampling.LANCZOS)

    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    rx = int(nw * 0.34)
    ry = max(8, int(target_h * 0.030))
    sd.ellipse([cx - rx, sole_y - ry + 2, cx + rx, sole_y + ry + 2], fill=(20, 42, 28, 66))
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=9))
    canvas.alpha_composite(shadow)

    canvas.alpha_composite(im, (int(round(cx - nw / 2)), int(round(sole_y - target_h))))
    return nw


def draw_header_row(canvas, x0, x1, cy, logo_w=300, logo_h=112, qr_w=285, qr_h=105):
    paste_fit(canvas, LOGO_PATH, logo_w, logo_h, x0 + logo_w / 2, cy)
    paste_fit(canvas, ISO_QR_PATH, qr_w, qr_h, x1 - qr_w / 2, cy)


def draw_full_bleed_chrome(canvas, left_editorial_bar=False):
    """Marco editorial full-bleed a sangre sobre #FFFFFF (cero tarjeta flotante)."""
    w, h = canvas.size
    d = ImageDraw.Draw(canvas)
    d.rectangle([0, 0, w, 22], fill=GREEN)
    d.rectangle([0, 22, w, 28], fill=GOLD_LINE)
    d.rectangle([0, h - 16, w, h], fill=GREEN)
    if left_editorial_bar:
        d.rectangle([0, 0, 18, h], fill=GREEN)
    return d


def draw_editorial_card(d, x0, y0, x1, y1, title, subtitle, f_title, f_sub, accent_w=10, radius=18):
    d.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=PANEL_SOFT)
    # Crisp left green accent strip inside rounded card
    d.rounded_rectangle([x0, y0, x0 + accent_w + 10, y1], radius=radius, fill=GREEN)
    d.rectangle([x0 + accent_w, y0, x0 + accent_w + 12, y1], fill=PANEL_SOFT)

    tx = x0 + accent_w + 34
    tw = (x1 - tx) - 32
    ht = measure_lines_height(d, title, f_title, tw, 6) + 12 + measure_lines_height(d, subtitle, f_sub, tw, 9)
    ty = y0 + ((y1 - y0) - ht) / 2
    ty = draw_left_text(d, tx, ty, title, f_title, GREEN_DARK, max_w=tw, line_gap=6)
    draw_left_text(d, tx, ty + 6, subtitle, f_sub, TEXT_DARK, max_w=tw, line_gap=9)


def save_jpg(img_rgba, path, quality=95):
    rgb = Image.new("RGB", img_rgba.size, (255, 255, 255))
    rgb.paste(img_rgba, (0, 0), img_rgba)
    rgb.save(path, "JPEG", quality=quality, subsampling=0, optimize=True, progressive=True)


def save_png(img_rgba, path):
    rgb = Image.new("RGB", img_rgba.size, (255, 255, 255))
    rgb.paste(img_rgba, (0, 0), img_rgba)
    rgb.save(path, "PNG", compress_level=3)


# ---------------------------------------------------------------------------
# ESCENAS FULL-BLEED (1080x1920 para Reel/Shorts y 1080x1350 para Feed 4:5)
# En 9:16 todo el contenido crítico queda dentro de la zona segura (y: 225..1540)
# ---------------------------------------------------------------------------
def render_scene_1(w, h, safe_t, safe_b):
    """Portada — Cleany Navidad oficial intacto, full-bleed sobre blanco puro."""
    is_tall = h > 1500
    canvas = Image.new("RGBA", (w, h), WHITE)
    d = draw_full_bleed_chrome(canvas, left_editorial_bar=False)
    cx = w / 2
    pad_x = 90 if is_tall else 76
    x0, x1 = pad_x, w - pad_x
    content_h = safe_b - safe_t

    # Subtle ambient gold dots in tall full-bleed margins (decorative only, never noisy)
    if is_tall:
        draw_sparkle(d, 118, 128, 12, 4, (230, 180, 34, 150))
        draw_sparkle(d, w - 118, 148, 10, 4, (230, 180, 34, 120))
        draw_sparkle(d, 130, h - 180, 12, 4, (230, 180, 34, 130))
        draw_sparkle(d, w - 130, h - 165, 14, 5, (230, 180, 34, 150))

    hdr_y = safe_t + int(content_h * (0.068 if is_tall else 0.066))
    draw_header_row(
        canvas, x0, x1, hdr_y,
        logo_w=305 if is_tall else 295,
        logo_h=112,
        qr_w=295 if is_tall else 285,
        qr_h=108,
    )
    d.line([x0, hdr_y + 72, x1, hdr_y + 72], fill=DIVIDER, width=2)

    # Cleany Navidad + sparkles + floor shadow strictly under boots
    cleany_h = int(content_h * (0.315 if is_tall else 0.305))
    sole_y = hdr_y + int(content_h * (0.090 if is_tall else 0.088)) + cleany_h
    draw_sparkle(d, cx - 280, sole_y - cleany_h * 0.72, 28, 10, GOLD)
    draw_sparkle(d, cx + 280, sole_y - cleany_h * 0.64, 24, 9, GOLD)
    draw_sparkle(d, cx - 235, sole_y - cleany_h * 0.28, 16, 6, (105, 138, 120, 210))
    draw_sparkle(d, cx + 240, sole_y - cleany_h * 0.22, 18, 6, (105, 138, 120, 210))
    paste_cleany_with_floor_shadow(canvas, CLEANY_2, cleany_h, cx, sole_y)

    # Pill
    pill_y = sole_y + int(content_h * 0.056)
    draw_pill(d, cx, pill_y, "FIESTAS 2026 · 2027", fnt(FONT_EX, 27), GREEN_SOFT, GREEN_DARK, pad_x=42, pad_y=14)

    # Headline
    title_y = pill_y + int(content_h * 0.050)
    title_font = fnt(FONT_EX, 70 if is_tall else 66)
    end_t = draw_centered_text(d, cx, title_y, "¡Felices fiestas\ny un gran 2027!", title_font, GREEN_DARK, line_gap=10)

    # Gold accent bar
    bar_y = end_t + 20
    d.rounded_rectangle([cx - 135, bar_y, cx + 135, bar_y + 9], radius=4, fill=GOLD)

    # Dark green box
    bx0, bx1 = x0, x1
    by0 = bar_y + int(content_h * 0.044)
    box_h = int(content_h * (0.185 if is_tall else 0.192))
    by1 = by0 + box_h
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=28, fill=GREEN_DARK)

    f_gold = fnt(FONT_EX, 39 if is_tall else 37)
    f_sub = fnt(FONT_SEMI, 30 if is_tall else 29)
    sub_max_w = (bx1 - bx0) - 86
    sub_txt = "Cerramos un año de intenso trabajo junto a cada organización, cliente y equipo."
    h_tot = (
        measure_lines_height(d, "Gracias por acompañarnos", f_gold, sub_max_w, 6)
        + 18
        + measure_lines_height(d, sub_txt, f_sub, sub_max_w, 10)
    )
    ty = by0 + (box_h - h_tot) / 2
    ty = draw_centered_text(d, cx, ty, "Gracias por acompañarnos", f_gold, GOLD, max_w=sub_max_w, line_gap=6)
    draw_centered_text(d, cx, ty + 14, sub_txt, f_sub, WHITE, max_w=sub_max_w, line_gap=10)

    # Signature
    sig_y = by1 + int((safe_b - by1) * 0.44)
    draw_centered_text(d, cx, sig_y, "Somos Star Union. Sabemos de limpieza.", fnt(FONT_EX, 29), GREEN_DARK)
    return canvas


def render_scene_2(w, h, safe_t, safe_b):
    """Lámina 2 — 100% editorial tipográfica (CERO fotos)."""
    is_tall = h > 1500
    canvas = Image.new("RGBA", (w, h), WHITE)
    d = draw_full_bleed_chrome(canvas, left_editorial_bar=True)
    cx = w / 2
    x0 = 92 if is_tall else 82
    x1 = w - (88 if is_tall else 76)
    cw = x1 - x0
    content_h = safe_b - safe_t

    hdr_y = safe_t + int(content_h * (0.068 if is_tall else 0.066))
    draw_header_row(
        canvas, x0, x1, hdr_y,
        logo_w=305 if is_tall else 295,
        logo_h=112,
        qr_w=295 if is_tall else 285,
        qr_h=108,
    )
    d.line([x0, hdr_y + 72, x1, hdr_y + 72], fill=DIVIDER, width=2)

    # Eyebrow
    ey_y = hdr_y + int(content_h * 0.095)
    d.text((x0, ey_y), "NUESTRO EQUIPO · STAR UNION SERVICIOS", font=fnt(FONT_EX, 23 if is_tall else 22), fill=GREEN)

    # Hero KPI
    kpi_y = ey_y + (50 if is_tall else 44)
    f_kpi = fnt(FONT_EX, 92 if is_tall else 86)
    end_kpi = draw_left_text(d, x0, kpi_y, "+500 personas", f_kpi, GREEN_DARK, line_gap=4)

    f_kpi_sub = fnt(FONT_BOLD, 39 if is_tall else 36)
    end_ks = draw_left_text(d, x0, end_kpi + 12, "en relación de dependencia directa", f_kpi_sub, GREEN, max_w=cw, line_gap=6)

    # Gold accent bar
    bar_y = end_ks + (26 if is_tall else 22)
    d.rounded_rectangle([x0, bar_y, x0 + 170, bar_y + 9], radius=4, fill=GOLD)

    # Editorial commitment statement
    ed_y = bar_y + (46 if is_tall else 40)
    ed_txt = (
        "Nos proponemos un compromiso renovado: seguir acompañando cada operación "
        "con equipos formados en nuestro centro de capacitación."
    )
    f_ed = fnt(FONT_SEMI, 35 if is_tall else 33)
    end_ed = draw_left_text(d, x0, ed_y, ed_txt, f_ed, TEXT_DARK, max_w=cw, line_gap=14)

    # Two clean typographic cards
    card_gap = 26 if is_tall else 22
    card_h = 166 if is_tall else 156
    c1_y0 = end_ed + (54 if is_tall else 48)
    draw_editorial_card(
        d, x0, c1_y0, x1, c1_y0 + card_h,
        "Centro de capacitación propio",
        "Formación técnica previa sobre superficies reales.",
        fnt(FONT_EX, 31 if is_tall else 30),
        fnt(FONT_REG, 27 if is_tall else 26),
    )
    c2_y0 = c1_y0 + card_h + card_gap
    draw_editorial_card(
        d, x0, c2_y0, x1, c2_y0 + card_h,
        "Supervisión operativa constante",
        "Acompañamiento directo en cada turno y sede.",
        fnt(FONT_EX, 31 if is_tall else 30),
        fnt(FONT_REG, 27 if is_tall else 26),
    )

    # Bottom footer line + signature
    foot_line_y = safe_b - (84 if is_tall else 74)
    d.line([x0, foot_line_y, x1, foot_line_y], fill=DIVIDER, width=2)
    draw_centered_text(d, cx, foot_line_y + 24, "Somos Star Union. Sabemos de limpieza.", fnt(FONT_EX, 28), GREEN_DARK)
    return canvas


def render_scene_3(w, h, safe_t, safe_b):
    """Lámina 3 — 100% editorial tipográfica (CERO fotos, CERO apilados)."""
    is_tall = h > 1500
    canvas = Image.new("RGBA", (w, h), WHITE)
    d = draw_full_bleed_chrome(canvas, left_editorial_bar=True)
    cx = w / 2
    x0 = 92 if is_tall else 82
    x1 = w - (88 if is_tall else 76)
    cw = x1 - x0
    content_h = safe_b - safe_t

    hdr_y = safe_t + int(content_h * (0.068 if is_tall else 0.066))
    draw_header_row(
        canvas, x0, x1, hdr_y,
        logo_w=305 if is_tall else 295,
        logo_h=112,
        qr_w=295 if is_tall else 285,
        qr_h=108,
    )
    d.line([x0, hdr_y + 72, x1, hdr_y + 72], fill=DIVIDER, width=2)

    # Eyebrow
    ey_y = hdr_y + int(content_h * 0.095)
    d.text((x0, ey_y), "INFRAESTRUCTURA Y CALIDAD · 365 DÍAS", font=fnt(FONT_EX, 23 if is_tall else 22), fill=GREEN)

    # Hero KPI
    kpi_y = ey_y + (50 if is_tall else 44)
    f_kpi = fnt(FONT_EX, 98 if is_tall else 90)
    end_kpi = draw_left_text(d, x0, kpi_y, "3.000 m²", f_kpi, GREEN_DARK, line_gap=4)

    f_kpi_sub = fnt(FONT_BOLD, 39 if is_tall else 36)
    end_ks = draw_left_text(d, x0, end_kpi + 12, "Base operativa propia y mejora continua", f_kpi_sub, GREEN, max_w=cw, line_gap=6)

    # Gold accent bar
    bar_y = end_ks + (26 if is_tall else 22)
    d.rounded_rectangle([x0, bar_y, x0 + 170, bar_y + 9], radius=4, fill=GOLD)

    # Two clean typographic cards
    card_gap = 26 if is_tall else 22
    card_h = 176 if is_tall else 160
    c1_y0 = bar_y + (48 if is_tall else 42)
    draw_editorial_card(
        d, x0, c1_y0, x1, c1_y0 + card_h,
        "Maquinaria propia y taller electromecánico",
        "Equipamiento mantenido en nuestra base operativa y en cada servicio.",
        fnt(FONT_EX, 30 if is_tall else 29),
        fnt(FONT_REG, 26 if is_tall else 25),
    )
    c2_y0 = c1_y0 + card_h + card_gap
    draw_editorial_card(
        d, x0, c2_y0, x1, c2_y0 + card_h,
        "Operación los 365 días del año",
        "Gestión certificada ISO 9001:2015 por TÜV Rheinland.",
        fnt(FONT_EX, 30 if is_tall else 29),
        fnt(FONT_REG, 26 if is_tall else 25),
    )

    # Dark green callout box
    foot_line_y = safe_b - (84 if is_tall else 74)
    box_h = 198 if is_tall else 188
    by1 = foot_line_y - (42 if is_tall else 34)
    by0 = by1 - box_h
    d.rounded_rectangle([x0, by0, x1, by1], radius=26, fill=GREEN_DARK)

    f_gold = fnt(FONT_EX, 36 if is_tall else 34)
    f_sub = fnt(FONT_SEMI, 29 if is_tall else 27)
    sub_max_w = cw - 80
    sub_txt = "Profundizamos nuestra gestión ya certificada, en la mejora continua."
    h_tot = (
        measure_lines_height(d, "Estándar auditable", f_gold, sub_max_w, 6)
        + 16
        + measure_lines_height(d, sub_txt, f_sub, sub_max_w, 9)
    )
    ty = by0 + (box_h - h_tot) / 2
    ty = draw_centered_text(d, cx, ty, "Estándar auditable", f_gold, GOLD, max_w=sub_max_w, line_gap=6)
    draw_centered_text(d, cx, ty + 12, sub_txt, f_sub, WHITE, max_w=sub_max_w, line_gap=9)

    # Bottom footer line + signature
    d.line([x0, foot_line_y, x1, foot_line_y], fill=DIVIDER, width=2)
    draw_centered_text(d, cx, foot_line_y + 24, "Somos Star Union. Sabemos de limpieza.", fnt(FONT_EX, 28), GREEN_DARK)
    return canvas


def render_scene_4(w, h, safe_t, safe_b):
    """Cierre — Cleany Navidad oficial intacto, full-bleed sobre blanco puro."""
    is_tall = h > 1500
    canvas = Image.new("RGBA", (w, h), WHITE)
    d = draw_full_bleed_chrome(canvas, left_editorial_bar=False)
    cx = w / 2
    pad_x = 90 if is_tall else 76
    x0, x1 = pad_x, w - pad_x
    content_h = safe_b - safe_t

    if is_tall:
        draw_sparkle(d, 118, 128, 12, 4, (230, 180, 34, 150))
        draw_sparkle(d, w - 118, 148, 10, 4, (230, 180, 34, 120))
        draw_sparkle(d, 130, h - 180, 12, 4, (230, 180, 34, 130))
        draw_sparkle(d, w - 130, h - 165, 14, 5, (230, 180, 34, 150))

    # Centered logo
    logo_cy = safe_t + int(content_h * 0.068)
    paste_fit(canvas, LOGO_PATH, 335, 118, cx, logo_cy)

    # Gold pill
    pill_y = logo_cy + int(content_h * 0.075)
    draw_pill(d, cx, pill_y, "FIESTAS 2026 · 2027", fnt(FONT_EX, 26), GOLD, GREEN_DARK, pad_x=42, pad_y=13)

    # Closing wish
    wish_y = pill_y + int(content_h * 0.052)
    wish_max_w = (x1 - x0) - 40
    f_wish = fnt(FONT_EX, 46 if is_tall else 43)
    end_w = draw_centered_text(
        d, cx, wish_y,
        "Te deseamos unas fiestas llenas de unión, alegría y buenos momentos.",
        f_wish, GREEN_DARK, max_w=wish_max_w, line_gap=10,
    )
    end_sub = draw_centered_text(
        d, cx, end_w + 18,
        "¡Excelente comienzo de año!",
        fnt(FONT_BOLD, 32 if is_tall else 30), GRAY, max_w=wish_max_w, line_gap=6,
    )

    # Dark green box at bottom
    bx0, bx1 = x0, x1
    box_h = int(content_h * (0.175 if is_tall else 0.176))
    by1 = safe_b - 22
    by0 = by1 - box_h
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=28, fill=GREEN_DARK)

    f_l1 = fnt(FONT_EX, 36 if is_tall else 34)
    f_l2 = fnt(FONT_BOLD, 29 if is_tall else 28)
    f_l3 = fnt(FONT_SEMI, 24)
    h1 = measure_lines_height(d, "En 2027: contá con Star Union.", f_l1, (bx1 - bx0) - 40, 0)
    h2 = measure_lines_height(d, "Somos Star Union. Sabemos de limpieza.", f_l2, (bx1 - bx0) - 40, 0)
    h3 = measure_lines_height(d, "www.starunion.com.ar", f_l3, (bx1 - bx0) - 40, 0)
    ht = h1 + 16 + h2 + 12 + h3
    sy = by0 + (box_h - ht) / 2
    sy = draw_centered_text(d, cx, sy, "En 2027: contá con Star Union.", f_l1, WHITE, line_gap=0)
    sy = draw_centered_text(d, cx, sy + 16, "Somos Star Union. Sabemos de limpieza.", f_l2, GOLD, line_gap=0)
    draw_centered_text(d, cx, sy + 12, "www.starunion.com.ar", f_l3, (226, 238, 231, 255), line_gap=0)

    # ISO QR badge above green box
    qr_h = 98 if is_tall else 86
    qr_cy = by0 - 26 - qr_h / 2
    paste_fit(canvas, ISO_QR_PATH, 310, qr_h, cx, qr_cy)

    # Cleany Navidad centered between subtitle and ISO QR
    avail_top = end_sub + 18
    avail_bot = qr_cy - qr_h / 2 - 26
    cleany_h = max(210, min(370 if is_tall else 345, int(avail_bot - avail_top)))
    sole_y = avail_top + (avail_bot - avail_top - cleany_h) / 2 + cleany_h
    draw_sparkle(d, cx - 275, sole_y - cleany_h * 0.68, 26, 9, GOLD)
    draw_sparkle(d, cx + 275, sole_y - cleany_h * 0.62, 24, 9, GOLD)
    draw_sparkle(d, cx - 230, sole_y - cleany_h * 0.25, 16, 6, (105, 138, 120, 210))
    draw_sparkle(d, cx + 235, sole_y - cleany_h * 0.22, 18, 6, (105, 138, 120, 210))
    paste_cleany_with_floor_shadow(canvas, CLEANY_1, cleany_h, cx, sole_y)
    return canvas


def render_gmb_1x1():
    """Placa GMB 1:1 full-bleed sobre blanco puro."""
    w, h = 1080, 1080
    canvas = Image.new("RGBA", (w, h), WHITE)
    d = draw_full_bleed_chrome(canvas, left_editorial_bar=False)
    cx = w / 2
    x0, x1 = 64, w - 64

    draw_header_row(canvas, x0, x1, 118, logo_w=275, logo_h=102, qr_w=265, qr_h=98)
    d.line([x0, 184, x1, 184], fill=DIVIDER, width=2)

    draw_pill(d, cx, 236, "FIESTAS 2026 · 2027", fnt(FONT_EX, 24), GOLD, GREEN_DARK, pad_x=38, pad_y=12)

    tx_left = x0
    d.text((tx_left, 304), "¡Felices fiestas", font=fnt(FONT_EX, 62), fill=GREEN_DARK)
    d.text((tx_left, 378), "y un gran 2027!", font=fnt(FONT_EX, 62), fill=GREEN_DARK)
    d.rounded_rectangle([tx_left, 480, tx_left + 186, 489], radius=4, fill=GOLD)

    p_lines = wrap_text(d, "Cerramos un año de intenso trabajo junto a cada organización, cliente y equipo.", fnt(FONT_SEMI, 29), 540)
    py = 518
    for ln in p_lines:
        d.text((tx_left, py), ln, font=fnt(FONT_SEMI, 29), fill=TEXT_DARK)
        py += 42

    bx0, by0, bx1, by1 = tx_left, 682, 608, 910
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=24, fill=GREEN_DARK)
    sub_cx = (bx0 + bx1) / 2
    g_w1 = "Te deseamos unas fiestas llenas de unión, alegría y buenos momentos."
    g_w2 = "En 2027: contá con Star Union."
    gh = measure_lines_height(d, g_w1, fnt(FONT_SEMI, 26), 490, 8) + 18 + measure_lines_height(d, g_w2, fnt(FONT_EX, 29), 490, 6)
    gy = by0 + ((by1 - by0) - gh) / 2
    wt = draw_centered_text(d, sub_cx, gy, g_w1, fnt(FONT_SEMI, 26), WHITE, max_w=490, line_gap=8)
    draw_centered_text(d, sub_cx, wt + 10, g_w2, fnt(FONT_EX, 29), GOLD, max_w=490, line_gap=6)

    cleany_cx = 836
    sole_y = 894
    draw_sparkle(d, 712, 412, 22, 8, GOLD)
    draw_sparkle(d, 968, 452, 19, 7, GOLD)
    draw_sparkle(d, 958, 728, 14, 5, (105, 138, 120, 210))
    paste_cleany_with_floor_shadow(canvas, CLEANY_2, 435, cleany_cx, sole_y)

    d.line([x0, 952, x1, 952], fill=DIVIDER, width=2)
    d.text((x0, 982), "Somos Star Union. Sabemos de limpieza.", font=fnt(FONT_EX, 25), fill=GREEN_DARK)
    rw = d.textbbox((0, 0), "www.starunion.com.ar", font=fnt(FONT_BOLD, 24))[2]
    d.text((x1 - rw, 983), "www.starunion.com.ar", font=fnt(FONT_BOLD, 24), fill=GRAY)
    return canvas


def build_video_mp4(png_scene_paths, out_mp4):
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    assert os.path.exists(AUDIO_WAV), f"Falta audio oficial: {AUDIO_WAV}"

    # Each scene holds 3.0s with 0.25s smooth crossfade => exact 12.00s
    durs = [3.25, 3.25, 3.25, 3.00]
    cmd = [ffmpeg_exe, "-y"]
    for p, dur in zip(png_scene_paths, durs):
        cmd += ["-loop", "1", "-t", f"{dur:.2f}", "-i", p]
    cmd += ["-i", AUDIO_WAV]

    vf = (
        "[0:v]fps=30,scale=1080:1920:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1[v0];"
        "[1:v]fps=30,scale=1080:1920:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1[v1];"
        "[2:v]fps=30,scale=1080:1920:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1[v2];"
        "[3:v]fps=30,scale=1080:1920:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1[v3];"
        "[v0][v1]xfade=transition=fade:duration=0.25:offset=3.00[x1];"
        "[x1][v2]xfade=transition=fade:duration=0.25:offset=6.00[x2];"
        "[x2][v3]xfade=transition=fade:duration=0.25:offset=9.00[vout];"
        "[4:a]atrim=0:12,asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.18,afade=t=out:st=10.6:d=1.4[aout]"
    )

    cmd += [
        "-filter_complex", vf,
        "-map", "[vout]",
        "-map", "[aout]",
        "-t", "12.00",
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "18",
        "-maxrate", "6M",
        "-bufsize", "12M",
        "-pix_fmt", "yuv420p",
        "-color_range", "tv",
        "-colorspace", "bt709",
        "-color_primaries", "bt709",
        "-color_trc", "bt709",
        "-r", "30",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart",
        out_mp4,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"ffmpeg failed:\n{res.stderr[-2500:]}")

    # Automated stream verification
    chk = subprocess.run([ffmpeg_exe, "-i", out_mp4], capture_output=True, text=True)
    info = chk.stderr
    print("=== FFMPEG VERIFY ===")
    for line in info.splitlines():
        if any(k in line for k in ("Duration:", "Video:", "Audio:")):
            print(" ", line.strip())

    assert "yuv420p" in info, "FAIL: falta yuv420p en salida MP4"
    assert "yuvj420p" not in info, "FAIL: detectado yuvj420p prohibido en salida MP4"
    assert "1080x1920" in info, "FAIL: resolución distinta de 1080x1920"
    assert "30 fps" in info, "FAIL: fps distinto de 30"
    assert "Duration: 00:00:12.00" in info, "FAIL: duración distinta de 12.00s"

    # Extract 4 real frames directly from the final MP4 for visual QA
    os.makedirs(QA_DIR, exist_ok=True)
    for label, ts in [("t0", "0.2"), ("t3", "3.5"), ("t6", "6.5"), ("t9", "9.5")]:
        out_f = os.path.join(QA_DIR, f"qa_mp4_{label}.png")
        ext = subprocess.run(
            [ffmpeg_exe, "-y", "-ss", ts, "-i", out_mp4, "-frames:v", "1", out_f],
            capture_output=True, text=True,
        )
        if ext.returncode != 0 or not os.path.exists(out_f):
            raise RuntimeError(f"No se pudo extraer frame QA {label}:\n{ext.stderr[-1000:]}")
        print(f"QA FRAME {label} ({ts}s): {out_f} ({os.path.getsize(out_f)} bytes)")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    renderers = [render_scene_1, render_scene_2, render_scene_3, render_scene_4]

    with tempfile.TemporaryDirectory(prefix="su_fiestas_png_") as tmp_dir:
        png_paths_9x16 = []
        for i, fn in enumerate(renderers):
            im = fn(1080, 1920, 225, 1540)
            jpg_out = os.path.join(OUT_DIR, f"su_20261223_fiestas_9x16_{i}.jpg")
            png_out = os.path.join(tmp_dir, f"scene_9x16_{i}.png")
            save_jpg(im, jpg_out, quality=95)
            save_png(im, png_out)
            png_paths_9x16.append(png_out)
            print("9:16:", jpg_out, os.path.getsize(jpg_out))

        for i, fn in enumerate(renderers):
            im = fn(1080, 1350, 52, 1298)
            jpg_out = os.path.join(OUT_DIR, f"su_20261223_fiestas_feed_{i}.jpg")
            save_jpg(im, jpg_out, quality=95)
            print("4:5 :", jpg_out, os.path.getsize(jpg_out))

        gmb = render_gmb_1x1()
        gmb_out = os.path.join(OUT_DIR, "su_20261223_fiestas_gmb_1x1.jpg")
        save_jpg(gmb, gmb_out, quality=95)
        print("1:1 :", gmb_out, os.path.getsize(gmb_out))

        reel_out = os.path.join(OUT_DIR, "su_20261223_fiestas_reel_12s.mp4")
        build_video_mp4(png_paths_9x16, reel_out)
        print("MP4 :", reel_out, os.path.getsize(reel_out))


if __name__ == "__main__":
    main()
