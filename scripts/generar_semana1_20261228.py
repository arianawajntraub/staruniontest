#!/usr/bin/env python3
"""
Genera las 3 piezas completas de Semana 1 (28/12 al 31/12/2026) de Star Union S.R.L.

Cumplimiento estricto:
  - CERO '01', '02', '03', '04', '1/4', 'MODELO P1/P2/T1/T2/T3' en las placas.
  - CERO 'FIESTAS 26/27' ni 'FIESTAS 2026 · 2027'.
  - 100% música oficial libre de derechos Star Union (13/12), alternando
    voz al inicio (28/12 y 31/12) y voz al cierre (30/12).
  - Full-bleed a sangre sobre #FFFFFF / #03582D / #024121 / #FFCC29, Open Sans.
  - Fotos reales HD únicas >= 1080 px (CERO p2-guamini-flota-propia-hd.jpg).
  - MP4 codificado desde PNG sin pérdida: 1080x1920 @ 30 fps, libx264, -crf 18,
    -maxrate 6M, -bufsize 12M, -pix_fmt yuv420p (PROHIBIDO yuvj420p),
    bt709 rango tv, -movflags +faststart.
  - Extrae cuadros QA reales del MP4 (t=0.2s y t=6.5s) para verificación visual.
"""
import math
import os
import re
import subprocess
import sys
import tempfile
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = "/Users/arianawajntraub/Documents/antigravity/star-union"
OUT_BASE = os.path.join(ROOT, "redes-sociales/semana-01-20261228")
QA_DIR = "/Users/arianawajntraub/.gemini/antigravity/brain/828117d8-0890-4b6f-821a-4d25c1f60b73/scratch"

sys.path.insert(0, os.path.join(ROOT, "fabrica"))
from lint_copys import lint_text  # noqa: E402

FONT_REG = os.path.join(ROOT, "assets/fonts/OpenSans-Regular.ttf")
FONT_SEMI = os.path.join(ROOT, "assets/fonts/OpenSans-SemiBold.ttf")
FONT_BOLD = os.path.join(ROOT, "assets/fonts/OpenSans-Bold.ttf")
FONT_EX = os.path.join(ROOT, "assets/fonts/OpenSans-ExtraBold.ttf")

LOGO_PATH = os.path.join(ROOT, "logo-horizontal-1200x300.png")
ISO_QR_PATH = os.path.join(ROOT, "assets/img/tuv-iso-9001-qr-starunion.png")
CLEANY_PATH = os.path.join(ROOT, "assets/img/cleany-transparente.png")

AUDIO_INICIO = os.path.join(ROOT, "audio/starunion_audio_oficial_12s_voz_inicio.wav")
AUDIO_CIERRE = os.path.join(ROOT, "audio/starunion_audio_oficial_12s_voz_cierre.wav")

PHOTO_PARQUE = os.path.join(ROOT, "brochures/img/p2-guamini-parque-maquinas-hd.jpg")      # 3392x2435
PHOTO_BARREDORA = os.path.join(ROOT, "brochures/img/p1-industria-hombre-a-bordo-hd.jpg")  # 3053x1756
PHOTO_BASE_MAQ = os.path.join(ROOT, "assets/img/perfit-curadas/perfit-base-maquinas.jpg") # 1200x1200

GREEN = (3, 88, 45, 255)          # #03582D
GREEN_DARK = (2, 65, 33, 255)     # #024121
GREEN_SOFT = (232, 241, 236, 255)
PANEL_SOFT = (244, 247, 245, 255) # #F4F7F5
DIVIDER = (214, 226, 219, 255)
GOLD = (255, 204, 41, 255)        # #FFCC29
GOLD_LINE = (230, 180, 34, 255)   # #E6B422
GRAY = (84, 94, 89, 255)
TEXT_DARK = (23, 35, 28, 255)
WHITE = (255, 255, 255, 255)

MIN_PHOTO_SIDE = 1080

RE_BAD_INDEX = re.compile(r"(?<!\d)0[1-4](?!\d)|[1-4]\s*/\s*4|MODELO\s+[PT]\d", re.I)
RE_BAD_FIESTAS = re.compile(r"FIESTAS\s*2[06]|26\s*/\s*27", re.I)
RE_BAD_EXTRA = re.compile(
    r"\+\s*de\s*500|0810|4602|5263|2275|renovam|renovand|familia|descanso|nochebuena|"
    r"z[áa]rate|la\s+plata|\bafip\b|f\.?\s*931|\bart\b|cl[áa]usula|anmat|biodegradab|"
    r"\bhalls?\b|piscina|tu\s+aeropuerto",
    re.I,
)


def assert_clean_slide_text(texts, label):
    for txt in texts:
        if RE_BAD_INDEX.search(txt):
            raise ValueError(f"[{label}] Numeración/etiqueta prohibida detectada: {txt!r}")
        if RE_BAD_FIESTAS.search(txt):
            raise ValueError(f"[{label}] Texto FIESTAS 26/27 prohibido detectado: {txt!r}")
        if RE_BAD_EXTRA.search(txt):
            raise ValueError(f"[{label}] Término bloqueado detectado: {txt!r}")
        errs = lint_text(txt, label)
        if errs:
            raise ValueError(f"[{label}] Linter falló:\n" + "\n".join(errs))


def assert_hd_photo(path):
    if "flota-propia-hd" in path:
        raise ValueError(f"Foto bloqueada (contiene 0810 en puerta): {path}")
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


def draw_sparkle(draw, cx, cy, r_out, r_in, fill):
    pts = []
    for i in range(8):
        r = r_out if i % 2 == 0 else r_in
        a = math.radians(-90 + i * 45)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    draw.polygon(pts, fill=fill)


