#!/usr/bin/env python3
"""
Genera las 7 plantillas base HD de Redes Sociales 2027 para Star Union S.R.L.
alineadas con el nuevo sitio www.starunion.com.ar, Biblia Oficial (21/12/2026)
y estándar técnico HD (24/12/2026):
  - Full-bleed a sangre (#FFFFFF / #03582D / #024121 / #FFCC29 <= 5%).
  - Open Sans al 100%.
  - Candado assert_hd_photo(): prohíbe fotos con lado menor < 1080 px.
  - Cero términos legales/HyS en redes públicas (regla de dos carriles).
  - Cero 0810, teléfonos fijos, WhatsApp en texto visible o datos inventados.
  - JPEG quality=95, subsampling=0 (4:4:4) para tipografía nítida.
"""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = "/Users/arianawajntraub/Documents/antigravity/star-union"
OUT_DIR = os.path.join(ROOT, "redes-sociales/bases-redes-2027/media")

FONT_REG = os.path.join(ROOT, "assets/fonts/OpenSans-Regular.ttf")
FONT_SEMI = os.path.join(ROOT, "assets/fonts/OpenSans-SemiBold.ttf")
FONT_BOLD = os.path.join(ROOT, "assets/fonts/OpenSans-Bold.ttf")
FONT_EX = os.path.join(ROOT, "assets/fonts/OpenSans-ExtraBold.ttf")

LOGO_PATH = os.path.join(ROOT, "logo-horizontal-1200x300.png")
LOGO_WHITE_PATH = os.path.join(ROOT, "assets/img/logo-footer-blanco.png")
ISO_QR_PATH = os.path.join(ROOT, "assets/img/tuv-iso-9001-qr-starunion.png")
CLEANY_PATH = os.path.join(ROOT, "assets/img/cleany-transparente.png")

PHOTO_PARQUE = os.path.join(ROOT, "brochures/img/p2-guamini-parque-maquinas-hd.jpg")   # 3392x2435
PHOTO_BARREDORA = os.path.join(ROOT, "brochures/img/p1-industria-hombre-a-bordo-hd.jpg") # 3053x1756

GREEN = (3, 88, 45, 255)          # #03582D
GREEN_DARK = (2, 65, 33, 255)     # #024121
GREEN_SOFT = (232, 241, 236, 255)
PANEL_SOFT = (244, 247, 245, 255) # #F4F7F5
DIVIDER = (214, 226, 219, 255)
GOLD = (255, 204, 41, 255)        # #FFCC29
GOLD_LINE = (230, 180, 34, 255)   # #E6B422
GRAY = (90, 99, 94, 255)
TEXT_DARK = (23, 35, 28, 255)
WHITE = (255, 255, 255, 255)

MIN_PHOTO_SIDE = 1080


def assert_hd_photo(path):
    with Image.open(path) as im:
        w, h = im.size
    if min(w, h) < MIN_PHOTO_SIDE:
        raise ValueError(f"Foto rechazada (< {MIN_PHOTO_SIDE}px): {w}x{h} -> {path}")
    return w, h


def fnt(path, size):
    return ImageFont.truetype(path, size)


def wrap_text(draw, text, font, max_w):
    lines = []
    for para in text.split("\n"):
        words = para.split()
        cur = ""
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


def draw_left_text(draw, x, y, text, font, fill, max_w=None, line_gap=10):
    lines = wrap_text(draw, text, font, max_w) if max_w else text.split("\n")
    cur_y = y
    for ln in lines:
        bb = draw.textbbox((0, 0), ln, font=font)
        th = bb[3] - bb[1]
        draw.text((x - bb[0], cur_y - bb[1]), ln, font=font, fill=fill)
        cur_y += th + line_gap
    return cur_y


