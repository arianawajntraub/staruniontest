#!/usr/bin/env python3
"""
Generador maestro unificado de brochures institucionales Star Union (A4, 2 páginas).
Estandariza CSS, curvas SVG, textos compartidos, grilla de firma y enlaces medidos
para que todo lo común sea idéntico entre todos los brochures.

Uso:
  python3 scripts/generar_brochures_su.py
  python3 scripts/generar_brochures_su.py --only oficinas_1230
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
from pathlib import Path
from urllib.parse import quote

REPO = Path("/Users/arianawajntraub/Documents/antigravity/star-union")
EDITABLES_DIR = REPO / "brochures" / "editables"
PDF_DIR = REPO / "brochures" / "pdf"
DRIVE_DIR = Path(
    "/Users/arianawajntraub/Library/CloudStorage/GoogleDrive-ariana@starunionservicios.com.ar/Mi unidad/su para AG/Brochures_2026_Aprobados"
)
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

ISO_URL = "https://www.starunion.com.ar/iso9001"
MAPS_URL = "https://maps.app.goo.gl/EUh7uEF1q3T4dFTx9"
WA_PHONE = "5491122759369"
BASE_EMAIL = "contacto@starunion.com.ar"

# Medición real de tinta visible del PNG logo-horizontal-1200x300.png (385x140):
# x=19..369 -> margen izq 4.94%, der 3.90%, tinta útil 91.17%.
# Caja tapa = 76 mm -> img = 83.36 mm, margin-left = -4.12 mm.
# Caja dorso = 56 mm -> img = 61.42 mm, margin-left = -3.03 mm.

# ==============================================================================
# CONSTANTES COMPARTIDAS (100% IDÉNTICAS EN TODOS LOS BROCHURES)
# ==============================================================================

SHARED_CSS = """  @page {
    size: A4 portrait;
    margin: 0;
  }
  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
  }
  html, body {
    width: 210mm;
    background: #d6dcd8;
    font-family: 'Open Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    color: #1f2937;
    font-size: 10pt;
    line-height: 1.44;
    font-kerning: normal;
    text-rendering: optimizeLegibility;
  }
  a {
    color: inherit;
    text-decoration: none;
  }

  /* BARRA SUPERIOR DE EDICIÓN INTERACTIVA (OCULTA POR DEFECTO; SE ACTIVA CON ?edit=1) */
  .editor-toolbar {
    position: sticky;
    top: 0;
    z-index: 9999;
    background: #133522;
    color: #ffffff;
    padding: 8px 14px;
    display: none;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    border-bottom: 2px solid #ffcc29;
    box-shadow: 0 4px 14px rgba(0,0,0,0.25);
    font-family: 'Open Sans', sans-serif;
    font-size: 11px;
  }
  body.show-editor-toolbar .editor-toolbar {
    display: flex;
  }
  .editor-toolbar .toolbar-title {
    display: flex;
    align-items: center;
    gap: 8px;
    font-weight: 600;
  }
  .editor-toolbar .toolbar-badge {
    background: #ffcc29;
    color: #133522;
    font-weight: 700;
    padding: 2.5px 8px;
    border-radius: 999px;
    font-size: 10px;
    text-transform: uppercase;
    letter-spacing: 0.04em;
  }
  .editor-toolbar .toolbar-actions {
    display: flex;
    align-items: center;
    gap: 5px;
    flex-wrap: wrap;
  }
  .btn-tool {
    background: rgba(255,255,255,0.12);
    color: #ffffff;
    border: 1px solid rgba(255,255,255,0.28);
    padding: 4.5px 8.5px;
    border-radius: 5px;
    font-size: 10.5px;
    font-weight: 600;
    cursor: pointer;
    font-family: 'Open Sans', sans-serif;
  }
  .btn-tool:hover {
    background: rgba(255,255,255,0.22);
  }
  .btn-export {
    background: #ffcc29;
    color: #133522;
    border: none;
    padding: 5px 11px;
    border-radius: 5px;
    font-size: 10.5px;
    font-weight: 700;
    cursor: pointer;
    font-family: 'Open Sans', sans-serif;
  }

  .editable-mode [contenteditable="true"] {
    outline: 1px dashed transparent;
    transition: outline 0.15s ease, background 0.15s ease;
    border-radius: 3px;
  }
  .editable-mode [contenteditable="true"]:hover {
    outline: 1px dashed #056f39;
  }
  .editable-mode [contenteditable="true"]:focus {
    outline: 2px solid #ffcc29;
  }
  .img-editable {
    cursor: pointer;
  }

  /* LIENZO A4 EXACTO */
  .page {
    width: 210mm;
    height: 297mm;
    background: #ffffff;
    margin: 0 auto 8mm auto;
    position: relative;
    overflow: hidden;
    page-break-after: always;
    box-shadow: 0 10px 32px rgba(0,0,0,0.18);
  }
  .page:last-of-type {
    page-break-after: auto;
    margin-bottom: 0;
  }

  @media print {
    html, body {
      background: #ffffff;
    }
    .editor-toolbar, .toast-saved {
      display: none !important;
    }
    .page {
      margin: 0;
      box-shadow: none;
    }
  }

  /* ==========================================================================
     PÁGINA 1 — TAPA / CARÁTULA INSTITUCIONAL
     ========================================================================== */
  .cover-page {
    position: relative;
    width: 210mm;
    height: 297mm;
    background: #03582d;
  }

  .cover-svg-bg {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    z-index: 1;
    pointer-events: none;
  }

  /* CAJA EXACTA DE MARCA EN TAPA: W = 76 mm (tinta del logo == tagline == mail == web == caja ISO) */
  .cover-brand-corner {
    position: absolute;
    top: 11mm;
    left: 13mm;
    width: 76mm;
    z-index: 5;
  }
  .cover-logo-box {
    width: 76mm;
    overflow: visible;
    margin-bottom: 2.3mm;
  }
  .cover-logo {
    width: 83.36mm;
    height: auto;
    margin-left: -4.12mm;
    display: block;
  }
  .cover-tagline {
    width: 76mm;
    font-family: 'Open Sans', sans-serif;
    font-size: 10.4pt;
    font-weight: 700;
    color: #676b67;
    letter-spacing: 7.324px;
    text-transform: uppercase;
    line-height: 1.12;
    margin: 0 0 2.0mm 0;
    white-space: nowrap;
    overflow: hidden;
  }
  .cover-phone {
    width: 76mm;
    font-family: 'Open Sans', sans-serif;
    font-size: 9.9pt;
    font-weight: 600;
    color: #03582d;
    letter-spacing: 0.15px;
    line-height: 1.2;
    margin: 0 0 1.2mm 0;
    text-align: center;
    white-space: nowrap;
  }
  .cover-phone a {
    display: inline-block;
    color: #03582d;
  }
  .cover-web {
    display: block;
    width: 76mm;
    font-family: 'Open Sans', sans-serif;
    font-size: 9.3pt;
    font-weight: 600;
    color: #03582d;
    letter-spacing: 2.318px;
    line-height: 1.2;
    margin: 0 0 2.9mm 0;
    text-align: center;
    text-indent: 2.318px;
    white-space: nowrap;
  }

  /* SELLO TÜV RHEINLAND ALINEADO A LA MISMA CAJA EXACTA DE 76 mm (TODA LA CAJA ES CLICABLE) */
  a.cover-iso-discrete {
    display: block;
    width: 76mm;
    padding: 5.5px 7px 6px 8px;
    background: #f4f7f5;
    border-left: 3.5px solid #03582d;
    border-radius: 3px;
    margin: 0;
    text-decoration: none;
  }
  .cover-iso-text {
    font-family: 'Open Sans', sans-serif;
    font-size: 7.4pt;
    line-height: 1.38;
    color: #374151;
    font-weight: 400;
    white-space: nowrap;
  }
  .cover-iso-text strong {
    color: #03582d;
    font-weight: 700;
    font-size: 8.6pt;
    display: block;
    margin-bottom: 1px;
  }
  .cover-iso-text .iso-link {
    color: #03582d;
    font-weight: 600;
    text-decoration: underline;
    text-decoration-color: rgba(3, 88, 45, 0.45);
    text-underline-offset: 2px;
  }

  /* 3 GRANDES MEDALLONES CIRCULARES DE TAPA */
  .cover-medallion {
    position: absolute;
    border-radius: 50%;
    overflow: hidden;
    background: #ffffff;
    z-index: 4;
    box-shadow: 0 14px 34px rgba(0, 0, 0, 0.24);
  }
  .cover-medallion img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
  }

  .med-top-right {
    width: 82mm;
    height: 82mm;
    top: 19mm;
    right: 19mm;
    border: 5.5mm solid #1d8366;
    z-index: 4;
  }
  .med-center-left {
    width: 110mm;
    height: 110mm;
    top: 83mm;
    left: 6mm;
    border: 6.5mm solid #8ab33e;
    z-index: 6;
  }
  .med-mid-right {
    width: 82mm;
    height: 82mm;
    top: 113mm;
    right: 8mm;
    border: 5.5mm solid #1d8366;
    z-index: 5;
  }

  /* BLOQUE INFERIOR DE TAPA — ALINEADO IZQUIERDA Y DERECHA EN LA MISMA COLUMNA EXACTA */
  .cover-title-block {
    position: absolute;
    bottom: 13mm;
    right: 15mm;
    width: 162mm;
    z-index: 7;
    text-align: right;
    color: #ffffff;
  }
  .cover-title-line1 {
    font-family: 'Open Sans', sans-serif;
    font-size: 40pt;
    font-weight: 300;
    line-height: 1.02;
    letter-spacing: 0.01em;
    color: #ffffff;
    display: block;
  }
  .cover-title-line2 {
    font-family: 'Open Sans', sans-serif;
    font-size: 72pt;
    font-weight: 300;
    line-height: 0.94;
    letter-spacing: -0.015em;
    color: #ffffff;
    display: block;
    margin-bottom: 3.4mm;
  }
  .cover-lower-box {
    width: 100%;
    text-align: left;
  }
  .cover-subtitle-gold {
    width: 100%;
    font-family: 'Open Sans', sans-serif;
    font-size: 13.0pt;
    font-weight: 600;
    color: #ffcc29;
    letter-spacing: 0.005em;
    line-height: 1.24;
    white-space: nowrap;
    text-align: justify;
    text-align-last: justify;
  }
  .cover-divider {
    width: 100%;
    height: 1px;
    background: rgba(255, 204, 41, 0.58);
    margin: 2.8mm 0 3.0mm 0;
  }
  .cover-lead-white {
    width: 100%;
    font-family: 'Open Sans', sans-serif;
    font-size: 10.3pt;
    font-weight: 400;
    color: #ffffff;
    line-height: 1.44;
    letter-spacing: -0.006em;
    word-spacing: -0.01em;
    text-align: justify;
    text-align-last: justify;
  }

  /* ==========================================================================
     PÁGINA 2 — REVERSO EDITORIAL ABIERTO IMPRESO
     ========================================================================== */
  .back-page {
    position: relative;
    width: 210mm;
    height: 297mm;
    background: #ffffff;
    display: flex;
    flex-direction: column;
    justify-content: flex-start;
  }

  /* CABECERA CON CURVA ORGÁNICA Y MEDALLONES DE BASE OPERATIVA GUAMINÍ */
  .back-header {
    position: relative;
    width: 210mm;
    height: 55.5mm;
    flex-shrink: 0;
  }
  .back-header-svg-wrap {
    position: absolute;
    inset: 0 0 3mm 0;
    overflow: hidden;
    z-index: 1;
    pointer-events: none;
  }
  .back-header-svg {
    width: 100%;
    height: 100%;
    display: block;
  }
  /* CAJA EXACTA DE MARCA EN PÁGINA 2: W = 56 mm (toda en zona blanca sobre la curva) */
  .back-brand-left {
    position: relative;
    z-index: 4;
    padding: 3.0mm 0 0 14mm;
    width: 70mm;
  }
  .back-logo-box {
    width: 56mm;
    overflow: visible;
    margin-bottom: 0.9mm;
  }
  .back-brand-left .back-logo {
    width: 61.42mm;
    height: auto;
    margin-left: -3.03mm;
    display: block;
  }
  .back-brand-left .back-phone {
    width: 56mm;
    font-family: 'Open Sans', sans-serif;
    font-size: 8.9pt;
    font-weight: 600;
    color: #03582d;
    letter-spacing: 0.1px;
    line-height: 1.22;
    margin: 0 0 0.7mm 0;
    text-align: center;
    white-space: nowrap;
  }
  .back-brand-left .back-phone a {
    display: inline-block;
    color: #03582d;
  }
  .back-brand-left .back-web {
    display: block;
    width: 56mm;
    font-family: 'Open Sans', sans-serif;
    font-size: 8.4pt;
    font-weight: 600;
    color: #03582d;
    letter-spacing: 2.005px;
    line-height: 1.2;
    text-align: center;
    text-indent: 2.005px;
    white-space: nowrap;
  }

  /* Medallones circulares de la cabecera de Página 2 */
  .back-medallion {
    position: absolute;
    border-radius: 50%;
    overflow: hidden;
    background: #ffffff;
    box-shadow: 0 8px 18px rgba(0,0,0,0.16);
  }
  .back-medallion img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
  }
  .back-med-main {
    width: 48mm;
    height: 48mm;
    top: 3mm;
    left: 84mm;
    border: 3.2mm solid #1d8366;
    z-index: 5;
  }
  .back-med-main img {
    object-position: 88% center;
  }
  .back-med-sec {
    width: 41mm;
    height: 41mm;
    top: 2.5mm;
    right: 12mm;
    border: 2.9mm solid #8ab33e;
    z-index: 4;
  }
  .back-med-sec img {
    object-position: 84% center;
  }
  .back-med-third {
    width: 32mm;
    height: 32mm;
    top: 19.5mm;
    left: 129mm;
    border: 2.5mm solid #0b6535;
    z-index: 6;
  }
  .back-med-third img {
    object-position: center 26%;
  }

  /* CUERPO EDITORIAL ABIERTO SOBRE BLANCO PURO */
  .editorial-section {
    padding: 2.4mm 16mm 3.4mm 16mm;
    background: #ffffff;
  }
  .editorial-main-title {
    font-family: 'Open Sans', sans-serif;
    font-size: 24pt;
    font-weight: 300;
    color: #0b6535;
    text-align: center;
    letter-spacing: 0.005em;
    line-height: 1.08;
    margin-bottom: 3.0mm;
    white-space: nowrap;
  }
  .editorial-p {
    font-family: 'Open Sans', sans-serif;
    font-size: 10.1pt;
    font-weight: 400;
    line-height: 1.40;
    color: #1f2937;
    margin-bottom: 2.2mm;
    text-align: justify;
    text-align-last: left;
    hyphens: none;
    letter-spacing: -0.005em;
    word-spacing: -0.01em;
  }
  .editorial-p:last-child {
    margin-bottom: 0;
  }
  .editorial-p strong,
  .resp-text strong,
  .quality-p strong {
    color: #03582d;
    font-weight: 700;
  }
  .editorial-p .link-key,
  .resp-text .link-key,
  .quality-p .link-key {
    color: #03582d;
    font-weight: 600;
  }
  .editorial-p .star-accent,
  .quality-p .star-accent {
    color: #e6b422;
  }

  /* FRANJA GRIS PIEDRA DE ANCHO COMPLETO: SERVICIO RESPONSABLE Y RESPALDO LABORAL */
  .responsible-band {
    background: #f2f4f3;
    border-top: 1px solid #d1d5db;
    border-bottom: 1px solid #d1d5db;
    padding: 4.5mm 16mm;
    display: grid;
    grid-template-columns: 41mm 1fr;
    gap: 5.5mm;
    align-items: center;
  }
  .resp-medallion-wrap {
    position: relative;
    width: 39mm;
    height: 39mm;
  }
  .resp-medallion-crescent {
    position: absolute;
    inset: -1.5mm -1.5mm -2.6mm -1.5mm;
    border-radius: 50%;
    background: linear-gradient(160deg, #1d8366 0%, #8ab33e 100%);
    z-index: 1;
  }
  .resp-medallion {
    position: relative;
    width: 39mm;
    height: 39mm;
    border-radius: 50%;
    overflow: hidden;
    border: 2.4mm solid #1d8366;
    background: #ffffff;
    z-index: 2;
  }
  .resp-medallion img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center 56%;
    display: block;
  }
  .resp-copy {
    text-align: left;
  }
  .resp-title {
    font-family: 'Open Sans', sans-serif;
    font-size: 11.8pt;
    font-weight: 800;
    color: #03582d;
    letter-spacing: 0.015em;
    margin-bottom: 1.5mm;
    text-transform: uppercase;
  }
  .resp-text {
    font-family: 'Open Sans', sans-serif;
    font-size: 9.7pt;
    font-weight: 400;
    line-height: 1.40;
    color: #133522;
    text-align: justify;
    text-align-last: left;
    hyphens: none;
    letter-spacing: -0.012em;
    word-spacing: -0.014em;
  }
  .resp-text strong {
    font-weight: 700;
    color: #03582d;
  }

  /* SECCIÓN INFERIOR BLANCA: CALIDAD + FIRMA ALINEADAS ARRIBA Y ABAJO */
  .quality-section {
    padding: 4.5mm 16mm 4.8mm 16mm;
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: center;
    background: #ffffff;
  }
  .quality-heading {
    font-family: 'Open Sans', sans-serif;
    font-size: 10pt;
    font-weight: 800;
    color: #03582d;
    letter-spacing: 0.02em;
    margin-bottom: 1.8mm;
    text-transform: uppercase;
  }
  .quality-columns {
    display: grid;
    grid-template-columns: 1.07fr 1.13fr;
    gap: 5.5mm;
    align-items: stretch;
  }
  .quality-copy {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .quality-p {
    font-family: 'Open Sans', sans-serif;
    font-size: 9.4pt;
    font-weight: 400;
    line-height: 1.44;
    color: #1f2937;
    margin-bottom: 2.2mm;
    text-align: justify;
    text-align-last: left;
    hyphens: none;
    letter-spacing: -0.011em;
    word-spacing: -0.014em;
  }
  .quality-p:last-child {
    margin-bottom: 0;
  }
  .quality-p strong {
    color: #03582d;
    font-weight: 700;
  }

  /* COLUMNA DERECHA: ISO ARRIBA == "En STAR UNION" | CLEANY + CONTACTO ABAJO == ÚLTIMA LÍNEA */
  .folder-signature {
    border-left: 2.2px solid #03582d;
    padding-left: 4.8mm;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 0;
  }
  .sig-tuv-meta {
    font-family: 'Open Sans', sans-serif;
    font-size: 8.2pt;
    line-height: 1.36;
    color: #4b5563;
    min-width: 0;
  }
  a.sig-tuv-link {
    display: block;
    text-decoration: none;
    color: inherit;
  }
  .sig-tuv-meta strong {
    color: #03582d;
    display: block;
    font-size: 9.1pt;
    font-weight: 700;
    line-height: 1.15;
    margin-bottom: 0.6mm;
    letter-spacing: -0.005em;
    white-space: nowrap;
  }
  .sig-tuv-sub {
    display: block;
    font-size: 8.3pt;
    color: #374151;
    white-space: nowrap;
  }
  .sig-tuv-scope {
    display: block;
    font-size: 8.1pt;
    color: #4b5563;
    white-space: nowrap;
  }
  .sig-iso-url {
    color: #03582d;
    font-weight: 600;
    text-decoration: underline;
    text-decoration-color: rgba(3, 88, 45, 0.45);
    text-underline-offset: 2px;
  }
  .sig-divider {
    height: 1px;
    background: #dde5e0;
    width: 100%;
    margin: 2.2mm 0;
  }
  .sig-bottom-row {
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    gap: 6px;
  }
  .sig-contact-lines {
    font-family: 'Open Sans', sans-serif;
    font-size: 8.3pt;
    line-height: 1.28;
    color: #1f2937;
    display: flex;
    flex-direction: column;
    gap: 0.95mm;
    min-width: 0;
  }
  .sig-cta-head {
    color: #03582d;
    font-size: 8.75pt;
    font-weight: 700;
    white-space: nowrap;
  }
  .sig-cta-sub {
    color: #374151;
    font-size: 8.05pt;
    font-weight: 600;
    white-space: nowrap;
    margin-bottom: 0.35mm;
  }
  .sig-row {
    font-size: 8.1pt;
    color: #374151;
    white-space: nowrap;
  }
  a.sig-row-link {
    display: inline-block;
    font-size: 8.1pt;
    color: #374151;
    white-space: nowrap;
    text-decoration: none;
  }
  .sig-label {
    font-weight: 600;
    color: #4b5563;
  }
  .sig-link {
    color: #03582d;
    font-size: 8.15pt;
    font-weight: 700;
    text-decoration: underline;
    text-decoration-color: rgba(3, 88, 45, 0.45);
    text-underline-offset: 2px;
    white-space: nowrap;
  }
  .sig-link-plain {
    color: #03582d;
    font-size: 8.2pt;
    font-weight: 600;
    line-height: 1.05;
    white-space: nowrap;
  }
  img.cleany-mini {
    height: 58px;
    width: auto;
    display: block;
    margin-bottom: -2px;
    flex-shrink: 0;
  }

  /* PIE DE PÁGINA VERDE INSTITUCIONAL (#03582D) */
  .back-footer-bar {
    width: 210mm;
    height: 10.5mm;
    background: #03582d;
    color: #ffffff;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 0 12mm;
    font-family: 'Open Sans', sans-serif;
    font-size: 8.55pt;
    font-weight: 600;
    letter-spacing: 0.03em;
    flex-shrink: 0;
    white-space: nowrap;
  }
  .back-footer-bar a {
    color: #ffffff;
  }

  .toast-saved {
    position: fixed;
    bottom: 18px;
    right: 18px;
    background: #03582d;
    color: #ffffff;
    padding: 9px 14px;
    border-radius: 6px;
    font-size: 11.5px;
    font-weight: 600;
    box-shadow: 0 8px 24px rgba(0,0,0,0.25);
    display: none;
    z-index: 10000;
  }

  /* MODO EMBED PARA VISOR INTERACTIVO (?face=1 tapa / ?face=2 dorso) */
  body.embed-face-1, body.embed-face-2 {
    background: transparent;
    overflow: hidden;
    margin: 0;
    padding: 0;
  }
  body.embed-face-1 .editor-toolbar,
  body.embed-face-2 .editor-toolbar,
  body.embed-face-1 #page2,
  body.embed-face-2 #page1 {
    display: none !important;
  }
  body.embed-face-1 .page,
  body.embed-face-2 .page {
    margin: 0;
    box-shadow: none;
  }"""

COVER_SVG_BG = """  <svg class="cover-svg-bg" viewBox="0 0 794 1123" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">
    <rect width="794" height="1123" fill="#0b6535"/>
    <path d="M440,0 L794,0 L794,540 C660,510 530,420 460,260 C410,150 420,55 440,0 Z" fill="#084d27"/>
    <path d="M585,0 L794,0 L794,820 C675,790 545,700 470,545 C395,390 465,160 585,0 Z" fill="#1d8366"/>
    <path d="M745,0 L794,0 L794,75 C590,340 330,680 0,1045 L0,965 C305,625 555,300 745,0 Z" fill="#8ab33e"/>
    <path d="M0,315 C45,348 135,372 265,348 C455,310 575,165 610,0 L646,0 C606,184 474,344 272,384 C136,410 42,386 0,352 Z" fill="#8ab33e"/>
    <path d="M0,0 L610,0 C575,165 455,310 265,348 C135,372 45,348 0,315 Z" fill="#ffffff"/>
  </svg>"""

BACK_HEADER_SVG = """      <svg class="back-header-svg" viewBox="0 0 794 235" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M0,155 C180,190 340,165 495,88 C610,30 700,0 794,0 L794,175 C635,222 450,226 265,202 C140,186 55,184 0,192 Z" fill="#8ab33e"/>
        <path d="M0,168 C185,198 355,175 525,88 C635,30 715,0 794,0 L794,155 C625,202 435,214 245,192 C125,178 50,178 0,185 Z" fill="#1d8366"/>
        <path d="M0,182 C195,208 375,182 555,88 C655,35 730,0 794,0 L794,132 C620,186 430,204 235,186 C115,174 45,180 0,194 Z" fill="#0b6535"/>
      </svg>"""

COVER_LEAD_WHITE = (
    "Más de 500 personas en relación de dependencia directa, maquinaria propia y servicio las "
    "24&nbsp;horas, los 365 días del año. Cobertura en todo el país con soporte desde nuestra "
    "base operativa propia en CABA, con centro de capacitación, depósito y taller electromecánico."
)


def utm_url(path: str, campaign: str, content: str) -> str:
    return (
        f"https://www.starunion.com.ar{path}"
        f"?utm_source=brochure_pdf&utm_medium=pdf&utm_campaign={campaign}&utm_content={content}"
    )


def cotizar_url(rubro_label: str, origen: str, campaign: str) -> str:
    return (
        f"https://www.starunion.com.ar/cotizar/?rubro={quote(rubro_label, safe='')}"
        f"&origen={origen}&utm_source=brochure_pdf&utm_medium=pdf"
        f"&utm_campaign={campaign}&utm_content=cta_cotizar"
    )


def wa_url(text: str) -> str:
    return f"https://wa.me/{WA_PHONE}?text={quote(text, safe='')}"


def mailto_url(subject: str) -> str:
    return f"mailto:{BASE_EMAIL}?subject={quote(subject, safe='')}"


def build_shared_p4(campaign: str) -> str:
    base_href = utm_url("/la-empresa/", campaign, "texto_base_guamini")
    return (
        "Aseguramos la continuidad de cada turno mediante control digital de presentismo con geolocalización y "
        "validación facial, gestionando reemplazos con personal propio ante cualquier ausencia. Toda la logística "
        f'se coordina con flota propia desde nuestra <a href="{base_href}" target="_blank" class="link-key">'
        "base operativa de 3.000 m² en CABA</a>, donde funcionan el centro de capacitación, el depósito de insumos "
        "y maquinaria, y el taller electromecánico en actividad desde 2010."
    )


def build_shared_resp_text(campaign: str) -> str:
    doc_href = utm_url("/licitaciones-y-pliegos/", campaign, "resp_documentacion")
    return (
        "Nuestro equipo está integrado por más de 500 personas en relación de dependencia directa, registradas "
        "y formadas en el centro de capacitación de nuestra base operativa. Star Union asume de forma directa los "
        "salarios, aportes, seguros y cargas sociales del personal. Cada mes ponemos a disposición del cliente la "
        f'<a href="{doc_href}" target="_blank" class="link-key">documentación laboral, previsional y de seguridad '
        "e higiene</a>: altas tempranas ante ARCA, certificados de ART con cláusula de no repetición, declaración "
        "jurada F. 931 con sus comprobantes de pago, recibos de haberes, constancias de capacitación y entrega de "
        "EPP, fichas técnicas, hojas de seguridad de los productos utilizados y Programa de Seguridad."
    )


def build_script(storage_key: str, badge_label: str) -> str:
    return f"""<script>
  const STORAGE_KEY = '{storage_key}';
  let activeImgElement = null;
  const imgInput = document.getElementById('imageInputPicker');
  const toast = document.getElementById('toastSaved');
  const isEditParam = new URLSearchParams(window.location.search).get('edit') === '1';

  function showToast(msg) {{
    toast.textContent = msg || '✓ Cambio guardado';
    toast.style.display = 'block';
    clearTimeout(window._toastTimer);
    window._toastTimer = setTimeout(() => {{ toast.style.display = 'none'; }}, 2000);
  }}

  function saveState() {{
    const data = {{
      p1: document.getElementById('page1').innerHTML,
      p2: document.getElementById('page2').innerHTML
    }};
    try {{
      localStorage.setItem(STORAGE_KEY, JSON.stringify(data));
      showToast('✓ Cambio guardado');
    }} catch (e) {{
      console.warn('No se pudo guardar en localStorage:', e);
    }}
  }}

  function loadState() {{
    try {{
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return;
      const data = JSON.parse(raw);
      if (data.p1) document.getElementById('page1').innerHTML = data.p1;
      if (data.p2) document.getElementById('page2').innerHTML = data.p2;
      bindEvents();
    }} catch (e) {{
      console.warn(e);
    }}
  }}

  function resetChanges() {{
    if (confirm('¿Restaurar el texto original del {badge_label}?')) {{
      localStorage.removeItem(STORAGE_KEY);
      location.reload();
    }}
  }}

  function setEditableState(enabled) {{
    document.body.classList.toggle('editable-mode', enabled);
    document.querySelectorAll('#page1 [contenteditable], #page2 [contenteditable]').forEach(el => {{
      el.setAttribute('contenteditable', enabled ? 'true' : 'false');
    }});
    const btn = document.getElementById('btnToggleEdit');
    if (btn) btn.textContent = enabled ? '🔒 Bloquear vista' : '✏️ Activar edición';
  }}

  function toggleEditMode() {{
    const nextState = !document.body.classList.contains('editable-mode');
    setEditableState(nextState);
  }}

  function bindEvents() {{
    document.querySelectorAll('#page1 [contenteditable], #page2 [contenteditable]').forEach(el => {{
      el.oninput = () => {{
        clearTimeout(window._saveTimer);
        window._saveTimer = setTimeout(saveState, 500);
      }};
    }});

    document.querySelectorAll('.img-editable').forEach(img => {{
      img.onclick = (e) => {{
        if (!document.body.classList.contains('editable-mode')) return;
        e.preventDefault();
        e.stopPropagation();
        activeImgElement = img;
        imgInput.click();
      }};
    }});
  }}

  imgInput.addEventListener('change', (e) => {{
    const file = e.target.files[0];
    if (!file || !activeImgElement) return;
    const reader = new FileReader();
    reader.onload = (ev) => {{
      activeImgElement.src = ev.target.result;
      saveState();
    }};
    reader.readAsDataURL(file);
    imgInput.value = '';
  }});

  window.addEventListener('DOMContentLoaded', () => {{
    const faceParam = new URLSearchParams(window.location.search).get('face');
    if (faceParam === '1' || faceParam === '2') {{
      document.body.classList.add(faceParam === '1' ? 'embed-face-1' : 'embed-face-2');
      setEditableState(false);
      let sx = 0, sy = 0;
      document.addEventListener('touchstart', (e) => {{
        if (e.touches.length !== 1) return;
        sx = e.touches[0].clientX;
        sy = e.touches[0].clientY;
      }}, {{ passive: true }});
      document.addEventListener('touchend', (e) => {{
        if (!e.changedTouches.length) return;
        const dx = e.changedTouches[0].clientX - sx;
        const dy = e.changedTouches[0].clientY - sy;
        if (Math.abs(dx) > 55 && Math.abs(dx) > Math.abs(dy) * 1.5) {{
          window.parent.postMessage({{ type: 'su-brochure-swipe', dir: dx < 0 ? 'next' : 'prev' }}, '*');
        }}
      }}, {{ passive: true }});
      return;
    }}
    loadState();
    if (isEditParam) {{
      document.body.classList.add('show-editor-toolbar');
      setEditableState(true);
    }} else {{
      setEditableState(false);
    }}
    bindEvents();
  }});