def draw_pill_left(draw, x0, cy, text, font, bg, fg, pad_x=24, pad_y=10):
    bb = draw.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x1 = x0 + tw + 2 * pad_x
    y0 = cy - th / 2 - pad_y
    y1 = cy + th / 2 + pad_y
    draw.rounded_rectangle([x0, y0, x1, y1], radius=(y1 - y0) / 2, fill=bg)
    draw.text((x0 + pad_x - bb[0], cy - th / 2 - bb[1]), text, font=font, fill=fg)
    return x1, y0, y1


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


def paste_cleany_with_floor_shadow(canvas, path, target_h, cx, sole_y):
    im = Image.open(path).convert("RGBA")
    im = im.crop(im.getbbox())
    nw = int(round(im.width * (target_h / im.height)))
    im = im.resize((nw, target_h), Image.Resampling.LANCZOS)

    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    rx = int(nw * 0.34)
    ry = max(8, int(target_h * 0.028))
    sd.ellipse([cx - rx, sole_y - ry + 2, cx + rx, sole_y + ry + 2], fill=(20, 42, 28, 66))
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=9))
    canvas.alpha_composite(shadow)

    canvas.alpha_composite(im, (int(round(cx - nw / 2)), int(round(sole_y - target_h))))
    return nw


def draw_chrome(canvas, left_bar=False):
    w, h = canvas.size
    d = ImageDraw.Draw(canvas)
    d.rectangle([0, 0, w, 20], fill=GREEN)
    d.rectangle([0, 20, w, 26], fill=GOLD_LINE)
    d.rectangle([0, h - 14, w, h], fill=GREEN)
    if left_bar:
        d.rectangle([0, 0, 18, h], fill=GREEN)
    return d


def draw_header_row(canvas, x0, x1, cy, logo_w=280, qr_w=265):
    paste_fit(canvas, LOGO_PATH, logo_w, 102, x0 + logo_w / 2, cy)
    paste_fit(canvas, ISO_QR_PATH, qr_w, 96, x1 - qr_w / 2, cy)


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


def draw_footer_web(canvas, x0, x1, y_line):
    d = ImageDraw.Draw(canvas)
    d.line([x0, y_line, x1, y_line], fill=DIVIDER, width=2)
    paste_fit(canvas, LOGO_PATH, 205, 70, x0 + 102, y_line + 50)
    f = fnt(FONT_BOLD, 22)
    lbl = "www.starunion.com.ar"
    bb = d.textbbox((0, 0), lbl, font=f)
    d.text((x1 - (bb[2] - bb[0]), y_line + 38 - bb[1]), lbl, font=f, fill=GRAY)