def draw_centered_text(draw, cx, y, text, font, fill, max_w=None, line_gap=10):
    lines = wrap_text(draw, text, font, max_w) if max_w else text.split("\n")
    cur_y = y
    for ln in lines:
        bb = draw.textbbox((0, 0), ln, font=font)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        draw.text((cx - tw / 2 - bb[0], cur_y - bb[1]), ln, font=font, fill=fill)
        cur_y += th + line_gap
    return cur_y


def measure_h(draw, text, font, max_w, line_gap=10):
    lines = wrap_text(draw, text, font, max_w) if max_w else text.split("\n")
    if not lines:
        return 0
    total = 0
    for i, ln in enumerate(lines):
        bb = draw.textbbox((0, 0), ln, font=font)
        total += (bb[3] - bb[1]) + (line_gap if i < len(lines) - 1 else 0)
    return total


def paste_fit(canvas, path, max_w, max_h, cx, cy):
    im = Image.open(path).convert("RGBA")
    if im.getbbox():
        im = im.crop(im.getbbox())
    ratio = min(max_w / im.width, max_h / im.height)
    nw, nh = int(round(im.width * ratio)), int(round(im.height * ratio))
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas.alpha_composite(im, (int(round(cx - nw / 2)), int(round(cy - nh / 2))))
    return nw, nh


def paste_photo_box(canvas, path, box, radius=0, centering=(0.5, 0.5)):
    assert_hd_photo(path)
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    bw, bh = x1 - x0, y1 - y0
    ph = Image.open(path).convert("RGB")
    ph = ImageOps.fit(ph, (bw, bh), method=Image.Resampling.LANCZOS, centering=centering).convert("RGBA")
    if radius > 0:
        mask = Image.new("L", (bw, bh), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, bw, bh], radius=radius, fill=255)
        canvas.paste(ph, (x0, y0), mask)
    else:
        canvas.alpha_composite(ph, (x0, y0))


def draw_chrome(canvas, left_bar=False):
    w, h = canvas.size
    d = ImageDraw.Draw(canvas)
    d.rectangle([0, 0, w, 20], fill=GREEN)
    d.rectangle([0, 20, w, 26], fill=GOLD_LINE)
    d.rectangle([0, h - 14, w, h], fill=GREEN)
    if left_bar:
        d.rectangle([0, 0, 18, h], fill=GREEN)
    return d


def draw_header_row(canvas, x0, x1, cy, logo_w=275, qr_w=270):
    paste_fit(canvas, LOGO_PATH, logo_w, 102, x0 + logo_w / 2, cy)
    paste_fit(canvas, ISO_QR_PATH, qr_w, 98, x1 - qr_w / 2, cy)


def draw_template_footer(canvas, x0, x1, y_line, label):
    d = ImageDraw.Draw(canvas)
    d.line([x0, y_line, x1, y_line], fill=DIVIDER, width=2)
    paste_fit(canvas, LOGO_PATH, 210, 74, x0 + 105, y_line + 56)
    f = fnt(FONT_BOLD, 21)
    bb = d.textbbox((0, 0), label, font=f)
    d.text((x1 - (bb[2] - bb[0]), y_line + 44 - bb[1]), label, font=f, fill=GRAY)


def draw_editorial_card(d, x0, y0, x1, y1, title, subtitle, f_t, f_s, accent_w=10, radius=16):
    d.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=PANEL_SOFT, outline=DIVIDER, width=1)
    d.rounded_rectangle([x0, y0, x0 + accent_w + 10, y1], radius=radius, fill=GREEN)
    d.rectangle([x0 + accent_w, y0, x0 + accent_w + 12, y1], fill=PANEL_SOFT)
    tx = x0 + accent_w + 34
    tw = (x1 - tx) - 28
    ht = measure_h(d, title, f_t, tw, 6) + 12 + measure_h(d, subtitle, f_s, tw, 9)
    ty = y0 + ((y1 - y0) - ht) / 2
    ty = draw_left_text(d, tx, ty, title, f_t, GREEN_DARK, max_w=tw, line_gap=6)
    draw_left_text(d, tx, ty + 6, subtitle, f_s, TEXT_DARK, max_w=tw, line_gap=9)