</script>"""


BROCHURES = [
    {
        "slug_file": "brochure-fabricas-e-industrias-1229",
        "drive_pdf_name": "Star Union - Limpieza de Fabricas 1229.pdf",
        "campaign": "fabricas_1229",
        "badge": "BROCHURE 1229",
        "badge_label": "Brochure 1229",
        "storage_key": "star_union_brochure_fabricas_1229_v3",
        "title": "Limpieza de fábricas y plantas industriales | Star Union",
        "toolbar_desc": "Limpieza de fábricas y plantas industriales — Clic en textos o fotos para editar",
        "vertical_path": "/limpieza-industrial/",
        "rubro_cotizar": "Plantas industriales, fábricas y centros logísticos",
        "origen_cotizar": "/brochure-fabricas-1229/",
        "mail_subject_consulta": "Consulta Brochure Limpieza de fábricas",
        "mail_subject_visita": "Solicitud de visita técnica — Limpieza de fábricas",
        "wa_text": (
            "Hola Star Union, estoy viendo el brochure de limpieza de fábricas y plantas industriales "
            "y quiero coordinar una visita técnica."
        ),
        "cover_line1": "Limpieza de",
        "cover_line2": "Fábricas",
        "cover_subtitle": "Servicio a medida para plantas industriales y centros logísticos",
        "medallions": [
            (
                "med-top-right",
                "foto_tapa_playa",
                "../img/pdf-opt/fabricas-industrias-1.jpg",
                "Operario Star Union uniformado con barredora industrial en playa logística",
                "Star Union — Limpieza industrial",
                "center 52%",
            ),
            (
                "med-center-left",
                "foto_tapa_lavadora",
                "../img/pdf-opt/fabricas-industrias-3.jpg",
                "Operario Star Union con maquinaria industrial entre racks",
                "Star Union — Limpieza industrial",
                "center 44%",
            ),
            (
                "med-mid-right",
                "foto_tapa_maquinaria",
                "../img/pdf-opt/perfit-base-maquinas.jpg",
                "Parque propio de maquinaria pesada Star Union",
                "Star Union — Parque propio de maquinaria",
                "center 55%",
            ),
        ],
        "h1": "Limpieza de fábricas y plantas industriales",
        "p1_audience": "plantas industriales y centros logísticos",
        "iso_scope_inline": "zonas productivas y no productivas de plantas industriales",
        "iso_scope_short": "Zonas productivas y no productivas",
        "p3_areas": "naves productivas, depósitos, vestuarios, duchas, comedores y oficinas técnicas",
        "quality_p1_end": (
            "para que cada planta mantenga sus áreas productivas, logísticas y administrativas "
            "en condiciones óptimas de orden, seguridad e higiene."
        ),
        "quality_equip": "equipamiento industrial propio",
        "quality_p2_end": "para responder con solvencia ante auditorías y exigencias de cada espacio productivo.",
        "cta_head": "Visita técnica y relevamiento en planta",
    },
    {
        "slug_file": "brochure-oficinas-corporativas-1230",
        "drive_pdf_name": "Star Union - Limpieza de Oficinas 1230.pdf",
        "campaign": "oficinas_1230",
        "badge": "BROCHURE 1230",
        "badge_label": "Brochure 1230",
        "storage_key": "star_union_brochure_oficinas_1230_v3",
        "title": "Limpieza de oficinas corporativas | Star Union",
        "toolbar_desc": "Limpieza de oficinas corporativas — Clic en textos o fotos para editar",
        "vertical_path": "/oficinas-corporativas/",
        "rubro_cotizar": "Oficinas corporativas",
        "origen_cotizar": "/brochure-oficinas-1230/",
        "mail_subject_consulta": "Consulta Brochure Limpieza de oficinas",
        "mail_subject_visita": "Solicitud de visita técnica — Limpieza de oficinas",
        "wa_text": (
            "Hola Star Union, estoy viendo el brochure de limpieza de oficinas corporativas "
            "y quiero coordinar una visita técnica."
        ),
        "cover_line1": "Limpieza de",
        "cover_line2": "Oficinas",
        "cover_subtitle": "Servicio a medida para oficinas corporativas y edificios administrativos",
        "medallions": [
            (
                "med-top-right",
                "foto_tapa_pasillo",
                "../img/pdf-opt/oficinas-corporativas-1.jpg",
                "Operario uniformado de Star Union en pasillo de oficinas vidriadas con canasto oficial",
                "Star Union — Oficinas corporativas",
                "center 35%",
            ),
            (
                "med-center-left",
                "foto_tapa_escritorio",
                "../img/pdf-opt/oficinas-corporativas-2.jpg",
                "Acondicionamiento de escritorio de vidrio y canasto oficial Star Union",
                "Star Union — Oficinas corporativas",
                "center 42%",
            ),
            (
                "med-mid-right",
                "foto_tapa_tabique",
                "../img/pdf-opt/oficinas-corporativas-3.jpg",
                "Limpieza de tabique vidriado en oficinas con uniforme y gorra oficial Star Union",
                "Star Union — Oficinas corporativas",
                "center 30%",
            ),
        ],
        "h1": "Limpieza de oficinas corporativas",
        "p1_audience": "oficinas corporativas, edificios administrativos y sedes empresariales",
        "iso_scope_inline": "organizaciones proveedoras de servicios",
        "iso_scope_short": "Organizaciones proveedoras de servicios",
        "p3_areas": (
            "puestos de trabajo, salas de reuniones, recepciones, pasillos, comedores, sanitarios, "
            "pisos y alfombras"
        ),
        "quality_p1_end": (
            "para que cada edificio y oficina mantenga sus áreas de trabajo y espacios comunes "
            "en condiciones óptimas de orden, seguridad e higiene."
        ),
        "quality_equip": "equipamiento profesional propio",
        "quality_p2_end": "para responder con solvencia ante las exigencias de cada sede corporativa.",
        "cta_head": "Visita técnica y relevamiento en sede",
    },
]


def render_html(cfg: dict) -> str:
    c = cfg["campaign"]
    vpath = cfg["vertical_path"]
    mail_consulta = mailto_url(cfg["mail_subject_consulta"])
    mail_visita = mailto_url(cfg["mail_subject_visita"])
    wa_href = wa_url(cfg["wa_text"])
    cotizar_href = cotizar_url(cfg["rubro_cotizar"], cfg["origen_cotizar"], c)

    med_css_extra = []
    med_html = []
    for cls, utm_slot, img_src, alt, title, obj_pos in cfg["medallions"]:
        med_css_extra.append(f"  .{cls} img {{ object-position: {obj_pos}; }}")
        med_html.append(
            f'  <a href="{utm_url(vpath, c, utm_slot)}" target="_blank" '
            f'class="cover-medallion {cls}" title="{title}">\n'
            f'    <img src="{img_src}" alt="{alt}" class="img-editable">\n'
            f"  </a>"
        )

    css = SHARED_CSS + "\n" + "\n".join(med_css_extra)
    medallions_block = "\n\n".join(med_html)

    p1 = (
        f'Desde 2001, <a href="{utm_url("/", c, "texto_marca_1")}" target="_blank">'
        '<strong>STAR<span class="star-accent">★</span>UNION</strong></a> '
        f'acompaña a {cfg["p1_audience"]} en todo el país, brindando limpieza integral y '
        f'<a href="{utm_url("/cobertura-y-operaciones-multi-sede/", c, "texto_cobertura")}" '
        'target="_blank" class="link-key">contratos unificados para empresas con múltiples sedes</a>.'
    )
    p2 = (
        f'Bajo nuestro Sistema de Gestión de la Calidad certificado <a href="{ISO_URL}" target="_blank" '
        f'class="link-key">ISO 9001:2015 por TÜV Rheinland</a>, con alcance en {cfg["iso_scope_inline"]}, '
        f'brindamos <a href="{utm_url(vpath, c, "texto_365")}" target="_blank">servicio las 24 horas, '
        "los 365 días del año</a>. Durante el primer mes diseñamos un plan de trabajo a medida para definir "
        "el alcance, las frecuencias y el esquema de supervisión junto a cada cliente."
    )
    p3 = (
        f'Unificamos en un solo proveedor la limpieza integral de {cfg["p3_areas"]}, junto con '
        f'<a href="{utm_url("/limpieza-en-altura/", c, "texto_altura")}" target="_blank" class="link-key">'
        "cuadrilla propia habilitada para limpieza de vidrios y trabajos en altura</a>. Operamos con "
        f'<a href="{utm_url("/la-empresa/", c, "texto_mantenimiento")}" target="_blank">'
        "maquinaria profesional propia</a> respaldada por mantenimiento preventivo programado y equipos de reposición."
    )
    p4 = build_shared_p4(c)
    resp_text = build_shared_resp_text(c)

    q_p1 = (
        f'En <a href="{utm_url("/", c, "texto_marca_2")}" target="_blank">'
        '<strong>STAR<span class="star-accent">★</span>UNION</strong></a> '
        f'trabajamos con foco en la calidad y la mejora continua {cfg["quality_p1_end"]}'
    )
    q_p2 = (
        f'Combinamos procedimientos auditados bajo norma <a href="{ISO_URL}" target="_blank" '
        f'class="link-key" style="white-space:nowrap;">ISO&nbsp;9001:2015</a>, {cfg["quality_equip"]}, '
        f'supervisión permanente y trato directo con la dirección {cfg["quality_p2_end"]}'
    )

    footer_bar = (
        f'<span><a href="{MAPS_URL}" target="_blank">Guaminí 5667 (C1439HAW), CABA</a>'
        f' &nbsp;·&nbsp; <a href="{utm_url("/la-empresa/", c, "footer_base")}" target="_blank">'
        "Base operativa 3.000 m²</a>"
        f' &nbsp;·&nbsp; <a href="{mail_consulta}">{BASE_EMAIL}</a>'
        f' &nbsp;·&nbsp; <a href="{utm_url(vpath, c, "footer_web")}" target="_blank">'
        "www.starunion.com.ar</a></span>"
    )

    return f"""<!DOCTYPE html>