def save_jpg(img_rgba, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    rgb = Image.new("RGB", img_rgba.size, (255, 255, 255))
    rgb.paste(img_rgba, (0, 0), img_rgba)
    rgb.save(path, "JPEG", quality=95, subsampling=0, optimize=True, progressive=True)


def save_png(img_rgba, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    rgb = Image.new("RGB", img_rgba.size, (255, 255, 255))
    rgb.paste(img_rgba, (0, 0), img_rgba)
    rgb.save(path, "PNG", compress_level=3)


# ---------------------------------------------------------------------------
# COMPOSITORES REUTILIZABLES (CERO NUMERACIÓN, CERO ETIQUETAS MODELO)
# ---------------------------------------------------------------------------
def comp_portada_foto(w, h, safe_t, safe_b, photo_path, centering, eyebrow, headline, subline):
    assert_clean_slide_text([eyebrow, headline, subline], "portada_foto")
    is_tall = h > 1500
    canvas = Image.new("RGBA", (w, h), WHITE)
    paste_photo_box(canvas, photo_path, (0, 0, w, h), centering=centering)

    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    top_fade = 380 if is_tall else 220
    for y in range(top_fade):
        alpha = int(120 * (1 - y / top_fade))
        od.line([0, y, w, y], fill=(2, 34, 18, alpha))
    bot_start = 760 if is_tall else 540
    for y in range(bot_start, h):
        t = (y - bot_start) / (h - bot_start)
        alpha = int(244 * (t ** 1.15))
        od.line([0, y, w, y], fill=(2, 50, 25, alpha))
    canvas.alpha_composite(ov)

    d = ImageDraw.Draw(canvas)
    d.rectangle([0, 0, w, 16], fill=GREEN)
    d.rectangle([0, 16, w, 21], fill=GOLD_LINE)

    x0 = 76 if is_tall else 72
    logo_top = (safe_t + 26) if is_tall else 58
    d.rounded_rectangle([x0, logo_top, x0 + 312, logo_top + 114], radius=16, fill=(255, 255, 255, 248))
    paste_fit(canvas, LOGO_PATH, 260, 84, x0 + 156, logo_top + 57)

    # Lower editorial headline strictly inside safe zone
    text_w = (875 - x0) if is_tall else (w - 144)
    f_ey = fnt(FONT_EX, 22)
    f_hd = fnt(FONT_EX, 58 if is_tall else 60)
    f_sub = fnt(FONT_SEMI, 28 if is_tall else 27)
    total_h = (
        9 + 26
        + measure_h(d, eyebrow, f_ey, text_w, 6) + 18
        + measure_h(d, headline, f_hd, text_w, 10) + 22
        + measure_h(d, subline, f_sub, text_w, 8)
    )
    anchor_bot = (safe_b - 28) if is_tall else (h - 76)
    y_bar = anchor_bot - total_h
    d.rounded_rectangle([x0, y_bar, x0 + 108, y_bar + 9], radius=4, fill=GOLD)
    y_ey = y_bar + 32
    y_ey = draw_left_text(d, x0, y_ey, eyebrow, f_ey, GOLD, max_w=text_w, line_gap=6)
    y_hd = draw_left_text(d, x0, y_ey + 12, headline, f_hd, WHITE, max_w=text_w, line_gap=10)
    draw_left_text(d, x0, y_hd + 14, subline, f_sub, (226, 238, 231, 255), max_w=text_w, line_gap=8)

    d.rectangle([0, h - 14, w, h], fill=GOLD)
    return canvas


def comp_editorial_cards(w, h, safe_t, safe_b, eyebrow, headline, subline, cards, hero_kpi=False, show_header=True):
    texts = [eyebrow, headline, subline] + [t for c in cards for t in c]
    assert_clean_slide_text(texts, "editorial_cards")
    is_tall = h > 1500
    canvas = Image.new("RGBA", (w, h), WHITE)
    d = draw_chrome(canvas, left_bar=True)
    cx = w / 2
    x0 = 88 if is_tall else 82
    x1 = w - (88 if is_tall else 76)
    cw = x1 - x0
    content_h = safe_b - safe_t

    cur_y = safe_t + int(content_h * 0.045)
    if show_header:
        hdr_y = safe_t + int(content_h * 0.062)
        draw_header_row(canvas, x0, x1, hdr_y, logo_w=285, qr_w=268)
        d.line([x0, hdr_y + 68, x1, hdr_y + 68], fill=DIVIDER, width=2)
        cur_y = hdr_y + (122 if is_tall else 112)

    d.text((x0, cur_y), eyebrow, font=fnt(FONT_EX, 22), fill=GREEN)
    cur_y += 46

    if hero_kpi:
        f_hd = fnt(FONT_EX, 88 if is_tall else 84)
        cur_y = draw_left_text(d, x0, cur_y, headline, f_hd, GREEN_DARK, max_w=cw, line_gap=4)
        cur_y = draw_left_text(d, x0, cur_y + 10, subline, fnt(FONT_BOLD, 37 if is_tall else 35), GREEN, max_w=cw, line_gap=8)
    else:
        f_hd = fnt(FONT_EX, 54 if is_tall else 52)
        cur_y = draw_left_text(d, x0, cur_y, headline, f_hd, GREEN_DARK, max_w=cw, line_gap=10)
        d.rounded_rectangle([x0, cur_y + 20, x0 + 152, cur_y + 29], radius=4, fill=GOLD)
        cur_y = draw_left_text(d, x0, cur_y + 56, subline, fnt(FONT_REG, 31 if is_tall else 29), TEXT_DARK, max_w=cw, line_gap=12)

    if hero_kpi:
        d.rounded_rectangle([x0, cur_y + 20, x0 + 162, cur_y + 29], radius=4, fill=GOLD)
        cur_y += 74
    else:
        cur_y += 46

    card_h = 188 if is_tall else 174
    gap = 26 if is_tall else 22
    foot_line_y = safe_b - (88 if is_tall else 80)
    avail = foot_line_y - 36 - cur_y
    if len(cards) * card_h + (len(cards) - 1) * gap > avail:
        card_h = max(144, int((avail - (len(cards) - 1) * gap) / len(cards)))

    for title, desc in cards:
        draw_editorial_card(
            d, x0, cur_y, x1, cur_y + card_h,
            title, desc,
            fnt(FONT_EX, 31 if is_tall else 30),
            fnt(FONT_REG, 27 if is_tall else 26),
        )
        cur_y += card_h + gap

    d.line([x0, foot_line_y, x1, foot_line_y], fill=DIVIDER, width=2)
    draw_centered_text(d, cx, foot_line_y + 24, "Somos Star Union. Sabemos de limpieza.", fnt(FONT_EX, 27), GREEN_DARK)
    return canvas


def comp_dato_foto(w, h, safe_t, safe_b, eyebrow, kpi, subhead, lead, photo_path, centering):
    assert_clean_slide_text([eyebrow, kpi, subhead, lead], "dato_foto")
    is_tall = h > 1500
    canvas = Image.new("RGBA", (w, h), WHITE)
    d = draw_chrome(canvas, left_bar=True)
    x0 = 88 if is_tall else 82
    x1 = w - (88 if is_tall else 76)
    cw = x1 - x0

    cur_y = safe_t + (46 if is_tall else 44)
    d.text((x0, cur_y), eyebrow, font=fnt(FONT_EX, 22), fill=GRAY)
    cur_y = draw_left_text(d, x0, cur_y + 44, kpi, fnt(FONT_EX, 92 if is_tall else 88), GREEN_DARK, max_w=cw, line_gap=4)
    cur_y = draw_left_text(d, x0, cur_y + 8, subhead, fnt(FONT_BOLD, 35 if is_tall else 33), GREEN, max_w=cw, line_gap=8)
    d.rounded_rectangle([x0, cur_y + 18, x0 + 148, cur_y + 27], radius=4, fill=GOLD)
    cur_y = draw_left_text(d, x0, cur_y + 52, lead, fnt(FONT_REG, 29 if is_tall else 28), TEXT_DARK, max_w=cw, line_gap=11)

    foot_line_y = safe_b - (96 if is_tall else 94)
    ph_y0 = cur_y + 34
    ph_y1 = foot_line_y - 34
    paste_photo_box(canvas, photo_path, (x0, ph_y0, x1, ph_y1), radius=20, centering=centering)
    d.rounded_rectangle([x0, ph_y0, x1, ph_y1], radius=20, outline=DIVIDER, width=2)

    draw_footer_web(canvas, x0, x1, foot_line_y)
    return canvas


def comp_cierre_iso(w, h, safe_t, safe_b, eyebrow, headline, subline, cta_text):
    assert_clean_slide_text([eyebrow, headline, subline, cta_text], "cierre_iso")
    is_tall = h > 1500
    canvas = Image.new("RGBA", (w, h), WHITE)
    d = draw_chrome(canvas, left_bar=False)
    cx = w / 2
    x0 = 90 if is_tall else 86
    x1 = w - (90 if is_tall else 86)
    cw = x1 - x0

    cur_y = safe_t + (64 if is_tall else 68)
    d.text((x0, cur_y), eyebrow, font=fnt(FONT_EX, 22), fill=GRAY)
    cur_y = draw_left_text(d, x0, cur_y + 46, headline, fnt(FONT_EX, 54 if is_tall else 52), GREEN_DARK, max_w=cw, line_gap=10)
    d.rounded_rectangle([x0, cur_y + 22, x0 + 148, cur_y + 31], radius=4, fill=GOLD)
    cur_y = draw_left_text(d, x0, cur_y + 60, subline, fnt(FONT_REG, 30 if is_tall else 29), TEXT_DARK, max_w=cw, line_gap=12)

    qb_h = 258 if is_tall else 248
    qb_y0 = cur_y + 48
    qb_y1 = qb_y0 + qb_h
    d.rounded_rectangle([x0, qb_y0, x1, qb_y1], radius=22, fill=PANEL_SOFT, outline=DIVIDER, width=2)
    paste_fit(canvas, ISO_QR_PATH, 540, 196, cx, (qb_y0 + qb_y1) / 2)

    cta_h = 186 if is_tall else 178
    cta_y0 = qb_y1 + 44
    cta_y1 = cta_y0 + cta_h
    d.rounded_rectangle([x0, cta_y0, x1, cta_y1], radius=24, fill=GREEN_DARK)
    f_cta = fnt(FONT_EX, 33 if is_tall else 32)
    f_web = fnt(FONT_BOLD, 25)
    hc = measure_h(d, cta_text, f_cta, cw - 70, 6) + 14 + measure_h(d, "www.starunion.com.ar", f_web, cw - 70, 4)
    cy = cta_y0 + (cta_h - hc) / 2
    cy = draw_centered_text(d, cx, cy, cta_text, f_cta, WHITE, max_w=cw - 70, line_gap=6)
    draw_centered_text(d, cx, cy + 12, "www.starunion.com.ar", f_web, GOLD, max_w=cw - 70, line_gap=4)

    draw_centered_text(d, cx, cta_y1 + 36, "Somos Star Union. Sabemos de limpieza.", fnt(FONT_EX, 26), GREEN_DARK)
    foot_line_y = safe_b - (96 if is_tall else 94)
    draw_footer_web(canvas, x0, x1, foot_line_y)
    return canvas


def comp_gmb_photo(pill_text, headline, body, cta_text, photo_path, centering):
    assert_clean_slide_text([pill_text, headline, body, cta_text], "gmb_photo")
    w, h = 1080, 1080
    canvas = Image.new("RGBA", (w, h), WHITE)
    d = draw_chrome(canvas, left_bar=False)
    x0, x1 = 62, w - 62

    draw_header_row(canvas, x0, x1, 114, logo_w=268, qr_w=258)
    d.line([x0, 180, x1, 180], fill=DIVIDER, width=2)

    draw_pill_left(d, x0, 240, pill_text, fnt(FONT_EX, 19), GREEN_SOFT, GREEN_DARK, pad_x=24, pad_y=10)
    end_t = draw_left_text(d, x0, 296, headline, fnt(FONT_EX, 50), GREEN_DARK, max_w=510, line_gap=8)
    d.rounded_rectangle([x0, end_t + 22, x0 + 140, end_t + 31], radius=4, fill=GOLD)
    end_b = draw_left_text(d, x0, end_t + 58, body, fnt(FONT_SEMI, 26), TEXT_DARK, max_w=500, line_gap=11)

    cta_y0 = max(end_b + 44, 718)
    cta_y1 = cta_y0 + 112
    d.rounded_rectangle([x0, cta_y0, 560, cta_y1], radius=16, fill=GREEN_DARK)
    f_cta = fnt(FONT_EX, 24)
    hc = measure_h(d, cta_text, f_cta, 460, 6)
    draw_centered_text(d, (x0 + 560) / 2, cta_y0 + ((cta_y1 - cta_y0) - hc) / 2, cta_text, f_cta, WHITE, max_w=460, line_gap=6)

    paste_photo_box(canvas, photo_path, (602, 224, x1, 902), radius=20, centering=centering)
    d.rounded_rectangle([602, 224, x1, 902], radius=20, outline=DIVIDER, width=2)

    d.line([x0, 952, x1, 952], fill=DIVIDER, width=2)
    d.text((x0, 984), "Somos Star Union. Sabemos de limpieza.", font=fnt(FONT_EX, 23), fill=GREEN_DARK)
    rw = d.textbbox((0, 0), "www.starunion.com.ar", font=fnt(FONT_BOLD, 23))[2]
    d.text((x1 - rw, 984), "www.starunion.com.ar", font=fnt(FONT_BOLD, 23), fill=GRAY)
    return canvas


# ---------------------------------------------------------------------------
# COMPOSITORES PIEZA 3 · JUEVES 31/12 (¡FELIZ 2027! — CERO 'FIESTAS 26/27')
# ---------------------------------------------------------------------------
def comp_2027_portada(w, h, safe_t, safe_b):
    texts = [
        "¡Feliz 2027!",
        "Gracias por acompañarnos",
        "Cerramos un año de intenso trabajo junto a cada empresa, institución y equipo.",
        "Somos Star Union. Sabemos de limpieza.",
    ]
    assert_clean_slide_text(texts, "2027_portada")
    is_tall = h > 1500
    canvas = Image.new("RGBA", (w, h), WHITE)
    d = draw_chrome(canvas, left_bar=False)
    cx = w / 2
    x0 = 90 if is_tall else 76
    x1 = w - (90 if is_tall else 76)
    cw = x1 - x0
    content_h = safe_b - safe_t

    if is_tall:
        draw_sparkle(d, 118, 128, 12, 4, (230, 180, 34, 150))
        draw_sparkle(d, w - 118, 148, 10, 4, (230, 180, 34, 120))
        draw_sparkle(d, 130, h - 180, 12, 4, (230, 180, 34, 130))
        draw_sparkle(d, w - 130, h - 165, 14, 5, (230, 180, 34, 150))

    hdr_y = safe_t + int(content_h * 0.068)
    draw_header_row(canvas, x0, x1, hdr_y, logo_w=295, qr_w=280)
    d.line([x0, hdr_y + 70, x1, hdr_y + 70], fill=DIVIDER, width=2)

    cleany_h = int(content_h * (0.345 if is_tall else 0.34))
    sole_y = hdr_y + int(content_h * 0.10) + cleany_h
    draw_sparkle(d, cx - 285, sole_y - cleany_h * 0.72, 28, 10, GOLD)
    draw_sparkle(d, cx + 285, sole_y - cleany_h * 0.64, 24, 9, GOLD)
    draw_sparkle(d, cx - 238, sole_y - cleany_h * 0.28, 16, 6, (105, 138, 120, 210))
    draw_sparkle(d, cx + 242, sole_y - cleany_h * 0.22, 18, 6, (105, 138, 120, 210))
    paste_cleany_with_floor_shadow(canvas, CLEANY_PATH, cleany_h, cx, sole_y)

    title_y = sole_y + int(content_h * 0.056)
    end_t = draw_centered_text(d, cx, title_y, "¡Feliz 2027!", fnt(FONT_EX, 92 if is_tall else 86), GREEN_DARK, line_gap=8)
    bar_y = end_t + 22
    d.rounded_rectangle([cx - 135, bar_y, cx + 135, bar_y + 9], radius=4, fill=GOLD)

    box_h = int(content_h * (0.195 if is_tall else 0.205))
    by0 = bar_y + int(content_h * 0.046)
    by1 = by0 + box_h
    d.rounded_rectangle([x0, by0, x1, by1], radius=28, fill=GREEN_DARK)

    f_gold = fnt(FONT_EX, 40 if is_tall else 38)
    f_sub = fnt(FONT_SEMI, 31 if is_tall else 29)
    max_w = cw - 86
    sub_txt = "Cerramos un año de intenso trabajo junto a cada empresa, institución y equipo."
    h_tot = measure_h(d, "Gracias por acompañarnos", f_gold, max_w, 6) + 18 + measure_h(d, sub_txt, f_sub, max_w, 10)
    ty = by0 + (box_h - h_tot) / 2
    ty = draw_centered_text(d, cx, ty, "Gracias por acompañarnos", f_gold, GOLD, max_w=max_w, line_gap=6)
    draw_centered_text(d, cx, ty + 14, sub_txt, f_sub, WHITE, max_w=max_w, line_gap=10)

    sig_y = by1 + int((safe_b - by1) * 0.44)
    draw_centered_text(d, cx, sig_y, "Somos Star Union. Sabemos de limpieza.", fnt(FONT_EX, 29), GREEN_DARK)
    return canvas


def comp_2027_cierre(w, h, safe_t, safe_b):
    texts = [
        "¡Excelente comienzo de año!",
        "Que el 2027 llegue con grandes proyectos, metas cumplidas y buenos momentos.",
        "En 2027: contá con Star Union.",
        "Somos Star Union. Sabemos de limpieza.",
    ]
    assert_clean_slide_text(texts, "2027_cierre")
    is_tall = h > 1500
    canvas = Image.new("RGBA", (w, h), WHITE)
    d = draw_chrome(canvas, left_bar=False)
    cx = w / 2
    x0 = 90 if is_tall else 76
    x1 = w - (90 if is_tall else 76)
    cw = x1 - x0
    content_h = safe_b - safe_t

    if is_tall:
        draw_sparkle(d, 118, 128, 12, 4, (230, 180, 34, 150))
        draw_sparkle(d, w - 118, 148, 10, 4, (230, 180, 34, 120))
        draw_sparkle(d, 130, h - 180, 12, 4, (230, 180, 34, 130))
        draw_sparkle(d, w - 130, h - 165, 14, 5, (230, 180, 34, 150))

    logo_cy = safe_t + int(content_h * 0.068)
    paste_fit(canvas, LOGO_PATH, 335, 118, cx, logo_cy)

    title_y = logo_cy + int(content_h * 0.088)
    wish_max_w = cw - 40
    end_w = draw_centered_text(d, cx, title_y, "¡Excelente comienzo de año!", fnt(FONT_EX, 52 if is_tall else 48), GREEN_DARK, max_w=wish_max_w, line_gap=10)
    end_sub = draw_centered_text(
        d, cx, end_w + 18,
        "Que el 2027 llegue con grandes proyectos, metas cumplidas y buenos momentos.",
        fnt(FONT_SEMI, 32 if is_tall else 30), GRAY, max_w=wish_max_w, line_gap=10,
    )

    box_h = int(content_h * (0.175 if is_tall else 0.178))
    by1 = safe_b - 22
    by0 = by1 - box_h
    d.rounded_rectangle([x0, by0, x1, by1], radius=28, fill=GREEN_DARK)

    f_l1 = fnt(FONT_EX, 36 if is_tall else 34)
    f_l2 = fnt(FONT_BOLD, 29 if is_tall else 28)
    f_l3 = fnt(FONT_SEMI, 24)
    ht = measure_h(d, "En 2027: contá con Star Union.", f_l1, cw - 40, 0) + 16 + measure_h(d, "Somos Star Union. Sabemos de limpieza.", f_l2, cw - 40, 0) + 12 + measure_h(d, "www.starunion.com.ar", f_l3, cw - 40, 0)
    sy = by0 + (box_h - ht) / 2
    sy = draw_centered_text(d, cx, sy, "En 2027: contá con Star Union.", f_l1, WHITE, line_gap=0)
    sy = draw_centered_text(d, cx, sy + 16, "Somos Star Union. Sabemos de limpieza.", f_l2, GOLD, line_gap=0)
    draw_centered_text(d, cx, sy + 12, "www.starunion.com.ar", f_l3, (226, 238, 231, 255), line_gap=0)

    qr_h = 98 if is_tall else 86
    qr_cy = by0 - 26 - qr_h / 2
    paste_fit(canvas, ISO_QR_PATH, 310, qr_h, cx, qr_cy)

    avail_top = end_sub + 22
    avail_bot = qr_cy - qr_h / 2 - 26
    cleany_h = max(210, min(375 if is_tall else 348, int(avail_bot - avail_top)))
    sole_y = avail_top + (avail_bot - avail_top - cleany_h) / 2 + cleany_h
    draw_sparkle(d, cx - 275, sole_y - cleany_h * 0.68, 26, 9, GOLD)
    draw_sparkle(d, cx + 275, sole_y - cleany_h * 0.62, 24, 9, GOLD)
    draw_sparkle(d, cx - 230, sole_y - cleany_h * 0.25, 16, 6, (105, 138, 120, 210))
    draw_sparkle(d, cx + 235, sole_y - cleany_h * 0.22, 18, 6, (105, 138, 120, 210))
    paste_cleany_with_floor_shadow(canvas, CLEANY_PATH, cleany_h, cx, sole_y)
    return canvas


def comp_2027_gmb():
    texts = [
        "¡Feliz 2027!",
        "Cerramos un año de intenso trabajo junto a cada empresa, institución y equipo.",
        "Que el 2027 llegue con grandes proyectos y metas cumplidas.",
        "En 2027: contá con Star Union.",
        "Somos Star Union. Sabemos de limpieza.",
    ]
    assert_clean_slide_text(texts, "2027_gmb")
    w, h = 1080, 1080
    canvas = Image.new("RGBA", (w, h), WHITE)
    d = draw_chrome(canvas, left_bar=False)
    x0, x1 = 64, w - 64

    draw_header_row(canvas, x0, x1, 118, logo_w=275, qr_w=265)
    d.line([x0, 184, x1, 184], fill=DIVIDER, width=2)

    tx_left = x0
    d.text((tx_left, 268), "¡Feliz 2027!", font=fnt(FONT_EX, 78), fill=GREEN_DARK)
    d.rounded_rectangle([tx_left, 392, tx_left + 186, 401], radius=4, fill=GOLD)

    end_p = draw_left_text(
        d, tx_left, 442,
        "Cerramos un año de intenso trabajo junto a cada empresa, institución y equipo.",
        fnt(FONT_SEMI, 31), TEXT_DARK, max_w=540, line_gap=12,
    )

    bx0, by0, bx1, by1 = tx_left, max(end_p + 56, 650), 612, 898
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=24, fill=GREEN_DARK)
    sub_cx = (bx0 + bx1) / 2
    g1 = "Que el 2027 llegue con grandes proyectos y metas cumplidas."
    g2 = "En 2027: contá con Star Union."
    gh = measure_h(d, g1, fnt(FONT_SEMI, 27), 490, 9) + 18 + measure_h(d, g2, fnt(FONT_EX, 30), 490, 6)
    gy = by0 + ((by1 - by0) - gh) / 2
    wt = draw_centered_text(d, sub_cx, gy, g1, fnt(FONT_SEMI, 27), WHITE, max_w=490, line_gap=9)
    draw_centered_text(d, sub_cx, wt + 12, g2, fnt(FONT_EX, 30), GOLD, max_w=490, line_gap=6)

    cleany_cx, sole_y = 838, 886
    draw_sparkle(d, 712, 378, 22, 8, GOLD)
    draw_sparkle(d, 968, 428, 19, 7, GOLD)
    draw_sparkle(d, 958, 708, 14, 5, (105, 138, 120, 210))
    paste_cleany_with_floor_shadow(canvas, CLEANY_PATH, 455, cleany_cx, sole_y)

    d.line([x0, 952, x1, 952], fill=DIVIDER, width=2)
    d.text((x0, 982), "Somos Star Union. Sabemos de limpieza.", font=fnt(FONT_EX, 24), fill=GREEN_DARK)
    rw = d.textbbox((0, 0), "www.starunion.com.ar", font=fnt(FONT_BOLD, 24))[2]
    d.text((x1 - rw, 983), "www.starunion.com.ar", font=fnt(FONT_BOLD, 24), fill=GRAY)
    return canvas


# ---------------------------------------------------------------------------
# BUILD VIDEO MP4 HD (PNG sin pérdida -> yuv420p bt709 tv crf 18 +faststart)
# ---------------------------------------------------------------------------
def build_video_mp4(png_scene_paths, audio_wav, out_mp4, qa_prefix):
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    assert os.path.exists(audio_wav), f"Falta audio oficial: {audio_wav}"
    durs = [3.25, 3.25, 3.25, 3.00]
    cmd = [ffmpeg_exe, "-y"]
    for p, dur in zip(png_scene_paths, durs):
        cmd += ["-loop", "1", "-t", f"{dur:.2f}", "-i", p]
    cmd += ["-i", audio_wav]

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
        raise RuntimeError(f"ffmpeg failed ({qa_prefix}):\n{res.stderr[-2500:]}")

    chk = subprocess.run([ffmpeg_exe, "-i", out_mp4], capture_output=True, text=True)
    info = chk.stderr
    print(f"=== FFMPEG VERIFY [{qa_prefix}] ===")
    for line in info.splitlines():
        if any(k in line for k in ("Duration:", "Video:", "Audio:")):
            print(" ", line.strip())

    assert "yuv420p" in info, f"[{qa_prefix}] FAIL: falta yuv420p"
    assert "yuvj420p" not in info, f"[{qa_prefix}] FAIL: yuvj420p prohibido"
    assert "1080x1920" in info, f"[{qa_prefix}] FAIL: no es 1080x1920"
    assert "30 fps" in info, f"[{qa_prefix}] FAIL: no es 30 fps"
    assert "Duration: 00:00:12.00" in info, f"[{qa_prefix}] FAIL: duración != 12.00s"

    os.makedirs(QA_DIR, exist_ok=True)
    for label, ts in [("t0", "0.2"), ("t6", "6.5")]:
        out_f = os.path.join(QA_DIR, f"qa_s1_{qa_prefix}_{label}.png")
        ext = subprocess.run(
            [ffmpeg_exe, "-y", "-ss", ts, "-i", out_mp4, "-frames:v", "1", out_f],
            capture_output=True, text=True,
        )
        if ext.returncode != 0 or not os.path.exists(out_f):
            raise RuntimeError(f"No se pudo extraer frame QA {qa_prefix} {label}")
        print(f"  QA frame {out_f} ({os.path.getsize(out_f)} bytes)")


def build_piece(folder_name, qa_prefix, audio_wav, renderers, gmb_fn):
    out_dir = os.path.join(OUT_BASE, folder_name)
    os.makedirs(out_dir, exist_ok=True)
    print(f"\n>>> Building {folder_name} (audio: {os.path.basename(audio_wav)})")

    with tempfile.TemporaryDirectory(prefix=f"su_{qa_prefix}_") as tmp_dir:
        png_paths = []
        for i, fn in enumerate(renderers):
            im = fn(1080, 1920, 225, 1540)
            jpg_p = os.path.join(out_dir, f"story_{i}.jpg")
            png_p = os.path.join(tmp_dir, f"story_{i}.png")
            save_jpg(im, jpg_p)
            save_png(im, png_p)
            png_paths.append(png_p)
            print(f"  9:16 story_{i}.jpg  {os.path.getsize(jpg_p):>8d} bytes")

        for i, fn in enumerate(renderers):
            im = fn(1080, 1350, 48, 1302)
            jpg_p = os.path.join(out_dir, f"feed_{i}.jpg")
            save_jpg(im, jpg_p)
            print(f"  4:5  feed_{i}.jpg   {os.path.getsize(jpg_p):>8d} bytes")

        gmb = gmb_fn()
        gmb_p = os.path.join(out_dir, "gmb_1x1.jpg")
        save_jpg(gmb, gmb_p)
        print(f"  1:1  gmb_1x1.jpg    {os.path.getsize(gmb_p):>8d} bytes")

        mp4_p = os.path.join(out_dir, "reel_12s.mp4")
        build_video_mp4(png_paths, audio_wav, mp4_p, qa_prefix)
        print(f"  MP4  reel_12s.mp4   {os.path.getsize(mp4_p):>8d} bytes")


def main():
    assert_hd_photo(PHOTO_PARQUE)
    assert_hd_photo(PHOTO_BARREDORA)
    assert_hd_photo(PHOTO_BASE_MAQ)

    # Pieza 1 · Lunes 28/12 — Plantas industriales y logística (voz al inicio)
    p1_renderers = [
        lambda w, h, st, sb: comp_portada_foto(
            w, h, st, sb, PHOTO_PARQUE, (0.56, 0.52),
            "PLANTAS INDUSTRIALES Y LOGÍSTICA",
            "Operación continua\nlos 365 días del año",
            "Gestión certificada ISO 9001:2015 · TÜV Rheinland",
        ),
        lambda w, h, st, sb: comp_editorial_cards(
            w, h, st, sb,
            "PLANTAS INDUSTRIALES · METODOLOGÍA",
            "Plan de trabajo armado\nen el primer mes",
            "Definimos el alcance junto a tu planta para ordenar turnos, zonas productivas y áreas de apoyo.",
            [
                ("Servicio 365 días / 24 hs", "Cobertura adaptada a naves productivas, depósitos, vestuarios y comedores."),
                ("Control digital de presentismo", "Fichaje geolocalizado con validación facial y reemplazo con personal propio ante ausencias."),
            ],
            hero_kpi=False, show_header=True,
        ),
        lambda w, h, st, sb: comp_dato_foto(
            w, h, st, sb,
            "INFRAESTRUCTURA PROPIA · BASE OPERATIVA",
            "3.000 m²",
            "Base operativa y taller electromecánico propio",
            "Mantenimiento preventivo y correctivo del parque de maquinarias en el cliente y en nuestra base.",
            PHOTO_BARREDORA, (0.35, 0.56),
        ),
        lambda w, h, st, sb: comp_cierre_iso(
            w, h, st, sb,
            "RESPALDO AUDITABLE",
            "Gestión de la Calidad\ncertificada ISO 9001:2015",
            "Sistema auditado por TÜV Rheinland para plantas industriales, centros logísticos y grandes superficies.",
            "Cotizá hoy el servicio para tu planta",
        ),
    ]
    p1_gmb = lambda: comp_gmb_photo(
        "PLANTAS INDUSTRIALES",
        "Operación continua\nlos 365 días",
        "Base operativa propia de 3.000 m², taller electromecánico propio y +500 personas en nómina directa.",
        "Cotizá hoy para\ntu planta",
        PHOTO_BARREDORA, (0.14, 0.56),
    )

    # Pieza 2 · Miércoles 30/12 — Escala operativa, nómina propia y cobertura nacional (voz al cierre)
    p2_renderers = [
        lambda w, h, st, sb: comp_editorial_cards(
            w, h, st, sb,
            "ESCALA OPERATIVA · TODO EL PAÍS",
            "+500 personas",
            "en relación de dependencia directa",
            [
                ("+25 años de trayectoria", "Acompañando operaciones industriales, corporativas, educativas y de salud desde 2001."),
                ("Contratos multi-sede en todo el país", "Un solo proveedor para sede central, plantas y sucursales bajo un mismo estándar."),
            ],
            hero_kpi=True, show_header=True,
        ),
        lambda w, h, st, sb: comp_editorial_cards(
            w, h, st, sb,
            "FORMACIÓN PREVIA · BASE OPERATIVA",
            "Equipos formados antes\nde ingresar a tu servicio",
            "Cada integrante entrena en el centro de capacitación de nuestra base operativa con práctica sobre 6 superficies reales.",
            [
                ("Procesos y equipamiento", "Entrenamiento técnico en procedimientos, productos y operación segura de maquinaria."),
                ("Supervisión operativa constante", "Acompañamiento directo en cada turno para sostener el estándar acordado."),
            ],
            hero_kpi=False, show_header=True,
        ),
        lambda w, h, st, sb: comp_dato_foto(
            w, h, st, sb,
            "RESPALDO OPERATIVO · MAQUINARIA PROPIA",
            "365 días",
            "Continuidad respaldada con flota y parque propio",
            "Depósito de materiales, stock propio, taller electromecánico y logística para sostener cada sede.",
            PHOTO_BASE_MAQ, (0.5, 0.55),
        ),
        lambda w, h, st, sb: comp_cierre_iso(
            w, h, st, sb,
            "SISTEMA DE GESTIÓN CERTIFICADO",
            "Operaciones auditadas\nbajo ISO 9001:2015",
            "Certificación TÜV Rheinland y cobertura en todo el país para organizaciones que exigen previsibilidad.",
            "Cotizá hoy el servicio para tu empresa",
        ),
    ]
    p2_gmb = lambda: comp_gmb_photo(
        "COBERTURA EN TODO EL PAÍS",
        "+500 personas en\nnómina directa",
        "Base operativa propia de 3.000 m², centro de capacitación y contratos multi-sede.",
        "Cotizá hoy para\ntu empresa",
        PHOTO_BASE_MAQ, (0.5, 0.55),
    )

    # Pieza 3 · Jueves 31/12 — ¡Feliz Año Nuevo 2027! (voz al inicio)
    p3_renderers = [
        comp_2027_portada,
        lambda w, h, st, sb: comp_editorial_cards(
            w, h, st, sb,
            "AÑO NUEVO 2027 · STAR UNION SERVICIOS",
            "Empezamos el 2027\nen movimiento",
            "Acompañamos cada operación en todo el país con personal en nómina directa, equipamiento propio y supervisión constante.",
            [
                ("+500 personas en nómina directa", "Equipos formados en nuestro centro de capacitación propio."),
                ("Base operativa propia de 3.000 m²", "Depósito, taller electromecánico y logística para sostener cada servicio."),
            ],
            hero_kpi=False, show_header=True,
        ),
        lambda w, h, st, sb: comp_editorial_cards(
            w, h, st, sb,
            "CALIDAD Y CONTINUIDAD · 365 DÍAS",
            "Presencia real\nen cada turno",
            "Profundizamos nuestra gestión ya certificada, en la mejora continua, para que cada instalación funcione sin pausas.",
            [
                ("Operación los 365 días del año", "Plantas industriales, edificios corporativos, universidades, clínicas y grandes superficies."),
                ("Estándar auditable TÜV Rheinland", "Cobertura en todo el país y contratos multi-sede."),
            ],
            hero_kpi=False, show_header=True,
        ),
        comp_2027_cierre,
    ]
    p3_gmb = comp_2027_gmb

    build_piece("01_lun28_industria", "p1_ind", AUDIO_INICIO, p1_renderers, p1_gmb)
    build_piece("02_mie30_escala", "p2_esc", AUDIO_CIERRE, p2_renderers, p2_gmb)
    build_piece("03_jue31_feliz_2027", "p3_2027", AUDIO_INICIO, p3_renderers, p3_gmb)
    print("\nALL SEMANA 1 PIECES GENERATED OK.")


if __name__ == "__main__":
    main()
