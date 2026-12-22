# Runbook de traspaso a producción en HostGator (`www.starunion.com.ar`)

**Fecha:** `22/12/2026`  
**Carpeta de entrega en Google Drive:** `Mi unidad/su para AG/PASE_PRODUCCION_HOSTGATOR_20261222/`  
**Archivos incluidos:**
- `starunion_produccion_20261222.zip` (sitio público nuevo limpio, URLs apuntando a `https://www.starunion.com.ar/`)
- `htaccess_fusionado_produccion.txt` (copia legible del `.htaccess` que ya va adentro del ZIP)
- `RUNBOOK_TRASPASO_HOSTGATOR.md` (este instructivo)

---

## 1. Estado del backup (ya hecho)

- **`/home5/mrepetto/BACKUP_public_html_20261222.zip` (`2,5 GB`):** ya quedó guardado a salvo en el servidor, afuera de `public_html/`.
- Podés **cancelar la descarga de `2,5 GB` en Chrome** (tarda `2` horas porque incluye carpetas históricas internas como `crm/`, `blog/` y `images/` que ni tocamos).
- Durante el traspaso real de esta noche, vas a mover únicamente los archivos web viejos a `/home5/mrepetto/BACKUP_WEB_VIEJA_20261222/` (pesan pocos MB y te permiten volver atrás en `60` segundos).

---

## 2. Hallazgo crítico verificado antes de subir

- En producción hoy, `https://www.starunion.com.ar/blog/` redirige `301` hacia `https://starunion.com.ar/blog/` (sin `www.`).
- **Por qué importa:** si `.htaccess` forzara `www.` globalmente, rompería WordPress `/blog/` en un bucle infinito de redirecciones.
- **Solución ya aplicada en `.htaccess`:**
  1. Conserva el handler obligatorio de cPanel **`ea-php82___lsphp`**.
  2. Fuerza HTTPS preservando el host exacto (`https://%{HTTP_HOST}%{REQUEST_URI}`).
  3. Excluye `/blog/`, `/crm/`, `/admin/`, `/iso/` y `/iso9001/` de la regla que limpia `/index.html`.
  4. Configura `ErrorDocument 404 /404.html` para mostrar nuestra página `404` de marca en español.
  5. Redirige `301` las `36` URLs históricas reales de `donde-limpiamos/`, `empresa/` y la raíz hacia las páginas nuevas.

---

## 3. Mapa estricto de `public_html/`

### A. Intocables (dejar quietos en `public_html/`, jamás mover ni borrar)
- **Apps y sistemas activos:** `crm/`, `blog/`, `admin/`, `iso/` (`MSG-1`), `iso9001/` (redirección TÜV), `.well-known/` (SSL), `cgi-bin/`.
- **Imágenes heredadas (posibles firmas de mail / mailings viejos):** `images/`, `Starunion-logo.png`.
- **Carpetas y scripts heredados sin colisión:** `blog.back/`, `encuesta/`, `estadisticas/`, `form/`, `mailling/`, `news/`, `php/`, `resultados/`, `sistema/`, `testing/`, `loginClientes.php`, `loginEmpleados.php`, `indexClientes.php`, `indexEmpleados.php`, `cambioPasswordCliente.php`, `cambioPasswordEmpleado.php`, `conexion.php`, `connect.php`, `funciones.php`.
- **Archivos `.htaccess.*` de cPanel:** dejar quietos (solo movemos `.htaccess`).

### B. Archivos y carpetas viejas a mover a `/home5/mrepetto/BACKUP_WEB_VIEJA_20261222/`
- **Carpetas (6):** `donde-limpiamos/`, `empresa/`, `enlaces/`, `css/`, `js/`, `fonts/`.
  *(Nota: `empresa/su-mas-info.pdf` queda guardado en `BACKUP_WEB_VIEJA_20261222/empresa/` por si algún mail viejo lo pide).*