<html lang="es-AR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="robots" content="noindex, nofollow">
<title>{cfg["title"]}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Open+Sans:ital,wght@0,300;0,400;0,600;0,700;0,800;1,400;1,600;1,700&display=swap" rel="stylesheet">
<style>
{css}
</style>
</head>
<body class="">

<div class="editor-toolbar">
  <div class="toolbar-title">
    <span class="toolbar-badge">{cfg["badge"]}</span>
    <span>{cfg["toolbar_desc"]}</span>
  </div>
  <div class="toolbar-actions">
    <button class="btn-tool" id="btnToggleEdit" onclick="toggleEditMode()">🔒 Bloquear vista</button>
    <button class="btn-tool" onclick="resetChanges()">↺ Restaurar original</button>
    <a class="btn-tool" href="../pdf/{cfg["slug_file"]}.pdf" target="_blank">⬇ PDF Compilado</a>
    <button class="btn-export" onclick="window.print()">🖨 Imprimir / Guardar PDF A4</button>
  </div>
</div>

<input type="file" id="imageInputPicker" accept="image/*" style="display:none">
<div class="toast-saved" id="toastSaved">✓ Cambio guardado</div>

<!-- ==========================================================================
     PÁGINA 1 — TAPA / CARÁTULA INSTITUCIONAL
     ========================================================================== -->