def draw_pill(draw, x0, cy, text, font, bg, fg, pad_x=28, pad_y=12):
    bb = draw.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x1 = x0 + tw + 2 * pad_x
    y0 = cy - th / 2 - pad_y
    y1 = cy + th / 2 + pad_y
    draw.rounded_rectangle([x0, y0, x1, y1], radius=(y1 - y0) / 2, fill=bg)
    draw.text((x0 + pad_x - bb[0], cy - th / 2 - bb[1]), text, font=font, fill=fg)
    return x1, y0, y1


def draw_dashed_rect(d, x0, y0, x1, y1, color, width=3, dash=18, gap=14):
    for x in range(int(x0), int(x1), dash + gap):
        d.line([x, y0, min(x + dash, x1), y0], fill=color, width=width)
        d.line([x, y1, min(x + dash, x1), y1], fill=color, width=width)
    for y in range(int(y0), int(y1), dash + gap):
        d.line([x0, y, x0, min(y + dash, y1)], fill=color, width=width)
        d.line([x1, y, x1, min(y + dash, y1)], fill=color, width=width)


def save_jpg(canvas, filename):
    os.makedirs(OUT_DIR, exist_ok=True)
    out = os.path.join(OUT_DIR, filename)
    rgb = Image.new("RGB", canvas.size, (255, 255, 255))
    rgb.paste(canvas, (0, 0), canvas)
    rgb.save(out, "JPEG", quality=95, subsampling=0, optimize=True, progressive=True)
    print(f"OK {filename:40s} {canvas.size[0]}x{canvas.size[1]}  {os.path.getsize(out):>8d} bytes")


# 1. Portada con Foto Real HD (4:5)
def build_01_portada_foto():
    w, h = 1080, 1350
    canvas = Image.new("RGBA", (w, h), WHITE)
    paste_photo_box(canvas, PHOTO_PARQUE, (0, 0, w, h), centering=(0.56, 0.55))

    # Subtle top gradient for crisp logo badge separation + strong bottom dark-green editorial scrim
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for y in range(210):
        alpha = int(115 * (1 - y / 210))
        od.line([0, y, w, y], fill=(2, 34, 18, alpha))
    for y in range(560, h):
        t = (y - 560) / (h - 560)
        alpha = int(238 * (t ** 1.25))
        od.line([0, y, w, y], fill=(2, 52, 26, alpha))
    canvas.alpha_composite(ov)

    d = ImageDraw.Draw(canvas)
    # Crisp brand chrome top/bottom
    d.rectangle([0, 0, w, 16], fill=GREEN)
    d.rectangle([0, 16, w, 21], fill=GOLD_LINE)

    # Top-left clean white logo pill
    d.rounded_rectangle([64, 58, 376, 174], radius=16, fill=(255, 255, 255, 248))
    paste_fit(canvas, LOGO_PATH, 262, 86, 220, 116)

    # Top-right subtle tag
    draw_pill(d, 742, 116, "MODELO P1 · FOTO HD", fnt(FONT_EX, 19), (255, 255, 255, 238), GREEN_DARK, pad_x=22, pad_y=11)

    # Lower editorial headline
    x0 = 72
    d.rounded_rectangle([x0, 922, x0 + 104, 930], radius=4, fill=GOLD)
    d.text((x0, 954), "PLANTAS INDUSTRIALES · BASE PROPIA", font=fnt(FONT_EX, 22), fill=GOLD)
    end_t = draw_left_text(
        d, x0, 998,
        "Estructura propia para\noperar los 365 días",
        fnt(FONT_EX, 62), WHITE, max_w=w - 144, line_gap=10,
    )
    draw_left_text(
        d, x0, end_t + 20,
        "Gestión certificada ISO 9001:2015 · TÜV Rheinland",
        fnt(FONT_SEMI, 27), (226, 238, 231, 255), max_w=w - 144,
    )
    d.rectangle([0, h - 14, w, h], fill=GOLD)
    save_jpg(canvas, "base_01_portada_foto_hd_4x5.jpg")


