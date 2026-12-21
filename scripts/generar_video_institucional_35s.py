#!/usr/bin/env python3
"""
Generador oficial del Video Institucional Horizontal 16:9 (35 segundos) — Star Union S.R.L.
Aplica compuerta dura contra fabrica/lint_copys.py (--video), usa tipografía Open Sans,
logo blanco transparente sin caja blanca, QR interno https://www.starunion.com.ar/iso9001
(sin número fijo de certificado TÜV), fotos reales HD curadas y audio oficial libre de derechos.
"""
import os
import sys
import json
import shutil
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

FRAMES_OUT_DIR = ROOT / "redes-sociales" / "piezas" / "video_institucional_frames"
FINAL_MP4 = ROOT / "redes-sociales" / "piezas" / "VIDEO_INSTITUCIONAL_HORIZONTAL_WEB_YOUTUBE_35SEG.mp4"

ISO_URL = "https://www.starunion.com.ar/iso9001"

LEFT_W = 1040
RIGHT_W = 880
H = 1080
W = LEFT_W + RIGHT_W

SCENES = [
    {
        "id": 1,
        "photo": ROOT / "assets" / "img" / "perfit-curadas" / "perfit-uniforme-oficial.jpg",
        "focus": (0.50, 0.38),
        "eyebrow": "LIMPIEZA PROFESIONAL B2B · DESDE 2001",
        "title": "Más de 25 años de respaldo operativo para empresas e instituciones.",
        "body": "+ de 500 personas en relación de dependencia directa, con cobertura en todo el país y abonos multi-sede.",
        "extra": None,
    },
    {
        "id": 2,
        "photo": ROOT / "assets" / "img" / "perfit-curadas" / "perfit-base-insumos.jpg",
        "focus": (0.50, 0.55),
        "extra_zoom": 1.0,
        "eyebrow": "INFRAESTRUCTURA PROPIA EN CABA",
        "title": "Base operativa propia de 3.000 m² para dar soporte a cada servicio.",
        "body": "Depósito central de maquinaria e insumos, centro de capacitación propio y flota de logística propia.",
        "extra": None,
    },
    {
        "id": 3,
        "photo": ROOT / "assets" / "img" / "perfit-curadas" / "perfit-taller-propio.jpg",
        "focus": (0.45, 0.12),
        "extra_zoom": 1.24,
        "eyebrow": "SERVICIO TÉCNICO INTERNO",
        "title": "Taller electromecánico propio y parque de maquinaria industrial.",
        "body": "Mantenimiento preventivo y correctivo en el cliente y en nuestra base operativa para sostener cada contrato.",
        "extra": None,
    },
    {
        "id": 4,
        "photo": ROOT / "assets" / "img" / "perfit-curadas" / "perfit-planta-industrial.jpg",
        "focus": (0.40, 0.45),
        "extra_zoom": 1.0,
        "eyebrow": "PLANTAS INDUSTRIALES Y LOGÍSTICA",
        "title": "Limpieza mecanizada para plantas, depósitos y grandes superficies.",
        "body": "Servicio los 365 días del año, las 24 hs, con plan de trabajo armado en el primer mes.",
        "extra": None,
    },
    {
        "id": 5,
        "photo": ROOT / "assets" / "img" / "perfit-curadas" / "perfit-corporativo-oficinas.jpg",
        "focus": (0.52, 0.45),
        "eyebrow": "ESPACIOS CORPORATIVOS E INSTITUCIONALES",
        "title": "Oficinas corporativas, colegios, universidades, consorcios y salud.",
        "body": "Divisiones propias para trabajos en altura, final de obra, espacios verdes y control de plagas.",
        "extra": None,
    },
    {
        "id": 6,
        "photo": ROOT / "assets" / "img" / "perfit-curadas" / "perfit-altura-cuadrilla.jpg",
        "focus": (0.45, 0.30),
        "eyebrow": "CALIDAD AUDITADA · TÜV RHEINLAND",
        "title": "Sistema de Gestión de la Calidad certificado ISO 9001:2015.",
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
        "WhatsApp: +54 9 11 2275-9369",
        "Tel: (+54 11) 4602-4906 / 5263-0286",
    ])
    payload = "\n".join(all_lines)
    errs = lint_copys.lint_video_text(payload, "VIDEO_INSTITUCIONAL_GUION")
    if errs:
        print("LINT VIDEO GATE FAILED:")
        for e in errs:
            print(" ", e)
        sys.exit(1)
    for asset in [LOGO_WHITE, CLEANY_PNG, MUSIC_WAV, VO_FIRMA_MP3] + [s["photo"] for s in SCENES]:
        if not asset.is_file():
            raise FileNotFoundError(f"Asset faltante: {asset}")
    print("✓ Gate de Linter (--video) y activos aprobado (0 violaciones).")


