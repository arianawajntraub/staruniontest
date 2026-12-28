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
    """Lámina editorial cuadrada 1080x1080 para video GMB (estándar s3)."""
    texts = [eyebrow, headline, subline] + [t for c in cards for t in c]
    assert_clean_slide_text(texts, "sq_editorial_cards")
    w = h = 1080
    canvas = Image.new("RGBA", (w, h), WHITE)
    d = ImageDraw.Draw(canvas)
    d.rectangle([0, 0, w, 18], fill=GREEN)
    d.rectangle([0, h - 12, w, h], fill=GREEN)
    d.rectangle([0, 0, 14, h], fill=GREEN)

    x0, x1 = 76, w - 76
    cx, cw = (x0 + x1) / 2, x1 - x0

    draw_header_row(canvas, x0, x1, 78, logo_w=245, qr_w=235)
    d.line([x0, 132, x1, 132], fill=DIVIDER, width=2)

    cur_y = 172
    d.text((x0, cur_y), eyebrow, font=fnt(FONT_EX, 21), fill=GREEN)
    cur_y = draw_left_text(d, x0, cur_y + 38, headline, fnt(FONT_EX, 52), GREEN_DARK, max_w=cw, line_gap=8)
    d.rounded_rectangle([x0, cur_y + 18, x0 + 104, cur_y + 23], radius=2, fill=GOLD)
    cur_y = draw_left_text(d, x0, cur_y + 44, subline, fnt(FONT_REG, 27), TEXT_DARK, max_w=cw, line_gap=10)
    cur_y += 38

    card_h = 156
    gap = 24
    foot_y = 976
    avail = foot_y - 28 - cur_y
    if len(cards) * card_h + (len(cards) - 1) * gap > avail:
        card_h = max(124, int((avail - (len(cards) - 1) * gap) / len(cards)))

    for title, desc in cards:
        draw_editorial_card(
            d, x0, cur_y, x1, cur_y + card_h,
            title, desc,
            fnt(FONT_EX, 29),
            fnt(FONT_REG, 24),
        )
        cur_y += card_h + gap

    d.line([x0, foot_y, x1, foot_y], fill=DIVIDER, width=2)
    draw_centered_text(d, cx, foot_y + 20, "Somos Star Union. Sabemos de limpieza.", fnt(FONT_EX, 23), GREEN_DARK)
    return canvas


