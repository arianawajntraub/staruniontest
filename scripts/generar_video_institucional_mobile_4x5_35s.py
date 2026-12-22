#!/usr/bin/env python3
"""
Generador oficial del Video Institucional Mobile 4:5 (1080x1350, 35 segundos) — Star Union.
Usa la misma compuerta dura de fabrica/lint_copys.py (--video), Open Sans, logo blanco
transparente, QR interno https://www.starunion.com.ar/iso9001, fotos reales HD curadas
y audio oficial libre de derechos con firma de voz inicial.
"""
import sys
import tempfile
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import qrcode
import imageio_ffmpeg

ROOT = Path("/Users/arianawajntraub/Documents/antigravity/star-union")
sys.path.insert(0, str(ROOT / "fabrica"))
import lint_copys  # noqa: E402

FONTS_DIR = ROOT / "assets" / "fonts"
FONT_REG = str(FONTS_DIR / "OpenSans-Regular.ttf")
FONT_SEMI = str(FONTS_DIR / "OpenSans-SemiBold.ttf")
FONT_BOLD = str(FONTS_DIR / "OpenSans-Bold.ttf")
FONT_EXB = str(FONTS_DIR / "OpenSans-ExtraBold.ttf")

LOGO_WHITE = ROOT / "assets" / "img" / "logo-footer-blanco.png"
CLEANY_PNG = ROOT / "assets" / "img" / "cleany-transparente.png"
MUSIC_WAV = ROOT / "audio" / "MUSICA PARA USAR SU LIBRE DE DERECHOS EDIT" / "MUSICA PARA USAR LIBRE DE DERECHOS SU 1.wav"
VO_FIRMA_MP3 = ROOT / "audio" / "vo_firma_corta.mp3"

FRAMES_OUT_DIR = ROOT / "redes-sociales" / "piezas" / "video_institucional_mobile_frames"
FINAL_MP4 = ROOT / "redes-sociales" / "piezas" / "VIDEO_INSTITUCIONAL_MOBILE_4x5_35SEG.mp4"
POSTER_JPG = ROOT / "assets" / "img" / "video-institucional-poster-mobile.jpg"

ISO_URL = "https://www.starunion.com.ar/iso9001"

W = 1080
H = 1350
PHOTO_H = 620
BAR_H = 8
PANEL_Y = PHOTO_H + BAR_H
PANEL_H = H - PANEL_Y  # 722

