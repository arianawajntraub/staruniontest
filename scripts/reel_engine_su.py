#!/usr/bin/env python3
"""
Motor reutilizable de Reels 9:16 (1080x1920, 30 fps, 12.0 s) y tarjetas
frosted-glass editoriales para Star Union S.R.L.

Especificación de Dirección de Arte (28/12/2026):
  - 0:00 SIEMPRE cerrado, completo y fijo (sin pantalla negra/blanca ni fade-in).
  - Franja blurreada editorial (GaussianBlur r=22 + tinte #082417 al 72% +
    brillo especular sutil + contorno hairline 1.5 px + rayita #FFCC29 52x4 px).
  - Zona central de foto (y=380..1280) virgen, scrim superior e inferior sutiles.
  - Micro Ken Burns subpíxel (bicúbico afín) en escenas con foto.
  - Micro-animación sobria `title settle` (cubic ease-out, <= 500 ms) en
    cambios de escena (t=3 s, 6 s, 9 s).
  - Mosca superior derecha 100% transparente rotativa (sin cajas ni círculos),
    adaptativa por luminancia en escena 3 y apagada en editoriales con header.
  - Pipe RGB -> ffmpeg: libx264, crf 18, maxrate 6M, bufsize 12M, yuv420p,
    bt709 rango tv, +faststart (prohibido yuvj420p).
"""
import math
import os
import subprocess
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = "/Users/arianawajntraub/Documents/antigravity/star-union"
QA_DIR = "/Users/arianawajntraub/.gemini/antigravity/brain/828117d8-0890-4b6f-821a-4d25c1f60b73/scratch"

FONT_REG = os.path.join(ROOT, "assets/fonts/OpenSans-Regular.ttf")
FONT_SEMI = os.path.join(ROOT, "assets/fonts/OpenSans-SemiBold.ttf")
FONT_BOLD = os.path.join(ROOT, "assets/fonts/OpenSans-Bold.ttf")
FONT_EX = os.path.join(ROOT, "assets/fonts/OpenSans-ExtraBold.ttf")

LOGO_WHITE_PATH = os.path.join(ROOT, "assets/img/logo-footer-blanco.png")
LOGO_GREEN_PATH = os.path.join(ROOT, "logo-horizontal-1200x300.png")
CLEANY_PATH = os.path.join(ROOT, "assets/img/cleany-transparente.png")

W, H = 1080, 1920
FPS = 30
SCENE_FRAMES = 90
TOTAL_SCENES = 4
TOTAL_FRAMES = SCENE_FRAMES * TOTAL_SCENES  # 360 frames = 12.0 s

GOLD = (255, 204, 41, 255)
WHITE = (255, 255, 255, 255)
EYEBROW_COLOR = (229, 231, 235, 220)
SUB_COLOR = (243, 244, 246, 238)
META_COLOR = (226, 238, 231, 215)
FROST_TINT = (8, 36, 23, 184)       # #082417 al 72%
HAIRLINE_COLOR = (255, 255, 255, 42)
SCRIM_RGB = (6, 20, 14)

_FONT_CACHE = {}
_BUG_CACHE = {}
_ROUND_MASK_CACHE = {}


def clamp(v, lo=0.0, hi=1.0):
    return lo if v < lo else (hi if v > hi else v)


def ease_out_cubic(p):
    p = clamp(p, 0.0, 1.0)
    return 1.0 - (1.0 - p) ** 3


def smoothstep(p):
    p = clamp(p, 0.0, 1.0)
    return p * p * (3.0 - 2.0 * p)


def fnt(path, size):
    key = (path, int(size))
    if key not in _FONT_CACHE:
        _FONT_CACHE[key] = ImageFont.truetype(path, int(size))
    return _FONT_CACHE[key]


def assert_hd_photo(path, min_side=1000):
    if "flota-propia-hd" in path:
        raise ValueError(f"Foto bloqueada (contiene 0810 en puerta): {path}")
    if not os.path.exists(path):
        raise FileNotFoundError(f"Foto no encontrada: {path}")
    with Image.open(path) as im:
        w, h = im.size
    if min(w, h) < min_side:
        raise ValueError(f"Foto rechazada (< {min_side}px): {w}x{h} -> {path}")
    return w, h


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


def measure_text_block(draw, text, font, max_w, line_gap=8):
    lines = wrap_text(draw, text, font, max_w)
    if not lines:
        return [], 0
    total = 0
    for i, ln in enumerate(lines):
        bb = draw.textbbox((0, 0), ln, font=font)
        total += (bb[3] - bb[1]) + (line_gap if i < len(lines) - 1 else 0)
    return lines, total


def draw_lines(draw, x, y, lines, font, fill, line_gap=8):
    cur_y = y
    for ln in lines:
        bb = draw.textbbox((0, 0), ln, font=font)
        draw.text((x - bb[0], cur_y - bb[1]), ln, font=font, fill=fill)
        cur_y += (bb[3] - bb[1]) + line_gap
    return cur_y


def scale_alpha(img_rgba, factor):
    f = clamp(factor, 0.0, 1.0)
    if f >= 0.999:
        return img_rgba
    out = img_rgba.copy()
    if f <= 0.001:
        out.putalpha(0)
        return out
    a = out.getchannel("A").point(lambda v: int(round(v * f)))
    out.putalpha(a)
    return out