# 2. Portada Editorial Tipográfica (4:5)
def build_02_portada_editorial():
    w, h = 1080, 1350
    canvas = Image.new("RGBA", (w, h), WHITE)
    d = draw_chrome(canvas, left_bar=True)
    x0, x1 = 84, w - 76
    cw = x1 - x0

    draw_header_row(canvas, x0, x1, 126, logo_w=280, qr_w=270)
    d.line([x0, 198, x1, 198], fill=DIVIDER, width=2)

    d.text((x0, 260), "STAR UNION SERVICIOS · ESCALA OPERATIVA", font=fnt(FONT_EX, 22), fill=GREEN)
    end_kpi = draw_left_text(d, x0, 310, "+500 personas", fnt(FONT_EX, 90), GREEN_DARK, line_gap=4)
    end_sub = draw_left_text(d, x0, end_kpi + 14, "en relación de dependencia directa", fnt(FONT_BOLD, 37), GREEN, max_w=cw)
    d.rounded_rectangle([x0, end_sub + 28, x0 + 165, end_sub + 37], radius=4, fill=GOLD)

    c1_y = end_sub + 96
    draw_editorial_card(
        d, x0, c1_y, x1, c1_y + 184,
        "Centro de capacitación propio",
        "Entrenamiento sobre 6 superficies reales antes de ingresar al servicio.",
        fnt(FONT_EX, 31), fnt(FONT_REG, 27),
    )
    c2_y = c1_y + 212
    draw_editorial_card(
        d, x0, c2_y, x1, c2_y + 184,
        "Supervisión operativa constante",
        "Acompañamiento directo en cada turno y sede en todo el país.",
        fnt(FONT_EX, 31), fnt(FONT_REG, 27),
    )

    draw_centered_text(d, w / 2, 1140, "Somos Star Union. Sabemos de limpieza.", fnt(FONT_EX, 27), GREEN_DARK)
    draw_template_footer(canvas, x0, x1, 1200, "MODELO P2 · PORTADA EDITORIAL 4:5")
    save_jpg(canvas, "base_02_portada_editorial_4x5.jpg")


# 3. Interna T1 · Estructura / FAQ Operativa (4:5)
def build_03_modelo_t1():
    w, h = 1080, 1350
    canvas = Image.new("RGBA", (w, h), WHITE)
    d = draw_chrome(canvas, left_bar=True)
    x0, x1 = 84, w - 76
    cw = x1 - x0

    d.text((x0, 120), "MODELO T1 · OPERACIÓN CONTINUA / FAQ", font=fnt(FONT_EX, 22), fill=GRAY)
    end_t = draw_left_text(
        d, x0, 174,
        "¿Cómo sostenemos la\noperación los 365 días?",
        fnt(FONT_EX, 58), GREEN_DARK, max_w=cw, line_gap=10,
    )
    d.rounded_rectangle([x0, end_t + 26, x0 + 140, end_t + 35], radius=4, fill=GOLD)
    end_lead = draw_left_text(
        d, x0, end_t + 68,
        "Servicio las 24 hs con plan de trabajo armado durante el primer mes para definir alcance y optimizar el control operativo.",
        fnt(FONT_REG, 32), TEXT_DARK, max_w=cw, line_gap=14,
    )

    c1_y = end_lead + 56
    draw_editorial_card(
        d, x0, c1_y, x1, c1_y + 196,
        "Fichaje digital geolocalizado",
        "Control GPS con validación facial y alertas de presentismo en tiempo real.",
        fnt(FONT_EX, 31), fnt(FONT_REG, 27),
    )
    c2_y = c1_y + 224
    draw_editorial_card(
        d, x0, c2_y, x1, c2_y + 196,
        "Cobertura con personal propio",
        "Ante ausencias o licencias, organizamos el reemplazo con equipo de nuestra nómina.",
        fnt(FONT_EX, 31), fnt(FONT_REG, 27),
    )

    draw_template_footer(canvas, x0, x1, 1200, "MODELO T1 · INTERNA 4:5")
    save_jpg(canvas, "base_03_modelo_T1_estructura_4x5.jpg")