SCENES = [
    {
        "id": 1,
        "photo": ROOT / "assets" / "img" / "perfit-curadas" / "perfit-uniforme-oficial.jpg",
        "focus": (0.50, 0.65),
        "extra_zoom": 1.0,
        "eyebrow": "LIMPIEZA PROFESIONAL B2B · DESDE 2001",
        "title": "Más de 25 años de respaldo operativo para empresas e instituciones.",
        "body": "+500 personas en relación de dependencia directa, con cobertura en todo el país y abonos multi-sede.",
        "extra": None,
    },
    {
        "id": 2,
        "photo": ROOT / "assets" / "img" / "perfit-curadas" / "perfit-base-insumos.jpg",
        "focus": (0.50, 0.96),
        "extra_zoom": 1.0,
        "eyebrow": "INFRAESTRUCTURA PROPIA EN CABA",
        "title": "Base operativa propia de 3.000 m² para dar soporte a cada servicio.",
        "body": "Depósito central de maquinaria e insumos, centro de capacitación propio y flota de logística propia.",
        "extra": None,
    },
    {
        "id": 3,
        "photo": ROOT / "assets" / "img" / "perfit-curadas" / "perfit-taller-propio.jpg",
        "focus": (0.20, 0.22),
        "extra_zoom": 1.0,
        "eyebrow": "SERVICIO TÉCNICO INTERNO",
        "title": "Taller electromecánico propio y parque de maquinaria industrial.",
        "body": "Mantenimiento preventivo y correctivo en el cliente y en nuestra base operativa para sostener cada contrato.",
        "extra": None,
    },
    {
        "id": 4,
        "photo": ROOT / "assets" / "img" / "perfit-curadas" / "perfit-planta-industrial.jpg",
        "focus": (0.42, 0.42),
        "extra_zoom": 1.0,
        "eyebrow": "PLANTAS INDUSTRIALES Y LOGÍSTICA",
        "title": "Limpieza mecanizada para plantas, depósitos y grandes superficies.",
        "body": "Servicio los 365 días del año, las 24 hs, con plan de trabajo armado en el primer mes.",
        "extra": None,
    },
    {
        "id": 5,
        "photo": ROOT / "assets" / "img" / "perfit-curadas" / "perfit-corporativo-oficinas.jpg",
        "focus": (0.50, 0.42),
        "extra_zoom": 1.0,
        "eyebrow": "ESPACIOS CORPORATIVOS E INSTITUCIONALES",
        "title": "Oficinas corporativas, colegios, universidades, consorcios y salud.",
        "body": "Divisiones propias para trabajos en altura, final de obra, espacios verdes y control de plagas.",
        "extra": None,
    },
    {
        "id": 6,
        "photo": ROOT / "assets" / "img" / "perfit-curadas" / "perfit-altura-cuadrilla.jpg",
        "focus": (0.46, 0.28),
        "extra_zoom": 1.0,
        "eyebrow": "CALIDAD AUDITADA · TÜV RHEINLAND",
        "title": "Gestión de la Calidad certificada ISO 9001:2015.",
        "body": "Procesos estandarizados y verificación oficial online siempre actualizada.",
        "extra": "qr",
    },
    {
        "id": 7,
        "photo": ROOT / "assets" / "img" / "base-guamini-transit.jpg",
        "focus": (0.50, 0.50),
        "extra_zoom": 1.0,
        "eyebrow": "COBERTURA EN TODO EL PAÍS",
        "title": "Cotizá tu servicio o enviá tu pliego.",
        "body": "",
        "extra": "cta",
    },
]


def run_lint_gate():
    all_lines = []
    for sc in SCENES:
        all_lines.append(sc["eyebrow"])
        all_lines.append(sc["title"])
        if sc["body"]:
            all_lines.append(sc["body"])
    all_lines.extend([
        "Validá el certificado vigente en",
        "www.starunion.com.ar/iso9001",
        "www.starunion.com.ar",
        "contacto@starunion.com.ar",
        "Cotizador online B2B y carga de pliegos",
        "Visitas técnicas y cobertura en todo el país",
        "Star Union · Sabemos de limpieza",
    ])
    payload = "\n".join(all_lines)
    errs = lint_copys.lint_video_text(payload, "VIDEO_INSTITUCIONAL_MOBILE_4x5")
    if errs:
        print("LINT VIDEO GATE FAILED:")
        for e in errs:
            print(" ", e)
        sys.exit(1)
    for asset in [LOGO_WHITE, CLEANY_PNG, MUSIC_WAV, VO_FIRMA_MP3] + [s["photo"] for s in SCENES]:
        if not asset.is_file():
            raise FileNotFoundError(f"Asset faltante: {asset}")
    print("✓ Gate de Linter (--video) y activos aprobado (0 violaciones).")


def build_gradient(w: int, h: int) -> Image.Image:
    col = Image.new("RGB", (1, h))
    px = col.load()
    c_top = (2, 65, 33)
    c_bot = (3, 88, 45)
    for y in range(h):
        t = y / max(1, h - 1)
        px[0, y] = tuple(int(c_top[i] * (1 - t) + c_bot[i] * t) for i in range(3))
    return col.resize((w, h), Image.Resampling.BILINEAR)