def build_left_gradient(w: int, h: int) -> Image.Image:
    # Vertical gradient from #024121 (top) to #03582d (bottom) + subtle darker depth
    col = Image.new("RGB", (1, h))
    px = col.load()
    c_top = (2, 65, 33)
    c_bot = (3, 88, 45)
    for y in range(h):
        t = y / (h - 1)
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


def make_qr_image(url: str, size: int = 164) -> Image.Image:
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


def render_left_panel(scene: dict, width: int = LEFT_W, show_divider: bool = True) -> Image.Image:
    panel = build_left_gradient(width, H).convert("RGBA")
    draw = ImageDraw.Draw(panel)

    # Accent vertical edge on border between text panel and photo (8 px, < 1% canvas area)
    if show_divider:
        draw.rectangle([width - 8, 0, width, H], fill=(255, 204, 41, 255))

    # Top transparent white Star Union logo (no white box)
    logo = Image.open(LOGO_WHITE).convert("RGBA")
    logo_target_w = 270
    logo_target_h = int(round(logo.height * (logo_target_w / logo.width)))
    logo_rs = logo.resize((logo_target_w, logo_target_h), Image.Resampling.LANCZOS)
    panel.alpha_composite(logo_rs, (86, 72))

    # Fonts
    f_eyebrow = ImageFont.truetype(FONT_EXB, 22)
    f_title = ImageFont.truetype(FONT_EXB, 52 if scene["id"] != 7 else 58)
    f_body = ImageFont.truetype(FONT_REG, 31)
    f_cta_big = ImageFont.truetype(FONT_EXB, 34)
    f_cta_sub = ImageFont.truetype(FONT_SEMI, 27)
    f_qr_label = ImageFont.truetype(FONT_SEMI, 23)
    f_qr_url = ImageFont.truetype(FONT_EXB, 26)
    f_foot = ImageFont.truetype(FONT_SEMI, 21)

    margin_x = 96
    text_col_right = 948 if scene["extra"] == "cta" else width
    max_w = text_col_right - margin_x - 64

    # Eyebrow pill / accent rule
    y = 260 if scene["extra"] is None else 230
    draw.rectangle([margin_x, y, margin_x + 58, y + 6], fill=(255, 204, 41, 255))
    y += 22
    draw.text((margin_x, y), scene["eyebrow"], font=f_eyebrow, fill=(255, 204, 41, 255))
    y += 46

    # Main Headline
    title_lines = wrap_text(draw, scene["title"], f_title, max_w)
    for ln in title_lines:
        draw.text((margin_x, y), ln, font=f_title, fill=(255, 255, 255, 255))
        y += 66

    # Body paragraph
    if scene["body"]:
        y += 22
        body_lines = wrap_text(draw, scene["body"], f_body, max_w)
        for ln in body_lines:
            draw.text((margin_x, y), ln, font=f_body, fill=(232, 244, 236, 255))
            y += 44

    # Scene 6: internal /iso9001 QR card
    if scene["extra"] == "qr":
        card_y = y + 36
        card_w = max_w
        card_h = 204
        draw.rounded_rectangle(
            [margin_x, card_y, margin_x + card_w, card_y + card_h],
            radius=22,
            fill=(255, 255, 255, 255),
        )
        qr_im = make_qr_image(ISO_URL, size=168).convert("RGBA")
        panel.alpha_composite(qr_im, (margin_x + 20, card_y + 18))
        tx = margin_x + 214
        draw.text((tx, card_y + 42), "VERIFICACIÓN OFICIAL VIGENTE", font=ImageFont.truetype(FONT_EXB, 18), fill=(3, 88, 45, 255))
        draw.text((tx, card_y + 74), "Escaneá o ingresá desde tu navegador:", font=f_qr_label, fill=(55, 65, 81, 255))
        draw.text((tx, card_y + 112), "www.starunion.com.ar/iso9001", font=f_qr_url, fill=(2, 65, 33, 255))

    # Scene 7: Clean contact block + Cleany bottom-right inside left column (van card 100% uncovered on right)
    if scene["extra"] == "cta":
        box_y = y + 26
        box_w = 576
        box_h = 264
        draw.rounded_rectangle(
            [margin_x, box_y, margin_x + box_w, box_y + box_h],
            radius=22,
            fill=(1, 44, 22, 230),
            outline=(255, 204, 41, 200),
            width=2,
        )
        draw.text((margin_x + 30, box_y + 26), "www.starunion.com.ar", font=f_cta_big, fill=(255, 204, 41, 255))
        draw.text((margin_x + 30, box_y + 78), "contacto@starunion.com.ar", font=f_cta_sub, fill=(255, 255, 255, 255))
        draw.text((margin_x + 30, box_y + 124), "WhatsApp: +54 9 11 2275-9369", font=ImageFont.truetype(FONT_SEMI, 25), fill=(232, 244, 236, 255))
        draw.text((margin_x + 30, box_y + 168), "Tel: (+54 11) 4602-4906 / 5263-0286", font=ImageFont.truetype(FONT_SEMI, 23), fill=(232, 244, 236, 255))
        draw.text((margin_x + 30, box_y + 214), "Pliegos, licitaciones y visitas técnicas en todo el país", font=ImageFont.truetype(FONT_REG, 18), fill=(203, 225, 211, 255))

        cleany = Image.open(CLEANY_PNG).convert("RGBA")
        bbox = cleany.getbbox()
        if bbox:
            cleany = cleany.crop(bbox)
        c_h = 290
        c_w = int(round(cleany.width * (c_h / cleany.height)))
        cleany_rs = cleany.resize((c_w, c_h), Image.Resampling.LANCZOS)
        cx = margin_x + box_w + 26
        cy = H - c_h - 72
        panel.alpha_composite(cleany_rs, (cx, cy))

    # Subtle institutional footer line inside left panel
    draw.text(
        (margin_x, H - 76),
        "Star Union S.R.L. · Sabemos de limpieza",
        font=f_foot,
        fill=(186, 216, 197, 255),
    )

    return panel.convert("RGB")