# 4. Interna T2 · Dato Duro + Infraestructura HD (4:5)
def build_04_modelo_t2():
    w, h = 1080, 1350
    canvas = Image.new("RGBA", (w, h), WHITE)
    d = draw_chrome(canvas, left_bar=True)
    x0, x1 = 84, w - 76
    cw = x1 - x0

    d.text((x0, 98), "MODELO T2 · CAPACIDAD OPERATIVA", font=fnt(FONT_EX, 22), fill=GRAY)
    end_kpi = draw_left_text(d, x0, 146, "3.000 m²", fnt(FONT_EX, 92), GREEN_DARK, line_gap=4)
    end_sub = draw_left_text(d, x0, end_kpi + 10, "Base operativa propia · CABA", fnt(FONT_BOLD, 34), GREEN, max_w=cw)
    d.rounded_rectangle([x0, end_sub + 22, x0 + 140, end_sub + 30], radius=4, fill=GOLD)
    end_lead = draw_left_text(
        d, x0, end_sub + 58,
        "Centro de capacitación sobre 6 superficies reales, depósito de maquinarias, taller electromecánico y flota de logística propia.",
        fnt(FONT_REG, 29), TEXT_DARK, max_w=cw, line_gap=12,
    )

    ph_y0 = end_lead + 38
    ph_y1 = 1138
    paste_photo_box(canvas, PHOTO_BARREDORA, (x0, ph_y0, x1, ph_y1), radius=20, centering=(0.35, 0.56))
    d.rounded_rectangle([x0, ph_y0, x1, ph_y1], radius=20, outline=DIVIDER, width=2)

    draw_template_footer(canvas, x0, x1, 1200, "MODELO T2 · DATO + FOTO HD 4:5")
    save_jpg(canvas, "base_04_modelo_T2_dato_infra_4x5.jpg")


# 5. Cierre T3 · Respaldo Auditable Corregido (4:5)
def build_05_modelo_t3():
    w, h = 1080, 1350
    canvas = Image.new("RGBA", (w, h), WHITE)
    d = draw_chrome(canvas, left_bar=False)
    cx = w / 2
    x0, x1 = 86, w - 86
    cw = x1 - x0

    d.text((x0, 124), "MODELO T3 · RESPALDO AUDITABLE", font=fnt(FONT_EX, 22), fill=GRAY)
    end_t = draw_left_text(
        d, x0, 178,
        "Gestión de la Calidad\ncertificada ISO 9001:2015",
        fnt(FONT_EX, 56), GREEN_DARK, max_w=cw, line_gap=10,
    )
    d.rounded_rectangle([x0, end_t + 26, x0 + 140, end_t + 35], radius=4, fill=GOLD)
    end_lead = draw_left_text(
        d, x0, end_t + 68,
        "Sistema auditado por TÜV Rheinland para plantas industriales, oficinas corporativas y grandes superficies.",
        fnt(FONT_REG, 30), TEXT_DARK, max_w=cw, line_gap=12,
    )

    # Framed QR block with generous margins
    qb_y0 = end_lead + 52
    qb_y1 = qb_y0 + 258
    d.rounded_rectangle([x0, qb_y0, x1, qb_y1], radius=22, fill=PANEL_SOFT, outline=DIVIDER, width=2)
    paste_fit(canvas, ISO_QR_PATH, 540, 198, cx, (qb_y0 + qb_y1) / 2)

    # Dark green CTA box (NO DM relevamiento!)
    cta_y0 = qb_y1 + 48
    cta_y1 = cta_y0 + 184
    d.rounded_rectangle([x0, cta_y0, x1, cta_y1], radius=24, fill=GREEN_DARK)
    f_cta = fnt(FONT_EX, 33)
    f_web = fnt(FONT_BOLD, 25)
    hc = measure_h(d, "Cotizá hoy el servicio para tu empresa", f_cta, cw - 70, 6) + 14 + measure_h(d, "www.starunion.com.ar", f_web, cw - 70, 4)
    cy = cta_y0 + ((cta_y1 - cta_y0) - hc) / 2
    cy = draw_centered_text(d, cx, cy, "Cotizá hoy el servicio para tu empresa", f_cta, WHITE, max_w=cw - 70, line_gap=6)
    draw_centered_text(d, cx, cy + 12, "www.starunion.com.ar", f_web, GOLD, max_w=cw - 70, line_gap=4)

    draw_centered_text(d, cx, cta_y1 + 38, "Somos Star Union. Sabemos de limpieza.", fnt(FONT_EX, 26), GREEN_DARK)
    draw_template_footer(canvas, x0, x1, 1200, "MODELO T3 · CIERRE 4:5")
    save_jpg(canvas, "base_05_modelo_T3_cierre_iso_4x5.jpg")


