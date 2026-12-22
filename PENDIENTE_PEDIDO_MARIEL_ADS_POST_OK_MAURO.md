# Pendiente para pedido completo a Mariel (Google Ads y GA4)

**Estado:** En espera del OK de Mauro. Al recibir su aprobación, redactar y enviar la nota y el pedido completo a Mariel en un solo bloque.

## Puntos a incluir en el pedido a Mariel

1. **Palabras clave negativas de empleo en Google Ads:**
   - Cargar negativas de empleo (`trabajo`, `empleo`, `cv`, `sueldo`, `busco trabajo`, `personal de limpieza trabajo`, `maestranza empleo`, `postulacion`) para frenar los clics pagos que hoy terminan en el formulario de empleo (`2` en los últimos 30 días).

2. **Destinos por rubro en Google Ads:**
   - Redirigir cada campaña de búsqueda a su página específica por rubro (industrias y logística, oficinas corporativas, colegios y clubes, trabajos en altura) con formulario de cotización visible en primera pantalla.
   - Dejar la portada genérica únicamente para la campaña de búsqueda de marca.

3. **Medición real de consultas en Google Analytics y Google Ads:**
   - Separar y activar el registro de envíos de formularios comerciales, clics a WhatsApp, clics a llamadas telefónicas y clics al certificado ISO.
   - Excluir los envíos del formulario de empleo de las conversiones comerciales.

4. **Material ya listo en la carpeta `Entrega_Mariel_Ads_2026`:**
   - Planilla `Star Union - Dominios Exclusion, Negativas e Instructivo Ads-GA4 (Mariel).xlsx`
   - Brochures `Star Union - Limpieza de Fabricas.pdf` y `Star Union - Limpieza de Oficinas.pdf`
   - Video `Star Union - Video Institucional 35s (Horizontal 16-9).mp4`

5. **Evaluación de landings de expansión interior:**
   - Definir alcance junto con Mauro solo para la pauta de Mariel, manteniendo `CABA, GBA, La Plata y Zárate` como cobertura fija en brochures y piezas generales.

6. **Actualización técnica del sitio (`22/12/2026`) y revisión a los 30 días:**
   - **Eventos nuevos ya activos:** `generate_lead` (estándar GA4/Ads, disparado junto a `lead_b2b_calificado_starunion` en envíos B2B exitosos) y `lead_descartado_fuera_alcance` (jamás importar como conversión).
   - **Atribución limpia:** se purgaron todos los `?utm_source=starunion_web` de los enlaces internos a `www.starunion.com.ar/iso9001` (ahora medidos vía evento `click_iso_certipedia`).
   - **CTAs directos de verticales:** las 8 verticales envían directo a `/cotizar/?rubro=<rubro>` (incluyendo `Grandes superficies` como rubro nativo #7).
   - **Stand-by 30 días:** medir `%` de ruido doméstico/chico sobre envíos reales de `/cotizar/` (gatillo `> 15%` o `> 3`/sem para activar compuerta dura de 3 botones), tasa Paso 1 → Paso 4 en Clarity/GA4 y balance `generate_lead` vs `salida_rrhh_form` / `lead_descartado_fuera_alcance`.
   - **Pendiente de definir con Mauro (Fase posterior, sin inventar datos):** eventual inclusión de CUIT, constancia de póliza de RC o SLA fijo de respuesta en `/licitaciones-y-pliegos/`, y publicación de mails de felicitación reales de clientes si en el futuro se aprueba compartir alguno.