def rounded_mask(w, h, radius, ss=4):
    key = (w, h, radius, ss)
    if key not in _ROUND_MASK_CACHE:
        m = Image.new("L", (w * ss, h * ss), 0)
        ImageDraw.Draw(m).rounded_rectangle(
            [0, 0, w * ss - 1, h * ss - 1],
            radius=radius * ss,
            fill=255,
        )
        _ROUND_MASK_CACHE[key] = m.resize((w, h), Image.Resampling.LANCZOS)
    return _ROUND_MASK_CACHE[key]


def rounded_hairline(w, h, radius, color, stroke_px=1.5, ss=4):
    key = ("hl", w, h, radius, color, stroke_px, ss)
    if key not in _ROUND_MASK_CACHE:
        sw = max(1, int(round(stroke_px * ss)))
        pad = sw
        layer = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
        ImageDraw.Draw(layer).rounded_rectangle(
            [pad // 2, pad // 2, w * ss - 1 - pad // 2, h * ss - 1 - pad // 2],
            radius=radius * ss,
            outline=color,
            width=sw,
        )
        _ROUND_MASK_CACHE[key] = layer.resize((w, h), Image.Resampling.LANCZOS)
    return _ROUND_MASK_CACHE[key]


def make_scrim_overlay(w, h, use_top=True, top_h=380, top_max=105, bot_start=1280, bot_max=148):
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    if use_top and top_h > 0:
        for y in range(min(top_h, h)):
            a = int(round(top_max * (1.0 - y / float(top_h))))
            od.line([0, y, w, y], fill=(SCRIM_RGB[0], SCRIM_RGB[1], SCRIM_RGB[2], a))
    if bot_start < h:
        span = float(h - bot_start)
        for y in range(max(0, bot_start), h):
            p = (y - bot_start) / span
            a = int(round(bot_max * (p ** 1.8)))
            od.line([0, y, w, y], fill=(SCRIM_RGB[0], SCRIM_RGB[1], SCRIM_RGB[2], a))
    return ov


def prepare_oversized_photo(path, target_w=W, target_h=H, centering=(0.5, 0.5), margin_scale=1.074, min_side=1000):
    assert_hd_photo(path, min_side=min_side)
    ow = int(round(target_w * margin_scale))
    oh = int(round(target_h * margin_scale))
    ph = Image.open(path).convert("RGB")
    ph = ImageOps.fit(ph, (ow, oh), method=Image.Resampling.LANCZOS, centering=centering)
    return ph


def transform_photo_ken_burns(oversized_rgb, out_w=W, out_h=H, scale=1.0):
    """Transformación afín subpíxel (bicúbica) sin jitter ni bordes negros."""
    sw, sh = oversized_rgb.size
    inv = (sw / float(out_w)) / float(scale)
    # Garantizar que el rectángulo muestreado quede dentro de la foto
    max_inv = min(sw / float(out_w), sh / float(out_h))
    inv = min(inv, max_inv)
    tx = (sw - out_w * inv) * 0.5
    ty = (sh - out_h * inv) * 0.5
    return oversized_rgb.transform(
        (out_w, out_h),
        Image.Transform.AFFINE,
        (inv, 0.0, tx, 0.0, inv, ty),
        resample=Image.Resampling.BICUBIC,
    ).convert("RGBA")


def compute_roi_luminance(img_rgb, box=(760, 260, 1020, 360)):
    x0, y0, x1, y1 = box
    crop = img_rgb.crop((x0, y0, x1, y1)).convert("RGB")
    px = list(crop.getdata())
    n = float(len(px))
    lums = [(0.2126 * r + 0.7152 * g + 0.0722 * b) / 255.0 for r, g, b in px]
    mean = sum(lums) / n
    var = sum((v - mean) ** 2 for v in lums) / n
    return float(mean), float(math.sqrt(var))


def _build_card_layout(eyebrow, headline, subline, footer_meta, card_w, pad_l, pad_r, pad_t, pad_b, is_tall=True):
    inner_w = card_w - pad_l - pad_r
    dummy = ImageDraw.Draw(Image.new("RGBA", (8, 8)))

    f_ey = fnt(FONT_SEMI, 22 if is_tall else 21)
    f_hd = fnt(FONT_EX, 52 if is_tall else 50)
    f_sub = fnt(FONT_REG, 30 if is_tall else 27)
    f_meta = fnt(FONT_SEMI, 21)

    ey_lines, ey_h = measure_text_block(dummy, eyebrow, f_ey, inner_w, 6) if eyebrow else ([], 0)
    hd_lines, hd_h = measure_text_block(dummy, headline, f_hd, inner_w, 6)
    sub_lines, sub_h = measure_text_block(dummy, subline, f_sub, inner_w, 8) if subline else ([], 0)
    meta_lines, meta_h = measure_text_block(dummy, footer_meta, f_meta, inner_w, 4) if footer_meta else ([], 0)

    gap_ey = 12 if eyebrow else 0
    gap_rule_top = 16
    rule_h = 4
    gap_rule_bot = 16 if (subline or footer_meta) else 0
    gap_meta = 14 if (subline and footer_meta) else 0

    content_h = ey_h + gap_ey + hd_h + gap_rule_top + rule_h + gap_rule_bot + sub_h + gap_meta + meta_h
    card_h = max(250, min(460, content_h + pad_t + pad_b))
    return {
        "inner_w": inner_w,
        "card_h": int(card_h),
        "content_h": int(content_h),
        "f_ey": f_ey, "ey_lines": ey_lines, "ey_h": ey_h, "gap_ey": gap_ey,
        "f_hd": f_hd, "hd_lines": hd_lines, "hd_h": hd_h,
        "gap_rule_top": gap_rule_top, "rule_h": rule_h, "gap_rule_bot": gap_rule_bot,
        "f_sub": f_sub, "sub_lines": sub_lines, "sub_h": sub_h,
        "gap_meta": gap_meta,
        "f_meta": f_meta, "meta_lines": meta_lines, "meta_h": meta_h,
    }


def _make_frosted_panel_base(photo_rgba, x0, y0, x1, y1, radius=24, blur_radius=22):
    """Recorta con margen +24 px para evitar bordes oscuros en GaussianBlur."""
    cw, ch = x1 - x0, y1 - y0
    pw, ph = photo_rgba.size
    pad = 24
    bx0, by0 = max(0, x0 - pad), max(0, y0 - pad)
    bx1, by1 = min(pw, x1 + pad), min(ph, y1 + pad)
    blurred = photo_rgba.crop((bx0, by0, bx1, by1)).convert("RGB").filter(
        ImageFilter.GaussianBlur(radius=blur_radius)
    )
    ix0, iy0 = x0 - bx0, y0 - by0
    crop_blur = blurred.crop((ix0, iy0, ix0 + cw, iy0 + ch)).convert("RGBA")

    # Tinte de vidrio ahumado institucional #082417 al 72%
    tint = Image.new("RGBA", (cw, ch), FROST_TINT)
    panel = Image.alpha_composite(crop_blur, tint)

    # Brillo especular superior sutil (0% -> 35% altura)
    spec = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    sd = ImageDraw.Draw(spec)
    sh = max(1, int(ch * 0.35))
    for y in range(sh):
        a = int(round(18 * (1.0 - y / float(sh))))
        sd.line([0, y, cw, y], fill=(255, 255, 255, a))
    panel = Image.alpha_composite(panel, spec)

    # Contorno hairline 1.5 px (4x supersampled)
    hl = rounded_hairline(cw, ch, radius, HAIRLINE_COLOR, stroke_px=1.5, ss=4)
    panel = Image.alpha_composite(panel, hl)

    # Aplicar máscara de esquinas redondeadas 4x
    mask = rounded_mask(cw, ch, radius, ss=4)
    out = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    out.paste(panel, (0, 0), mask)
    return out


def render_frosted_card_over_photo(
    photo_rgba,
    eyebrow,
    headline,
    subline,
    footer_meta=None,
    anim_local_f=None,
    x0=64,
    x1=924,
    y1=1520,
    radius=24,
    pad_l=40,
    pad_r=38,
    pad_t=34,
    pad_b=34,
    use_top_scrim=True,
    bot_scrim_start=None,
    is_tall=True,
):
    """Compone scrims sutiles + franja blurreada editorial con micro-animación opcional."""
    pw, ph = photo_rgba.size
    if bot_scrim_start is None:
        bot_scrim_start = 1280 if is_tall else 860
    top_h = 380 if is_tall else 240
    scrim = make_scrim_overlay(pw, ph, use_top=use_top_scrim, top_h=top_h, bot_start=bot_scrim_start)
    base = Image.alpha_composite(photo_rgba.convert("RGBA"), scrim)

    card_w = x1 - x0
    lay = _build_card_layout(eyebrow, headline, subline, footer_meta, card_w, pad_l, pad_r, pad_t, pad_b, is_tall=is_tall)
    card_h = lay["card_h"]
    y0 = y1 - card_h

    # Parámetros de micro-animación title settle (None o >= 15 => reposo total)
    if anim_local_f is None or anim_local_f >= 15:
        card_dy, card_a = 0, 1.0
        title_dy, title_a = 0, 1.0
        rule_w, rule_a = 52, 1.0
        sub_dy, sub_a = 0, 1.0
    else:
        lf = max(0, int(anim_local_f))
        pc = ease_out_cubic(lf / 8.0)
        card_dy = int(round(10 * (1.0 - pc)))
        card_a = 0.35 + 0.65 * pc

        pt = ease_out_cubic((lf - 1) / 10.0)
        title_dy = int(round(18 * (1.0 - pt)))
        title_a = clamp((lf - 1) / 6.0, 0.0, 1.0)

        pr = ease_out_cubic((lf - 4) / 8.0)
        rule_w = int(round(52 * pr))
        rule_a = clamp((lf - 4) / 4.0, 0.0, 1.0)

        ps = ease_out_cubic((lf - 5) / 10.0)
        sub_dy = int(round(12 * (1.0 - ps)))
        sub_a = clamp((lf - 5) / 7.0, 0.0, 1.0)

    # Blur panel sampleado en la posición actual
    panel = _make_frosted_panel_base(photo_rgba, x0, y0, x1, y1, radius=radius, blur_radius=22)
    if card_a < 0.999:
        panel = scale_alpha(panel, card_a)
    base.alpha_composite(panel, (x0, y0 + card_dy))

    # Calcular origen Y centrado vertical dentro de la tarjeta
    cur_y = y0 + card_dy + (card_h - lay["content_h"]) // 2
    tx = x0 + pad_l

    # Volanta + Titular
    if title_a > 0.01:
        t_layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
        td = ImageDraw.Draw(t_layer)
        ty = cur_y + title_dy
        if lay["ey_lines"]:
            ty = draw_lines(td, tx, ty, lay["ey_lines"], lay["f_ey"], EYEBROW_COLOR, line_gap=6)
            ty = ty - 6 + lay["gap_ey"]
        draw_lines(td, tx, ty, lay["hd_lines"], lay["f_hd"], WHITE, line_gap=6)
        base.alpha_composite(scale_alpha(t_layer, title_a))

    y_after_title = cur_y + (lay["ey_h"] + lay["gap_ey"] if lay["ey_lines"] else 0) + lay["hd_h"]

    # Rayita #FFCC29 (52x4 px, wipe izq -> der)
    rule_y = y_after_title + lay["gap_rule_top"]
    if rule_a > 0.01 and rule_w >= 2:
        r_layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
        rd = ImageDraw.Draw(r_layer)
        rd.rounded_rectangle([tx, rule_y, tx + rule_w, rule_y + lay["rule_h"]], radius=2, fill=GOLD)
        base.alpha_composite(scale_alpha(r_layer, rule_a))

    # Bajada + metadata opcional
    y_sub = rule_y + lay["rule_h"] + lay["gap_rule_bot"]
    if sub_a > 0.01 and (lay["sub_lines"] or lay["meta_lines"]):
        s_layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(s_layer)
        sy = y_sub + sub_dy
        if lay["sub_lines"]:
            sy = draw_lines(sd, tx, sy, lay["sub_lines"], lay["f_sub"], SUB_COLOR, line_gap=8)
            sy = sy - 8 + lay["gap_meta"]
        if lay["meta_lines"]:
            draw_lines(sd, tx, sy, lay["meta_lines"], lay["f_meta"], META_COLOR, line_gap=4)
        base.alpha_composite(scale_alpha(s_layer, sub_a))

    return base


def _load_bug_sprite(kind, with_shadow=True):
    """Carga sprite transparente sin cajas/círculos; drop-shadow ultra sutil opcional."""
    key = (kind, bool(with_shadow))
    if key in _BUG_CACHE:
        return _BUG_CACHE[key]

    if kind == "logo_white":
        path, max_w, max_h, y_top = LOGO_WHITE_PATH, 240, 84, 276
    elif kind == "logo_green":
        path, max_w, max_h, y_top = LOGO_GREEN_PATH, 240, 84, 276
    elif kind == "cleany":
        path, max_w, max_h, y_top = CLEANY_PATH, 160, 148, 264
    else:
        raise ValueError(f"Bug kind desconocido: {kind}")

    im = Image.open(path).convert("RGBA")
    if im.getbbox():
        im = im.crop(im.getbbox())
    ratio = min(max_w / float(im.width), max_h / float(im.height))
    nw, nh = int(round(im.width * ratio)), int(round(im.height * ratio))
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)

    pad = 16
    cw, ch = nw + pad * 2, nh + pad * 2
    sprite = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    if with_shadow:
        a = im.getchannel("A").point(lambda v: int(round(v * 0.42)))
        sh_col = Image.new("RGBA", (nw, nh), (4, 14, 9, 255))
        sh_col.putalpha(a)
        sh_pad = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        sh_pad.alpha_composite(sh_col, (pad, pad + 3))
        sh_pad = sh_pad.filter(ImageFilter.GaussianBlur(radius=8))
        sprite.alpha_composite(sh_pad)
    sprite.alpha_composite(im, (pad, pad))

    x_right = 1016
    cx = x_right - nw / 2.0
    cy = y_top + nh / 2.0
    val = (sprite, cx, cy)
    _BUG_CACHE[key] = val
    return val


