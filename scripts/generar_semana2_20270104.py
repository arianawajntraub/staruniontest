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
    make_editorial_scene_spec,
    make_photo_scene_spec,
    prepare_oversized_photo,
    render_frosted_card_over_photo,
    transform_photo_ken_burns,
)
from generar_semana1_20261228 import (  # noqa: E402
    GREEN,
    LOGO_PATH,
    LOGO_WHITE_PATH,
    assert_clean_slide_text,
    comp_cierre_iso,
    comp_dato_foto,
    comp_editorial_cards,
    comp_gmb_photo,
    paste_fit,
    save_jpg,
)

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


def build_piece(folder_name, qa_prefix, audio_wav, renderers, gmb_fn, s1_photo_spec):
    out_dir = os.path.join(OUT_BASE, folder_name)
    os.makedirs(out_dir, exist_ok=True)
    print(f"\n>>> Building {folder_name} (audio: {os.path.basename(audio_wav)})")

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

    gmb = gmb_fn()
    gmb_p = os.path.join(out_dir, "gmb_1x1.jpg")
    save_jpg(gmb, gmb_p)
    print(f"  1:1  gmb_1x1.jpg    {os.path.getsize(gmb_p):>8d} bytes")

    scenes = [s1_photo_spec] + [make_editorial_scene_spec(im, None, mosca_mode=("none", False)) for im in story_imgs[1:]]
    mp4_p = os.path.join(out_dir, "reel_12s.mp4")
    encode_reel_scenes_to_mp4(scenes, audio_wav, mp4_p, qa_prefix, extract_qa_times=(0.0, 3.2, 6.5, 9.5))
    print(f"  MP4  reel_12s.mp4   {os.path.getsize(mp4_p):>8d} bytes")


def main():
    assert_hd_photo(PHOTO_D02, min_side=1000)
    assert_hd_photo(PHOTO_D01, min_side=1000)
    assert_hd_photo(PHOTO_AULA, min_side=1000)
    assert_hd_photo(PHOTO_CLUB, min_side=1000)

    # Mié 2027-01-06 · Centro de capacitación propio (voz al inicio)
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
            "Cotizá hoy el servicio para tu empresa",
        ),
    ]
    cap_gmb = lambda: comp_gmb_photo(
        "CAPACITACIÓN PROPIA",
        "Equipos formados\nantes del primer turno",
        "Práctica sobre 6 superficies reales en el centro de capacitación de nuestra base operativa y +500 personas en nómina directa.",
        "Cotizá hoy para\ntu empresa",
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

    # Vie 2027-01-08 · Colegios, universidades y clubes deportivos (voz al cierre)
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
            "Cotizá hoy el servicio para tu institución",
        ),
    ]
    edu_gmb = lambda: comp_gmb_photo(
        "EDUCACIÓN Y CLUBES",
        "Nos adaptamos al\ncalendario escolar",
        "Pausamos o reducimos el abono en vacaciones de verano e invierno. Aulas, vestuarios, pisos deportivos y piletas.",
        "Cotizá hoy para\ntu institución",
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

    build_piece("02_mie06_capacitacion", "s2_cap", AUDIO_INICIO, cap_renderers, cap_gmb, cap_s1)
    build_piece("03_vie08_educacion_clubes", "s2_edu", AUDIO_CIERRE, edu_renderers, edu_gmb, edu_s1)
    print("\nSEMANA 2 PREVIEW GENERATED OK (NO SUBIDO A APROBALO).")


if __name__ == "__main__":
    main()