def cover_crop(img: Image.Image, target_w: int, target_h: int, focus=(0.5, 0.5), extra_zoom: float = 1.0) -> Image.Image:
    sw, sh = img.size
    scale = max(target_w / sw, target_h / sh) * extra_zoom
    nw = int(round(sw * scale))
    nh = int(round(sh * scale))
    resized = img.resize((nw, nh), Image.Resampling.LANCZOS)
    max_x = max(0, nw - target_w)
    max_y = max(0, nh - target_h)
    x0 = int(round(max_x * focus[0]))
    y0 = int(round(max_y * focus[1]))
    return resized.crop((x0, y0, x0 + target_w, y0 + target_h))


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_w: int):
    words = text.split()
    lines = []
    curr = []
    for w in words:
        trial = " ".join(curr + [w])
        if draw.textlength(trial, font=font) <= max_w or not curr:
            curr.append(w)
        else:
            lines.append(" ".join(curr))
            curr = [w]
    if curr:
        lines.append(" ".join(curr))
    return lines


def make_qr_image(url: str, size: int = 140) -> Image.Image:
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=8,
        border=2,
    )
    qr.add_data(url)
    qr.make(fit=True)
    im = qr.make_image(fill_color="#024121", back_color="#ffffff").convert("RGB")
    return im.resize((size, size), Image.Resampling.NEAREST)


def draw_progress_dots(draw: ImageDraw.ImageDraw, active_idx: int, total: int = 7, x_right: int = 1016, cy: int = 58):
    r = 6
    gap = 22
    total_w = (total - 1) * gap
    start_x = x_right - total_w
    for i in range(1, total + 1):
        cx = start_x + (i - 1) * gap
        if i == active_idx:
            draw.rounded_rectangle([cx - 10, cy - r, cx + 10, cy + r], radius=r, fill=(255, 204, 41, 255))
        else:
            draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(120, 165, 138, 175))