def comp_square_cierre_iso(eyebrow, headline, subline, cta_text):
    """Lámina de cierre ISO + CTA comercial concreto 1080x1080 para video GMB (estándar s3)."""
    assert_clean_slide_text([eyebrow, headline, subline, cta_text], "sq_cierre_iso")
    w = h = 1080
    canvas = Image.new("RGBA", (w, h), WHITE)
    d = ImageDraw.Draw(canvas)
    d.rectangle([0, 0, w, 18], fill=GREEN)
    d.rectangle([0, h - 12, w, h], fill=GREEN)

    x0, x1 = 76, w - 76
    cx, cw = (x0 + x1) / 2, x1 - x0

    cur_y = 66
    d.text((x0, cur_y), eyebrow, font=fnt(FONT_EX, 21), fill=GRAY)
    cur_y = draw_left_text(d, x0, cur_y + 38, headline, fnt(FONT_EX, 52), GREEN_DARK, max_w=cw, line_gap=8)
    d.rounded_rectangle([x0, cur_y + 18, x0 + 104, cur_y + 23], radius=2, fill=GOLD)
    cur_y = draw_left_text(d, x0, cur_y + 44, subline, fnt(FONT_REG, 26), TEXT_DARK, max_w=cw, line_gap=10)

    qb_h = 198
    qb_y0 = cur_y + 34
    qb_y1 = qb_y0 + qb_h
    d.rounded_rectangle([x0, qb_y0, x1, qb_y1], radius=20, fill=PANEL_SOFT, outline=DIVIDER, width=2)
    paste_fit(canvas, ISO_QR_PATH, 460, 154, cx, (qb_y0 + qb_y1) / 2)

    cta_h = 160
    cta_y0 = qb_y1 + 32
    cta_y1 = cta_y0 + cta_h
    d.rounded_rectangle([x0, cta_y0, x1, cta_y1], radius=22, fill=GREEN_DARK)
    f_cta = fnt(FONT_EX, 30)
    f_web = fnt(FONT_BOLD, 24)
    hc = measure_h(d, cta_text, f_cta, cw - 68, 6) + 12 + measure_h(d, "www.starunion.com.ar", f_web, cw - 68, 4)
    cy = cta_y0 + (cta_h - hc) / 2
    cy = draw_centered_text(d, cx, cy, cta_text, f_cta, WHITE, max_w=cw - 68, line_gap=6)
    draw_centered_text(d, cx, cy + 12, "www.starunion.com.ar", f_web, GOLD, max_w=cw - 68, line_gap=4)

    foot_y = 976
    draw_centered_text(d, cx, cta_y1 + 26, "Somos Star Union. Sabemos de limpieza.", fnt(FONT_EX, 23), GREEN_DARK)
    d.line([x0, foot_y, x1, foot_y], fill=DIVIDER, width=2)
    paste_fit(canvas, LOGO_PATH, 185, 62, x0 + 92, foot_y + 42)
    f_lbl = fnt(FONT_BOLD, 21)
    lbl = "www.starunion.com.ar"
    bb = d.textbbox((0, 0), lbl, font=f_lbl)
    d.text((x1 - (bb[2] - bb[0]), foot_y + 30 - bb[1]), lbl, font=f_lbl, fill=GRAY)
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
            "Práctica real sobre 6 superficies · ISO 9001:2015",
            force_logo_45="green",
            force_mosca_916="logo_green",
        ),
        lambda w, h, st, sb: comp_editorial_cards(
            w, h, st, sb,
            "FORMACIÓN EN BASE OPERATIVA",
            "El método se entrena\nantes del primer turno",
            "Cada integrante se forma en el centro de capacitación de nuestra base operativa antes de salir a campo.",
            [
                ("Práctica sobre 6 superficies reales", "Entrenamiento técnico en pisos, vidrios y áreas de alto tránsito."),
                ("Operación segura de maquinaria", "Uso correcto de equipos profesionales para cuidar cada superficie y sostener el rendimiento."),
            ],
            hero_kpi=False, show_header=True,
        ),
        lambda w, h, st, sb: comp_dato_foto(
            w, h, st, sb,
            "BASE OPERATIVA PROPIA · CABA",
            "3.000 m²",
            "Centro de capacitación, depósito y taller propio",
            "Entrenamos equipos y preparamos maquinaria desde nuestra base operativa para sostener cada contrato.",
            PHOTO_D01, (0.50, 0.58),
        ),
        lambda w, h, st, sb: comp_cierre_iso(
            w, h, st, sb,
            "RESPALDO AUDITABLE",
            "Gestión de la Calidad\ncertificada ISO 9001:2015",
            "Sistema auditado por TÜV Rheinland para plantas, oficinas, colegios, clínicas y grandes superficies.",
            "Cotizá tu abono hoy",
        ),
    ]
    cap_gmb = lambda: comp_gmb_photo(
        "CAPACITACIÓN PROPIA",
        "Equipos formados\nantes del primer turno",
        "Práctica sobre 6 superficies reales en el centro de capacitación de nuestra base operativa y +500 personas en nómina directa.",
        "Cotizá tu abono hoy",
        PHOTO_D01, (0.50, 0.58),
    )
    cap_s1 = make_photo_scene_spec(
        PHOTO_D02, (0.50, 0.42),
        "CENTRO DE CAPACITACIÓN PROPIO",
        "Equipos formados antes\nde ingresar al servicio",
        "Práctica real sobre 6 superficies · ISO 9001:2015",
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
            "INSTITUCIONES EDUCATIVAS · CICLO 2027",
            "El contrato sigue el ritmo\nde tu institución",
            "Acompañamos aulas, pasillos, sanitarios y áreas administrativas con personal en nómina directa.",
            [
                ("Flexibilidad en recesos escolares", "Pausamos o reducimos el abono en vacaciones de verano e invierno según tu actividad."),
                ("Control digital de presentismo", "Fichaje geolocalizado con validación facial y reemplazo con personal propio ante ausencias."),
            ],
            hero_kpi=False, show_header=True,
        ),
        lambda w, h, st, sb: comp_dato_foto(
            w, h, st, sb,
            "CLUBES DEPORTIVOS Y CAMPUS",
            "365 días",
            "Cuidado técnico de pisos deportivos y piletas",
            "Mantenemos vestuarios, gimnasios, canchas de parquet, piletas y predios de alto tránsito en todo el país.",
            PHOTO_CLUB, (0.50, 0.38),
        ),
        lambda w, h, st, sb: comp_cierre_iso(
            w, h, st, sb,
            "RESPALDO AUDITABLE",
            "Gestión de la Calidad\ncertificada ISO 9001:2015",
            "Sistema auditado por TÜV Rheinland para colegios, universidades y clubes deportivos en todo el país.",
            "Cotizá tu abono de limpieza profesional hoy",
        ),
    ]
    edu_gmb = lambda: comp_gmb_photo(
        "EDUCACIÓN Y CLUBES",
        "Nos adaptamos al\ncalendario escolar",
        "Pausamos o reducimos el abono en vacaciones de verano e invierno. Aulas, vestuarios, pisos deportivos y piletas.",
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
                "INSTITUCIONES EDUCATIVAS · 2027",
                "El contrato sigue el ritmo\nde tu institución",
                "Aulas, pasillos, sanitarios y áreas comunes con nómina directa.",
                [
                    ("Flexibilidad en recesos escolares", "Pausamos o reducimos el abono en vacaciones de verano e invierno."),
                    ("Control digital de presentismo", "Fichaje GPS con validación facial y reemplazo con personal propio."),
                ],
            )
        ),
        make_square_photo_scene_spec(
            PHOTO_CLUB, (0.50, 0.38),
            "CLUBES DEPORTIVOS Y CAMPUS",
            "365 días · Pisos\ndeportivos y piletas",
            "Vestuarios, gimnasios, canchas de parquet y predios en todo el país",
            mosca_kind="auto", kb_dir=-1,
        ),
        make_square_editorial_scene_spec(
            comp_square_cierre_iso(
                "RESPALDO AUDITABLE",
                "Gestión de la Calidad\ncertificada ISO 9001:2015",
                "Sistema auditado por TÜV Rheinland para colegios, universidades y clubes.",
                "Cotizá tu abono de limpieza profesional hoy",
            )
        ),
    ]

    build_piece("02_mie06_capacitacion", "s2_cap", AUDIO_INICIO, cap_renderers, cap_gmb, cap_s1, gmb_video_scenes=None, gmb_only=gmb_only)
    build_piece("03_vie08_educacion_clubes", "s2_edu", AUDIO_CIERRE, edu_renderers, edu_gmb, edu_s1, gmb_video_scenes=edu_gmb_video, gmb_only=gmb_only)
    print("\nSEMANA 2 PREVIEW GENERATED OK (NO SUBIDO A APROBALO).")


if __name__ == "__main__":
    main()