- **Archivos raíz:** `.htaccess`, `index.html`, `casos-de-exito.html`, `contacto.html`, `contacto.php`, `contacto2.php`, `gracias.php`, `gracias2.php`, `interesados.php`, `limpieza-bahia-blanca.html`, `limpieza-neuquen.html`, `politicas-de-privacidad.html`, `preguntas-frecuentes.html`, `responsabilidad-social.html`, `newsletter.html`, `newsletter.php`, `error404.php`, `robots.txt`, `sitemap.xml`, `llms.txt`, `LLM.txt`.

---

## 4. Paso a paso del pase esta noche (`~19:30 hs`, ya fuera del horario de Google Ads)

**Corte visible para el visitante:** **`~15` segundos** (orden atómico validado por auditor DevOps). **Corte de correos/DNS:** `0` segundos.

1. En **cPanel → File Manager**, parate en `/home5/mrepetto/` (afuera de `public_html/`) → `+ Folder` → creá **las `2` carpetas vacías primero**: **`BACKUP_WEB_VIEJA_20261222`** y **`SITIO_NUEVO_PAUSA`**.
2. Entrá a `public_html/` (confirmando `Show Hidden Files` tildado en *Settings*) → tocá **`Upload`** → subí **`starunion_produccion_20261222.zip`** y esperá a que llegue al **`100%`** *(todavía **sin** extraer)*.
3. Con el `.zip` ya subido al `100%`, seleccioná únicamente la lista **B** de arriba → **`Move`** → destino: `/BACKUP_WEB_VIEJA_20261222`.
4. De inmediato, hacé 1 clic izquierdo sobre `starunion_produccion_20261222.zip` → **`Extract`** → confirmá destino `/public_html` → **`Extract Files`**.
5. Borrá `starunion_produccion_20261222.zip` de `public_html/` (o movelo a `/BACKUP_WEB_VIEJA_20261222/` si preferís conservarlo allí).

---

## 5. Rollback en `60` segundos (si algo inesperado falla)

1. En `public_html/`, mové hacia **`/SITIO_NUEVO_PAUSA/`** *(ya creada en el Paso 1)* exactamente estos elementos del sitio nuevo:
   - **Carpetas nuevas (`23`):** `assets`, `bahia-blanca`, `buenos-aires-amba`, `certificacion-iso`, `clinicas-y-hospitales`, `cobertura-regional-unificada`, `cobertura-y-operaciones-multi-sede`, `consorcios`, `cotizar`, `enlaces`, `grandes-superficies`, `la-empresa`, `licitaciones-y-pliegos`, `limpieza-en-altura`, `limpieza-industrial`, `neuquen-vaca-muerta`, `oficinas-corporativas`, `postulaciones`, `privacidad`, `puerto-madryn`, `servicios-especiales`, `trelew`, `universidades-y-clubes`.
   - **Archivos raíz nuevos (`10`):** `.htaccess`, `404.html`, `LLM.txt`, `certificado-iso-starunion.pdf`, `favicon.ico`, `favicon.svg`, `index.html`, `llms.txt`, `robots.txt`, `sitemap.xml`.
   *(Jamás tocar `crm/`, `blog/`, `admin/`, `iso/`, `iso9001/`, `.well-known/`, `cgi-bin/`, `images/` ni `Starunion-logo.png`).*
2. Entrá a `/home5/mrepetto/BACKUP_WEB_VIEJA_20261222/`, seleccioná todo → **`Move`** → destino `/public_html`.
3. Recargá `https://www.starunion.com.ar/` en incógnito: el sitio anterior vuelve exacto al instante (sin propagación de DNS).

---

## 6. Checklist de validación post-pase (`10` minutos en incógnito)