<section class="page cover-page" id="page1">

{COVER_SVG_BG}

  <div class="cover-brand-corner">
    <div class="cover-logo-box">
      <a href="{utm_url(vpath, c, "logo_tapa")}" target="_blank">
        <img src="../img/pdf-opt/logo-horizontal-1200x300.png" alt="Star Union S.R.L." class="cover-logo img-editable">
      </a>
    </div>
    <div class="cover-tagline" contenteditable="true">SABEMOS DE LIMPIEZA</div>
    <div class="cover-phone" contenteditable="true">
      <a href="{mail_consulta}"><span>{BASE_EMAIL}</span></a>
    </div>
    <a href="{utm_url(vpath, c, "web_tapa")}" target="_blank" class="cover-web" contenteditable="true"><span>www.starunion.com.ar</span></a>

    <a href="{ISO_URL}" target="_blank" class="cover-iso-discrete" title="Validar certificado ISO 9001:2015 en TÜV Rheinland">
      <div class="cover-iso-text" contenteditable="true">
        <strong>Certificación ISO 9001:2015 · TÜV&nbsp;Rheinland</strong>
        Star Union desde 2001 · <span class="iso-link">www.starunion.com.ar/iso9001</span>
      </div>
    </a>
  </div>

{medallions_block}

  <div class="cover-title-block">
    <span class="cover-title-line1" contenteditable="true">{cfg["cover_line1"]}</span>
    <span class="cover-title-line2" contenteditable="true">{cfg["cover_line2"]}</span>
    <div class="cover-lower-box">
      <div class="cover-subtitle-gold" contenteditable="true">{cfg["cover_subtitle"]}</div>
      <div class="cover-divider" aria-hidden="true"></div>
      <div class="cover-lead-white" contenteditable="true">{COVER_LEAD_WHITE}</div>
    </div>
  </div>

