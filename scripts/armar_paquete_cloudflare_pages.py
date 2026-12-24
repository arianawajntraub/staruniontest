#!/usr/bin/env python3
"""
Genera el paquete listo para Cloudflare Pages (Direct Upload) de Star Union S.R.L.
SIN tocar el repositorio de staging, HostGator ni ningún registro DNS/correo.

Salida en Google Drive:
  Mi unidad/su para AG/PASE_CLOUDFLARE_PAGES_20261224/
    - STARUNION_CLOUDFLARE_PAGES_20261224.zip
    - sitio_cloudflare_pages/
    - GUIA_PASE_Y_ROLLBACK_CLOUDFLARE_PAGES.md
"""
import os
import re
import shutil
import sys
import zipfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRIVE_OUT = (
    "/Users/arianawajntraub/Library/CloudStorage/"
    "GoogleDrive-ariana@starunionservicios.com.ar/Mi unidad/"
    "su para AG/PASE_CLOUDFLARE_PAGES_20261224"
)
ZIP_NAME = "STARUNION_CLOUDFLARE_PAGES_20261224.zip"
FOLDER_NAME = "sitio_cloudflare_pages"

STAGING_BASE = "https://wajntraub.ar/staruniontest/"
PROD_BASE = "https://www.starunion.com.ar/"

ROOT_FILES = [
    "index.html",
    "404.html",
    "favicon.ico",
    "favicon.svg",
    "robots.txt",
    "sitemap.xml",
    "llms.txt",
    "LLM.txt",
    "certificado-iso-starunion.pdf",
]

PUBLIC_DIRS = [
    "limpieza-industrial",
    "oficinas-corporativas",
    "universidades-y-clubes",
    "consorcios",
    "clinicas-y-hospitales",
    "limpieza-en-altura",
    "servicios-especiales",
    "grandes-superficies",
    "cobertura-y-operaciones-multi-sede",
    "cobertura-regional-unificada",
    "buenos-aires-amba",
    "bahia-blanca",
    "neuquen-vaca-muerta",
    "trelew",
    "puerto-madryn",
    "la-empresa",
    "certificacion-iso",
    "licitaciones-y-pliegos",
    "cotizar",
    "postulaciones",
    "privacidad",
    "enlaces",
]

FORBIDDEN_TOP_ENTRIES = {
    ".htaccess",
    "crm",
    "blog",
    "admin",
    "iso",
    ".well-known",
    "cgi-bin",
    "images",
    "Starunion-logo.png",
    "donde-limpiamos",
    "empresa",
    "loginClientes.php",
    "loginEmpleados.php",
    "brochures",
    "redes-sociales",
    "accesos",
    "llamada-mauro",
    "propuesta-sitio-mauro",
    "radar-comercial",
    "comunicacion-interna",
    "audio",
    "scripts",
    ".git",
}

