#!/usr/bin/env python3
"""
Genera la pieza rediseñada s3 de Limpieza de fachadas y trabajos en altura
reprogramada para el lunes 04/01/2027 (pieza Aprobalo Cloud: 666bdd66-1f1e-4569-81ee-921fe5f7a023).

Estándar s3 (28/12/2026):
  - Logo 100% transparente directo (cero caja o parche sólido).
  - Amarillo #FFCC29 solo en sutilezas (rayita 52x4 px / barra fina y URL escrita).
  - Franja blurreada editorial en portada foto HD.
  - MP4 1080x1920 @ 30 fps, libx264, crf 18, yuv420p bt709 tv, +faststart,
    cuadro 0:00 cerrado y audio oficial 13/12 (voz al cierre).
  - Safe zones exactas de safe_zones.json:
    REEL_9_16 (x0=90, x1=924, y1=1500) y CARRUSEL_4_5 (x0=80, x1=1000, y1=1240).
"""
import os
import sys
from PIL import Image, ImageDraw, ImageOps

ROOT = "/Users/arianawajntraub/Documents/antigravity/star-union"
OUT_DIR = os.path.join(ROOT, "redes-sociales/semana-02-20270104/01_lun04_altura")

sys.path.insert(0, os.path.join(ROOT, "scripts"))
from reel_engine_su import (  # noqa: E402
    assert_hd_photo,
    draw_top_right_mosca,
    encode_reel_scenes_to_mp4,
    encode_square_scenes_to_mp4,
    make_editorial_scene_spec,
    make_photo_scene_spec,
    make_square_editorial_scene_spec,
    make_square_photo_scene_spec,
    prepare_oversized_photo,
    render_frosted_card_over_photo,
    transform_photo_ken_burns,
)
from generar_semana2_20270104 import (  # noqa: E402
    comp_square_cierre_iso,
    comp_square_editorial_cards,
)
from generar_semana1_20261228 import (  # noqa: E402
    DIVIDER,
    FONT_BOLD,
    FONT_EX,
    FONT_REG,
    GOLD,
    GRAY,
    GREEN,
    GREEN_DARK,
    LOGO_WHITE_PATH,
    TEXT_DARK,
    WHITE,
    assert_clean_slide_text,
    comp_cierre_iso,
    comp_editorial_cards,
    comp_gmb_photo,
    draw_chrome,
    draw_footer_web,
    draw_left_text,
    fnt,
    paste_fit,
    save_jpg,
)

PHOTO_ALTURA_PORTADA = os.path.join(ROOT, "assets/img/perfit-curadas/perfit-altura-cuadrilla.jpg")  # 1035x1400
PHOTO_ALTURA_T2 = os.path.join(ROOT, "assets/img/altura-curtain-wall-1.jpg")                       # 1426x951
AUDIO_CIERRE = os.path.join(ROOT, "audio/starunion_audio_oficial_12s_voz_cierre.wav")


def comp_portada_altura(w, h, safe_t, safe_b):
    eyebrow = "LIMPIEZA EN ALTURA · SERVICIO B2B"
    headline = "Fachadas y vidrios\ncon cuadrilla propia"
    subline = "Gestión certificada ISO 9001:2015 · TÜV Rheinland"
    assert_clean_slide_text([eyebrow, headline, subline], "altura_portada")
    is_tall = h > 1500
    ov_ph = prepare_oversized_photo(
        PHOTO_ALTURA_PORTADA, w, h, centering=(0.50, 0.42), margin_scale=1.04, min_side=1000
    )
    ph = transform_photo_ken_burns(ov_ph, w, h, scale=1.0)
    if is_tall:
        canvas = render_frosted_card_over_photo(
            ph, eyebrow, headline, subline,
            anim_local_f=None, x0=90, x1=924, y1=1500,
            use_top_scrim=False, is_tall=True,
        )
        draw_top_right_mosca(canvas, "logo_green", with_shadow=False, alpha=1.0, scale=1.0)
    else:
        canvas = render_frosted_card_over_photo(
            ph, eyebrow, headline, subline,
            anim_local_f=None, x0=80, x1=w - 80, y1=1240,
            use_top_scrim=True, bot_scrim_start=860, is_tall=False,
        )
        paste_fit(canvas, LOGO_WHITE_PATH, 260, 86, 80 + 130, 133)
        d = ImageDraw.Draw(canvas)
        d.rectangle([0, 0, w, 22], fill=GREEN)
        d.rectangle([0, h - 14, w, h], fill=GREEN)
    return canvas