def render_all():
    run_lint_gate()
    FRAMES_OUT_DIR.mkdir(parents=True, exist_ok=True)
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        clip_paths = []

        # Clip duration 5.343s each, 6 crossfades of 0.40s -> total 35.00s
        clip_dur = 5.343
        fade_dur = 0.40

        for sc in SCENES:
            idx = sc["id"]
            photo_raw = Image.open(sc["photo"]).convert("RGB")
            ez = sc.get("extra_zoom", 1.0)
            frame_out = FRAMES_OUT_DIR / f"escena_{idx:02d}.png"
            clip_out = tmp / f"clip_{idx:02d}.mp4"

            if idx == 7:
                # Full-canvas deep green background with full bumper-to-bumper van card cleanly framed on the right (x=960..1856, y=262..800)
                full_bg = render_left_panel(sc, width=W, show_divider=False)
                card_x, card_y, card_w, card_h = 960, 260, 896, 536
                # Add subtle yellow/white border around van card on full_bg
                draw7 = ImageDraw.Draw(full_bg)
                draw7.rounded_rectangle(
                    [card_x - 4, card_y - 4, card_x + card_w + 4, card_y + card_h + 4],
                    radius=20,
                    outline=(255, 204, 41),
                    width=3,
                )
                bg7_path = tmp / "bg_07.png"
                full_bg.save(bg7_path, "PNG")

                van_card = cover_crop(photo_raw, card_w, card_h, focus=(0.5, 0.5), extra_zoom=1.0)
                van_big = cover_crop(photo_raw, int(round(card_w * 1.06)), int(round(card_h * 1.06)), focus=(0.5, 0.5), extra_zoom=1.0)
                van_big_path = tmp / "van_big_07.png"
                van_big.save(van_big_path, "PNG")

                # Rounded mask for static PNG
                mask = Image.new("L", (card_w, card_h), 0)
                ImageDraw.Draw(mask).rounded_rectangle([0, 0, card_w, card_h], radius=16, fill=255)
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
                    "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                    "-pix_fmt", "yuv420p",
                    "-an",
                    str(clip_out),
                ]
                subprocess.run(cmd_clip, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
                clip_paths.append(clip_out)
                print(f"✓ Escena {idx}/7 renderizada -> {frame_out.name}")
                continue

            left_im = render_left_panel(sc)
            left_path = tmp / f"left_{idx:02d}.png"
            left_im.save(left_path, "PNG")

            zoom_w, zoom_h = int(round(RIGHT_W * 1.08)), int(round(H * 1.08))
            right_big = cover_crop(photo_raw, zoom_w, zoom_h, focus=sc["focus"], extra_zoom=ez)
            right_big_path = tmp / f"right_big_{idx:02d}.png"
            right_big.save(right_big_path, "PNG")

            right_static = cover_crop(photo_raw, RIGHT_W, H, focus=sc["focus"], extra_zoom=ez)
            comp = Image.new("RGB", (W, H))
            comp.paste(left_im, (0, 0))
            comp.paste(right_static, (LEFT_W, 0))
            comp.save(frame_out, "PNG")

            cmd_clip = [
                ffmpeg_exe, "-y",
                "-loop", "1", "-t", str(clip_dur), "-i", str(left_path),
                "-loop", "1", "-t", str(clip_dur), "-i", str(right_big_path),
                "-filter_complex",
                (
                    f"[1:v]scale=w=iw*(1+0.04*(t/{clip_dur})):h=-2:eval=frame,"
                    f"crop={RIGHT_W}:{H}:(iw-{RIGHT_W})/2:(ih-{H})/2[r];"
                    f"[0:v][r]hstack=inputs=2,fps=30,format=yuv420p[v]"
                ),
                "-map", "[v]",
                "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                "-pix_fmt", "yuv420p",
                "-an",
                str(clip_out),
            ]
            subprocess.run(cmd_clip, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
            clip_paths.append(clip_out)
            print(f"✓ Escena {idx}/7 renderizada -> {frame_out.name}")

        # Concatenate 7 clips with smooth fade xfade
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

        # Add official royalty-free music + opening voice signature (0.25s)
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
            "-c:v", "libx264", "-preset", "medium", "-crf", "20",
            "-pix_fmt", "yuv420p",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-movflags", "+faststart",
            "-t", f"{total_dur:.3f}",
            str(FINAL_MP4),
        ]
        subprocess.run(cmd_final, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        print(f"✓ Video final generado: {FINAL_MP4} ({total_dur:.2f}s)")

        # Verify output video + audio loudness via ffmpeg ebur128
        probe = subprocess.run(
            [ffmpeg_exe, "-i", str(FINAL_MP4), "-filter_complex", "ebur128=peak=true", "-f", "null", "-"],
            text=True,
            capture_output=True,
        )
        print("=== FFMPEG VERIFY ===")
        for line in probe.stderr.splitlines():
            if any(k in line for k in ["Duration:", "Video:", "Audio:", "I:", "Threshold:", "Peak:", "LRA:"]):
                print(line)


if __name__ == "__main__":
    render_all()