def draw_top_right_mosca(canvas_rgba, kind, with_shadow=True, alpha=1.0, scale=1.0):
    if not kind or kind == "none" or alpha <= 0.01:
        return canvas_rgba
    sprite, cx, cy = _load_bug_sprite(kind, with_shadow=with_shadow)
    sp = sprite
    if abs(scale - 1.0) > 0.002:
        nw = max(1, int(round(sp.width * scale)))
        nh = max(1, int(round(sp.height * scale)))
        sp = sp.resize((nw, nh), Image.Resampling.LANCZOS)
    if alpha < 0.999:
        sp = scale_alpha(sp, alpha)
    px = int(round(cx - sp.width / 2.0))
    py = int(round(cy - sp.height / 2.0))
    canvas_rgba.alpha_composite(sp, (px, py))
    return canvas_rgba


def _mosca_state_for_frame(global_f, scene_modes):
    """Devuelve lista de (kind, with_shadow, alpha, scale) para relevo broadcast."""
    s_idx = min(TOTAL_SCENES - 1, global_f // SCENE_FRAMES)
    cur_kind, cur_sh = scene_modes[s_idx]

    # Escena 0 frame 0..87 => fijo al 100%
    out = []
    if s_idx > 0:
        local_f = global_f - s_idx * SCENE_FRAMES
        prev_kind, prev_sh = scene_modes[s_idx - 1]
        if local_f <= 1 and prev_kind != "none" and prev_kind != cur_kind:
            # Saliente: frames -2..1 => local_f 0..1 corresponden al final (p=0.5..1.0)
            p = clamp((local_f + 2) / 4.0, 0.0, 1.0)
            out.append((prev_kind, prev_sh, 1.0 - p, 1.00 - 0.03 * p))
        if cur_kind != "none":
            if cur_kind == prev_kind:
                out.append((cur_kind, cur_sh, 1.0, 1.0))
            elif local_f < 2:
                pass
            elif local_f <= 9:
                p = ease_out_cubic((local_f - 2) / 7.0)
                out.append((cur_kind, cur_sh, p, 0.96 + 0.04 * p))
            else:
                out.append((cur_kind, cur_sh, 1.0, 1.0))
    else:
        # Escena 0: fija desde t=0, solo saliente en últimos 2 frames si cambia
        if s_idx < TOTAL_SCENES - 1:
            next_kind, _ = scene_modes[s_idx + 1]
            rem = (s_idx + 1) * SCENE_FRAMES - global_f
            if rem <= 2 and next_kind != cur_kind and cur_kind != "none":
                p = clamp((2 - rem) / 4.0, 0.0, 1.0)
                out.append((cur_kind, cur_sh, 1.0 - p, 1.00 - 0.03 * p))
                return out
        if cur_kind != "none":
            out.append((cur_kind, cur_sh, 1.0, 1.0))

    # Saliente en últimos 2 frames de escenas 1 y 2 si cambia
    if s_idx in (1, 2):
        next_kind, _ = scene_modes[s_idx + 1]
        rem = (s_idx + 1) * SCENE_FRAMES - global_f
        if rem <= 2 and next_kind != cur_kind and cur_kind != "none":
            p = clamp((2 - rem) / 4.0, 0.0, 1.0)
            return [(cur_kind, cur_sh, 1.0 - p, 1.00 - 0.03 * p)]
    return out


def make_photo_scene_spec(
    photo_path,
    centering,
    eyebrow,
    headline,
    subline,
    footer_meta=None,
    mosca_kind="auto",
    kb_dir=1,
    min_side=1000,
    card_x0=64,
    card_x1=924,
    card_y1=1520,
):
    """Prepara una escena de foto con Ken Burns subpíxel + franja frosted + mosca adaptativa."""
    oversized = prepare_oversized_photo(photo_path, W, H, centering=centering, margin_scale=1.074, min_side=min_side)
    # Evaluar luminancia sobre el frame base antes de scrim
    preview_rgb = transform_photo_ken_burns(oversized, W, H, scale=1.0).convert("RGB")
    lum_mean, lum_std = compute_roi_luminance(preview_rgb, (760, 260, 1020, 360))
    if mosca_kind == "auto":
        if lum_mean >= 0.76 and lum_std <= 0.12:
            resolved_bug = ("logo_green", False)
            use_top_scrim = False
        else:
            resolved_bug = ("logo_white", True)
            use_top_scrim = True
    elif mosca_kind == "logo_white":
        resolved_bug = ("logo_white", True)
        use_top_scrim = True
    elif mosca_kind == "logo_green":
        resolved_bug = ("logo_green", False)
        use_top_scrim = False
    elif mosca_kind == "cleany":
        resolved_bug = ("cleany", True)
        use_top_scrim = True
    else:
        resolved_bug = ("none", False)
        use_top_scrim = False

    return {
        "type": "photo",
        "oversized": oversized,
        "eyebrow": eyebrow,
        "headline": headline,
        "subline": subline,
        "footer_meta": footer_meta,
        "kb_dir": kb_dir,
        "use_top_scrim": use_top_scrim,
        "mosca": resolved_bug,
        "lum": (round(lum_mean, 3), round(lum_std, 3)),
        "card_x0": card_x0,
        "card_x1": card_x1,
        "card_y1": card_y1,
    }


def make_editorial_scene_spec(bg_rgba, content_rgba=None, mosca_mode=("none", False)):
    """Escena editorial blanca: opcional content_rgba separado para micro-settle sobrio."""
    return {
        "type": "editorial",
        "bg": bg_rgba.convert("RGBA"),
        "content": content_rgba.convert("RGBA") if content_rgba is not None else None,
        "mosca": mosca_mode,
    }


def _render_scene_frame(spec, scene_idx, local_f):
    if spec["type"] == "photo":
        t = clamp(local_f / float(SCENE_FRAMES - 1), 0.0, 1.0)
        kb = 1.000 + 0.032 * t if spec["kb_dir"] >= 0 else 1.032 - 0.032 * t
        photo = transform_photo_ken_burns(spec["oversized"], W, H, scale=kb)
        # Escena 0: SIEMPRE cerrada y fija desde f=0
        anim_f = None if scene_idx == 0 else local_f
        frame = render_frosted_card_over_photo(
            photo,
            spec["eyebrow"],
            spec["headline"],
            spec["subline"],
            footer_meta=spec["footer_meta"],
            anim_local_f=anim_f,
            x0=spec.get("card_x0", 64),
            x1=spec.get("card_x1", 924),
            y1=spec.get("card_y1", 1520),
            use_top_scrim=spec["use_top_scrim"],
            is_tall=True,
        )
        return frame
    else:
        bg = spec["bg"]
        content = spec["content"]
        if content is None:
            if scene_idx == 0 or local_f >= 12:
                return bg.copy()
            # Leve settle de opacidad + dy sobre lienzo editorial completo
            p = ease_out_cubic(local_f / 11.0)
            dy = int(round(12 * (1.0 - p)))
            out = Image.new("RGBA", (W, H), (255, 255, 255, 255))
            # Conservar barras superior e inferior fijas (0..22 y H-14..H)
            out.alpha_composite(scale_alpha(bg, 0.30 + 0.70 * p), (0, dy))
            d = ImageDraw.Draw(out)
            d.rectangle([0, 0, W, 22], fill=(3, 88, 45, 255))
            d.rectangle([0, H - 14, W, H], fill=(3, 88, 45, 255))
            return out
        else:
            out = bg.copy()
            if scene_idx == 0 or local_f >= 12:
                out.alpha_composite(content)
            else:
                p = ease_out_cubic(local_f / 11.0)
                dy = int(round(14 * (1.0 - p)))
                out.alpha_composite(scale_alpha(content, 0.25 + 0.75 * p), (0, dy))
            return out


def encode_reel_scenes_to_mp4(scenes, audio_wav, out_mp4, qa_prefix, extract_qa_times=(0.0, 3.2, 3.6, 6.5, 9.5)):
    """Renderiza 360 frames (12.0 s @ 30 fps) por pipe rawvideo hacia ffmpeg."""
    assert len(scenes) == TOTAL_SCENES, f"Se requieren {TOTAL_SCENES} escenas"
    assert os.path.exists(audio_wav), f"Falta audio oficial: {audio_wav}"
    os.makedirs(os.path.dirname(out_mp4), exist_ok=True)
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

    scene_modes = [s["mosca"] for s in scenes]
    cmd = [
        ffmpeg_exe, "-y",
        "-f", "rawvideo",
        "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}",
        "-r", str(FPS),
        "-i", "pipe:0",
        "-i", audio_wav,
        "-vf", "scale=1080:1920:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1",
        "-af", "atrim=0:12,asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.18,afade=t=out:st=10.6:d=1.4",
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
        "-r", str(FPS),
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart",
        out_mp4,
    ]

    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None
    try:
        for gf in range(TOTAL_FRAMES):
            s_idx = min(TOTAL_SCENES - 1, gf // SCENE_FRAMES)
            local_f = gf - s_idx * SCENE_FRAMES

            # Crossfade 6 frames smoothstep centrado en cortes 90, 180, 270
            frame = None
            for cut in (90, 180, 270):
                if cut - 3 <= gf <= cut + 2:
                    prev_s = cut // SCENE_FRAMES - 1
                    next_s = prev_s + 1
                    p = smoothstep((gf - (cut - 3) + 0.5) / 6.0)
                    f_prev = _render_scene_frame(scenes[prev_s], prev_s, gf - prev_s * SCENE_FRAMES)
                    f_next = _render_scene_frame(scenes[next_s], next_s, max(0, gf - next_s * SCENE_FRAMES))
                    frame = Image.blend(f_prev, f_next, p)
                    break
            if frame is None:
                frame = _render_scene_frame(scenes[s_idx], s_idx, local_f)

            # Componer mosca superior derecha transparente (sin caja ni círculo)
            for kind, with_sh, alpha, sc in _mosca_state_for_frame(gf, scene_modes):
                draw_top_right_mosca(frame, kind, with_shadow=with_sh, alpha=alpha, scale=sc)

            proc.stdin.write(frame.convert("RGB").tobytes())
        proc.stdin.close()
        stderr = proc.stderr.read().decode("utf-8", errors="replace")
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"ffmpeg failed ({qa_prefix}):\n{stderr[-2500:]}")
    except Exception:
        try:
            proc.kill()
        except Exception:
            pass
        raise

    chk = subprocess.run([ffmpeg_exe, "-i", out_mp4], capture_output=True, text=True)
    info = chk.stderr
    print(f"=== FFMPEG VERIFY [{qa_prefix}] ===")
    for line in info.splitlines():
        if any(k in line for k in ("Duration:", "Video:", "Audio:")):
            print(" ", line.strip())
    for i, s in enumerate(scenes):
        if s["type"] == "photo":
            print(f"  escena {i+1}: lum={s['lum']} -> mosca={s['mosca'][0]} (top_scrim={s['use_top_scrim']})")

    assert "yuv420p" in info, f"[{qa_prefix}] FAIL: falta yuv420p"
    assert "yuvj420p" not in info, f"[{qa_prefix}] FAIL: yuvj420p prohibido"
    assert "1080x1920" in info, f"[{qa_prefix}] FAIL: no es 1080x1920"
    assert "30 fps" in info, f"[{qa_prefix}] FAIL: no es 30 fps"
    assert "Duration: 00:00:12.00" in info, f"[{qa_prefix}] FAIL: duración != 12.00s"

    os.makedirs(QA_DIR, exist_ok=True)
    out_frames = []
    for ts in extract_qa_times:
        tag = f"t{ts:.1f}".replace(".", "_")
        out_f = os.path.join(QA_DIR, f"qa_da_{qa_prefix}_{tag}.png")
        ext = subprocess.run(
            [ffmpeg_exe, "-y", "-ss", f"{ts:.2f}", "-i", out_mp4, "-frames:v", "1", out_f],
            capture_output=True, text=True,
        )
        if ext.returncode != 0 or not os.path.exists(out_f):
            raise RuntimeError(f"No se pudo extraer frame QA {qa_prefix} {ts}")
        out_frames.append(out_f)
        print(f"  QA frame {out_f} ({os.path.getsize(out_f)} bytes)")
    return out_frames


# ---------------------------------------------------------------------------
# MOTOR CUADRADO 1:1 (1080x1080, 30 fps, 12.0 s) PARA GOOGLE BUSINESS PROFILE
# ---------------------------------------------------------------------------
SQ = 1080


def _load_square_bug_sprite(kind, with_shadow=True):
    key = ("sq", kind, bool(with_shadow))
    if key in _BUG_CACHE:
        return _BUG_CACHE[key]

    if kind == "logo_white":
        path, max_w, max_h, y_top = LOGO_WHITE_PATH, 220, 76, 48
    elif kind == "logo_green":
        path, max_w, max_h, y_top = LOGO_GREEN_PATH, 220, 76, 48
    elif kind == "cleany":
        path, max_w, max_h, y_top = CLEANY_PATH, 140, 130, 40
    else:
        raise ValueError(f"Square bug kind desconocido: {kind}")

    im = Image.open(path).convert("RGBA")
    if im.getbbox():
        im = im.crop(im.getbbox())
    ratio = min(max_w / float(im.width), max_h / float(im.height))
    nw, nh = int(round(im.width * ratio)), int(round(im.height * ratio))
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)

    pad = 16
    cw, ch = nw + pad * 2, nh + pad * 2
    sprite = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    if with_shadow:
        a = im.getchannel("A").point(lambda v: int(round(v * 0.42)))
        sh_col = Image.new("RGBA", (nw, nh), (4, 14, 9, 255))
        sh_col.putalpha(a)
        sh_pad = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        sh_pad.alpha_composite(sh_col, (pad, pad + 3))
        sh_pad = sh_pad.filter(ImageFilter.GaussianBlur(radius=8))
        sprite.alpha_composite(sh_pad)
    sprite.alpha_composite(im, (pad, pad))

    x_right = 1024
    cx = x_right - nw / 2.0
    cy = y_top + nh / 2.0
    val = (sprite, cx, cy)
    _BUG_CACHE[key] = val
    return val


