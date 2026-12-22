/**
 * STAR UNION S.R.L. — MOTOR CORPORATIVO DE COTIZACIÓN PASO A PASO Y DERIVACIÓN DE LAS 3 PUERTAS
 * 1) Cotizador conversacional paso a paso (Paso 1 → 2 → 3) con fondo traslúcido (backdrop-blur) para celular y escritorio.
 * 2) Envío directo a Comercial (api/cotizar.php) con Reply-To real del cliente + evento limpio GA4/Ads.
 * 3) Derivación de 3 puertas en WhatsApp: Empresas -> WhatsApp contextual | RRHH -> Formulario online en pestaña nueva | Proveedores -> vista aislada compras@.
 */

(function () {
  var EMAIL_COMPRAS = 'compras@starunion.com.ar';
  var BROWIX_LOGIN_URL = 'https://pro.browix.com/login';
  var WA_PHONE = '5491122759369';

  var utmSource = '';
  var utmMedium = '';
  var utmCampaign = '';
  try {
    var initParams = new URLSearchParams(window.location.search || '');
    utmSource = initParams.get('utm_source') || sessionStorage.getItem('su_utm_source') || '';
    utmMedium = initParams.get('utm_medium') || sessionStorage.getItem('su_utm_medium') || '';
    utmCampaign = initParams.get('utm_campaign') || sessionStorage.getItem('su_utm_campaign') || '';
    if (utmSource) sessionStorage.setItem('su_utm_source', utmSource);
    if (utmMedium) sessionStorage.setItem('su_utm_medium', utmMedium);
    if (utmCampaign) sessionStorage.setItem('su_utm_campaign', utmCampaign);
  } catch (e) {}

  function resolveBaseRoot() {
    var scripts = document.querySelectorAll('script[src*="starunion-b2b.js"]');
    if (scripts.length) {
      var src = scripts[0].getAttribute('src') || '';
      return src.split('assets/js/starunion-b2b.js')[0];
    }
    return '/';
  }

  function resolveRrhhFormUrl() {
    return resolveBaseRoot() + 'postulaciones/';
  }

  function resolveApiUrl() {
    return resolveBaseRoot() + 'api/cotizar.php';
  }

  function copyPlainText(text, btn, feedbackText) {
    if (!navigator.clipboard) {
      var ta = document.createElement('textarea');
      ta.value = text;
      ta.style.position = 'fixed';
      ta.style.opacity = '0';
      document.body.appendChild(ta);
      ta.select();
      try { document.execCommand('copy'); } catch (err) {}
      document.body.removeChild(ta);
    } else {
      navigator.clipboard.writeText(text).catch(function () {});
    }
    if (btn) {
      var orig = btn.getAttribute('data-orig-label') || btn.textContent;
      btn.setAttribute('data-orig-label', orig);
      btn.textContent = feedbackText || '✓ Copiado';
      setTimeout(function () {
        btn.textContent = orig;
      }, 2200);
    }
  }

  function detectPageDefaults() {
    var p = (window.location.pathname || '').toLowerCase();
    var res = { rubro: '', especialidad: '', otroDetalle: '', localidad: '' };
    if (p.indexOf('/limpieza-industrial') !== -1) {
      res.rubro = 'Plantas industriales, fábricas y centros logísticos';
    } else if (p.indexOf('/oficinas-corporativas') !== -1) {
      res.rubro = 'Oficinas corporativas';
    } else if (p.indexOf('/universidades-y-clubes') !== -1) {
      res.rubro = 'Universidades, colegios y clubes deportivos';
    } else if (p.indexOf('/consorcios') !== -1) {
      res.rubro = 'Consorcios de vivienda y grandes torres';
    } else if (p.indexOf('/clinicas-y-hospitales') !== -1) {
      res.rubro = 'Clínicas, sanatorios, hospitales y laboratorios';
    } else if (p.indexOf('/limpieza-en-altura') !== -1) {
      res.rubro = 'Servicios especiales (altura, final de obra, predios y plagas)';
      res.especialidad = '1. Lavado de naves, vidrios o cartelería en altura';
    } else if (p.indexOf('/servicios-especiales') !== -1) {
      res.rubro = 'Servicios especiales (altura, final de obra, predios y plagas)';
    } else if (p.indexOf('/grandes-superficies') !== -1) {
      res.rubro = 'Grandes superficies, aeropuertos y centros comerciales';
      res.otroDetalle = '';
    }

    if (p.indexOf('/buenos-aires-amba') !== -1) {
      res.localidad = 'AMBA';
    } else if (p.indexOf('/bahia-blanca') !== -1) {
      res.localidad = 'Bahía Blanca';
    } else if (p.indexOf('/neuquen-vaca-muerta') !== -1) {
      res.localidad = 'Neuquén';
    } else if (p.indexOf('/trelew') !== -1) {
      res.localidad = 'Trelew, Chubut';
    } else if (p.indexOf('/puerto-madryn') !== -1) {
      res.localidad = 'Puerto Madryn, Chubut';
    }
    return res;
  }

  function buildContextualWaMessage(pathname, rawHref) {
    if (rawHref) {
      try {
        var qIndex = rawHref.indexOf('text=');
        if (qIndex !== -1) {
          var rawText = decodeURIComponent(rawHref.slice(qIndex + 5).split('&')[0].replace(/\+/g, ' '));
          var lowerRaw = rawText.toLowerCase();
          if (lowerRaw.indexOf('brochure interactivo') !== -1) {
            return rawText
              .replace(/\s+sin\s+cargo/gi, '')
              .replace(/\s+B2B/gi, '')
              .trim();
          }
          if (lowerRaw.indexOf('final de obra') !== -1) {
            return 'Hola Star Union, nos interesa evaluar una propuesta de limpieza de final de obra para nuestra empresa o predio. Les comparto localidad y superficie aproximada: ';
          }
          if (lowerRaw.indexOf('espacios verdes') !== -1) {
            return 'Hola Star Union, nos interesa evaluar una propuesta de corte mecanizado y mantenimiento de grandes predios. Les comparto empresa, localidad y superficie aproximada: ';
          }
          if (lowerRaw.indexOf('control de plagas') !== -1) {
            return 'Hola Star Union, nos interesa evaluar una propuesta de fumigación certificada y control de plagas para nuestra empresa. Les comparto localidad y rubro: ';
          }
        }
      } catch (err) {}
    }

    var p = (pathname || '').toLowerCase();
    if (p.indexOf('/limpieza-industrial') !== -1) {
      return 'Hola Star Union, nos interesa evaluar una propuesta de limpieza industrial a medida para nuestra planta o centro logístico. Les comparto empresa, localidad y esquema que buscamos cubrir: ';
    }
    if (p.indexOf('/oficinas-corporativas') !== -1) {
      return 'Hola Star Union, nos interesa evaluar una propuesta de limpieza profesional a medida para nuestras oficinas o edificio corporativo. Les comparto empresa, localidad y esquema horario: ';
    }
    if (p.indexOf('/universidades-y-clubes') !== -1) {
      return 'Hola Star Union, nos interesa evaluar una propuesta de limpieza profesional a medida para nuestra institución educativa o club. Les comparto institución, localidad y esquema a cubrir: ';
    }
    if (p.indexOf('/consorcios') !== -1) {
      return 'Hola Star Union, nos interesa evaluar una propuesta de limpieza profesional para nuestro consorcio o edificio. Les comparto dirección o barrio y carga horaria buscada: ';
    }
    if (p.indexOf('/clinicas-y-hospitales') !== -1) {
      return 'Hola Star Union, nos interesa evaluar una propuesta de higiene institucional para nuestra clínica, sanatorio o laboratorio. Les comparto institución, localidad y áreas a cubrir: ';
    }
    if (p.indexOf('/limpieza-en-altura') !== -1) {
      return 'Hola Star Union, nos interesa evaluar una propuesta de limpieza de vidrios o trabajos en altura con cuadrillas propias certificadas. Les comparto edificio o planta, localidad y alcance estimado: ';
    }
    if (p.indexOf('/servicios-especiales') !== -1) {
      return 'Hola Star Union, nos interesa evaluar una propuesta de servicios especiales (altura, final de obra, predios o plagas) para nuestra empresa. Les comparto localidad y superficie aproximada: ';
    }
    if (p.indexOf('/grandes-superficies') !== -1) {
      return 'Hola Star Union, nos interesa evaluar una propuesta de limpieza profesional para grandes superficies o red de sucursales. Les comparto empresa, localidades y esquema buscado: ';
    }
    if (p.indexOf('/cobertura-y-operaciones-multi-sede') !== -1 || p.indexOf('/cobertura-regional-unificada') !== -1) {
      return 'Hola Star Union, nos interesa evaluar una propuesta de limpieza multi-sede para nuestra organización. Les comparto empresa y localidades donde operamos: ';
    }
    if (p.indexOf('/buenos-aires-amba') !== -1) {
      return 'Hola Star Union, nos interesa evaluar una propuesta de limpieza profesional a medida en CABA o Gran Buenos Aires. Les comparto empresa, rubro y esquema buscado: ';
    }
    if (p.indexOf('/bahia-blanca') !== -1) {
      return 'Hola Star Union, nos interesa evaluar una propuesta de limpieza profesional a medida para nuestras instalaciones en Bahía Blanca. Les comparto empresa, rubro y carga horaria buscada: ';
    }
    if (p.indexOf('/neuquen-vaca-muerta') !== -1) {
      return 'Hola Star Union, nos interesa evaluar una propuesta de limpieza profesional a medida para nuestras instalaciones en Neuquén / Vaca Muerta. Les comparto empresa, rubro y esquema buscado: ';
    }
    if (p.indexOf('/trelew') !== -1) {
      return 'Hola Star Union, nos interesa evaluar una propuesta de limpieza profesional a medida para nuestras instalaciones en Trelew. Les comparto empresa, rubro y carga horaria buscada: ';
    }
    if (p.indexOf('/puerto-madryn') !== -1) {
      return 'Hola Star Union, nos interesa evaluar una propuesta de limpieza profesional a medida para nuestras instalaciones en Puerto Madryn. Les comparto empresa, rubro y carga horaria buscada: ';
    }
    if (p.indexOf('/la-empresa') !== -1) {
      return 'Hola Star Union, nos interesa coordinar un relevamiento técnico y evaluar una propuesta a medida para nuestra organización. Les comparto empresa, localidad y rubro: ';
    }
    if (p.indexOf('/certificacion-iso') !== -1) {
      return 'Hola Star Union, nos interesa evaluar una propuesta de limpieza profesional bajo Sistema de Gestión certificado ISO 9001:2015. Les comparto empresa, localidad y alcance buscado: ';
    }
    if (p.indexOf('/licitaciones-y-pliegos') !== -1) {
      return 'Hola Star Union, les escribo desde Compras para invitarlos a participar en una licitación o coordinar visita técnica. Les comparto empresa y localidad: ';
    }
    return 'Hola Star Union, nos interesa evaluar una propuesta de limpieza profesional a medida para nuestra organización. Les comparto empresa, localidad y esquema que buscamos cubrir: ';
  }

  function buildWaEndpoint(msg) {
    return 'https://api.whatsapp.com/send?phone=' + WA_PHONE + '&text=' + encodeURIComponent(msg);
  }

  function injectGlobalUxStyles() {
    if (document.getElementById('su-b2b-ux-styles')) return;
    var st = document.createElement('style');
    st.id = 'su-b2b-ux-styles';
    st.textContent = [
      'body.su-overlay-active { overflow: hidden !important; }',
      'body.su-overlay-active .su-wa-floating-btn, body.su-input-focused .su-wa-floating-btn { opacity: 0 !important; pointer-events: none !important; transform: translateY(10px) !important; }',
      '@media (max-width: 639px) {',
      '  .su-wa-floating-btn { padding: 12px !important; width: 48px !important; height: 48px !important; justify-content: center !important; bottom: 14px !important; right: 14px !important; box-shadow: 0 10px 24px rgba(3,88,45,0.28) !important; }',
      '  .su-wa-floating-btn span { display: none !important; }',
      '}',
      '#su-wizard-backdrop {',
      '  display: none; position: fixed; inset: 0; z-index: 9990;',
      '  background: rgba(15, 23, 42, 0.46);',
      '  backdrop-filter: blur(6px); -webkit-backdrop-filter: blur(6px);',
      '  align-items: center; justify-content: center; padding: 12px;',
      '}',
      '#su-wizard-backdrop.is-open { display: flex; animation: suFadeBackdrop 0.18s ease-out; }',
      '@keyframes suFadeBackdrop { from { opacity: 0; } to { opacity: 1; } }',
      '#su-wizard-card {',
      '  background: rgba(255, 255, 255, 0.98); width: 100%; max-width: 540px; max-height: 90vh;',
      '  border-radius: 20px; box-shadow: 0 28px 60px -12px rgba(0,0,0,0.32);',
      '  border: 1px solid rgba(229,231,235,0.95); border-top: 4px solid #03582d;',
      '  display: flex; flex-direction: column; overflow: hidden; font-family: "Open Sans", sans-serif;',
      '}',
      '.su-wiz-body { padding: 20px 22px 22px; overflow-y: auto; -webkit-overflow-scrolling: touch; }',
      '@media (max-width: 639px) {',
      '  #su-wizard-backdrop { padding: 8px; align-items: center; }',
      '  #su-wizard-card { max-height: 92vh; border-radius: 18px; }',
      '  .su-wiz-body { padding: 15px 15px 16px; }',
      '  .su-choice-btn { padding: 10px 12px; min-height: 44px; font-size: 13px; }',
      '  .su-pill-opt { padding: 7px 8px; min-height: 38px; font-size: 12px; }',
      '}',
      '.su-choice-btn {',
      '  width: 100%; text-align: left; background: #f9fafb; border: 1.5px solid #e5e7eb;',
      '  border-radius: 12px; padding: 12px 14px; font-size: 13.5px; font-weight: 700; color: #111827;',
      '  display: flex; align-items: center; justify-content: space-between; gap: 10px;',
      '  cursor: pointer; transition: all 0.14s ease; font-family: "Open Sans", sans-serif; min-height: 48px;',
      '}',
      '.su-choice-btn:hover { border-color: #03582d; background: #f4f7f5; color: #03582d; }',
      '.su-choice-btn.is-selected { border-color: #03582d; background: #eef6f1; color: #03582d; box-shadow: 0 0 0 1px #03582d; }',
      '.su-pill-opt {',
      '  text-align: center; background: #ffffff; border: 1.5px solid #d1d5db; border-radius: 10px;',
      '  padding: 9px 10px; font-size: 12.5px; font-weight: 700; color: #1f2937; cursor: pointer;',
      '  transition: all 0.14s ease; font-family: "Open Sans", sans-serif; min-height: 42px; display:flex; align-items:center; justify-content:center;',
      '}',
      '.su-pill-opt:hover { border-color: #03582d; color: #03582d; }',
      '.su-pill-opt.is-selected { background: #03582d; border-color: #03582d; color: #ffffff; }',
      '.su-wiz-input {',
      '  width: 100%; background: #ffffff; border: 1.5px solid #d1d5db; border-radius: 10px;',
      '  padding: 10px 13px; font-size: 16px; color: #111827; outline: none; font-family: "Open Sans", sans-serif;',
      '}',
      '@media (min-width: 640px) { .su-wiz-input { font-size: 14px; } }',
      '.su-wiz-input:focus { border-color: #03582d; box-shadow: 0 0 0 3px rgba(3,88,45,0.1); }'
    ].join('\n');
    document.head.appendChild(st);
  }

  var CLOUD_COTIZADOR_API = 'https://script.google.com/macros/s/AKfycbwnBTLtcf1mTQbfpLOmP2IcxTx4E3AJB7RGtimwDLHj7KCKYB8jF2g6hg6ajfHWVYqUPA/exec';

  function resolveCotizarLandingUrl(opts) {
    opts = opts || {};
    var defaults = detectPageDefaults();
    var rubro = opts.rubro || defaults.rubro || '';
    var esp = opts.especialidad || (!opts.rubro && defaults.especialidad) || '';
    var otro = opts.otroDetalle || (!opts.rubro && defaults.otroDetalle) || '';
    var loc = opts.localidad || defaults.localidad || '';
    var qp = [];
    if (rubro) qp.push('rubro=' + encodeURIComponent(rubro));
    if (esp) qp.push('especialidad=' + encodeURIComponent(esp));
    if (otro) qp.push('otro=' + encodeURIComponent(otro));
    if (loc) qp.push('localidad=' + encodeURIComponent(loc));
    qp.push('origen=' + encodeURIComponent(window.location.pathname || '/'));
    if (utmSource) qp.push('utm_source=' + encodeURIComponent(utmSource));
    if (utmMedium) qp.push('utm_medium=' + encodeURIComponent(utmMedium));
    if (utmCampaign) qp.push('utm_campaign=' + encodeURIComponent(utmCampaign));
    return resolveBaseRoot() + 'cotizar/' + (qp.length ? '?' + qp.join('&') : '');
  }

  function submitPayloadToApi(payload, onSuccess, onError) {
    window.dataLayer = window.dataLayer || [];
    var isStagingHost = window.location.hostname.indexOf('wajntraub.ar') !== -1 ||
                        window.location.hostname === 'localhost' ||
                        window.location.hostname === '127.0.0.1';

    var cloudBody = {
      tipo_solicitud: 'cotizacion',
      entorno: isStagingHost ? 'staging' : 'produccion',
      empresa: payload.empresa || '',
      nombre: payload.nombre || '',
      email: payload.email || '',
      telefono: payload.telefono || '',
      rubro: payload.otro_rubro_detalle ? ('Otro: ' + payload.otro_rubro_detalle) : (payload.tipo_organizacion || ''),
      alcance: payload.especialidad_requerida || payload.cantidad_personas || '',
      horas_dia: payload.escala_especial || payload.cantidad_horas || '',
      dias_semana: payload.dias_servicio || '',
      localidad: payload.ubicacion || '',
      sedes_adicionales: payload.sedes_adicionales || '',
      comentarios: payload.escala || '',
      origen_pagina: payload.pagina_origen || window.location.pathname,
      canal_origen: 'Sitio web Star Union',
      utm_source: utmSource,
      utm_medium: utmMedium,
      utm_campaign: utmCampaign,
      website_url: payload.website_hp || ''
    };

    fetch(CLOUD_COTIZADOR_API, {
      method: 'POST',
      headers: { 'Content-Type': 'text/plain;charset=utf-8' },
      body: JSON.stringify(cloudBody)
    })
      .then(function (res) { return res.json(); })
      .then(function (j) {
        if (j && j.ok) {
          onSuccess(j);
        } else {
          throw new Error((j && j.error) || 'Error de validación');
        }
      })
      .catch(function () {
        onError();
      });
  }

  function fireQualifiedLeadEvents(payload, isMultiSede) {
    window.dataLayer = window.dataLayer || [];
    window.dataLayer.push({
      event: 'lead_b2b_calificado_starunion',
      b2b_vertical: payload.tipo_organizacion,
      b2b_specialty: payload.especialidad_requerida || 'abono_regular',
      b2b_headcount: payload.cantidad_personas || 'especial',
      b2b_hours: payload.cantidad_horas || payload.escala_especial,
      b2b_location: payload.ubicacion,
      b2b_multisede: isMultiSede ? 'si' : 'no'
    });
    window.dataLayer.push({
      event: 'generate_lead',
      lead_type: 'b2b_cotizador',
      b2b_vertical: payload.tipo_organizacion,
      b2b_location: payload.ubicacion,
      b2b_multisede: isMultiSede ? 'si' : 'no'
    });
    if (typeof window.gtag === 'function') {
      window.gtag('event', 'lead_b2b_calificado_starunion', {
        event_category: 'B2B_Form',
        b2b_vertical: payload.tipo_organizacion,
        b2b_specialty: payload.especialidad_requerida || 'abono_regular',
        b2b_headcount: payload.cantidad_personas || 'especial',
        b2b_hours: payload.cantidad_horas || payload.escala_especial || '',
        b2b_location: payload.ubicacion || '',
        b2b_multisede: isMultiSede ? 'si' : 'no'
      });
      window.gtag('event', 'generate_lead', {
        lead_type: 'b2b_cotizador',
        b2b_vertical: payload.tipo_organizacion,
        b2b_location: payload.ubicacion || '',
        b2b_multisede: isMultiSede ? 'si' : 'no'
      });
    }
  }

  // Controlador único del menú móvil (hamburguesa <-> cruz, teclado Escape, clic fuera y clic en enlaces)
  function initMobileNavDrawer() {
    var btn = document.getElementById('mobile-nav-toggle');
    var drawer = document.getElementById('mobile-nav-drawer');
    if (!btn || !drawer) return;

    var openIcon = btn.querySelector('[data-icon="open"]');
    var closeIcon = btn.querySelector('[data-icon="close"]');

    function setOpen(isOpen) {
      drawer.classList.toggle('hidden', !isOpen);
      if (openIcon) openIcon.classList.toggle('hidden', isOpen);
      if (closeIcon) closeIcon.classList.toggle('hidden', !isOpen);
      btn.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
      btn.setAttribute('aria-label', isOpen ? 'Cerrar menú de navegación' : 'Abrir menú de navegación');
    }

    btn.addEventListener('click', function (e) {
      e.stopPropagation();
      setOpen(drawer.classList.contains('hidden'));
    });

    drawer.querySelectorAll('a, button').forEach(function (el) {
      el.addEventListener('click', function () {
        setOpen(false);
      });
    });

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && !drawer.classList.contains('hidden')) {
        setOpen(false);
        btn.focus();
      }
    });

    document.addEventListener('click', function (e) {
      if (drawer.classList.contains('hidden')) return;
      var header = btn.closest('header');
      if (header && !header.contains(e.target)) {
        setOpen(false);
      }
    });

    setOpen(false);
  }

  document.addEventListener('DOMContentLoaded', function () {
    injectGlobalUxStyles();
    initMobileNavDrawer();

    // Marcar botón flotante de WhatsApp para compactarlo en celular, ocultarlo cuando el cotizador/inputs están activos y retrasarlo en escritorio hasta scrollear 220px
    document.querySelectorAll('a.fixed[href*="whatsapp"], a.fixed[href*="wa.me"], a.fixed[href="#atencion-whatsapp"]').forEach(function (el) {
      el.classList.add('su-wa-floating-btn');
      el.style.transition = 'opacity .2s ease, transform .2s ease';
    });
    function updateWaDesktopVisibility() {
      var isDesktop = window.innerWidth >= 1024;
      var show = !isDesktop || (window.scrollY || document.documentElement.scrollTop || 0) > 220;
      document.querySelectorAll('.su-wa-floating-btn').forEach(function (el) {
        if (isDesktop) {
          el.style.opacity = show ? '1' : '0';
          el.style.pointerEvents = show ? 'auto' : 'none';
          el.style.transform = show ? 'translateY(0)' : 'translateY(8px)';
        } else {
          el.style.opacity = '';
          el.style.pointerEvents = '';
          el.style.transform = '';
        }
      });
    }
    window.addEventListener('scroll', updateWaDesktopVisibility, { passive: true });
    window.addEventListener('resize', updateWaDesktopVisibility, { passive: true });
    updateWaDesktopVisibility();

    // Tracking GA4 unificado para todos los enlaces de verificación ISO 9001 (sin UTMs internos)
    document.querySelectorAll('a[href*="starunion.com.ar/iso9001"]').forEach(function (isoLink) {
      isoLink.addEventListener('click', function () {
        if (typeof window.gtag === 'function') {
          window.gtag('event', 'click_iso_certipedia', {
            page_path: window.location.pathname
          });
        }
      });
    });

    document.addEventListener('focusin', function (e) {
      if (e.target && (e.target.tagName === 'INPUT' || e.target.tagName === 'SELECT' || e.target.tagName === 'TEXTAREA')) {
        document.body.classList.add('su-input-focused');
      }
    });
    document.addEventListener('focusout', function () {
      setTimeout(function () {
        var ae = document.activeElement;
        if (!ae || (ae.tagName !== 'INPUT' && ae.tagName !== 'SELECT' && ae.tagName !== 'TEXTAREA')) {
          document.body.classList.remove('su-input-focused');
        }
      }, 150);
    });

    // Disparadores del Cotizador Guiado Paso a Paso (/cotizar/) con contexto de rubro y página de origen
    document.querySelectorAll('[data-open-cotizador], a[href="#cotizar-form"], a[href="#formulario-cotizacion"]').forEach(function (trigger) {
      trigger.addEventListener('click', function (e) {
        e.preventDefault();
        var rubroAttr = trigger.getAttribute('data-rubro') || '';
        var locAttr = trigger.getAttribute('data-localidad') || '';
        window.location.href = resolveCotizarLandingUrl({ rubro: rubroAttr, localidad: locAttr });
      });
    });

    if (window.location.search && window.location.search.indexOf('cotizar=1') !== -1) {
      window.location.href = resolveCotizarLandingUrl();
    }

    // Anclas a #contacto (deslizar suave a la sección de datos y formulario inferior)
    document.querySelectorAll('a[href="#contacto"]').forEach(function (anchor) {
      anchor.addEventListener('click', function (e) {
        var targetEl = document.getElementById('contacto');
        if (!targetEl) return;
        e.preventDefault();
        var mobileDrawer = document.getElementById('mobile-nav-drawer');
        if (mobileDrawer && !mobileDrawer.classList.contains('hidden')) {
          mobileDrawer.classList.add('hidden');
        }
        targetEl.scrollIntoView({ behavior: 'smooth', block: 'start' });
      });
    });

    // Formularios completos embebidos al pie (#contacto)
    var b2bForms = document.querySelectorAll('.js-b2b-quote-form');

    b2bForms.forEach(function (form) {
      var tipoSelect = form.querySelector('[name="tipo_organizacion"]');
      var otroWrap = form.querySelector('.js-otro-rubro-wrap');
      var otroInput = form.querySelector('[name="otro_rubro_detalle"]');
      var regularWrap = form.querySelector('.js-regular-dotacion-wrap');
      var especialWrap = form.querySelector('.js-especial-servicio-wrap');
      var especialidadSelect = form.querySelector('[name="especialidad_requerida"]');
      var escalaEspecialInput = form.querySelector('[name="escala_especial"]');
      var personasSelect = form.querySelector('[name="cantidad_personas"]');
      var horasSelect = form.querySelector('[name="cantidad_horas"]');
      var diasSelect = form.querySelector('[name="dias_servicio"]');
      var warningBox = form.querySelector('.b2b-warning-alert');
      var submitBtn = form.querySelector('button[type="submit"]');

      var addSedeBtn = form.querySelector('.js-add-sede-btn');
      var sedesList = form.querySelector('.js-multi-sede-list');

      if (addSedeBtn && sedesList) {
        addSedeBtn.addEventListener('click', function () {
          var count = sedesList.querySelectorAll('.js-sede-extra-row').length;
          if (count >= 6) return;
          var row = document.createElement('div');
          row.className = 'js-sede-extra-row grid grid-cols-1 sm:grid-cols-12 gap-2 pt-2 items-center';
          row.innerHTML = [
            '<input type="text" placeholder="Sede adicional (localidad / dirección)" class="js-sede-loc sm:col-span-6 w-full bg-white border border-gray-300 rounded-lg px-3 py-2 text-xs focus:border-brand outline-none">',
            '<input type="text" placeholder="Dotación u horario estimado en esa sede" class="js-sede-dot sm:col-span-5 w-full bg-white border border-gray-300 rounded-lg px-3 py-2 text-xs focus:border-brand outline-none">',
            '<button type="button" title="Quitar sede" class="js-remove-sede sm:col-span-1 text-gray-400 hover:text-gray-800 font-bold text-sm py-1 cursor-pointer">✕</button>'
          ].join('');
          row.querySelector('.js-remove-sede').addEventListener('click', function () {
            row.remove();
          });
          sedesList.appendChild(row);
        });
      }

      function evaluateFormState() {
        var val = tipoSelect ? tipoSelect.value : '';
        var horasVal = horasSelect ? horasSelect.value : '';
        var espVal = especialidadSelect ? especialidadSelect.value : '';
        var isEspecial = val.indexOf('Servicios especiales') !== -1;

        if (otroWrap && otroInput) {
          if (val === 'Otro rubro o establecimiento (especificar)') {
            otroWrap.classList.remove('hidden');
            otroInput.required = true;
          } else {
            otroWrap.classList.add('hidden');
            otroInput.required = false;
            otroInput.value = '';
          }
        }

        if (regularWrap && especialWrap) {
          if (isEspecial) {
            regularWrap.classList.add('hidden');
            especialWrap.classList.remove('hidden');
            if (personasSelect) personasSelect.required = false;
            if (horasSelect) horasSelect.required = false;
            if (diasSelect) diasSelect.required = false;
            if (especialidadSelect) especialidadSelect.required = true;
            if (escalaEspecialInput) escalaEspecialInput.required = true;
          } else {
            regularWrap.classList.remove('hidden');
            especialWrap.classList.add('hidden');
            if (personasSelect) personasSelect.required = true;
            if (horasSelect) horasSelect.required = true;
            if (diasSelect) diasSelect.required = true;
            if (especialidadSelect) {
              especialidadSelect.required = false;
              especialidadSelect.value = '';
            }
            if (escalaEspecialInput) {
              escalaEspecialInput.required = false;
              escalaEspecialInput.value = '';
            }
          }
        }

        var blockedMsg = '';
        if (val.indexOf('NO_CALIFICA') === 0) {
          blockedMsg = 'Star Union S.R.L. presta servicios exclusivos para empresas, industrias, edificios corporativos, consorcios e instituciones.';
        } else if (!isEspecial && horasVal.indexOf('NO_CALIFICA') === 0) {
          blockedMsg = 'Nuestros esquemas corporativos se organizan en jornada completa (8 hs) o jornada reducida (4 hs).';
        } else if (isEspecial && espVal.indexOf('NO_CALIFICA') === 0) {
          blockedMsg = 'Nuestra división de Servicios Especiales opera en forma exclusiva para plantas industriales, edificios corporativos, grandes predios y centros comerciales.';
        }

        if (warningBox) {
          if (blockedMsg) {
            warningBox.textContent = blockedMsg;
            warningBox.classList.remove('hidden');
            warningBox.style.display = 'block';
            if (submitBtn) {
              submitBtn.disabled = true;
              submitBtn.style.opacity = '0.45';
              submitBtn.style.cursor = 'not-allowed';
            }
          } else {
            warningBox.classList.add('hidden');
            warningBox.style.display = 'none';
            if (submitBtn) {
              submitBtn.disabled = false;
              submitBtn.style.opacity = '1';
              submitBtn.style.cursor = 'pointer';
            }
          }
        }
      }

      if (tipoSelect) tipoSelect.addEventListener('change', evaluateFormState);
      if (horasSelect) horasSelect.addEventListener('change', evaluateFormState);
      if (especialidadSelect) especialidadSelect.addEventListener('change', evaluateFormState);
      evaluateFormState();

      form.addEventListener('submit', function (e) {
        e.preventDefault();

        var empresa = (form.querySelector('[name="empresa"]')?.value || '').trim();
        var nombre = (form.querySelector('[name="nombre"]')?.value || '').trim();
        var emailInput = form.querySelector('[name="email"]');
        var telInput = form.querySelector('[name="telefono"]');
        var legacyCargo = form.querySelector('[name="cargo"]');

        var email = (emailInput ? emailInput.value : (legacyCargo ? legacyCargo.value : '')).trim();
        var telefono = (telInput ? telInput.value : '').trim();

        var tipoBase = form.querySelector('[name="tipo_organizacion"]')?.value || '';
        var otroDetalle = (form.querySelector('[name="otro_rubro_detalle"]')?.value || '').trim();
        var especialidad = (form.querySelector('[name="especialidad_requerida"]')?.value || '').trim();
        var escalaEspecial = (form.querySelector('[name="escala_especial"]')?.value || '').trim();
        var cantidadPersonas = (form.querySelector('[name="cantidad_personas"]')?.value || '').trim();
        var cantidadHoras = (form.querySelector('[name="cantidad_horas"]')?.value || '').trim();
        var diasServicio = (form.querySelector('[name="dias_servicio"]')?.value || '').trim();
        var ubicacion = (form.querySelector('[name="ubicacion"]')?.value || '').trim();
        var observaciones = (form.querySelector('[name="escala"]')?.value || form.querySelector('[name="mensaje"]')?.value || '').trim();
        var hp = (form.querySelector('[name="website_hp"]')?.value || '').trim();

        if (
          !tipoBase ||
          tipoBase.indexOf('NO_CALIFICA') === 0 ||
          cantidadHoras.indexOf('NO_CALIFICA') === 0 ||
          especialidad.indexOf('NO_CALIFICA') === 0
        ) {
          evaluateFormState();
          return;
        }

        var sedesExtras = [];
        if (sedesList) {
          sedesList.querySelectorAll('.js-sede-extra-row').forEach(function (r) {
            var loc = (r.querySelector('.js-sede-loc')?.value || '').trim();
            var dot = (r.querySelector('.js-sede-dot')?.value || '').trim();
            if (loc || dot) {
              sedesExtras.push(loc + (dot ? ' (' + dot + ')' : ''));
            }
          });
        }

        var payload = {
          empresa: empresa,
          nombre: nombre,
          email: email,
          telefono: telefono,
          tipo_organizacion: tipoBase,
          otro_rubro_detalle: otroDetalle,
          especialidad_requerida: especialidad,
          escala_especial: escalaEspecial,
          cantidad_personas: cantidadPersonas,
          cantidad_horas: cantidadHoras,
          dias_servicio: diasServicio,
          ubicacion: ubicacion,
          sedes_adicionales: sedesExtras.join(' | '),
          escala: observaciones,
          pagina_origen: window.location.pathname,
          website_hp: hp
        };

        var origBtnText = submitBtn ? submitBtn.textContent : '';
        if (submitBtn) {
          submitBtn.disabled = true;
          submitBtn.textContent = 'Enviando solicitud a Comercial...';
        }

        submitPayloadToApi(
          payload,
          function (resData) {
            fireQualifiedLeadEvents(payload, sedesExtras.length > 0);
            var cNom2 = nombre.replace(/[,\s]+$/, '').trim().replace(/</g, '&lt;');
            var cEmp2 = empresa.replace(/[,\s]+$/, '').trim().replace(/</g, '&lt;');
            var h4Txt = (cEmp2 && cEmp2.toLowerCase() !== cNom2.toLowerCase())
              ? ('Gracias, ' + cNom2 + '. Registramos la solicitud de ' + cEmp2 + '.')
              : ('Gracias, ' + cNom2 + '. Registramos tu solicitud comercial.');
            var previewBtn = (resData && resData.preview_url)
              ? '<div class="pt-1"><a href="' + resData.preview_url + '" target="_blank" rel="noopener noreferrer" class="text-xs font-extrabold text-brand underline">Ver comprobante estructurado de la solicitud ↗</a></div>'
              : '';
            var confirmBox = document.createElement('div');
            confirmBox.className = 'bg-white border border-gray-200 border-t-4 border-t-brand rounded-2xl p-6 text-left space-y-3 shadow-sm';
            confirmBox.innerHTML = [
              '<div class="inline-flex items-center gap-2 bg-[#eef6f1] text-brand text-xs font-extrabold uppercase tracking-wider px-3 py-1 rounded-full">',
                '✓ Solicitud recibida',
              '</div>',
              '<h4 class="text-lg font-extrabold text-[#000000]">' + h4Txt + '</h4>',
              '<p class="text-sm text-[#676b67] leading-relaxed">',
                'Dirección Comercial analizará el requerimiento y responderá en forma directa a <strong class="text-[#000000]">' + email.replace(/</g, '&lt;') + '</strong> o al <strong class="text-[#000000]">' + telefono.replace(/</g, '&lt;') + '</strong>.',
              '</p>',
              previewBtn,
              '<div class="pt-2 border-t border-gray-200 text-xs text-[#676b67] flex flex-wrap items-center justify-between gap-2">',
                '<span>Correo comercial: <strong class="text-brand">contacto@starunion.com.ar</strong></span>',
                '<span>Base operativa Guaminí 5667 (C1439HAW), CABA · ISO 9001:2015</span>',
              '</div>'
            ].join('');
            form.replaceWith(confirmBox);
          },
          function () {
            if (submitBtn) {
              submitBtn.disabled = false;
              submitBtn.textContent = origBtnText;
            }
            if (warningBox) {
              warningBox.textContent = 'No pudimos registrar el envío en este instante. Por favor intentá otra vez o escribinos a contacto@starunion.com.ar.';
              warningBox.classList.remove('hidden');
              warningBox.style.display = 'block';
            }
          }
        );
      });
    });
  });

  // Modal de derivación de las 3 puertas en WhatsApp
  document.addEventListener('DOMContentLoaded', function () {
    var waLinks = document.querySelectorAll('a[href*="api.whatsapp.com"], a[href*="wa.me"], a[data-wa-trigger="1"]');
    if (!waLinks.length) return;

    var modal = document.getElementById('su-wa-filter-modal');
    function resetModalToMain() {
      var mainView = document.getElementById('su-wa-main-view');
      var comprasView = document.getElementById('su-wa-compras-view');
      if (mainView) mainView.style.display = 'block';
      if (comprasView) comprasView.style.display = 'none';
    }
    function closeModal() {
      if (modal) modal.style.display = 'none';
      document.body.classList.remove('su-overlay-active');
      resetModalToMain();
    }

    if (!modal) {
      modal = document.createElement('div');
      modal.id = 'su-wa-filter-modal';
      modal.style.cssText = 'display:none;position:fixed;inset:0;z-index:9999;background:rgba(15,23,42,0.48);backdrop-filter:blur(5px);-webkit-backdrop-filter:blur(5px);align-items:center;justify-content:center;padding:16px;';
      modal.innerHTML = [
        "<div role='dialog' aria-modal='true' style='background:#ffffff;max-width:440px;width:100%;border-radius:18px;padding:24px;box-shadow:0 24px 48px rgba(0,0,0,0.24);border-top:4px solid #03582d;font-family:\"Open Sans\",sans-serif;'>",
          "<div style='display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;'>",
            "<span style='font-size:11px;font-weight:800;text-transform:uppercase;color:#03582d;letter-spacing:0.06em;'>Atención directa · Star Union</span>",
            "<button type='button' id='su-wa-close' aria-label='Cerrar ventana' style='background:none;border:none;font-size:18px;line-height:1;cursor:pointer;color:#6b7280;padding:4px;'>✕</button>",
          "</div>",

          "<div id='su-wa-main-view'>",
            "<h3 style='font-size:18px;font-weight:800;color:#000000;margin:0 0 6px 0;line-height:1.25;'>¿Con qué área necesitás comunicarte?</h3>",
            "<p style='font-size:13px;color:#4b5563;margin:0 0 16px 0;line-height:1.45;'>Seleccioná una opción para derivarte con el canal correspondiente en una pestaña nueva:</p>",
            "<div style='display:flex;flex-direction:column;gap:10px;'>",
              "<a id='su-wa-go-b2b' href='#' target='_blank' rel='noopener noreferrer' style='display:block;background:#03582d;color:#ffffff;padding:14px 16px;border-radius:10px;text-decoration:none;border:1px solid #03582d;transition:background 0.15s;'>",
                "<span style='display:flex;align-items:center;justify-content:space-between;font-weight:800;font-size:13.5px;'>",
                  "<span>Solicitar cotización para mi empresa o institución</span>",
                  "<svg width='15' height='15' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'><path d='M9 5l7 7-7 7'/></svg>",
                "</span>",
                "<span style='display:block;font-size:11.5px;font-weight:400;color:rgba(255,255,255,0.88);margin-top:3px;'>Exclusivo empresas, industrias, instituciones y consorcios (sin viviendas particulares).</span>",
              "</a>",

              "<a id='su-wa-go-rrhh' href='" + resolveRrhhFormUrl() + "' target='_blank' rel='noopener noreferrer' style='display:flex;align-items:center;justify-content:space-between;background:#f9fafb;color:#111827;font-weight:700;font-size:13px;padding:12px 16px;border-radius:10px;border:1px solid #d1d5db;text-decoration:none;'>",
                "<span>Busco trabajo / Cargar CV en Recursos Humanos</span>",
                "<svg width='14' height='14' viewBox='0 0 24 24' fill='none' stroke='#03582d' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'><path d='M9 5l7 7-7 7'/></svg>",
              "</a>",

              "<a id='su-wa-go-browix' href='" + BROWIX_LOGIN_URL + "' target='_blank' rel='noopener noreferrer' style='display:flex;align-items:center;justify-content:space-between;background:#ffffff;color:#374151;font-weight:700;font-size:13px;padding:11px 16px;border-radius:10px;border:1px solid #e5e7eb;text-decoration:none;'>",
                "<span>Soy parte de Star Union. Acceso empleados</span>",
                "<svg width='14' height='14' viewBox='0 0 24 24' fill='none' stroke='#6b7280' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'><path d='M7 17L17 7M9 7h8v8'/></svg>",
              "</a>",

              "<button type='button' id='su-wa-open-compras' style='display:flex;align-items:center;justify-content:space-between;width:100%;text-align:left;background:#ffffff;color:#374151;font-weight:700;font-size:13px;padding:12px 16px;border-radius:10px;border:1px solid #e5e7eb;cursor:pointer;font-family:\"Open Sans\",sans-serif;'>",
                "<span>Soy proveedor de insumos o servicios</span>",
                "<svg width='14' height='14' viewBox='0 0 24 24' fill='none' stroke='#6b7280' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'><path d='M9 5l7 7-7 7'/></svg>",
              "</button>",
            "</div>",
          "</div>",

          "<div id='su-wa-compras-view' style='display:none;'>",
            "<button type='button' id='su-wa-back-main' style='display:inline-flex;align-items:center;gap:5px;background:none;border:none;padding:0;margin:0 0 12px 0;font-size:12px;font-weight:700;color:#03582d;cursor:pointer;font-family:\"Open Sans\",sans-serif;'><svg width='13' height='13' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'><path d='M15 19l-7-7 7-7'/></svg><span>Volver</span></button>",
            "<h3 style='font-size:17px;font-weight:800;color:#000000;margin:0 0 8px 0;line-height:1.3;'>Recepción de propuestas de proveedores</h3>",
            "<p style='font-size:13px;color:#374151;margin:0 0 14px 0;line-height:1.5;'>Copiá la casilla de Compras y envianos tu presentación o catálogo por correo:</p>",
            "<div style='display:flex;align-items:center;justify-content:space-between;gap:10px;background:#f9fafb;border:1px solid #d1d5db;border-radius:10px;padding:11px 14px;'>",
              "<span style='font-weight:800;color:#000000;font-size:13.5px;user-select:all;'>" + EMAIL_COMPRAS + "</span>",
              "<button type='button' id='su-copy-compras-btn' style='background:#03582d;border:none;border-radius:8px;padding:7px 12px;font-size:12px;font-weight:700;cursor:pointer;color:#ffffff;font-family:\"Open Sans\",sans-serif;white-space:nowrap;'>Copiar correo</button>",
            "</div>",
          "</div>",
        "</div>"
      ].join('');
      document.body.appendChild(modal);

      document.getElementById('su-wa-close').addEventListener('click', closeModal);
      modal.addEventListener('click', function (e) {
        if (e.target === modal) closeModal();
      });
      document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape' && modal.style.display === 'flex') closeModal();
      });

      document.getElementById('su-wa-go-b2b').addEventListener('click', function () {
        if (typeof window.gtag === 'function') {
          window.gtag('event', 'contacto_wa_empresa_b2b', {
            event_category: 'B2B_Lead',
            source_page: window.location.pathname
          });
        }
        try {
          var isStagingWa = window.location.hostname.indexOf('wajntraub.ar') !== -1 ||
                            window.location.hostname === 'localhost' ||
                            window.location.hostname === '127.0.0.1';
          var dflt = detectPageDefaults();
          fetch(CLOUD_COTIZADOR_API, {
            method: 'POST',
            headers: { 'Content-Type': 'text/plain;charset=utf-8' },
            body: JSON.stringify({
              tipo_solicitud: 'derivacion_whatsapp',
              entorno: isStagingWa ? 'staging' : 'produccion',
              empresa: 'Clic WhatsApp B2B',
              nombre: 'Vía botón WhatsApp web',
              rubro: dflt.rubro || 'Consulta corporativa',
              localidad: dflt.localidad || 'A confirmar',
              origen_pagina: window.location.pathname || '/',
              utm_source: utmSource || '',
              utm_medium: utmMedium || '',
              utm_campaign: utmCampaign || ''
            }),
            keepalive: true
          }).catch(function () {});
        } catch (err) {}
        closeModal();
      });

      document.getElementById('su-wa-go-rrhh').addEventListener('click', function () {
        if (typeof window.gtag === 'function') {
          window.gtag('event', 'salida_rrhh_form', { ubicacion: 'modal_whatsapp' });
        }
        closeModal();
      });

      document.getElementById('su-wa-open-compras').addEventListener('click', function () {
        document.getElementById('su-wa-main-view').style.display = 'none';
        document.getElementById('su-wa-compras-view').style.display = 'block';
      });

      document.getElementById('su-wa-back-main').addEventListener('click', function () {
        resetModalToMain();
      });

      document.getElementById('su-copy-compras-btn').addEventListener('click', function () {
        copyPlainText(EMAIL_COMPRAS, this, '✓ Copiado');
      });
    }

    waLinks.forEach(function (link) {
      if (link.id === 'su-wa-go-b2b') return;
      var origHref = link.getAttribute('href') || '';
      if (origHref && origHref !== '#atencion-whatsapp') {
        link.setAttribute('data-wa-orig-href', origHref);
        if (link.id !== 'vBtnWa') {
          link.setAttribute('href', '#atencion-whatsapp');
          link.removeAttribute('target');
        }
      }

      link.addEventListener('click', function (e) {
        e.preventDefault();
        var currentDynamicHref = link.id === 'vBtnWa'
          ? (link.getAttribute('href') || link.getAttribute('data-wa-orig-href') || '')
          : (link.getAttribute('data-wa-orig-href') || '');
        var cleanMsg = buildContextualWaMessage(window.location.pathname, currentDynamicHref);
        var finalUrl = buildWaEndpoint(cleanMsg);
        var b2bBtn = document.getElementById('su-wa-go-b2b');
        if (b2bBtn) b2bBtn.setAttribute('href', finalUrl);
        resetModalToMain();
        document.body.classList.add('su-overlay-active');
        modal.style.display = 'flex';
      });
    });

    // Fachada limpia para videos institucionales (inyecta <video> + <track> al clic)
    function bindVideoGaEvents(videoEl) {
      var videoId = videoEl.getAttribute('data-ga-video') || 'video_institucional_35s';
      var firedPlay = false;
      var fired50 = false;
      var firedEnd = false;
      function sendVideoEv(evName) {
        if (typeof window.gtag === 'function') {
          window.gtag('event', evName, {
            video_id: videoId,
            page_path: window.location.pathname
          });
        }
      }
      videoEl.addEventListener('play', function () {
        if (firedPlay) return;
        firedPlay = true;
        sendVideoEv('video_institucional_play');
      });
      videoEl.addEventListener('timeupdate', function () {
        if (fired50 || !videoEl.duration || isNaN(videoEl.duration)) return;
        if ((videoEl.currentTime / videoEl.duration) >= 0.5) {
          fired50 = true;
          sendVideoEv('video_institucional_50pct');
        }
      });
      videoEl.addEventListener('ended', function () {
        if (firedEnd) return;
        firedEnd = true;
        sendVideoEv('video_institucional_complete');
      });
    }

    document.querySelectorAll('video[data-ga-video]').forEach(bindVideoGaEvents);

    document.querySelectorAll('[data-su-video-facade]').forEach(function (box) {
      box.addEventListener('click', function () {
        if (box.getAttribute('data-mounted') === '1') return;
        box.setAttribute('data-mounted', '1');
        var src = box.getAttribute('data-src') || '';
        var poster = box.getAttribute('data-poster') || '';
        var vtt = box.getAttribute('data-vtt') || '';
        var gaId = box.getAttribute('data-ga-id') || 'video_institucional_35s';
        var v = document.createElement('video');
        v.controls = true;
        v.autoplay = true;
        v.playsInline = true;
        v.setAttribute('playsinline', '');
        v.setAttribute('data-ga-video', gaId);
        if (poster) v.setAttribute('poster', poster);
        v.className = 'w-full h-full object-cover bg-[#024121] block';
        var s = document.createElement('source');
        s.src = src;
        s.type = 'video/mp4';
        v.appendChild(s);
        if (vtt) {
          var tr = document.createElement('track');
          tr.kind = 'captions';
          tr.srclang = 'es';
          tr.label = 'Español';
          tr.src = vtt;
          tr.default = true;
          v.appendChild(tr);
        }
        box.innerHTML = '';
        box.appendChild(v);
        box.style.cursor = 'default';
        bindVideoGaEvents(v);
        var pr = v.play();
        if (pr && typeof pr.catch === 'function') pr.catch(function () {});
      });
    });

    // Botón flotante "Volver arriba" (izquierda inferior, opuesto a la burbuja de WhatsApp)
    (function initBackToTop() {
      if (document.getElementById('su-back-to-top')) return;
      var btn = document.createElement('button');
      btn.type = 'button';
      btn.id = 'su-back-to-top';
      btn.setAttribute('aria-label', 'Volver arriba');
      btn.setAttribute('title', 'Volver arriba');
      btn.style.cssText = 'position:fixed;bottom:20px;left:16px;z-index:45;width:44px;height:44px;border-radius:9999px;background:rgba(255,255,255,0.96);color:#03582d;border:1.5px solid #cbd5e1;box-shadow:0 6px 18px rgba(0,0,0,0.14);display:flex;align-items:center;justify-content:center;cursor:pointer;opacity:0;pointer-events:none;transform:translateY(8px);transition:opacity .2s ease,transform .2s ease,background-color .15s ease,color .15s ease;';
      btn.innerHTML = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 15l-6-6-6 6"/></svg>';
      btn.addEventListener('mouseenter', function () {
        btn.style.background = '#03582d';
        btn.style.color = '#ffffff';
        btn.style.borderColor = '#03582d';
      });
      btn.addEventListener('mouseleave', function () {
        btn.style.background = 'rgba(255,255,255,0.96)';
        btn.style.color = '#03582d';
        btn.style.borderColor = '#cbd5e1';
      });
      btn.addEventListener('click', function () {
        window.scrollTo({ top: 0, behavior: 'smooth' });
      });
      document.body.appendChild(btn);
      function updateVisibility() {
        var show = (window.scrollY || document.documentElement.scrollTop || 0) > 420;
        btn.style.opacity = show ? '1' : '0';
        btn.style.pointerEvents = show ? 'auto' : 'none';
        btn.style.transform = show ? 'translateY(0)' : 'translateY(8px)';
      }
      window.addEventListener('scroll', updateVisibility, { passive: true });
      updateVisibility();
    })();
  });
})();