ISO9001_HTML = """<!DOCTYPE html>
<html lang="es-AR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Certificación ISO 9001:2015 TÜV Rheinland | Star Union S.R.L.</title>
  <meta name="robots" content="noindex, follow">
  <meta http-equiv="refresh" content="1;url=https://www.certipedia.com/quality_marks/9000041847">
  <link rel="canonical" href="https://www.starunion.com.ar/certificacion-iso/">
  <!-- Google tag (gtag.js) · GA4 Star Union (G-YDDJQHK8VC) -->
  <script async src="https://www.googletagmanager.com/gtag/js?id=G-YDDJQHK8VC"></script>
  <script>
    var TARGET_URL = 'https://www.certipedia.com/quality_marks/9000041847';
    var redirected = false;
    function goCertipedia() {
      if (redirected) return;
      redirected = true;
      window.location.replace(TARGET_URL);
    }

    var params = new URLSearchParams(window.location.search);
    var utmSource = params.get('utm_source') || 'direct';
    var utmMedium = params.get('utm_medium') || 'direct';
    var utmCampaign = params.get('utm_campaign') || 'iso9001';
    var utmContent = params.get('utm_content') || 'iso9001_redirect';

    window.dataLayer = window.dataLayer || [];
    function gtag(){ dataLayer.push(arguments); }
    gtag('js', new Date());
    gtag('config', 'G-YDDJQHK8VC', { send_page_view: true });
    gtag('event', 'click_iso_certipedia', {
      utm_source: utmSource,
      utm_medium: utmMedium,
      utm_campaign: utmCampaign,
      utm_content: utmContent,
      transport_type: 'beacon',
      event_callback: goCertipedia
    });

    setTimeout(goCertipedia, 450);
  </script>
  <style>
    body {
      font-family: 'Open Sans', system-ui, -apple-system, sans-serif;
      background: #ffffff;
      color: #133522;
      display: flex;
      align-items: center;
      justify-content: center;
      min-height: 100vh;
      margin: 0;
      padding: 24px;
      text-align: center;
    }
    .card {
      max-width: 480px;
      border: 1px solid #d1d5db;
      border-top: 4px solid #03582d;
      border-radius: 12px;
      padding: 28px 24px;
    }
    h1 {
      font-size: 18px;
      margin: 0 0 10px;
      color: #03582d;
    }
    p {
      font-size: 14px;
      line-height: 1.5;
      color: #374151;
      margin: 0 0 18px;
    }
    a.btn {
      display: inline-block;
      background: #03582d;
      color: #ffffff;
      text-decoration: none;
      font-weight: 700;
      font-size: 14px;
      padding: 11px 18px;
      border-radius: 8px;
    }
    a.sub {
      display: block;
      margin-top: 12px;
      font-size: 13px;
      color: #03582d;
    }
  </style>
</head>
<body>
  <div class="card">
    <h1>Star Union S.R.L. · ISO 9001:2015 TÜV Rheinland</h1>
    <p>Validando certificación oficial vigente...</p>
    <a class="btn" href="https://www.certipedia.com/quality_marks/9000041847" rel="noopener noreferrer">Abrir certificación en TÜV Rheinland</a>
    <a class="sub" href="https://www.starunion.com.ar/">Ir a www.starunion.com.ar</a>
  </div>
</body>
</html>
"""

REDIRECTS_TXT = """# Portales y sistemas activos en HostGator (starunion.com.ar sin www)
/blog https://starunion.com.ar/blog/ 301
/blog/* https://starunion.com.ar/blog/:splat 301
/crm https://starunion.com.ar/crm/ 308
/crm/* https://starunion.com.ar/crm/:splat 308
/admin https://starunion.com.ar/admin/ 308
/admin/* https://starunion.com.ar/admin/:splat 308
/iso https://starunion.com.ar/iso/ 301
/iso/* https://starunion.com.ar/iso/:splat 301
/images/* https://starunion.com.ar/images/:splat 301
/Starunion-logo.png https://starunion.com.ar/Starunion-logo.png 301
/encuesta https://starunion.com.ar/encuesta/ 301
/encuesta/* https://starunion.com.ar/encuesta/:splat 301
/mailling/* https://starunion.com.ar/mailling/:splat 301
/news/* https://starunion.com.ar/news/:splat 301
/form/* https://starunion.com.ar/form/:splat 301
/sistema https://starunion.com.ar/sistema/ 308
/sistema/* https://starunion.com.ar/sistema/:splat 308
/loginClientes.php https://starunion.com.ar/loginClientes.php 308
/loginEmpleados.php https://starunion.com.ar/loginEmpleados.php 308
/indexClientes.php https://starunion.com.ar/indexClientes.php 308
/indexEmpleados.php https://starunion.com.ar/indexEmpleados.php 308
/cambioPasswordCliente.php https://starunion.com.ar/cambioPasswordCliente.php 308
/cambioPasswordEmpleado.php https://starunion.com.ar/cambioPasswordEmpleado.php 308

# Redirecciones 301 heredadas — /donde-limpiamos/
/donde-limpiamos/fabricas.html /limpieza-industrial/ 301
/donde-limpiamos/oficinas.html /oficinas-corporativas/ 301
/donde-limpiamos/organismos-oficiales.html /oficinas-corporativas/ 301
/donde-limpiamos/universidades-y-colegios.html /universidades-y-clubes/ 301
/donde-limpiamos/instituciones-deportivas.html /universidades-y-clubes/ 301
/donde-limpiamos/consorcios.html /consorcios/ 301
/donde-limpiamos/clinicas-y-hospitales.html /clinicas-y-hospitales/ 301
/donde-limpiamos/laboratorios.html /clinicas-y-hospitales/ 301
/donde-limpiamos/aeropuertos.html /grandes-superficies/ 301
/donde-limpiamos/centros-comerciales.html /grandes-superficies/ 301
/donde-limpiamos/concesionarios.html /grandes-superficies/ 301
/donde-limpiamos/hoteles.html /grandes-superficies/ 301
/donde-limpiamos/terminal-de-omnibus.html /grandes-superficies/ 301
/donde-limpiamos/final-de-obra.html /servicios-especiales/ 301
/donde-limpiamos /#donde-limpiamos 301
/donde-limpiamos/ /#donde-limpiamos 301
/donde-limpiamos/donde-limpiamos.html /#donde-limpiamos 301

# Redirecciones 301 heredadas — /empresa/
/empresa/servicios-especiales.html /servicios-especiales/ 301
/empresa/nosotros.html /la-empresa/ 301
/empresa/capacitacion.html /la-empresa/ 301
/empresa/control-biometrico.html /la-empresa/ 301
/empresa/deposito-de-maquinas.html /la-empresa/ 301
/empresa/deposito-materiales.html /la-empresa/ 301
/empresa/flota.html /la-empresa/ 301
/empresa/oficinas.html /la-empresa/ 301
/empresa/servicio-tecnico.html /la-empresa/ 301
/empresa/uniformes.html /la-empresa/ 301
/empresa/su-mas-info.pdf /la-empresa/ 301
/empresa /la-empresa/ 301
/empresa/ /la-empresa/ 301
/empresa/index.php /la-empresa/ 301

# Redirecciones 301 heredadas — raíz
/limpieza-bahia-blanca.html /bahia-blanca/ 301
/limpieza-neuquen.html /neuquen-vaca-muerta/ 301
/casos-de-exito.html /#donde-limpiamos 301
/contacto.html /cotizar/ 301
/contacto.php /cotizar/ 301
/contacto2.php /cotizar/ 301
/gracias.php /cotizar/ 301
/gracias2.php /cotizar/ 301
/presupuesto.php /cotizar/ 301
/interesados.php /postulaciones/ 301
/rrhh.php /postulaciones/ 301
/politicas-de-privacidad.html /privacidad/ 301
/preguntas-frecuentes.html /#preguntas-frecuentes 301
/responsabilidad-social.html /la-empresa/ 301
/newsletter.html / 301
/newsletter.php / 301
/index.php / 301
/calidad.php /certificacion-iso/ 301
/empresa.php /la-empresa/ 301
/servicios.php /#donde-limpiamos 301
/clientes.php /#donde-limpiamos 301
/error404.php /404.html 301
"""