def draw_square_top_right_mosca(canvas_rgba, kind, with_shadow=True, alpha=1.0, scale=1.0):
    if not kind or kind == "none" or alpha <= 0.01:
        return canvas_rgba
    sprite, cx, cy = _load_square_bug_sprite(kind, with_shadow=with_shadow)
    sp = sprite
    if abs(scale - 1.0) > 0.002:
        nw = max(1, int(round(sp.width * scale)))
        nh = max(1, int(round(sp.height * scale)))
        sp = sp.resize((nw, nh), Image.Resampling.LANCZOS)
    if alpha < 0.999:
        sp = scale_alpha(sp, alpha)
    px = int(round(cx - sp.width / 2.0))
    py = int(round(cy - sp.height / 2.0))
    canvas_rgba.alpha_composite(sp, (px, py))
    return canvas_rgba


def make_square_photo_scene_spec(
    photo_path,
    centering,
    eyebrow,
    headline,
    subline,
    footer_meta=None,
    mosca_kind="auto",
    kb_dir=1,
    min_side=1000,
    card_x0=64,
    card_x1=1016,
    card_y1=1016,
):
    """Prepara una escena cuadrada 1080x1080 de foto con Ken Burns + franja frosted + mosca."""
    oversized = prepare_oversized_photo(photo_path, SQ, SQ, centering=centering, margin_scale=1.074, min_side=min_side)
    preview_rgb = transform_photo_ken_burns(oversized, SQ, SQ, scale=1.0).convert("RGB")
    lum_mean, lum_std = compute_roi_luminance(preview_rgb, (770, 36, 1036, 136))
    if mosca_kind == "auto":
        if lum_mean >= 0.72 and lum_std <= 0.22:
            resolved_bug = ("logo_green", False)
            use_top_scrim = False
        else:
            resolved_bug = ("logo_white", True)
            use_top_scrim = True
    elif mosca_kind == "logo_white":
        resolved_bug = ("logo_white", True)
        use_top_scrim = True
    elif mosca_kind == "logo_green":
        resolved_bug = ("logo_green", False)
        use_top_scrim = False
    elif mosca_kind == "cleany":
        resolved_bug = ("cleany", True)
        use_top_scrim = True
    else:
        resolved_bug = ("none", False)
        use_top_scrim = False

    return {
        "type": "photo",
        "oversized": oversized,
        "eyebrow": eyebrow,
        "headline": headline,
        "subline": subline,
        "footer_meta": footer_meta,
        "kb_dir": kb_dir,
        "use_top_scrim": use_top_scrim,
        "mosca": resolved_bug,
        "lum": (round(lum_mean, 3), round(lum_std, 3)),
        "card_x0": card_x0,
        "card_x1": card_x1,
        "card_y1": card_y1,
    }