# 6. Base Reel / Shorts / TikTok VID-A (9:16 Sitio Nuevo)
def build_06_reel_vida():
    w, h = 1080, 1920
    canvas = Image.new("RGBA", (w, h), WHITE)
    paste_photo_box(canvas, PHOTO_PARQUE, (0, 0, w, h), centering=(0.56, 0.50))

    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for y in range(420):
        alpha = int(115 * (1 - y / 420))
        od.line([0, y, w, y], fill=(2, 34, 18, alpha))
    for y in range(780, h):
        t = (y - 780) / (h - 780)
        alpha = int(246 * (t ** 1.05))
        od.line([0, y, w, y], fill=(2, 46, 23, alpha))
    canvas.alpha_composite(ov)

    # Mosca transparente giratoria (Logo <-> Cleany entero) en x: 780..990, y: 226..354 (sin caja blanca!)
    im_cl = Image.open(CLEANY_PATH).convert("RGBA")
    im_cl = im_cl.crop(im_cl.getbbox())
    th = 114
    tw = int(round(im_cl.width * (th / im_cl.height)))
    im_cl = im_cl.resize((tw, th), Image.Resampling.LANCZOS)
    cx_bug, cy_bug = 900, 286
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([cx_bug - 34, cy_bug + 50, cx_bug + 34, cy_bug + 62], fill=(0, 0, 0, 95))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=6))
    canvas.alpha_composite(sh)
    canvas.alpha_composite(im_cl, (int(cx_bug - tw / 2), int(cy_bug - th / 2)))

    d = ImageDraw.Draw(canvas)
    f_micro = fnt(FONT_EX, 15)
    mb = d.textbbox((0, 0), "LOGO / CLEANY", font=f_micro)
    d.text((cx_bug - (mb[2] - mb[0]) / 2, 352), "LOGO / CLEANY", font=f_micro, fill=(255, 255, 255, 225))

    # Top-left clean identifier badge inside safe zone
    draw_pill(d, 72, 260, "BASE REEL / SHORTS · VID-A", fnt(FONT_EX, 20), (3, 88, 45, 230), WHITE, pad_x=24, pad_y=12)

    # Lower text strictly inside SAFE_L=72, SAFE_R=875, SAFE_B=1520
    x0 = 72
    safe_w = 875 - 72  # 803 px max width avoiding right social icon rail
    d.rounded_rectangle([x0, 1110, x0 + 116, 1119], radius=4, fill=GOLD)
    d.text((x0, 1144), "TALLER ELECTROMECÁNICO PROPIO", font=fnt(FONT_EX, 22), fill=GOLD)
    end_t = draw_left_text(
        d, x0, 1188,
        "Maquinaria propia y\nmantenimiento preventivo",
        fnt(FONT_EX, 52), WHITE, max_w=safe_w, line_gap=10,
    )
    end_sub = draw_left_text(
        d, x0, end_t + 22,
        "En cada cliente y en nuestra base operativa de 3.000 m².",
        fnt(FONT_SEMI, 29), (232, 241, 236, 255), max_w=safe_w, line_gap=10,
    )
    d.text((x0, end_sub + 28), "ISO 9001:2015 · TÜV Rheinland  |  Audio oficial 13/12", font=fnt(FONT_BOLD, 21), fill=GOLD)

    # Faint dashed safe-zone overlay (template spec visual reference)
    guide = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(guide)
    draw_dashed_rect(gd, 72, 225, 875, 1520, (255, 204, 41, 145), width=2, dash=16, gap=14)
    gd.text((76, 1532), "ZONA SEGURA 9:16 (SAFE_L=72 · SAFE_T=225 · SAFE_R=875 · SAFE_B=1520)", font=fnt(FONT_BOLD, 17), fill=(255, 204, 41, 215))
    canvas.alpha_composite(guide)

    save_jpg(canvas, "base_06_reel_vidA_9x16.jpg")


