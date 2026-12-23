#!/usr/bin/env python3
"""
Genera el paquete ZIP limpio de producción para HostGator (public_html)
en una carpeta temporal SIN modificar el repositorio de staging.

Salida:
  /Users/arianawajntraub/Library/CloudStorage/GoogleDrive-ariana@starunionservicios.com.ar/
    Mi unidad/su para AG/PASE_PRODUCCION_HOSTGATOR_20261222/
      - starunion_produccion_20261222.zip
      - htaccess_fusionado_produccion.txt
      - RUNBOOK_TRASPASO_HOSTGATOR.md
"""
import os
import re
import shutil
import sys
import tempfile
import zipfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRIVE_OUT = (
    "/Users/arianawajntraub/Library/CloudStorage/"
    "GoogleDrive-ariana@starunionservicios.com.ar/Mi unidad/"
    "su para AG/PASE_PRODUCCION_HOSTGATOR_20261222"
)
ZIP_NAME = "starunion_produccion_20261222.zip"

STAGING_BASE = "https://wajntraub.ar/staruniontest/"
PROD_BASE = "https://www.starunion.com.ar/"

ROOT_FILES = [
    "index.html",
    "404.html",
    ".htaccess",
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
    "crm",
    "blog",
    "admin",
    "iso",
    "iso9001",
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

ASSET_REF_RE = re.compile(r"assets/[A-Za-z0-9._/\-]+")
TEXT_EXTS = {".html", ".xml", ".txt", ".js", ".css", ".vtt"}


def clean_asset_rel(ref: str) -> str:
    return ref.split("?")[0].split("#")[0].rstrip(".,;:'\")]} ")


def main():
    os.makedirs(DRIVE_OUT, exist_ok=True)
    zip_path = os.path.join(DRIVE_OUT, ZIP_NAME)

    with tempfile.TemporaryDirectory(prefix="su_hostgator_") as stage:
        # 1. Copy root files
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

        # 3. Replace staging base URL -> production base URL in text files
        replaced_files = 0
        for root, _, files in os.walk(stage):
            for fname in files:
                ext = os.path.splitext(fname)[1].lower()
                if ext not in TEXT_EXTS:
                    continue
                fpath = os.path.join(root, fname)
                with open(fpath, "r", encoding="utf-8") as f:
                    txt = f.read()
                if STAGING_BASE in txt:
                    txt = txt.replace(STAGING_BASE, PROD_BASE)
                    with open(fpath, "w", encoding="utf-8") as f:
                        f.write(txt)
                    replaced_files += 1
                # Also catch bare wajntraub.ar/staruniontest without trailing slash
                if "wajntraub.ar/staruniontest" in txt:
                    txt = txt.replace("wajntraub.ar/staruniontest", "www.starunion.com.ar")
                    with open(fpath, "w", encoding="utf-8") as f:
                        f.write(txt)
                    replaced_files += 1

        # 4. Collect all referenced assets under assets/
        refs = set()
        # Always include core CSS/JS + institutional videos/captions
        refs.add("assets/css/starunion.min.css")
        refs.add("assets/js/starunion-b2b.js")
        video_dir = os.path.join(REPO, "assets", "video")
        if os.path.isdir(video_dir):
            for vf in os.listdir(video_dir):
                if vf == ".DS_Store":
                    continue
                refs.add(f"assets/video/{vf}")

        # Scan all staged text files iteratively (so assets referenced inside JS are also caught)
        scanned = set()
        while True:
            new_found = set()
            # Scan stage text files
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

        # Re-run staging->prod URL replace in any copied text asset (e.g. starunion-b2b.js)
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
                    replaced_files += 1

        # 5. Automated safety checks
        errors = []
        top_entries = set(os.listdir(stage))
        bad_tops = sorted(top_entries & FORBIDDEN_TOP_ENTRIES)
        if bad_tops:
            errors.append(f"Colisión con carpetas/archivos prohibidos o intocables: {bad_tops}")

        # Verify 0 references to wajntraub.ar/staruniontest or Tailwind CDN
        staging_hits = []
        tailwind_hits = []
        missing_assets = []
        for root, _, files in os.walk(stage):
            for fname in files:
                ext = os.path.splitext(fname)[1].lower()
                if ext not in TEXT_EXTS:
                    continue
                fpath = os.path.join(root, fname)
                rel_f = os.path.relpath(fpath, stage)
                with open(fpath, "r", encoding="utf-8") as f:
                    txt = f.read()
                if "wajntraub.ar/staruniontest" in txt:
                    staging_hits.append(rel_f)
                if ext == ".html":
                    if "cdn.tailwindcss.com" in txt:
                        tailwind_hits.append(rel_f)
                    if 'src=\\"' in txt or 'href=\\"' in txt:
                        errors.append(f"Comillas escapadas inválidas en HTML: {rel_f}")
                    for m in ASSET_REF_RE.findall(txt):
                        aref = clean_asset_rel(m)
                        if not aref or aref.endswith("/"):
                            continue
                        if not os.path.isfile(os.path.join(stage, aref)):
                            missing_assets.append((rel_f, aref))

        if staging_hits:
            errors.append(f"Quedaron URLs de staging en: {staging_hits}")
        if tailwind_hits:
            errors.append(f"Quedó cdn.tailwindcss.com en: {tailwind_hits}")
        if missing_assets:
            errors.append(f"Assets faltantes en ZIP: {missing_assets}")

        # Verify .htaccess mandatory directives
        ht = open(os.path.join(stage, ".htaccess"), "r", encoding="utf-8").read()
        for needle in (
            "ea-php82___lsphp",
            "ErrorDocument 404 /404.html",
            "!^/(blog|crm|admin|iso|iso9001)(/|$)",
            "RewriteRule ^ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]",
            "mod_expires.c",
            "Cache-Control",
        ):
            if needle not in ht:
                errors.append(f"Falta directiva obligatoria en .htaccess: {needle}")

        if errors:
            print("ERRORES DE VERIFICACIÓN:")
            for e in errors:
                print(" -", e)
            sys.exit(1)

        # 6. Build full ZIP + lightweight incremental speed-update ZIP (no videos/PDF already live)
        file_count = 0
        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
            for root, dirs, files in os.walk(stage):
                dirs.sort()
                for fname in sorted(files):
                    fpath = os.path.join(root, fname)
                    arcname = os.path.relpath(fpath, stage)
                    zf.write(fpath, arcname)
                    file_count += 1

        speed_zip_path = os.path.join(DRIVE_OUT, "ACTUALIZACION_VELOCIDAD_20261222.zip")
        speed_count = 0
        with zipfile.ZipFile(speed_zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
            for root, dirs, files in os.walk(stage):
                dirs.sort()
                for fname in sorted(files):
                    fpath = os.path.join(root, fname)
                    arcname = os.path.relpath(fpath, stage)
                    if arcname.startswith("assets/video/") and arcname.endswith(".mp4"):
                        continue
                    if arcname == "certificado-iso-starunion.pdf":
                        continue
                    zf.write(fpath, arcname)
                    speed_count += 1

        # Copy .htaccess readable + runbook alongside ZIP in Drive
        shutil.copy2(os.path.join(stage, ".htaccess"), os.path.join(DRIVE_OUT, "htaccess_fusionado_produccion.txt"))
        rb_src = os.path.join(REPO, "RUNBOOK_TRASPASO_HOSTGATOR.md")
        if os.path.isfile(rb_src):
            shutil.copy2(rb_src, os.path.join(DRIVE_OUT, "RUNBOOK_TRASPASO_HOSTGATOR.md"))

        size_mb = os.path.getsize(zip_path) / (1024 * 1024)
        speed_mb = os.path.getsize(speed_zip_path) / (1024 * 1024)
        print(f"OK ZIP GENERADO: {zip_path}")
        print(f"  archivos={file_count} | tamano={size_mb:.2f} MB | staging_url_replacements={replaced_files}")
        print(f"OK SPEED ZIP: {speed_zip_path}")
        print(f"  archivos={speed_count} | tamano={speed_mb:.2f} MB")
        print("  top_entries:", sorted(top_entries))
        print("  assets_missing=0 | staging_hits=0 | tailwind_hits=0 | forbidden_collisions=0 | htaccess_checks=PASS")


if __name__ == "__main__":
    main()