1. `https://www.starunion.com.ar/` abre con HTTPS, fotos `WebP`, video y menú móvil.
2. `https://www.starunion.com.ar/blog/` abre WordPress sin bucle de redirección.
3. **`crm/`, `admin/`, `iso/` (`MSG-1`) e `iso9001/`** abren intactos (confirma que `DirectoryIndex index.html index.php` no tapa ningún `index.php` en subcarpetas).
4. `https://www.starunion.com.ar/iso9001` sigue redirigiendo a TÜV Certipedia (`9000041847`).
5. Prueba real en `/cotizar/` y `/licitaciones-y-pliegos/` (verificar llegada al mail y a la planilla).
6. `/postulaciones/` abre el formulario oficial de RRHH.
7. Redirecciones `301` activas: `/donde-limpiamos/fabricas.html` → `/limpieza-industrial/`, `/donde-limpiamos/oficinas.html` → `/oficinas-corporativas/`, `/empresa/nosotros.html` → `/la-empresa/`, `/interesados.php` → `/postulaciones/`, `/contacto.php` → `/cotizar/`.
8. `/ruta-inexistente-prueba/` devuelve `HTTP 404` con la página de marca de Star Union en español.
9. GA4 (Tiempo Real) y Microsoft Clarity registran la visita.
10. Reenviar `https://www.starunion.com.ar/sitemap.xml` en Google Search Console y mandar el mail completo a Mariel.

---

## 7. Prompt para el segundo chat auditor (esta tarde)

Copiá y pegá este bloque en un chat nuevo, adjuntando `htaccess_fusionado_produccion.txt` y `RUNBOOK_TRASPASO_HOSTGATOR.md`:

> Actuá como un ingeniero DevOps/Apache senior escéptico. Auditá este traspaso a HostGator (`public_html/`) antes de ejecutarlo esta noche.
> Revisá únicamente estos 4 puntos y decime si hay algún error bloqueante o riesgo real:
> 1. **Bucles o choques de redirección en `.htaccess`:** considerando que `www.starunion.com.ar/blog/` redirige a `starunion.com.ar/blog/` (sin `www.`), que existe `ea-php82___lsphp` y que queremos `ErrorDocument 404 /404.html`.
> 2. **Protección de sistemas activos:** `crm/`, `blog/`, `admin/`, `iso/`, `iso9001/`, `.well-known/`, `cgi-bin/`, `images/`, `Starunion-logo.png`, `loginClientes.php`, `loginEmpleados.php`.
> 3. **Cobertura de redirecciones `301`** respecto a las URLs del sitemap viejo (`donde-limpiamos/`, `empresa/`, `limpieza-bahia-blanca.html`, `limpieza-neuquen.html`, `casos-de-exito.html`, `contacto.html/.php`, `interesados.php`, `politicas-de-privacidad.html`, `preguntas-frecuentes.html`, `responsabilidad-social.html`, `newsletter.html/.php`, `error404.php`).
> 4. **Claridad y seguridad del rollback en `60` segundos.**
> Devolveme veredicto **`APROBADO`** o **`CORREGIR`** con líneas exactas. No inventes mejoras genéricas.

---

## 8. Dependencia crítica de infraestructura (no dar de baja sin migrar)

- **Cuenta titular obligatoria:** **`ariana@starunionservicios.com.ar`** (Google Workspace).
- Todo el motor de formularios del sitio nuevo (`/cotizar/` y `/licitaciones-y-pliegos/`), la escritura en Google Sheet (`1cw_tDx8zbKNCV5ufPrYcMi_UO19KfFnAri6h65WRAxk`), la carga de pliegos en Google Drive y el despacho de correos mediante el alias **`notificaciones@starunionservicios.com.ar`** (con **`Reply-To` directo a `comercial@starunion.com.ar`, sin filtro de reenvío automático**) dependen de esa cuenta.
- **Si `ariana@starunionservicios.com.ar` se da de baja o se suspende, todo este circuito deja de funcionar** hasta migrar el Apps Script, la planilla y la carpeta de pliegos a otra cuenta Google titular.
- **Todo el correo corporativo `@starunion.com.ar` sigue en cPanel sin ninguna alteración.**