</section>

<!-- ==========================================================================
     PÁGINA 2 — REVERSO EDITORIAL ABIERTO
     ========================================================================== -->
<section class="page back-page" id="page2">

  <div class="back-header">
    <div class="back-header-svg-wrap">
{BACK_HEADER_SVG}
    </div>

    <div class="back-brand-left">
      <div class="back-logo-box">
        <a href="{utm_url("/la-empresa/", c, "logo_dorso")}" target="_blank">
          <img src="../img/pdf-opt/logo-horizontal-1200x300.png" alt="Star Union S.R.L." class="back-logo img-editable">
        </a>
      </div>
      <div class="back-phone" contenteditable="true">
        <a href="{mail_consulta}"><span>{BASE_EMAIL}</span></a>
      </div>
      <a href="{utm_url(vpath, c, "web_dorso")}" target="_blank" class="back-web" contenteditable="true"><span>www.starunion.com.ar</span></a>
    </div>

    <a href="{utm_url("/la-empresa/", c, "medallon_guamini_fachada")}" target="_blank" class="back-medallion back-med-main" title="Base operativa propia de 3.000 m² en Guaminí 5667">
      <img src="../img/pdf-opt/p2-guamini-fachada-flota-hd.jpg" alt="Base operativa propia en calle Guaminí y flota Star Union" class="img-editable">
    </a>
    <a href="{utm_url("/la-empresa/", c, "medallon_guamini_maquinas")}" target="_blank" class="back-medallion back-med-sec" title="Parque propio de maquinaria en Guaminí">
      <img src="../img/pdf-opt/p2-guamini-parque-maquinas-hd.jpg" alt="Parque de lustradoras y maquinaria industrial en Guaminí" class="img-editable">
    </a>
    <a href="{utm_url("/la-empresa/", c, "medallon_guamini_uniforme")}" target="_blank" class="back-medallion back-med-third" title="Uniforme oficial Star Union">
      <img src="../img/pdf-opt/perfit-uniforme-oficial.jpg" alt="Uniforme oficial Star Union" class="img-editable">
    </a>
  </div>

  <div class="editorial-section">
    <h1 class="editorial-main-title" contenteditable="true">{cfg["h1"]}</h1>

    <p class="editorial-p" contenteditable="true">{p1}</p>

    <p class="editorial-p" contenteditable="true">{p2}</p>

    <p class="editorial-p" contenteditable="true">{p3}</p>

    <p class="editorial-p" contenteditable="true">{p4}</p>
  </div>

  <div class="responsible-band">
    <div class="resp-medallion-wrap">
      <div class="resp-medallion-crescent"></div>
      <a href="{utm_url("/la-empresa/", c, "medallon_flota")}" target="_blank" class="resp-medallion" style="display:block;" title="Flota de logística propia y soporte operativo">
        <img src="../img/pdf-opt/perfit-flota-utilitario.jpg" alt="Flota de logística propia Star Union" class="img-editable">
      </a>
    </div>
    <div class="resp-copy">
      <div class="resp-title" contenteditable="true">Servicio responsable y respaldo laboral</div>
      <p class="resp-text" contenteditable="true">{resp_text}</p>
    </div>
  </div>

  <div class="quality-section">
    <div class="quality-heading" contenteditable="true">Calidad y garantía de servicio</div>
    <div class="quality-columns">
      <div class="quality-copy">
        <p class="quality-p" contenteditable="true">{q_p1}</p>
        <p class="quality-p" contenteditable="true">{q_p2}</p>
      </div>

      <div class="folder-signature">
        <a class="sig-tuv-link" href="{ISO_URL}" target="_blank" title="Validar certificado ISO 9001:2015 en TÜV Rheinland">
          <div class="sig-tuv-meta" contenteditable="true">
            <strong>Certificación ISO 9001:2015</strong>
            <span class="sig-tuv-sub">TÜV&nbsp;Rheinland · <span class="sig-iso-url">starunion.com.ar/iso9001</span></span>
            <span class="sig-tuv-scope">{cfg["iso_scope_short"]}</span>
          </div>
        </a>
        <div class="sig-divider" aria-hidden="true"></div>
        <div class="sig-bottom-row">
          <div class="sig-contact-lines" contenteditable="true">
            <a class="sig-cta-head" href="{utm_url('/cobertura-y-operaciones-multi-sede/', c, 'cta_cobertura')}" target="_blank">{cfg["cta_head"]}</a>
            <a class="sig-cta-sub" href="{utm_url('/cobertura-y-operaciones-multi-sede/', c, 'cta_cobertura')}" target="_blank">Cobertura en todo el país y contratos multi-sede</a>
            <a class="sig-row-link" href="{cotizar_href}" target="_blank"><span class="sig-label">Presupuestos:</span> <span class="sig-link">www.starunion.com.ar/cotizar/</span></a>
            <a class="sig-link" href="{wa_href}" target="_blank">Contacto comercial por WhatsApp ↗</a>
            <a class="sig-link-plain" href="{mail_visita}">{BASE_EMAIL}</a>
          </div>
          <img src="../img/pdf-opt/cleany-transparente.png" alt="Cleany Star Union" class="cleany-mini img-editable">
        </div>
      </div>
    </div>
  </div>

  <footer class="back-footer-bar" contenteditable="true">
    {footer_bar}
  </footer>