def comp_dato_foto_altura(w, h, safe_t, safe_b):
    eyebrow = "UN SOLO PROVEEDOR INTEGRAL"
    kpi = "+500"
    subhead = "Personas en nómina directa en todo el país"
    lead = "Integramos la limpieza interior diaria y los trabajos en altura de torres, plantas y centros comerciales."
    assert_clean_slide_text([eyebrow, kpi, subhead, lead], "altura_dato_foto")
    assert_hd_photo(PHOTO_ALTURA_T2, min_side=950)

    is_tall = h > 1500
    canvas = Image.new("RGBA", (w, h), WHITE)
    d = draw_chrome(canvas, left_bar=True)
    x0 = 92 if is_tall else 84
    x1 = 940 if is_tall else 996
    cw = x1 - x0

    cur_y = safe_t + (32 if is_tall else 28)
    d.text((x0, cur_y), eyebrow, font=fnt(FONT_EX, 22), fill=GRAY)
    cur_y = draw_left_text(d, x0, cur_y + 42, kpi, fnt(FONT_EX, 90 if is_tall else 84), GREEN_DARK, max_w=cw, line_gap=4)
    cur_y = draw_left_text(d, x0, cur_y + 8, subhead, fnt(FONT_BOLD, 34 if is_tall else 32), GREEN, max_w=cw, line_gap=8)
    d.rounded_rectangle([x0, cur_y + 16, x0 + 128, cur_y + 22], radius=3, fill=GOLD)
    cur_y = draw_left_text(d, x0, cur_y + 46, lead, fnt(FONT_REG, 28 if is_tall else 27), TEXT_DARK, max_w=cw, line_gap=11)

    foot_line_y = safe_b - (88 if is_tall else 84)
    ph_y0 = cur_y + 30
    ph_y1 = foot_line_y - 30
    bw, bh = int(x1 - x0), int(ph_y1 - ph_y0)
    ph = Image.open(PHOTO_ALTURA_T2).convert("RGB")
    ph = ImageOps.fit(ph, (bw, bh), method=Image.Resampling.LANCZOS, centering=(0.48, 0.35)).convert("RGBA")
    mask = Image.new("L", (bw, bh), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, bw, bh], radius=20, fill=255)
    canvas.paste(ph, (int(x0), int(ph_y0)), mask)
    d.rounded_rectangle([x0, ph_y0, x1, ph_y1], radius=20, outline=DIVIDER, width=2)

    draw_footer_web(canvas, x0, x1, foot_line_y)
    return canvas


def build_altura_gmb_video():
    alt_gmb_video = [
        make_square_photo_scene_spec(
            PHOTO_ALTURA_PORTADA, (0.50, 0.40),
            "LIMPIEZA EN ALTURA · SERVICIO B2B",
            "Fachadas y vidrios\ncon cuadrilla propia",
            "Gestión certificada ISO 9001:2015 · TÜV Rheinland",
            mosca_kind="logo_green", kb_dir=1,
        ),
        make_square_editorial_scene_spec(
            comp_square_editorial_cards(
                "TRABAJOS EN ALTURA",
                "Coordinación planificada\nen cada edificio",
                "Limpieza de fachadas vidriadas sin frenar la actividad diaria.",
                [
                    ("Cuadrilla propia habilitada", "Personal en nómina directa con equipamiento profesional."),
                    ("Planificación por franjas", "Horarios de menor circulación y supervisión constante en sitio."),
                ],
            )
        ),
        make_square_photo_scene_spec(
            PHOTO_ALTURA_T2, (0.48, 0.35),
            "UN SOLO PROVEEDOR INTEGRAL",
            "+500 personas\nen nómina directa",
            "Limpieza interior diaria y altura en todo el país",
            mosca_kind="auto", kb_dir=-1, min_side=950,
        ),
        make_square_editorial_scene_spec(
            comp_square_cierre_iso(
                "RESPALDO AUDITABLE",
                "Gestión de la Calidad\ncertificada ISO 9001:2015",
                "Sistema auditado por TÜV Rheinland para edificios, plantas y grandes superficies.",
                "Cotizá tu servicio hoy",
            )
        ),
    ]
    gmb_mp4_p = os.path.join(OUT_DIR, "gmb_1x1.mp4")
    encode_square_scenes_to_mp4(alt_gmb_video, AUDIO_CIERRE, gmb_mp4_p, "p4_alt", extract_qa_times=(0.0, 3.2, 6.5, 9.5))
    print(f"  1:1  gmb_1x1.mp4    {os.path.getsize(gmb_mp4_p):>8d} bytes")


