# Infraestructura, arquitectura y dependencias — Star Union S.R.L.

**Última actualización:** `22/12/2026`  
**Alcance:** sitio web corporativo (`www.starunion.com.ar`), formularios, medición, correo y plan de independencia en Fase 2. *(Este documento excluye contraseñas y credenciales).*

> **⚠️ DEPENDENCIA CRÍTICA — Cuenta Google Workspace `ariana@starunionservicios.com.ar`**
>
> Hoy, todo el circuito de recepción del sitio web nuevo corre sobre la cuenta Google Workspace **`ariana@starunionservicios.com.ar`**:
> - Endpoints de los formularios **`/cotizar/`** y **`/licitaciones-y-pliegos/`** (Google Apps Script).
> - Escritura en la planilla **Google Sheet** de pedidos entrantes (`1cw_tDx8zbKNCV5ufPrYcMi_UO19KfFnAri6h65WRAxk`).
> - Almacenamiento de archivos adjuntos / pliegos en **Google Drive** (carpeta `1Ej5GKIBQZs2HExQgUopGc3OU95uwibNH`).
> - Despacho de correos automáticos usando el alias **`notificaciones@starunionservicios.com.ar`** (con `Reply-To` directo a `comercial@starunion.com.ar`, sin filtro de reenvío automático sobre el correo de Ariana).
> - Formulario oficial de Recursos Humanos vinculado en **`/postulaciones/`** (Google Form).
>
> **Si `ariana@starunionservicios.com.ar` se da de baja o se suspende, estos formularios, la planilla, la carpeta de pliegos y los comprobantes automáticos dejan de funcionar** hasta migrar todo a otra cuenta titular o ejecutar una de las `3` vías de Fase 2 detalladas abajo.
>
> *Importante:* todo el correo corporativo **`@starunion.com.ar`** vive en HostGator cPanel y opera independiente de Google Workspace.

---

## 1. Mapa completo de arquitectura y cuentas titulares

| Capa / Servicio | Identificador o ubicación | Cuenta titular / gestor | Rol |
| :--- | :--- | :--- | :--- |
| **Producción web** | `https://www.starunion.com.ar/` (`/home5/mrepetto/public_html/`) | HostGator cPanel (`mrepetto`, `ea-php82`) | Sitio público estático (`24` páginas HTML, `WebP`, `MP4`, `PDF ISO`) |
| **Respaldo web en paralelo** | `https://exsitio.starunion.com.ar/` (bloqueado con `Disallow: /`) | HostGator cPanel (`mrepetto`) | Archivo consultable del sitio anterior |
| **Correo corporativo** | `@starunion.com.ar` (`contacto@`, `comercial@`, etc.) | HostGator cPanel Mail (MX / DNS intocables) | Correo oficial de la empresa (`0` dependencia de Google) |
| **Puente formularios (Fase 1)** | Google Apps Script (`AKfycbwnBTLtcf1mTQbfpLOmP2IcxTx4E3AJB7RGtimwDLHj7KCKYB8jF2g6hg6ajfHWVYqUPA`) | `ariana@starunionservicios.com.ar` | Recibe `/cotizar/` y `/licitaciones-y-pliegos/`, guarda en Sheet + Drive y despacha `2` correos |
| **Planilla de pedidos** | `https://docs.google.com/spreadsheets/d/1cw_tDx8zbKNCV5ufPrYcMi_UO19KfFnAri6h65WRAxk/edit` | `ariana@starunionservicios.com.ar` | Registro vivo de consultas, estado comercial y enlaces a pliegos |
| **Carpeta pliegos Drive** | ID `1Ej5GKIBQZs2HExQgUopGc3OU95uwibNH` | `ariana@starunionservicios.com.ar` | Depósito automático de PDFs / Word / Excel enviados desde la web |
| **Alias saliente** | `notificaciones@starunionservicios.com.ar` (`Reply-To: comercial@starunion.com.ar`) | `ariana@starunionservicios.com.ar` | Remitente visible del comprobante al cliente y del aviso interno a `contacto@` (`CC` temporal a Ariana `15` días) |
| **Código y staging** | GitHub `arianawajntraub/staruniontest` → `https://wajntraub.ar/staruniontest/` | GitHub / Ariana | Repositorio fuente, QA automático y previsualización |
| **Google Analytics 4** | Medición `G-YDDJQHK8VC` · Propiedad `356146296` | Cuenta Google Analytics / Mariel + Ariana | Tráfico, `generate_lead`, `lead_b2b_calificado_starunion`, `contacto_wa_empresa_b2b`, `click_iso_certipedia` |
| **Google Ads** | Cuenta `447-724-2318` | Gestión Mariel | Campañas de búsqueda (`Red de Búsqueda` L–V 8–17 hs, `Search-Marca` L–V 8–18 hs) |
| **Microsoft Clarity** | Proyecto `zwqttk7mln` | Clarity (vinculado a GA4) | Mapas de calor y grabaciones de sesión |
| **Google Search Console** | Propiedad dominio `starunion.com.ar` (verificada TXT) | `starunionsocial@gmail.com` | Indexación y envío de `sitemap.xml` |
| **Email marketing** | Perfit (`cleany@...` → responde a `comercial@starunion.com.ar`) | Perfit | Mailing mensual a base comercial |