def make_square_editorial_scene_spec(bg_rgba):
    """Escena editorial cuadrada 1080x1080 (header/footer propios, sin mosca)."""
    assert bg_rgba.size == (SQ, SQ), f"Se esperaba {SQ}x{SQ}, recibido {bg_rgba.size}"
    return {
        "type": "editorial",
        "bg": bg_rgba.convert("RGBA"),
        "content": None,
        "mosca": ("none", False),
    }


def _render_square_scene_frame(spec, scene_idx, local_f):
    if spec["type"] == "photo":
        t = clamp(local_f / float(SCENE_FRAMES - 1), 0.0, 1.0)
        kb = 1.000 + 0.032 * t if spec["kb_dir"] >= 0 else 1.032 - 0.032 * t
        photo = transform_photo_ken_burns(spec["oversized"], SQ, SQ, scale=kb)
        anim_f = None if scene_idx == 0 else local_f
        frame = render_frosted_card_over_photo(
            photo,
            spec["eyebrow"],
            spec["headline"],
            spec["subline"],
            footer_meta=spec["footer_meta"],
            anim_local_f=anim_f,
            x0=spec.get("card_x0", 64),
            x1=spec.get("card_x1", 1016),
            y1=spec.get("card_y1", 1016),
            pad_l=36,
            pad_r=36,
            pad_t=28,
            pad_b=28,
            use_top_scrim=spec["use_top_scrim"],
            bot_scrim_start=600,
            is_tall=False,
        )
        return frame
    bg = spec["bg"]
    if scene_idx == 0 or local_f >= 12:
        return bg.copy()
    p = ease_out_cubic(local_f / 11.0)
    dy = int(round(12 * (1.0 - p)))
    out = Image.new("RGBA", (SQ, SQ), (255, 255, 255, 255))
    out.alpha_composite(scale_alpha(bg, 0.30 + 0.70 * p), (0, dy))
    d = ImageDraw.Draw(out)
    d.rectangle([0, 0, SQ, 18], fill=(3, 88, 45, 255))
    d.rectangle([0, SQ - 12, SQ, SQ], fill=(3, 88, 45, 255))
    return out