def main():
    gmb_only = "--gmb-only" in sys.argv
    assert_hd_photo(PHOTO_ALTURA_PORTADA, min_side=1000)
    assert_hd_photo(PHOTO_ALTURA_T2, min_side=950)
    os.makedirs(OUT_DIR, exist_ok=True)

    if gmb_only:
        print(">>> Building 01_lun04_altura GMB video 1:1 ONLY")
        build_altura_gmb_video()
        print("\nALTURA 2027-01-04 GMB VIDEO GENERATED OK.")
        return

    renderers = [
        comp_portada_altura,
        lambda w, h, st, sb: comp_editorial_cards(
            w, h, st, sb,
            "TRABAJOS EN ALTURA · OPERACIÓN SEGURA",
            "Coordinación planificada\nen cada edificio",
            "Ejecutamos limpieza de fachadas vidriadas y frentes corporativos sin interrumpir la actividad diaria.",
            [
                ("Cuadrilla propia habilitada", "Personal en nómina directa capacitado para trabajos en altura con equipamiento profesional."),
                ("Planificación por franjas", "Organizamos horarios de menor circulación con supervisión constante en sitio."),
            ],
            hero_kpi=False, show_header=True,
        ),
        comp_dato_foto_altura,
        lambda w, h, st, sb: comp_cierre_iso(
            w, h, st, sb,
            "RESPALDO AUDITABLE",
            "Gestión de la Calidad\ncertificada ISO 9001:2015",
            "Sistema auditado por TÜV Rheinland para edificios corporativos, plantas y grandes superficies.",
            "Cotizá tu servicio hoy",
        ),
    ]

    print(">>> Building 01_lun04_altura (audio: starunion_audio_oficial_12s_voz_cierre.wav)")
    story_imgs = []
    for i, fn in enumerate(renderers):
        im = fn(1080, 1920, 225, 1500)
        story_imgs.append(im)
        p = os.path.join(OUT_DIR, f"story_{i}.jpg")
        save_jpg(im, p)
        print(f"  9:16 story_{i}.jpg  {os.path.getsize(p):>8d} bytes")

    for i, fn in enumerate(renderers):
        im = fn(1080, 1350, 90, 1240)
        p = os.path.join(OUT_DIR, f"feed_{i}.jpg")
        save_jpg(im, p)
        print(f"  4:5  feed_{i}.jpg   {os.path.getsize(p):>8d} bytes")

    gmb = comp_gmb_photo(
        "TRABAJOS EN ALTURA",
        "Fachadas y vidrios\ncon cuadrilla propia",
        "Cuadrilla propia en nómina directa, planificación por franjas y cobertura en todo el país.",
        "Cotizá tu servicio hoy",
        PHOTO_ALTURA_PORTADA, (0.45, 0.35),
    )
    gmb_p = os.path.join(OUT_DIR, "gmb_1x1.jpg")
    save_jpg(gmb, gmb_p)
    print(f"  1:1  gmb_1x1.jpg    {os.path.getsize(gmb_p):>8d} bytes")

    s1_spec = make_photo_scene_spec(
        PHOTO_ALTURA_PORTADA, (0.50, 0.42),
        "LIMPIEZA EN ALTURA · SERVICIO B2B",
        "Fachadas y vidrios\ncon cuadrilla propia",
        "Gestión certificada ISO 9001:2015 · TÜV Rheinland",
        mosca_kind="auto", kb_dir=1, min_side=1000,
        card_x0=90, card_x1=924, card_y1=1500,
    )
    scenes = [s1_spec] + [make_editorial_scene_spec(im, None, mosca_mode=("none", False)) for im in story_imgs[1:]]
    mp4_p = os.path.join(OUT_DIR, "reel_12s.mp4")
    encode_reel_scenes_to_mp4(scenes, AUDIO_CIERRE, mp4_p, "p4_alt", extract_qa_times=(0.0, 3.2, 6.5, 9.5))
    print(f"  MP4  reel_12s.mp4   {os.path.getsize(mp4_p):>8d} bytes")
    build_altura_gmb_video()
    print("\nALTURA 2027-01-04 GENERATED OK.")


if __name__ == "__main__":
    main()
