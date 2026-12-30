#!/usr/bin/env python3
"""
Genera las 2 piezas nuevas de Semana 2 (enero 2027) en estándar s3 — SOLO PREVIA
(NO subir a Aprobalo Cloud hasta recibir el OK de Ariana):
  - Mié 2027-01-06: Centro de capacitación propio (audio voz al inicio)
  - Vie 2027-01-08: Colegios, universidades y clubes deportivos (audio voz al cierre)

*(Lun 2027-01-04 · Altura ya está creada y en revisión en Aprobalo: 666bdd66-1f1e-4569-81ee-921fe5f7a023)*
"""
import os
import sys
from PIL import Image, ImageDraw

ROOT = "/Users/arianawajntraub/Documents/antigravity/star-union"
OUT_BASE = os.path.join(ROOT, "redes-sociales/semana-02-20270104")

sys.path.insert(0, os.path.join(ROOT, "scripts"))
from reel_engine_su import (  # noqa: E402
    assert_hd_photo,
    compute_roi_luminance,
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
from generar_semana1_20261228 import (  # noqa: E402
    DIVIDER,
    FONT_BOLD,
    FONT_EX,
    FONT_REG,
    GOLD,
    GRAY,
    GREEN,
    GREEN_DARK,
    ISO_QR_PATH,
    LOGO_PATH,
    LOGO_WHITE_PATH,
    PANEL_SOFT,
    TEXT_DARK,
    WHITE,
    assert_clean_slide_text,
    comp_cierre_iso,
    comp_dato_foto,
    comp_editorial_cards,
    comp_gmb_photo,
    draw_centered_text,
    draw_editorial_card,
    draw_header_row,
    draw_left_text,
    fnt,
    measure_h,
    paste_fit,
    save_jpg,
)


def comp_square_editorial_cards(eyebrow, headline, subline, cards):
    """Lámina editorial cuadrada 1080x1080 para video GMB (estándar s3 legible)."""
    texts = [eyebrow, headline] + ([subline] if subline else []) + [t for c in cards for t in c]
    assert_clean_slide_text(texts, "sq_editorial_cards")
    w = h = 1080
    canvas = Image.new("RGBA", (w, h), WHITE)
    d = ImageDraw.Draw(canvas)
    d.rectangle([0, 0, w, 18], fill=GREEN)
    d.rectangle([0, h - 12, w, h], fill=GREEN)
    d.rectangle([0, 0, 14, h], fill=GREEN)

    x0, x1 = 80, w - 80
    cx, cw = (x0 + x1) / 2, x1 - x0

    paste_fit(canvas, LOGO_PATH, 215, 70, x0 + 107, 76)
    d.line([x0, 124, x1, 124], fill=DIVIDER, width=2)

    cur_y = 158
    d.text((x0, cur_y), eyebrow, font=fnt(FONT_EX, 28), fill=GREEN)
    cur_y = draw_left_text(d, x0, cur_y + 44, headline, fnt(FONT_EX, 60), GREEN_DARK, max_w=cw, line_gap=10)
    d.rounded_rectangle([x0, cur_y + 20, x0 + 124, cur_y + 26], radius=3, fill=GOLD)
    if subline:
        cur_y = draw_left_text(d, x0, cur_y + 46, subline, fnt(FONT_REG, 30), TEXT_DARK, max_w=cw, line_gap=10)
        cur_y += 34
    else:
        cur_y += 52

    foot_y = 974
    gap = 24
    n_cards = max(1, len(cards))
    avail = foot_y - 32 - cur_y
    card_h = min(220, max(180, int((avail - (n_cards - 1) * gap) / n_cards)))
    total_cards_h = n_cards * card_h + (n_cards - 1) * gap
    if avail - total_cards_h > 28:
        cur_y += int((avail - total_cards_h) * 0.35)

    for title, desc in cards:
        draw_editorial_card(
            d, x0, cur_y, x1, cur_y + card_h,
            title, desc,
            fnt(FONT_EX, 38),
            fnt(FONT_REG, 30),
        )
        cur_y += card_h + gap

    d.line([x0, foot_y, x1, foot_y], fill=DIVIDER, width=2)
    draw_centered_text(d, cx, foot_y + 20, "Somos Star Union. Sabemos de limpieza.", fnt(FONT_EX, 26), GREEN_DARK)
    return canvas


def comp_square_cierre_iso(eyebrow, headline, subline, cta_text):
    """Lámina de cierre ISO + CTA comercial concreto 1080x1080 para video GMB (estándar s3 legible)."""
    assert_clean_slide_text([eyebrow, headline, subline, cta_text], "sq_cierre_iso")
    w = h = 1080
    canvas = Image.new("RGBA", (w, h), WHITE)
    d = ImageDraw.Draw(canvas)
    d.rectangle([0, 0, w, 18], fill=GREEN)
    d.rectangle([0, h - 12, w, h], fill=GREEN)

    x0, x1 = 80, w - 80
    cx, cw = (x0 + x1) / 2, x1 - x0

    cur_y = 70
    d.text((x0, cur_y), eyebrow, font=fnt(FONT_EX, 28), fill=GRAY)
    cur_y = draw_left_text(d, x0, cur_y + 44, headline, fnt(FONT_EX, 58), GREEN_DARK, max_w=cw, line_gap=10)
    d.rounded_rectangle([x0, cur_y + 20, x0 + 124, cur_y + 26], radius=3, fill=GOLD)
    cur_y = draw_left_text(d, x0, cur_y + 46, subline, fnt(FONT_REG, 32), TEXT_DARK, max_w=cw, line_gap=10)

    qb_h = 200
    qb_y0 = cur_y + 34
    qb_y1 = qb_y0 + qb_h
    d.rounded_rectangle([x0, qb_y0, x1, qb_y1], radius=22, fill=PANEL_SOFT, outline=DIVIDER, width=2)
    paste_fit(canvas, ISO_QR_PATH, 480, 160, cx, (qb_y0 + qb_y1) / 2)

    cta_h = 170
    cta_y0 = qb_y1 + 30
    cta_y1 = cta_y0 + cta_h
    d.rounded_rectangle([x0, cta_y0, x1, cta_y1], radius=24, fill=GREEN_DARK)
    f_cta = fnt(FONT_EX, 38)
    f_web = fnt(FONT_BOLD, 28)
    hc = measure_h(d, cta_text, f_cta, cw - 56, 6) + 14 + measure_h(d, "www.starunion.com.ar", f_web, cw - 56, 4)
    cy = cta_y0 + (cta_h - hc) / 2
    cy = draw_centered_text(d, cx, cy, cta_text, f_cta, WHITE, max_w=cw - 56, line_gap=6)
    draw_centered_text(d, cx, cy + 12, "www.starunion.com.ar", f_web, GOLD, max_w=cw - 56, line_gap=4)

    foot_y = 958
    tag_y = cta_y1 + int(((foot_y - cta_y1) - 28) / 2)
    draw_centered_text(d, cx, max(cta_y1 + 20, tag_y), "Somos Star Union. Sabemos de limpieza.", fnt(FONT_EX, 25), GREEN_DARK)
    d.line([x0, foot_y, x1, foot_y], fill=DIVIDER, width=2)
    paste_fit(canvas, LOGO_PATH, 185, 58, x0 + 92, foot_y + 38)
    f_lbl = fnt(FONT_BOLD, 23)
    lbl = "www.starunion.com.ar"
    bb = d.textbbox((0, 0), lbl, font=f_lbl)
    d.text((x1 - (bb[2] - bb[0]), foot_y + 26 - bb[1]), lbl, font=f_lbl, fill=GRAY)
    return canvas

DRIVE_N1 = (
    "/Users/arianawajntraub/Library/CloudStorage/GoogleDrive-ariana@starunionservicios.com.ar"
    "/Mi unidad/su para AG/BANCO_IMAGENES_SU/01_N1_PUBLICA_PROTAGONISTA/Capacitaciones_Maquinaria_y_Taller"
)
PHOTO_D02 = os.path.join(DRIVE_N1, "N1_TALLER-MAQ_revision-interna-lavadora-uniforme_2026_IMG6429.jpg")  # 3024x4032
PHOTO_D01 = os.path.join(DRIVE_N1, "N1_TALLER-MAQ_salon-maquinas-uniforme_2026_IMG6420.jpg")            # 3024x4032
PHOTO_AULA = os.path.join(ROOT, "assets/img/perfit-curadas/perfit-educacion-aula.jpg")                   # 1036x1400
PHOTO_CLUB = os.path.join(ROOT, "assets/img/perfit-curadas/perfit-clubes-parquet.jpg")                   # 1035x1400

AUDIO_INICIO = os.path.join(ROOT, "audio/starunion_audio_oficial_12s_voz_inicio.wav")
AUDIO_CIERRE = os.path.join(ROOT, "audio/starunion_audio_oficial_12s_voz_cierre.wav")


def comp_portada_foto_auto(w, h, photo_path, centering, eyebrow, headline, subline, force_logo_45=None, force_mosca_916=None):
    assert_clean_slide_text([eyebrow, headline, subline], "portada_foto_s2")
    is_tall = h > 1500
    ov_ph = prepare_oversized_photo(photo_path, w, h, centering=centering, margin_scale=1.04, min_side=1000)
    ph = transform_photo_ken_burns(ov_ph, w, h, scale=1.0)
    ph_rgb = ph.convert("RGB")
    if is_tall:
        lum_m, lum_s = compute_roi_luminance(ph_rgb, (760, 260, 1020, 360))
        if force_mosca_916:
            bug = force_mosca_916
        else:
            bug = "logo_green" if (lum_m >= 0.72 and lum_s <= 0.22) else "logo_white"
        use_top = bug == "logo_white"
        print(f"  [9:16 logo] {os.path.basename(photo_path)}: lum=({lum_m:.3f}, {lum_s:.3f}) -> {bug} (top_scrim={use_top})")
        canvas = render_frosted_card_over_photo(
            ph, eyebrow, headline, subline,
            anim_local_f=None, x0=90, x1=924, y1=1500,
            use_top_scrim=use_top, is_tall=True,
        )
        draw_top_right_mosca(canvas, bug, with_shadow=use_top, alpha=1.0, scale=1.0)
    else:
        lum_m, lum_s = compute_roi_luminance(ph_rgb, (80, 90, 340, 176))
        if force_logo_45:
            logo_choice = force_logo_45
        else:
            logo_choice = "green" if lum_m >= 0.70 else "white"
        use_top = logo_choice == "white"
        print(f"  [4:5  logo] {os.path.basename(photo_path)}: lum=({lum_m:.3f}, {lum_s:.3f}) -> {logo_choice} (top_scrim={use_top})")
        canvas = render_frosted_card_over_photo(
            ph, eyebrow, headline, subline,
            anim_local_f=None, x0=80, x1=w - 80, y1=1240,
            use_top_scrim=use_top, bot_scrim_start=860, is_tall=False,
        )
        logo_p = LOGO_PATH if logo_choice == "green" else LOGO_WHITE_PATH
        paste_fit(canvas, logo_p, 260, 86, 80 + 130, 133)
        d = ImageDraw.Draw(canvas)
        d.rectangle([0, 0, w, 22], fill=GREEN)
        d.rectangle([0, h - 14, w, h], fill=GREEN)
    return canvas


def build_piece(folder_name, qa_prefix, audio_wav, renderers, gmb_fn, s1_photo_spec, gmb_video_scenes=None, gmb_only=False):
    out_dir = os.path.join(OUT_BASE, folder_name)
    os.makedirs(out_dir, exist_ok=True)
    print(f"\n>>> Building {folder_name} (audio: {os.path.basename(audio_wav)}, gmb_only={gmb_only})")

    if not gmb_only:
        story_imgs = []
        for i, fn in enumerate(renderers):
            im = fn(1080, 1920, 225, 1500)
            story_imgs.append(im)
            p = os.path.join(out_dir, f"story_{i}.jpg")
            save_jpg(im, p)
            print(f"  9:16 story_{i}.jpg  {os.path.getsize(p):>8d} bytes")

        for i, fn in enumerate(renderers):
            im = fn(1080, 1350, 90, 1240)
            p = os.path.join(out_dir, f"feed_{i}.jpg")
            save_jpg(im, p)
            print(f"  4:5  feed_{i}.jpg   {os.path.getsize(p):>8d} bytes")

        scenes = [s1_photo_spec] + [make_editorial_scene_spec(im, None, mosca_mode=("none", False)) for im in story_imgs[1:]]
        mp4_p = os.path.join(out_dir, "reel_12s.mp4")
        encode_reel_scenes_to_mp4(scenes, audio_wav, mp4_p, qa_prefix, extract_qa_times=(0.0, 3.2, 6.5, 9.5))
        print(f"  MP4  reel_12s.mp4   {os.path.getsize(mp4_p):>8d} bytes")

    if gmb_fn is not None:
        gmb = gmb_fn()
        gmb_p = os.path.join(out_dir, "gmb_1x1.jpg")
        save_jpg(gmb, gmb_p)
        print(f"  1:1  gmb_1x1.jpg    {os.path.getsize(gmb_p):>8d} bytes")

    if gmb_video_scenes is not None:
        gmb_mp4_p = os.path.join(out_dir, "gmb_1x1.mp4")
        encode_square_scenes_to_mp4(gmb_video_scenes, audio_wav, gmb_mp4_p, qa_prefix, extract_qa_times=(0.0, 3.2, 6.5, 9.5))
        print(f"  1:1  gmb_1x1.mp4    {os.path.getsize(gmb_mp4_p):>8d} bytes")


def main():
    gmb_only = "--gmb-only" in sys.argv
    assert_hd_photo(PHOTO_D02, min_side=1000)
    assert_hd_photo(PHOTO_D01, min_side=1000)
    assert_hd_photo(PHOTO_AULA, min_side=1000)
    assert_hd_photo(PHOTO_CLUB, min_side=1000)

    # Mié 2027-01-06 · Centro de capacitación propio (voz al inicio · GMB PLACA 1:1)
    cap_renderers = [
        lambda w, h, st, sb: comp_portada_foto_auto(
            w, h, PHOTO_D02, (0.50, 0.42),
            "CENTRO DE CAPACITACIÓN PROPIO",
            "Equipos formados antes\nde ingresar al servicio",
            "Práctica sobre 6 superficies · ISO 9001:2015",
            force_logo_45="green",
            force_mosca_916="logo_green",
        ),
        lambda w, h, st, sb: comp_editorial_cards(
            w, h, st, sb,
            "FORMACIÓN EN BASE PROPIA",
            "El método se entrena\nantes del primer turno",
            "",
            [
                ("6 superficies reales", "Práctica técnica en pisos, vidrios y alto tránsito."),
                ("Manejo seguro de equipos", "Uso correcto de maquinaria para cuidar cada superficie."),
            ],
            hero_kpi=False, show_header=False,
        ),
        lambda w, h, st, sb: comp_dato_foto(
            w, h, st, sb,
            "BASE OPERATIVA · CABA",
            "3.000 m²",
            "Capacitación, depósito y taller propio",
            "",
            PHOTO_D01, (0.50, 0.58),
        ),
        lambda w, h, st, sb: comp_cierre_iso(
            w, h, st, sb,
            "CALIDAD CERTIFICADA",
            "Gestión auditada\nISO 9001:2015",
            "TÜV Rheinland · Cobertura en todo el país.",
            "Cotizá tu abono hoy",
        ),
    ]
    cap_gmb = lambda: comp_gmb_photo(
        "CAPACITACIÓN PROPIA",
        "Equipos formados\nantes del primer turno",
        "Práctica sobre 6 superficies reales y +500 personas en equipo propio.",
        "Cotizá tu abono hoy",
        PHOTO_D01, (0.50, 0.58),
    )
    cap_s1 = make_photo_scene_spec(
        PHOTO_D02, (0.50, 0.42),
        "CENTRO DE CAPACITACIÓN PROPIO",
        "Equipos formados antes\nde ingresar al servicio",
        "Práctica sobre 6 superficies · ISO 9001:2015",
        mosca_kind="logo_green", kb_dir=1, min_side=1000,
        card_x0=90, card_x1=924, card_y1=1500,
    )

    # Vie 2027-01-08 · Colegios, universidades y clubes deportivos (voz al cierre · GMB VIDEO 1:1)
    edu_renderers = [
        lambda w, h, st, sb: comp_portada_foto_auto(
            w, h, PHOTO_AULA, (0.50, 0.35),
            "COLEGIOS, UNIVERSIDADES Y CLUBES",
            "Nos adaptamos al\ncalendario escolar",
            "Pausamos o reducimos el abono en vacaciones\nISO 9001:2015 · TÜV Rheinland",
            force_logo_45="green",
            force_mosca_916="logo_green",
        ),
        lambda w, h, st, sb: comp_editorial_cards(
            w, h, st, sb,
            "EDUCACIÓN · CICLO 2027",
            "El contrato sigue el ritmo\nde tu institución",
            "",
            [
                ("Recesos escolares", "Pausamos o reducimos el abono en verano e invierno."),
                ("Control de presentismo", "Fichaje GPS con validación facial y reemplazo propio."),
            ],
            hero_kpi=False, show_header=False,
        ),
        lambda w, h, st, sb: comp_dato_foto(
            w, h, st, sb,
            "CLUBES Y CAMPUS",
            "365 días",
            "Pisos deportivos, vestuarios y piletas",
            "",
            PHOTO_CLUB, (0.50, 0.38),
        ),
        lambda w, h, st, sb: comp_cierre_iso(
            w, h, st, sb,
            "CALIDAD CERTIFICADA",
            "Gestión auditada\nISO 9001:2015",
            "TÜV Rheinland · Colegios, universidades y clubes.",
            "Cotizá tu abono hoy",
        ),
    ]
    edu_gmb = lambda: comp_gmb_photo(
        "EDUCACIÓN Y CLUBES",
        "Nos adaptamos al\ncalendario escolar",
        "Pausamos o reducimos el abono en verano e invierno. Aulas, vestuarios y piletas.",
        "Cotizá tu abono hoy",
        PHOTO_CLUB, (0.50, 0.38),
    )
    edu_s1 = make_photo_scene_spec(
        PHOTO_AULA, (0.50, 0.35),
        "COLEGIOS, UNIVERSIDADES Y CLUBES",
        "Nos adaptamos al\ncalendario escolar",
        "Pausamos o reducimos el abono en vacaciones\nISO 9001:2015 · TÜV Rheinland",
        mosca_kind="logo_green", kb_dir=1, min_side=1000,
        card_x0=90, card_x1=924, card_y1=1500,
    )
    edu_gmb_video = [
        make_square_photo_scene_spec(
            PHOTO_AULA, (0.50, 0.35),
            "COLEGIOS, UNIVERSIDADES Y CLUBES",
            "Nos adaptamos al\ncalendario escolar",
            "Pausamos o reducimos el abono en vacaciones\nISO 9001:2015 · TÜV Rheinland",
            mosca_kind="logo_green", kb_dir=1,
        ),
        make_square_editorial_scene_spec(
            comp_square_editorial_cards(
                "EDUCACIÓN · CICLO 2027",
                "El contrato sigue el ritmo\nde tu institución",
                "",
                [
                    ("Recesos escolares", "Pausamos o reducimos el abono en verano e invierno."),
                    ("Control de presentismo", "Fichaje GPS con validación facial y reemplazo propio."),
                ],
            )
        ),
        make_square_photo_scene_spec(
            PHOTO_CLUB, (0.50, 0.38),
            "CLUBES Y CAMPUS",
            "365 días · Pisos\ndeportivos y piletas",
            "Vestuarios, canchas y predios en todo el país",
            mosca_kind="auto", kb_dir=-1,
        ),
        make_square_editorial_scene_spec(
            comp_square_cierre_iso(
                "CALIDAD CERTIFICADA",
                "Gestión auditada\nISO 9001:2015",
                "TÜV Rheinland · Colegios, universidades y clubes.",
                "Cotizá tu abono hoy",
            )
        ),
    ]

    build_piece("02_mie06_capacitacion", "s2_cap", AUDIO_INICIO, cap_renderers, cap_gmb, cap_s1, gmb_video_scenes=None, gmb_only=gmb_only)
    build_piece("03_vie08_educacion_clubes", "s2_edu", AUDIO_CIERRE, edu_renderers, edu_gmb, edu_s1, gmb_video_scenes=edu_gmb_video, gmb_only=gmb_only)
    print("\nSEMANA 2 PREVIEW GENERATED OK (NO SUBIDO A APROBALO).")


if __name__ == "__main__":
    main()