HEADERS_TXT = """/assets/*
  Cache-Control: public, max-age=31536000, immutable

/favicon.ico
  Cache-Control: public, max-age=31536000, immutable

/favicon.svg
  Cache-Control: public, max-age=31536000, immutable

/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
"""

ASSET_REF_RE = re.compile(r"assets/[A-Za-z0-9._/\-]+")
TEXT_EXTS = {".html", ".xml", ".txt", ".js", ".css", ".vtt"}

FORBIDDEN_BRANDS_RE = re.compile(
    r"Toyota|Coca-Cola|Reginald|Mondelez|Air Liquide|Stihl|Biosidus|Glencore|Ferroclor|"
    r"\bBain\b|Under Armour|Häfele|Hafele|Makita|New York University|\bUTDT\b|Di Tella|"
    r"Lincoln|Belgrano Day|\bBDS\b|Club de Amigos|Torre Promenade|Promenade|Bellacup|"
    r"Hospital Alta Complejidad|Hospital de Alta Complejidad|María Humphreys|"
    r"Makro|Alsea|\bAluar\b|Profertil|\bYPF\b|Aeropuerto local|"
    r"Organizaciones líderes|Trayectoria comprobable · Referencias activas",
    re.I,
)


def clean_asset_rel(ref: str) -> str:
    return ref.split("?")[0].split("#")[0].rstrip(".,;:'\")]} ")


def replace_staging_urls(stage: str) -> int:
    replaced = 0
    for root, _, files in os.walk(stage):
        for fname in files:
            ext = os.path.splitext(fname)[1].lower()
            if ext not in TEXT_EXTS:
                continue
            fpath = os.path.join(root, fname)
            with open(fpath, "r", encoding="utf-8") as f:
                txt = f.read()
            new_txt = txt.replace(STAGING_BASE, PROD_BASE).replace(
                "wajntraub.ar/staruniontest", "www.starunion.com.ar"
            )
            if new_txt != txt:
                with open(fpath, "w", encoding="utf-8") as f:
                    f.write(new_txt)
                replaced += 1
    return replaced