---

## 2. Sistemas activos intocables dentro de `public_html/` (HostGator)

Jamás mover, sobrescribir ni borrar en `public_html/`:
- **`crm/`** — CRM interno activo.
- **`blog/`** — WordPress activo (`www.starunion.com.ar/blog/` redirige a `starunion.com.ar/blog/` sin `www.`; `.htaccess` preserva `%{HTTP_HOST}` para evitar bucles).
- **`admin/`** — panel administrativo activo.
- **`iso/`** — portal interno **`MSG-1`** (`iso.starunion.com.ar`).
- **`iso9001/`** — redirección y medidor GA4 hacia TÜV Certipedia (`ID 9000041847`).
- **`.well-known/`** y **`cgi-bin/`** — SSL y servidor cPanel.
- **`images/`** y **`Starunion-logo.png`** — activos usados por firmas de mail y envíos anteriores.
- **Scripts/portales heredados sin choque:** `loginClientes.php`, `loginEmpleados.php`, `indexClientes.php`, `indexEmpleados.php`, `cambioPassword*.php`, `conexion.php`, `connect.php`, `funciones.php`, `blog.back/`, `encuesta/`, `estadisticas/`, `form/`, `mailling/`, `news/`, `php/`, `resultados/`, `sistema/`, `testing/`.

---

## 3. Fase 2 — `3` caminos para eliminar la dependencia de `ariana@starunionservicios.com.ar`

1. **Vía A · Con el futuro CRM de Mauro (recomendada integral):** los formularios `/cotizar/` y `/licitaciones-y-pliegos/` envían directo a la API del CRM + servicio de correo transaccional (`Resend` o `Postmark`) autenticado con **`SPF` / `DKIM` de `starunion.com.ar`**.
2. **Vía B · Todo dentro de HostGator (costo `\$0`, sin Google):** activar `api/cotizar.php` con SMTP autenticado (`PHPMailer`) usando una casilla institucional propia de `@starunion.com.ar` (por ejemplo `web@starunion.com.ar`).
3. **Vía C · Conservar Google Sheet + Drive sin nombre propio:** transferir la propiedad de la planilla, la carpeta de pliegos y el proyecto de Apps Script a una casilla institucional genérica de la empresa (por ejemplo `sistemas@starunionservicios.com.ar`).

---

## 4. Documentos relacionados

- [RUNBOOK_TRASPASO_HOSTGATOR.md](./RUNBOOK_TRASPASO_HOSTGATOR.md) — pasos exactos del pase, mapa de `public_html/`, rollback en `60` s y checklist post-pase.
- [MEMORIA_VIVA_ACUERDOS_STAR_UNION.md](./MEMORIA_VIVA_ACUERDOS_STAR_UNION.md) — historial vivo de decisiones de negocio, marca y tecnología.
- [BIBLIA_OFICIAL_MARCA_STAR_UNION.md](./BIBLIA_OFICIAL_MARCA_STAR_UNION.md) — fuente única de verdad de marca, copy y reglas visuales.
- `scripts/armar_paquete_hostgator.py` — generador reproducible y verificado del ZIP limpio de producción.
- `scripts/puente_google_sheet_nivel1.gs` — código fuente del Apps Script de producción (con alias `notificaciones@starunionservicios.com.ar` y respaldo automático a `MailApp`).