</section>

{build_script(cfg["storage_key"], cfg["badge_label"])}
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", help="Compilar únicamente la campaña indicada (ej. oficinas_1230)")
    args = parser.parse_args()

    EDITABLES_DIR.mkdir(parents=True, exist_ok=True)
    PDF_DIR.mkdir(parents=True, exist_ok=True)

    targets = [b for b in BROCHURES if not args.only or b["campaign"] == args.only]
    if not targets:
        raise SystemExit(f"Campaña no encontrada: {args.only}")

    for cfg in targets:
        html_path = EDITABLES_DIR / f"{cfg['slug_file']}.html"
        pdf_path = PDF_DIR / f"{cfg['slug_file']}.pdf"
        html_content = render_html(cfg)
        html_path.write_text(html_content, encoding="utf-8")

        subprocess.check_call(
            [
                CHROME,
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                "--print-to-pdf-no-header",
                f"--print-to-pdf={pdf_path}",
                f"file://{html_path}",
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        size_kb = pdf_path.stat().st_size / 1024
        print(f"OK {cfg['slug_file']}: HTML={len(html_content.encode('utf-8'))} B | PDF={size_kb:.1f} KB")

        if DRIVE_DIR.exists():
            dst = DRIVE_DIR / cfg["drive_pdf_name"]
            shutil.copy2(pdf_path, dst)
            print(f"   -> Drive: {dst}")


if __name__ == "__main__":
    main()