def main():
    os.makedirs(DRIVE_OUT, exist_ok=True)
    stage = os.path.join(DRIVE_OUT, FOLDER_NAME)
    zip_path = os.path.join(DRIVE_OUT, ZIP_NAME)

    if os.path.isdir(stage):
        shutil.rmtree(stage)
    os.makedirs(stage, exist_ok=True)

    # 1. Copy root files (excluding .htaccess — Cloudflare Pages uses _redirects + _headers)
    for fname in ROOT_FILES:
        src = os.path.join(REPO, fname)
        if not os.path.isfile(src):
            raise FileNotFoundError(f"Falta archivo raíz obligatorio: {src}")
        shutil.copy2(src, os.path.join(stage, fname))

    # 2. Copy public directories
    for dname in PUBLIC_DIRS:
        src_dir = os.path.join(REPO, dname)
        if not os.path.isdir(src_dir):
            raise FileNotFoundError(f"Falta carpeta pública obligatoria: {src_dir}")
        dst_dir = os.path.join(stage, dname)
        shutil.copytree(src_dir, dst_dir, ignore=shutil.ignore_patterns(".DS_Store"))

    # 3. Write Cloudflare Pages-specific files
    iso_dir = os.path.join(stage, "iso9001")
    os.makedirs(iso_dir, exist_ok=True)
    with open(os.path.join(iso_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(ISO9001_HTML)
    with open(os.path.join(stage, "_redirects"), "w", encoding="utf-8") as f:
        f.write(REDIRECTS_TXT)
    with open(os.path.join(stage, "_headers"), "w", encoding="utf-8") as f:
        f.write(HEADERS_TXT)

    # 4. Replace staging URLs -> production URLs
    replaced_files = replace_staging_urls(stage)

    # 5. Collect all referenced assets under assets/
    refs = {"assets/css/starunion.min.css", "assets/js/starunion-b2b.js"}
    video_dir = os.path.join(REPO, "assets", "video")
    if os.path.isdir(video_dir):
        for vf in os.listdir(video_dir):
            if vf != ".DS_Store":
                refs.add(f"assets/video/{vf}")

    scanned = set()
    while True:
        new_found = set()
        for root, _, files in os.walk(stage):
            for fname in files:
                ext = os.path.splitext(fname)[1].lower()
                if ext not in TEXT_EXTS:
                    continue
                fpath = os.path.join(root, fname)
                if fpath in scanned:
                    continue
                scanned.add(fpath)
                with open(fpath, "r", encoding="utf-8") as f:
                    txt = f.read()
                for m in ASSET_REF_RE.findall(txt):
                    rel = clean_asset_rel(m)
                    if rel and not rel.endswith("/"):
                        new_found.add(rel)
        refs.update(new_found)
        copied_any = False
        for rel in sorted(refs):
            dst = os.path.join(stage, rel)
            if os.path.exists(dst):
                continue
            src = os.path.join(REPO, rel)
            if os.path.isfile(src):
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy2(src, dst)
                copied_any = True
        if not copied_any:
            break

    replaced_files += replace_staging_urls(stage)

    # 6. Automated checks (limits, redirects, zero brands, zero staging leaks, zero broken refs)
    errors = []
    top_entries = set(os.listdir(stage))
    bad_tops = sorted(top_entries & FORBIDDEN_TOP_ENTRIES)
    if bad_tops:
        errors.append(f"Colisión con entradas prohibidas: {bad_tops}")

    all_files = []
    max_file = (0, "")
    for root, _, files in os.walk(stage):
        for fname in files:
            fpath = os.path.join(root, fname)
            rel = os.path.relpath(fpath, stage)
            sz = os.path.getsize(fpath)
            all_files.append((rel, sz))
            if sz > max_file[0]:
                max_file = (sz, rel)
            if sz >= 25 * 1024 * 1024:
                errors.append(f"Archivo supera 25 MiB (límite Cloudflare Pages): {rel} ({sz} bytes)")

            ext = os.path.splitext(fname)[1].lower()
            if ext in TEXT_EXTS:
                txt = open(fpath, "r", encoding="utf-8").read()
                if "wajntraub.ar/staruniontest" in txt:
                    errors.append(f"Quedó URL de staging en: {rel}")
                m_brand = FORBIDDEN_BRANDS_RE.findall(txt)
                if m_brand:
                    errors.append(f"Quedó marca de cliente en {rel}: {m_brand}")
                if ext == ".html":
                    if "cdn.tailwindcss.com" in txt:
                        errors.append(f"Quedó cdn.tailwindcss.com en: {rel}")
                    if 'src=\\"' in txt or 'href=\\"' in txt:
                        errors.append(f"Comillas escapadas en: {rel}")
                    if "casos-de-exito" in txt:
                        errors.append(f"Quedó casos-de-exito en: {rel}")
                    for m in ASSET_REF_RE.findall(txt):
                        aref = clean_asset_rel(m)
                        if aref and not aref.endswith("/") and not os.path.isfile(os.path.join(stage, aref)):
                            errors.append(f"Asset faltante en {rel}: {aref}")

    if len(all_files) > 1000:
        errors.append(f"Total de archivos ({len(all_files)}) supera límite Direct Upload Dashboard (1.000)")

    # Validate og:image & iso9001
    idx_txt = open(os.path.join(stage, "index.html"), "r", encoding="utf-8").read()
    if "https://www.starunion.com.ar/assets/img/og-star-union-logo.jpg?v=20261222" not in idx_txt:
        errors.append("index.html no tiene og:image apuntando al logo nuevo de producción")

    iso_txt = open(os.path.join(stage, "iso9001", "index.html"), "r", encoding="utf-8").read()
    if "9000041847" not in iso_txt or "click_iso_certipedia" not in iso_txt:
        errors.append("iso9001/index.html incompleto")

    # Validate _redirects syntax & limits
    static_r = 0
    dynamic_r = 0
    rule_sources = set()
    for lineno, raw in enumerate(REDIRECTS_TXT.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if len(line) > 1000:
            errors.append(f"_redirects L{lineno} supera 1000 caracteres")
        parts = line.split()
        if len(parts) != 3:
            errors.append(f"_redirects L{lineno} sintaxis inválida (esperaba 3 columnas): {line}")
            continue
        src_r, dst_r, code_r = parts
        if code_r not in {"301", "302", "303", "307", "308"}:
            errors.append(f"_redirects L{lineno} código inválido: {code_r}")
        if "#" in src_r:
            errors.append(f"_redirects L{lineno} source no puede tener fragmento #: {src_r}")
        rule_sources.add(src_r)
        if "*" in src_r or ":" in src_r:
            dynamic_r += 1
        else:
            static_r += 1

    for req_src in ("/blog", "/blog/*", "/crm", "/crm/*", "/admin", "/admin/*", "/iso", "/iso/*"):
        if req_src not in rule_sources:
            errors.append(f"_redirects falta regla obligatoria: {req_src}")
    if static_r > 2000 or dynamic_r > 100:
        errors.append(f"_redirects excede límites Cloudflare (static={static_r}, dynamic={dynamic_r})")

    if errors:
        print("ERRORES DE VERIFICACIÓN CLOUDFLARE PAGES:")
        for e in errors:
            print(" -", e)
        sys.exit(1)

    # 7. Ensure clean 0644 permissions on staged files & build ZIP
    for root, dirs, files in os.walk(stage):
        dirs.sort()
        for fname in sorted(files):
            os.chmod(os.path.join(root, fname), 0o644)

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for root, dirs, files in os.walk(stage):
            dirs.sort()
            for fname in sorted(files):
                fpath = os.path.join(root, fname)
                arcname = os.path.relpath(fpath, stage)
                zf.write(fpath, arcname)

    # Test ZIP integrity & permissions
    with zipfile.ZipFile(zip_path, "r") as zf:
        assert zf.testzip() is None, "ZIP corrupto"
        bad_modes = [
            (i.filename, oct(i.external_attr >> 16))
            for i in zf.infolist()
            if ((i.external_attr >> 16) & 0o444) != 0o444
        ]
        assert not bad_modes, f"Permisos incorrectos en ZIP: {bad_modes[:5]}"

    zip_mb = os.path.getsize(zip_path) / (1024 * 1024)
    print(f"OK CLOUDFLARE PAGES ZIP: {zip_path}")
    print(f"  archivos={len(all_files)} (limite 1000) | tamano_zip={zip_mb:.2f} MB")
    print(f"  archivo_mas_grande={max_file[1]} ({max_file[0]/(1024*1024):.2f} MB / limite 25 MiB)")
    print(f"  _redirects: static={static_r}/2000 | dynamic={dynamic_r}/100")
    print(f"  staging_url_replacements={replaced_files} | staging_hits=0 | brand_hits=0 | missing_assets=0 | collisions=0")
    print(f"  permisos_0644=PASS | testzip=OK | iso9001=OK | og_image=OK")


if __name__ == "__main__":
    main()