def encode_square_scenes_to_mp4(scenes, audio_wav, out_mp4, qa_prefix, extract_qa_times=(0.0, 3.2, 6.5, 9.5)):
    """Renderiza 360 frames cuadrados 1080x1080 (12.0 s @ 30 fps) para GMB."""
    assert len(scenes) == TOTAL_SCENES, f"Se requieren {TOTAL_SCENES} escenas"
    assert os.path.exists(audio_wav), f"Falta audio oficial: {audio_wav}"
    os.makedirs(os.path.dirname(out_mp4), exist_ok=True)
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

    scene_modes = [s["mosca"] for s in scenes]
    cmd = [
        ffmpeg_exe, "-y",
        "-f", "rawvideo",
        "-pix_fmt", "rgb24",
        "-s", f"{SQ}x{SQ}",
        "-r", str(FPS),
        "-i", "pipe:0",
        "-i", audio_wav,
        "-vf", "scale=1080:1080:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1",
        "-af", "atrim=0:12,asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.18,afade=t=out:st=10.6:d=1.4",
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
        "-r", str(FPS),
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart",
        out_mp4,
    ]

    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None
    try:
        for gf in range(TOTAL_FRAMES):
            s_idx = min(TOTAL_SCENES - 1, gf // SCENE_FRAMES)
            local_f = gf - s_idx * SCENE_FRAMES

            frame = None
            for cut in (90, 180, 270):
                if cut - 3 <= gf <= cut + 2:
                    prev_s = cut // SCENE_FRAMES - 1
                    next_s = prev_s + 1
                    p = smoothstep((gf - (cut - 3) + 0.5) / 6.0)
                    f_prev = _render_square_scene_frame(scenes[prev_s], prev_s, gf - prev_s * SCENE_FRAMES)
                    f_next = _render_square_scene_frame(scenes[next_s], next_s, max(0, gf - next_s * SCENE_FRAMES))
                    frame = Image.blend(f_prev, f_next, p)
                    break
            if frame is None:
                frame = _render_square_scene_frame(scenes[s_idx], s_idx, local_f)

            for kind, with_sh, alpha, sc in _mosca_state_for_frame(gf, scene_modes):
                draw_square_top_right_mosca(frame, kind, with_shadow=with_sh, alpha=alpha, scale=sc)

            proc.stdin.write(frame.convert("RGB").tobytes())
        proc.stdin.close()
        stderr = proc.stderr.read().decode("utf-8", errors="replace")
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"ffmpeg square failed ({qa_prefix}):\n{stderr[-2500:]}")
    except Exception:
        try:
            proc.kill()
        except Exception:
            pass
        raise

    chk = subprocess.run([ffmpeg_exe, "-i", out_mp4], capture_output=True, text=True)
    info = chk.stderr
    fsize = os.path.getsize(out_mp4)
    print(f"=== FFMPEG SQUARE VERIFY [{qa_prefix}] ({fsize / (1024*1024):.2f} MB) ===")
    for line in info.splitlines():
        if any(k in line for k in ("Duration:", "Video:", "Audio:")):
            print(" ", line.strip())
    for i, s in enumerate(scenes):
        if s["type"] == "photo":
            print(f"  escena {i+1}: lum={s['lum']} -> mosca={s['mosca'][0]} (top_scrim={s['use_top_scrim']})")

    assert "yuv420p" in info, f"[{qa_prefix}] FAIL: falta yuv420p"
    assert "yuvj420p" not in info, f"[{qa_prefix}] FAIL: yuvj420p prohibido"
    assert "1080x1080" in info, f"[{qa_prefix}] FAIL: no es 1080x1080"
    assert "30 fps" in info, f"[{qa_prefix}] FAIL: no es 30 fps"
    assert "Duration: 00:00:12.00" in info, f"[{qa_prefix}] FAIL: duración != 12.00s"
    assert fsize < 70 * 1024 * 1024, f"[{qa_prefix}] FAIL: excede 70 MB"

    os.makedirs(QA_DIR, exist_ok=True)
    out_frames = []
    for ts in extract_qa_times:
        tag = f"t{ts:.1f}".replace(".", "_")
        out_f = os.path.join(QA_DIR, f"qa_sq_{qa_prefix}_{tag}.png")
        ext = subprocess.run(
            [ffmpeg_exe, "-y", "-ss", f"{ts:.2f}", "-i", out_mp4, "-frames:v", "1", out_f],
            capture_output=True, text=True,
        )
        if ext.returncode != 0 or not os.path.exists(out_f):
            raise RuntimeError(f"No se pudo extraer frame QA square {qa_prefix} {ts}")
        out_frames.append(out_f)
        print(f"  QA frame {out_f} ({os.path.getsize(out_f)} bytes)")
    return out_frames