def render_bottom_panel(scene: dict) -> Image.Image:
    # Full panel height includes the 8px yellow horizontal bar on top for clean vstack
    canvas = Image.new("RGBA", (W, BAR_H + PANEL_H), (255, 204, 41, 255))
    panel = build_gradient(W, PANEL_H).convert("RGBA")
    draw = ImageDraw.Draw(panel)

    # Top white logo (transparent, no white box)
    logo = Image.open(LOGO_WHITE).convert("RGBA")
    logo_w = 220
    logo_h = int(round(logo.height * (logo_w / logo.width)))
    logo_rs = logo.resize((logo_w, logo_h), Image.Resampling.LANCZOS)
    panel.alpha_composite(logo_rs, (64, 28))

    # 7 progress dots on right
    draw_progress_dots(draw, scene["id"], total=len(SCENES), x_right=1016, cy=28 + logo_h // 2)

    margin_x = 64
    max_w = W - margin_x * 2  # 952

    f_eyebrow = ImageFont.truetype(FONT_EXB, 25)
    is_qr = scene["extra"] == "qr"
    f_title = ImageFont.truetype(FONT_EXB, 48 if is_qr else 52)
    title_lh = 58 if is_qr else 64
    f_body = ImageFont.truetype(FONT_SEMI, 30 if is_qr else 34)
    body_lh = 40 if is_qr else 46
    f_foot = ImageFont.truetype(FONT_SEMI, 24)

    # Accent rule + eyebrow
    draw.rectangle([margin_x, 114, margin_x + 64, 120], fill=(255, 204, 41, 255))
    draw.text((margin_x, 134), scene["eyebrow"], font=f_eyebrow, fill=(255, 204, 41, 255))

    y = 178
    for ln in wrap_text(draw, scene["title"], f_title, max_w):
        draw.text((margin_x, y), ln, font=f_title, fill=(255, 255, 255, 255))
        y += title_lh

    if scene["body"]:
        y += 20
        for ln in wrap_text(draw, scene["body"], f_body, max_w):
            draw.text((margin_x, y), ln, font=f_body, fill=(238, 246, 240, 255))
            y += body_lh

    if is_qr:
        card_y = max(y + 28, 434)
        card_h = 176
        draw.rounded_rectangle(
            [margin_x, card_y, margin_x + max_w, card_y + card_h],
            radius=22,
            fill=(255, 255, 255, 255),
        )
        qr_im = make_qr_image(ISO_URL, size=140).convert("RGBA")
        panel.alpha_composite(qr_im, (margin_x + 22, card_y + 18))
        tx = margin_x + 190
        draw.text((tx, card_y + 28), "VERIFICACIÓN OFICIAL VIGENTE", font=ImageFont.truetype(FONT_EXB, 20), fill=(3, 88, 45, 255))
        draw.text((tx, card_y + 66), "Escaneá o ingresá desde tu celular:", font=ImageFont.truetype(FONT_SEMI, 24), fill=(55, 65, 81, 255))
        draw.text((tx, card_y + 108), "www.starunion.com.ar/iso9001", font=ImageFont.truetype(FONT_EXB, 30), fill=(2, 65, 33, 255))

    # Footer
    draw.text((margin_x, 668), "Star Union · Sabemos de limpieza", font=f_foot, fill=(186, 216, 197, 255))

    canvas.paste(panel, (0, BAR_H))
    return canvas.convert("RGB")


def render_scene7_bg(scene: dict) -> Image.Image:
    full_bg = build_gradient(W, H).convert("RGBA")
    draw = ImageDraw.Draw(full_bg)

    card_x, card_y, card_w, card_h = 64, 42, 952, 490
    draw.rounded_rectangle(
        [card_x - 4, card_y - 4, card_x + card_w + 4, card_y + card_h + 4],
        radius=21,
        outline=(255, 204, 41, 255),
        width=3,
    )

    logo = Image.open(LOGO_WHITE).convert("RGBA")
    logo_w = 220
    logo_h = int(round(logo.height * (logo_w / logo.width)))
    logo_rs = logo.resize((logo_w, logo_h), Image.Resampling.LANCZOS)
    full_bg.alpha_composite(logo_rs, (64, 560))
    draw_progress_dots(draw, scene["id"], total=len(SCENES), x_right=1016, cy=560 + logo_h // 2)

    margin_x = 64
    draw.rectangle([margin_x, 636, margin_x + 64, 642], fill=(255, 204, 41, 255))
    draw.text((margin_x, 652), scene["eyebrow"], font=ImageFont.truetype(FONT_EXB, 26), fill=(255, 204, 41, 255))

    y = 696
    f_title = ImageFont.truetype(FONT_EXB, 52)
    for ln in wrap_text(draw, scene["title"], f_title, 952):
        draw.text((margin_x, y), ln, font=f_title, fill=(255, 255, 255, 255))
        y += 62

    box_y = max(y + 34, 856)
    box_w = 668
    box_h = 286
    draw.rounded_rectangle(
        [margin_x, box_y, margin_x + box_w, box_y + box_h],
        radius=24,
        fill=(1, 44, 22, 235),
        outline=(255, 204, 41, 215),
        width=3,
    )
    draw.text((margin_x + 34, box_y + 34), "www.starunion.com.ar", font=ImageFont.truetype(FONT_EXB, 40), fill=(255, 204, 41, 255))
    draw.text((margin_x + 34, box_y + 96), "contacto@starunion.com.ar", font=ImageFont.truetype(FONT_SEMI, 32), fill=(255, 255, 255, 255))
    draw.text((margin_x + 34, box_y + 158), "Cotizador online B2B y carga de pliegos", font=ImageFont.truetype(FONT_SEMI, 25), fill=(232, 244, 236, 255))
    draw.text((margin_x + 34, box_y + 204), "Visitas técnicas y cobertura en todo el país", font=ImageFont.truetype(FONT_REG, 22), fill=(203, 225, 211, 255))

    cleany = Image.open(CLEANY_PNG).convert("RGBA")
    bbox = cleany.getbbox()
    if bbox:
        cleany = cleany.crop(bbox)
    c_h = 300
    c_w = int(round(cleany.width * (c_h / cleany.height)))
    if c_w > 260:
        c_w = 260
        c_h = int(round(cleany.height * (c_w / cleany.width)))
    cleany_rs = cleany.resize((c_w, c_h), Image.Resampling.LANCZOS)
    cx = margin_x + box_w + (W - margin_x - (margin_x + box_w) - c_w) // 2 + 12
    cy = box_y + box_h - c_h
    full_bg.alpha_composite(cleany_rs, (cx, cy))

    draw.text((margin_x, 1280), "Star Union · Sabemos de limpieza", font=ImageFont.truetype(FONT_SEMI, 24), fill=(186, 216, 197, 255))
    return full_bg.convert("RGB")


def render_all():
    run_lint_gate()
    FRAMES_OUT_DIR.mkdir(parents=True, exist_ok=True)
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        clip_paths = []
        clip_dur = 5.343
        fade_dur = 0.40

        for sc in SCENES:
            idx = sc["id"]
            photo_raw = Image.open(sc["photo"]).convert("RGB")
            ez = sc.get("extra_zoom", 1.0)
            frame_out = FRAMES_OUT_DIR / f"escena_{idx:02d}.png"
            clip_out = tmp / f"clip_{idx:02d}.mp4"

            if idx == 7:
                full_bg = render_scene7_bg(sc)
                card_x, card_y, card_w, card_h = 64, 42, 952, 490
                bg7_path = tmp / "bg_07.png"
                full_bg.save(bg7_path, "PNG")

                van_card = cover_crop(photo_raw, card_w, card_h, focus=(0.5, 0.5), extra_zoom=1.0)
                van_big = cover_crop(photo_raw, int(round(card_w * 1.06)), int(round(card_h * 1.06)), focus=(0.5, 0.5), extra_zoom=1.0)
                van_big_path = tmp / "van_big_07.png"
                van_big.save(van_big_path, "PNG")

                mask = Image.new("L", (card_w, card_h), 0)
                ImageDraw.Draw(mask).rounded_rectangle([0, 0, card_w, card_h], radius=18, fill=255)
                comp7 = full_bg.copy()
                comp7.paste(van_card, (card_x, card_y), mask)
                comp7.save(frame_out, "PNG")

                cmd_clip = [
                    ffmpeg_exe, "-y",
                    "-loop", "1", "-t", str(clip_dur), "-i", str(bg7_path),
                    "-loop", "1", "-t", str(clip_dur), "-i", str(van_big_path),
                    "-filter_complex",
                    (
                        f"[1:v]scale=w=iw*(1+0.03*(t/{clip_dur})):h=-2:eval=frame,"
                        f"crop={card_w}:{card_h}:(iw-{card_w})/2:(ih-{card_h})/2[van];"
                        f"[0:v][van]overlay={card_x}:{card_y},fps=30,format=yuv420p[v]"
                    ),
                    "-map", "[v]",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                    "-pix_fmt", "yuv420p",
                    "-an",
                    str(clip_out),
                ]
                subprocess.run(cmd_clip, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
                clip_paths.append(clip_out)
                print(f"✓ Escena mobile {idx}/7 -> {frame_out.name}")
                continue

            bottom_im = render_bottom_panel(sc)
            bottom_path = tmp / f"bottom_{idx:02d}.png"
            bottom_im.save(bottom_path, "PNG")

            zoom_w, zoom_h = int(round(W * 1.08)), int(round(PHOTO_H * 1.08))
            top_big = cover_crop(photo_raw, zoom_w, zoom_h, focus=sc["focus"], extra_zoom=ez)
            top_big_path = tmp / f"top_big_{idx:02d}.png"
            top_big.save(top_big_path, "PNG")

            top_static = cover_crop(photo_raw, W, PHOTO_H, focus=sc["focus"], extra_zoom=ez)
            comp = Image.new("RGB", (W, H))
            comp.paste(top_static, (0, 0))
            comp.paste(bottom_im, (0, PHOTO_H))
            comp.save(frame_out, "PNG")

            if idx == 1:
                POSTER_JPG.parent.mkdir(parents=True, exist_ok=True)
                comp.save(POSTER_JPG, "JPEG", quality=90, optimize=True)
                print(f"✓ Poster mobile guardado -> {POSTER_JPG.name}")

            cmd_clip = [
                ffmpeg_exe, "-y",
                "-loop", "1", "-t", str(clip_dur), "-i", str(top_big_path),
                "-loop", "1", "-t", str(clip_dur), "-i", str(bottom_path),
                "-filter_complex",
                (
                    f"[0:v]scale=w=iw*(1+0.04*(t/{clip_dur})):h=-2:eval=frame,"
                    f"crop={W}:{PHOTO_H}:(iw-{W})/2:(ih-{PHOTO_H})/2[top];"
                    f"[top][1:v]vstack=inputs=2,fps=30,format=yuv420p[v]"
                ),
                "-map", "[v]",
                "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                "-pix_fmt", "yuv420p",
                "-an",
                str(clip_out),
            ]
            subprocess.run(cmd_clip, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
            clip_paths.append(clip_out)
            print(f"✓ Escena mobile {idx}/7 -> {frame_out.name}")

        inputs_v = []
        for cp in clip_paths:
            inputs_v.extend(["-i", str(cp)])

        xf_parts = []
        prev_label = "[0:v]"
        for i in range(1, len(clip_paths)):
            offset = round(i * (clip_dur - fade_dur), 3)
            out_label = f"[v{i}]" if i < len(clip_paths) - 1 else "[vout]"
            xf_parts.append(
                f"{prev_label}[{i}:v]xfade=transition=fade:duration={fade_dur}:offset={offset}{out_label}"
            )
            prev_label = out_label

        music_idx = len(clip_paths)
        vo_idx = len(clip_paths) + 1
        total_dur = round(len(clip_paths) * clip_dur - (len(clip_paths) - 1) * fade_dur, 3)
        vo_delay_ms = 250
        vo_start_s = vo_delay_ms / 1000.0

        audio_filter = (
            f"[{music_idx}:a]atrim=0:{total_dur},asetpts=PTS-STARTPTS,"
            f"afade=t=in:st=0:d=0.4,afade=t=out:st={total_dur - 2.0:.3f}:d=2.0,"
            f"volume='if(between(t,{max(0.0, vo_start_s - 0.20):.3f},{vo_start_s + 2.80:.3f}),0.42,1.0)':eval=frame[m];"
            f"[{vo_idx}:a]adelay={vo_delay_ms}|{vo_delay_ms},volume=1.35,apad=whole_dur={total_dur}[vo];"
            f"[m][vo]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,"
            f"loudnorm=I=-15.5:TP=-1.5:LRA=9,"
            f"alimiter=limit=0.84:level=false,aresample=48000[aout]"
        )

        full_filter = ";".join(xf_parts) + ";" + audio_filter
        FINAL_MP4.parent.mkdir(parents=True, exist_ok=True)
        cmd_final = [
            ffmpeg_exe, "-y",
            *inputs_v,
            "-i", str(MUSIC_WAV),
            "-i", str(VO_FIRMA_MP3),
            "-filter_complex", full_filter,
            "-map", "[vout]", "-map", "[aout]",
            "-c:v", "libx264", "-preset", "medium", "-crf", "22",
            "-pix_fmt", "yuv420p",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-movflags", "+faststart",
            "-t", f"{total_dur:.3f}",
            str(FINAL_MP4),
        ]
        subprocess.run(cmd_final, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        size_mb = FINAL_MP4.stat().st_size / (1024 * 1024)
        print(f"✓ Video mobile 4:5 generado: {FINAL_MP4} ({total_dur:.2f}s, {size_mb:.2f} MB)")


if __name__ == "__main__":
    render_all()