# 7. Base Google Business Profile (1:1)
def build_07_gmb():
    w, h = 1080, 1080
    canvas = Image.new("RGBA", (w, h), WHITE)
    d = draw_chrome(canvas, left_bar=False)
    x0, x1 = 62, w - 62

    draw_header_row(canvas, x0, x1, 114, logo_w=268, qr_w=258)
    d.line([x0, 180, x1, 180], fill=DIVIDER, width=2)

    # Left column
    draw_pill(d, x0, 238, "COBERTURA EN TODO EL PAÍS", fnt(FONT_EX, 19), GREEN_SOFT, GREEN_DARK, pad_x=24, pad_y=10)
    end_t = draw_left_text(d, x0, 294, "Limpieza industrial\ny corporativa", fnt(FONT_EX, 52), GREEN_DARK, max_w=510, line_gap=8)
    d.rounded_rectangle([x0, end_t + 22, x0 + 140, end_t + 31], radius=4, fill=GOLD)
    end_b = draw_left_text(
        d, x0, end_t + 58,
        "Base operativa propia de 3.000 m², +500 personas en nómina directa y operación los 365 días.",
        fnt(FONT_SEMI, 26), TEXT_DARK, max_w=500, line_gap=11,
    )

    cta_y0 = end_b + 48
    cta_y1 = cta_y0 + 106
    d.rounded_rectangle([x0, cta_y0, 560, cta_y1], radius=16, fill=GREEN_DARK)
    draw_centered_text(d, (x0 + 560) / 2, cta_y0 + 26, "Cotizá hoy el servicio\npara tu empresa", fnt(FONT_EX, 23), WHITE, line_gap=6)

    # Right column crisp HD photo
    paste_photo_box(canvas, PHOTO_BARREDORA, (602, 224, x1, 902), radius=20, centering=(0.14, 0.56))
    d.rounded_rectangle([602, 224, x1, 902], radius=20, outline=DIVIDER, width=2)

    # Footer
    d.line([x0, 952, x1, 952], fill=DIVIDER, width=2)
    d.text((x0, 984), "Somos Star Union. Sabemos de limpieza.", font=fnt(FONT_EX, 23), fill=GREEN_DARK)
    rw = d.textbbox((0, 0), "www.starunion.com.ar", font=fnt(FONT_BOLD, 23))[2]
    d.text((x1 - rw, 984), "www.starunion.com.ar", font=fnt(FONT_BOLD, 23), fill=GRAY)
    save_jpg(canvas, "base_07_gmb_1x1.jpg")


def main():
    assert_hd_photo(PHOTO_PARQUE)
    assert_hd_photo(PHOTO_BARREDORA)
    build_01_portada_foto()
    build_02_portada_editorial()
    build_03_modelo_t1()
    build_04_modelo_t2()
    build_05_modelo_t3()
    build_06_reel_vida()
    build_07_gmb()


if __name__ == "__main__":
    main()
