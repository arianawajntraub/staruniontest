// =========================================================================
// STAR UNION S.R.L. — PUENTE NIVEL 1 (GOOGLE SHEET + DRIVE + 2 MAILS · $0)
// =========================================================================
// ⚠️ DEPENDENCIA CRÍTICA: todo este motor (formularios /cotizar/ y
// /licitaciones-y-pliegos/, pliegos en Drive, planilla y mails vía
// notificaciones@starunionservicios.com.ar) depende de la cuenta Google
// Workspace ariana@starunionservicios.com.ar. Si esa cuenta se da de baja
// o se suspende, los formularios dejan de operar hasta migrar el Apps Script,
// la planilla y Drive a otra cuenta titular.
// =========================================================================
// 1) Mail interno (prueba: mrepetto@ + CC ariana@ / producción: contacto@ + CC ariana@ 15 días) con Reply-To al cliente
// 2) Comprobante automático al cliente con su pedido completo y Reply-To a comercial@starunion.com.ar

const CONFIG = {
  MODO_PRUEBA: false,
  SHEET_NAME: '1. Pedidos entrantes',
  MAURO_SHEET_NAME: '2. Respuestas Mauro Sitio',
  DRIVE_FOLDER_ID: '1Ej5GKIBQZs2HExQgUopGc3OU95uwibNH',
  MAIL_PRUEBA_TO: 'mrepetto@starunion.com.ar',
  MAIL_PRUEBA_CC: 'ariana@starunion.com.ar',
  MAIL_PRODUCCION_TO: 'contacto@starunion.com.ar',
  MAIL_PRODUCCION_CC: 'ariana@starunionservicios.com.ar',
  MAIL_FROM_ALIAS: 'notificaciones@starunionservicios.com.ar',
  MAIL_CLIENTE_REPLY_TO: 'comercial@starunion.com.ar',
  MAIL_RESPUESTAS_MAURO_TO: 'ariana@starunionservicios.com.ar',
  MAIL_RESPUESTAS_MAURO_CC: 'ariana@starunion.com.ar'
};

function enviarCorreoConAlias(to, subject, body, opts) {
  try {
    const aliasTarget = String(CONFIG.MAIL_FROM_ALIAS || '').trim().toLowerCase();
    if (aliasTarget) {
      const aliases = GmailApp.getAliases().map(function (a) { return String(a).trim().toLowerCase(); });
      if (aliases.indexOf(aliasTarget) !== -1) {
        const gOpts = Object.assign({}, opts, { from: CONFIG.MAIL_FROM_ALIAS });
        GmailApp.sendEmail(to, subject, body, gOpts);
        return;
      }
    }
  } catch (errAlias) {}
  MailApp.sendEmail(to, subject, body, opts);
}

function doGet() {
  return ContentService.createTextOutput(JSON.stringify({
    ok: true,
    service: 'star-union-nivel1-google-sheet',
    modo_prueba: CONFIG.MODO_PRUEBA,
    from_alias: CONFIG.MAIL_FROM_ALIAS,
    auto_respuesta_cliente: true,
    respuestas_mauro: true
  })).setMimeType(ContentService.MimeType.JSON);
}

function doPost(e) {
  try {
    const raw = (e && e.postData && e.postData.contents) ? e.postData.contents : '{}';
    const data = JSON.parse(raw);
    if (data.website_hp || data.website_url) return jsonOut({ ok: true, filtered: true });
    if (data.action === 'preupload') {
      return jsonOut({ ok: true, files: guardarArchivosEnDrive(data.archivos || [], data.empresa || 'Pliego') });
    }
    if (data.action === 'respuestas_mauro_sitio') {
      return guardarRespuestasMauroSitio(data);
    }

    const ss = SpreadsheetApp.openById('1cw_tDx8zbKNCV5ufPrYcMi_UO19KfFnAri6h65WRAxk');
    const sheet = ss.getSheetByName(CONFIG.SHEET_NAME) || ss.getSheets()[0];
    const fechaAr = Utilities.formatDate(new Date(), 'America/Argentina/Buenos_Aires', 'dd/MM/yyyy HH:mm');
    const esPrueba = CONFIG.MODO_PRUEBA || data.entorno === 'staging';
    const tipo = String(data.tipo_solicitud || 'cotizacion');
    const esWhatsapp = tipo === 'derivacion_whatsapp';
    const esLicitacion = tipo === 'licitacion_pliego' || (data.archivos && data.archivos.length > 0);

    const driveFiles = Array.isArray(data.archivos_guardados) && data.archivos_guardados.length
      ? data.archivos_guardados
      : guardarArchivosEnDrive(data.archivos || [], data.empresa || 'Consulta');
    const linksPliegos = driveFiles.map(function (f) { return f.name + ': ' + f.url; }).join('\n');
    const nombresPliegos = driveFiles.map(function (f) { return f.name; }).join(', ');

    const canalLabel = esWhatsapp ? 'WhatsApp (desde web)' : (esLicitacion ? 'Licitaciones / Pliegos (Web)' : 'Cotizador Web');
    const origenParts = [
      data.utm_source ? ('Fuente: ' + data.utm_source) : '',
      data.utm_medium ? ('Medio: ' + data.utm_medium) : '',
      data.utm_campaign ? ('Campaña: ' + data.utm_campaign) : '',
      data.origen_pagina ? ('Página: ' + data.origen_pagina) : ''
    ].filter(Boolean).join(' | ') || 'Directo / Orgánico';
    const jornadaTexto = [data.horas_dia || data.cantidad_horas || '', data.dias_semana || data.dias_servicio || ''].filter(Boolean).join(' · ');
    const localidadTexto = [data.localidad || data.ubicacion || '', data.sedes_adicionales ? ('Sedes: ' + data.sedes_adicionales) : ''].filter(Boolean).join(' | ');
    const rubroTxt = data.rubro || data.tipo_organizacion || 'Servicio corporativo';
    const alcanceTxt = data.alcance || data.cantidad_personas || '-';

    // 1) Guardar fila en Google Sheet
    sheet.appendRow([
      fechaAr, canalLabel, esPrueba ? 'PRUEBA (TEST)' : 'Producción',
      data.empresa || '-', data.nombre || (esWhatsapp ? 'Vía WhatsApp' : '-'),
      data.email || '-', data.telefono || '-',
      rubroTxt, alcanceTxt,
      jornadaTexto || '-', localidadTexto || '-',
      linksPliegos || '-', origenParts, 'Nuevo', data.comentarios || data.escala || ''
    ]);

    let mailInternoEnviado = false;
    let mailClienteEnviado = false;

    if (!esWhatsapp && data.silent !== '1') {
      const sheetUrl = ss.getUrl();

      // 2A) CORREO INTERNO A STAR UNION (Reply-To al cliente)
      const toAddr = esPrueba ? CONFIG.MAIL_PRUEBA_TO : CONFIG.MAIL_PRODUCCION_TO;
      const ccAddr = esPrueba ? CONFIG.MAIL_PRUEBA_CC : CONFIG.MAIL_PRODUCCION_CC;
      const prefijo = esPrueba
        ? (esLicitacion ? '[PRUEBA SITIO NUEVO · LICITACIÓN]' : '[PRUEBA SITIO NUEVO · COTIZACIÓN]')
        : (esLicitacion ? '[LICITACIÓN / PLIEGO WEB]' : '[Web Corporativa]');
      const asuntoInterno = prefijo + ' ' + (data.empresa || 'Nueva consulta') + ' — ' + rubroTxt;

      const bannerPruebaHtml = esPrueba
        ? '<div style="background:#fff7d6;border:2px solid #ffcc29;border-radius:10px;padding:12px 16px;margin-bottom:16px;font-size:13px;color:#133522;"><strong>⚠️ CORREO DE PRUEBA (TEST) — SITIO WEB NUEVO STAR UNION</strong><br>Este mensaje es una prueba en vivo (enviado a <strong>mrepetto@starunion.com.ar</strong> con copia a <strong>ariana@starunion.com.ar</strong>). Al publicar en <em>www.starunion.com.ar</em> entrará directo a <strong>contacto@starunion.com.ar</strong> sin este cartel.</div>'
        : '';
      const bannerPruebaTxt = esPrueba ? '⚠️ [CORREO DE PRUEBA / TEST — SITIO WEB NUEVO STAR UNION]\n\n' : '';

      const waClienteUrl = construirUrlWhatsAppCliente(data, rubroTxt, alcanceTxt, localidadTexto);
      const bodyTxt = bannerPruebaTxt +
        'Fecha y hora: ' + fechaAr + '\nCanal: ' + canalLabel + '\nEmpresa: ' + (data.empresa || '-') +
        '\nContacto: ' + (data.nombre || '-') + '\nCorreo: ' + (data.email || '-') + '\nTeléfono: ' + (data.telefono || '-') +
        '\nRubro: ' + rubroTxt + '\nDotación / Alcance: ' + alcanceTxt +
        '\nJornada y días: ' + (jornadaTexto || '-') + '\nLocalidad / Sedes: ' + (localidadTexto || '-') +
        (linksPliegos ? ('\nPliegos en Drive:\n' + linksPliegos) : '') +
        (data.comentarios ? ('\nComentarios: ' + data.comentarios) : '') +
        (waClienteUrl ? ('\nWhatsApp rápido al cliente: ' + waClienteUrl) : '') +
        '\nOrigen: ' + origenParts + '\n\nPlanilla de seguimiento: ' + sheetUrl;

      const tieneMailCliente = data.email && String(data.email).indexOf('@') !== -1;
      const avisoRespuestaHtml = tieneMailCliente
        ? ('<p style="color:#676b67;font-size:12px;margin-top:10px;">Al tocar <strong>Responder</strong> en este correo, tu respuesta sale directo a <strong>' + esc(data.email) + '</strong>.</p>')
        : ('<p style="color:#676b67;font-size:12px;margin-top:10px;">El contacto dejó solo teléfono: podés llamarlo o tocar el botón de WhatsApp arriba para enviarle el acuse en 1 clic.</p>');

      const bodyHtml = '<link href="https://fonts.googleapis.com/css2?family=Open+Sans:wght@400;600;700;800&display=swap" rel="stylesheet"><div style="font-family:\'Open Sans\',-apple-system,BlinkMacSystemFont,\'Segoe UI\',sans-serif;max-width:640px;color:#111827;line-height:1.5;">' + bannerPruebaHtml +
        '<div style="background:#03582d;color:#ffffff;padding:16px 20px;border-radius:12px 12px 0 0;">' +
        '<div style="font-size:11px;text-transform:uppercase;letter-spacing:1px;opacity:0.9;">Star Union S.R.L. · ' + esc(canalLabel) + '</div>' +
        '<div style="font-size:19px;font-weight:bold;margin-top:4px;">' + esc(data.empresa || 'Nueva consulta corporativa') + '</div></div>' +
        '<div style="border:1px solid #e5e7eb;border-top:none;padding:20px;border-radius:0 0 12px 12px;background:#ffffff;">' +
        '<table style="width:100%;border-collapse:collapse;font-size:14px;">' +
        filaHtml('Fecha y hora', fechaAr) + filaHtml('Contacto', data.nombre) + filaHtml('Correo (Responder directo)', data.email) +
        filaHtml('Teléfono', data.telefono) + filaHtml('Rubro', rubroTxt) +
        filaHtml('Dotación / Alcance', alcanceTxt) + filaHtml('Jornada y días', jornadaTexto) +
        filaHtml('Localidad / Sedes', localidadTexto) + (data.comentarios ? filaHtml('Comentarios', data.comentarios) : '') +
        filaHtml('Origen', origenParts) + '</table>' +
        (driveFiles.length ? '<div style="margin-top:14px;padding:12px;background:#f4f7f5;border-radius:8px;font-size:13px;"><strong>📎 Pliegos guardados en Google Drive:</strong><br>' + driveFiles.map(function (f) { return '• <a href="' + f.url + '" style="color:#03582d;font-weight:bold;">' + esc(f.name) + '</a>'; }).join('<br>') + '</div>' : '') +
        '<div style="margin-top:18px;padding-top:14px;border-top:1px solid #e5e7eb;font-size:13px;">' +
        '<a href="' + sheetUrl + '" style="display:inline-block;background:#03582d;color:#ffffff;text-decoration:none;font-weight:bold;padding:10px 16px;border-radius:8px;margin-right:8px;margin-bottom:6px;">Abrir planilla de consultas (cambiar estado) →</a>' +
        (waClienteUrl ? '<a href="' + waClienteUrl + '" style="display:inline-block;background:#16a34a;color:#ffffff;text-decoration:none;font-weight:bold;padding:10px 16px;border-radius:8px;margin-bottom:6px;">Escribirle por WhatsApp (mensaje listo) ↗</a>' : '') +
        avisoRespuestaHtml + '</div></div></div>';

      const mailOpts = { htmlBody: bodyHtml, name: esPrueba ? 'PRUEBA Sitio Nuevo Star Union' : 'Sitio Web Star Union' };
      if (ccAddr) mailOpts.cc = ccAddr;
      if (data.email && String(data.email).indexOf('@') !== -1) {
        mailOpts.replyTo = String(data.email).split(/[,;]/).map(function (x) { return x.trim(); }).filter(Boolean).join(', ');
      }
      if (driveFiles.length) {
        const blobs = [];
        driveFiles.forEach(function (f) {
          if (f.id && (!f.size || f.size < 10 * 1024 * 1024)) {
            try { blobs.push(DriveApp.getFileById(f.id).getBlob()); } catch (err) {}
          }
        });
        if (blobs.length) mailOpts.attachments = blobs;
      }
      enviarCorreoConAlias(toAddr, asuntoInterno, bodyTxt, mailOpts);
      mailInternoEnviado = true;

      // 2B) COMPROBANTE AUTOMÁTICO AL CLIENTE (Reply-To a comercial@starunion.com.ar)
      const clienteEmails = String(data.email || '').split(/[,;]+/)
        .map(function (x) { return x.trim(); })
        .filter(function (x) { return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(x); });

      if (clienteEmails.length > 0) {
        const asuntoCliente = (esPrueba ? '[PRUEBA SITIO NUEVO] ' : '') +
          'Recibimos tu solicitud de cotización — Star Union S.R.L.';

        const bannerClientePrueba = esPrueba
          ? '<div style="background:#fff7d6;border:2px solid #ffcc29;border-radius:10px;padding:10px 14px;margin-bottom:14px;font-size:12px;color:#133522;"><strong>⚠️ AVISO DE PRUEBA (TEST):</strong> Este es el comprobante automático que recibirá cada empresa al completar el cotizador en <em>www.starunion.com.ar</em>.</div>'
          : '';

        const clienteTxt =
          (esPrueba ? '[PRUEBA SITIO NUEVO]\n\n' : '') +
          '¡Hola ' + (data.nombre || '') + '!\n\n' +
          'Recibimos correctamente tu solicitud para ' + (data.empresa || 'tu organización') + '. Nuestro equipo comercial ya tiene el detalle y se pondrá en contacto a la brevedad.\n\n' +
          'RESUMEN DE TU SOLICITUD:\n' +
          '• Fecha y hora: ' + fechaAr + '\n' +
          '• Organización: ' + (data.empresa || '-') + '\n' +
          '• Rubro / servicio: ' + rubroTxt + '\n' +
          '• Dotación / alcance: ' + alcanceTxt + '\n' +
          (jornadaTexto ? ('• Jornada y días: ' + jornadaTexto + '\n') : '') +
          '• Localidad / sedes: ' + (localidadTexto || '-') + '\n' +
          (nombresPliegos ? ('• Archivos recibidos: ' + nombresPliegos + '\n') : '') +
          (data.comentarios ? ('• Observaciones: ' + data.comentarios + '\n') : '') +
          '\nSi querés sumar información, planos o documentación adicional, podés responder directamente a este correo (llega directo a ' + CONFIG.MAIL_CLIENTE_REPLY_TO + ').\n\n' +
          'Star Union S.R.L. · Limpieza profesional corporativa e industrial\n' +
          'Certificación ISO 9001:2015 TÜV Rheinland · Base operativa CABA (3.000 m²)\n' +
          'contacto@starunion.com.ar · www.starunion.com.ar';

        const clienteHtml =
          '<link href="https://fonts.googleapis.com/css2?family=Open+Sans:wght@400;600;700;800&display=swap" rel="stylesheet"><div style="font-family:\'Open Sans\',-apple-system,BlinkMacSystemFont,\'Segoe UI\',sans-serif;max-width:620px;color:#111827;line-height:1.55;">' +
          bannerClientePrueba +
          '<div style="background:#03582d;color:#ffffff;padding:18px 22px;border-radius:12px 12px 0 0;">' +
          '<div style="font-size:11px;text-transform:uppercase;letter-spacing:1px;opacity:0.9;">Star Union S.R.L. · Confirmación de solicitud</div>' +
          '<div style="font-size:19px;font-weight:bold;margin-top:4px;">Recibimos tu solicitud de cotización</div>' +
          '</div>' +
          '<div style="border:1px solid #e5e7eb;border-top:none;padding:22px;border-radius:0 0 12px 12px;background:#ffffff;">' +
          '<p style="margin:0 0 14px 0;font-size:14px;">¡Hola <strong>' + esc(data.nombre || '') + '</strong>! Confirmamos la recepción de tu solicitud para <strong>' + esc(data.empresa || 'tu organización') + '</strong>. Nuestro equipo comercial revisará el alcance y responderá a la brevedad.</p>' +
          '<div style="background:#f4f7f5;border:1px solid #d1e7da;border-radius:10px;padding:14px 16px;margin-bottom:16px;">' +
          '<div style="font-size:11px;font-weight:bold;text-transform:uppercase;color:#03582d;margin-bottom:8px;">Detalle de tu solicitud</div>' +
          '<table style="width:100%;border-collapse:collapse;font-size:13.5px;">' +
          filaHtml('Fecha y hora', fechaAr) +
          filaHtml('Organización', data.empresa) +
          filaHtml('Rubro / servicio', rubroTxt) +
          filaHtml('Dotación / alcance', alcanceTxt) +
          (jornadaTexto ? filaHtml('Jornada y días', jornadaTexto) : '') +
          filaHtml('Localidad / sedes', localidadTexto) +
          (nombresPliegos ? filaHtml('Archivos recibidos', nombresPliegos) : '') +
          (data.comentarios ? filaHtml('Observaciones', data.comentarios) : '') +
          '</table></div>' +
          '<p style="margin:0 0 16px 0;font-size:13px;color:#374151;">Si necesitás sumar un dato o enviar documentación complementaria, <strong>respondé directamente a este correo</strong> y le llegará al equipo en <strong>' + CONFIG.MAIL_CLIENTE_REPLY_TO + '</strong>.</p>' +
          '<div style="padding-top:14px;border-top:1px solid #e5e7eb;font-size:12px;color:#676b67;">' +
          '<strong style="color:#133522;">Star Union S.R.L.</strong> · Sistema de Gestión Certificado ISO 9001:2015 (TÜV Rheinland)<br>' +
          'Base operativa CABA (3.000 m²) · <strong>contacto@starunion.com.ar</strong> · www.starunion.com.ar' +
          '</div></div></div>';

        try {
          enviarCorreoConAlias(clienteEmails.join(', '), asuntoCliente, clienteTxt, {
            htmlBody: clienteHtml,
            name: 'Star Union S.R.L. · Atención Comercial',
            replyTo: CONFIG.MAIL_CLIENTE_REPLY_TO
          });
          mailClienteEnviado = true;
        } catch (errCli) {}
      }
    }

    return jsonOut({
      ok: true,
      entorno: esPrueba ? 'staging' : 'produccion',
      mail_sent: mailInternoEnviado,
      client_mail_sent: mailClienteEnviado,
      files: driveFiles
    });
  } catch (err) {
    return jsonOut({ ok: false, error: String(err) });
  }
}

function guardarArchivosEnDrive(archivos, empresa) {
  if (!archivos || !archivos.length) return [];
  const folder = DriveApp.getFolderById(CONFIG.DRIVE_FOLDER_ID);
  const stamp = Utilities.formatDate(new Date(), 'America/Argentina/Buenos_Aires', 'yyyyMMdd_HHmm');
  const safeEmp = String(empresa || 'Consulta').replace(/[^a-zA-Z0-9_-]/g, '_').slice(0, 35);
  const res = [];
  archivos.slice(0, 3).forEach(function (a) {
    if (!a || !a.base64 || !a.name) return;
    const bytes = Utilities.base64Decode(a.base64);
    const blob = Utilities.newBlob(bytes, a.type || 'application/octet-stream', stamp + '_' + safeEmp + '_' + a.name);
    const file = folder.createFile(blob);
    try { file.setSharing(DriveApp.Access.ANYONE_WITH_LINK, DriveApp.Permission.VIEW); } catch (err) {}
    res.push({ id: file.getId(), name: a.name, url: file.getUrl(), size: bytes.length });
  });
  return res;
}

function filaHtml(label, val) {
  return '<tr><td style="padding:5px 8px 5px 0;color:#676b67;font-weight:bold;width:155px;vertical-align:top;">' + esc(label) + '</td><td style="padding:5px 0;color:#111827;">' + esc(val || '-') + '</td></tr>';
}

function esc(s) {
  return String(s || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

function jsonOut(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}

function normalizarTelefonoWhatsAppAr(raw) {
  let digits = String(raw || '').replace(/\D/g, '');
  if (digits.length < 8) return '';
  if (digits.indexOf('00') === 0) digits = digits.slice(2);
  if (digits.indexOf('549') === 0 && digits.length >= 12) return digits;
  if (digits.indexOf('54') === 0) {
    let rest = digits.slice(2);
    if (rest.indexOf('0') === 0) rest = rest.slice(1);
    if (rest.indexOf('15') === 0 && rest.length >= 10) rest = '11' + rest.slice(2);
    return rest.indexOf('9') === 0 ? ('54' + rest) : ('549' + rest);
  }
  if (digits.indexOf('0') === 0) digits = digits.slice(1);
  if (digits.indexOf('15') === 0 && digits.length === 10) digits = '11' + digits.slice(2);
  if (digits.length === 10) return '549' + digits;
  return digits.length >= 11 ? digits : ('549' + digits);
}

function construirUrlWhatsAppCliente(data, rubroTxt, alcanceTxt, localidadTexto) {
  const num = normalizarTelefonoWhatsAppAr(data && data.telefono);
  if (!num) return '';
  const nombre = String((data && data.nombre) || '').trim();
  const saludo = nombre ? ('Hola ' + nombre + ',') : 'Hola,';
  const locPart = (localidadTexto && localidadTexto !== '-') ? (' en ' + localidadTexto) : '';
  const alcPart = (alcanceTxt && alcanceTxt !== '-') ? (' (' + alcanceTxt + ')') : '';
  const msg = saludo + ' te escribimos de Star Union S.R.L. Recibimos tu solicitud de cotización por ' +
    (rubroTxt || 'servicio corporativo') + alcPart + locPart +
    '. Ya estamos revisando el detalle para responderte.';
  return 'https://wa.me/' + num + '?text=' + encodeURIComponent(msg);
}

function guardarRespuestasMauroSitio(data) {
  const ss = SpreadsheetApp.openById('1cw_tDx8zbKNCV5ufPrYcMi_UO19KfFnAri6h65WRAxk');
  let sheet = ss.getSheetByName(CONFIG.MAURO_SHEET_NAME);
  if (!sheet) {
    sheet = ss.insertSheet(CONFIG.MAURO_SHEET_NAME);
  }
  if (sheet.getLastRow() === 0) {
    sheet.appendRow([
      'Fecha y hora',
      'P1 · Cotizador y Video 35 s',
      'P2 · Nómina',
      'P3 · ARAA',
      'P4 · /certificacion-iso/',
      'P5 · 0810',
      'P6 · Datos técnicos',
      'F1 · Industria',
      'F2 · Oficinas',
      'F3 · Universidades/Clubes',
      'F4 · Consorcios',
      'F5 · Salud',
      'F6 · ISO 9001',
      'Resumen completo'
    ]);
    sheet.setFrozenRows(1);
    const hdr = sheet.getRange(1, 1, 1, 14);
    hdr.setFontWeight('bold').setBackground('#03582d').setFontColor('#ffffff');
  }

  const fechaAr = Utilities.formatDate(new Date(), 'America/Argentina/Buenos_Aires', 'dd/MM/yyyy HH:mm');
  const choices = (data && data.choices && typeof data.choices === 'object') ? data.choices : {};
  const notes = (data && data.notes && typeof data.notes === 'object') ? data.notes : {};
  const resumen = String((data && data.resumen_texto) || '').trim();

  function fmtCell(id) {
    const val = String(choices[id] || '').trim();
    const note = String(notes[id] || '').trim();
    if (!val && !note) return 'Sin responder';
    if (val && note) return val + ' | Nota: ' + note;
    return val || ('Nota: ' + note);
  }

  sheet.appendRow([
    fechaAr,
    fmtCell('P1'), fmtCell('P2'), fmtCell('P3'), fmtCell('P4'), fmtCell('P5'), fmtCell('P6'),
    fmtCell('F1'), fmtCell('F2'), fmtCell('F3'), fmtCell('F4'), fmtCell('F5'), fmtCell('F6'),
    resumen || '-'
  ]);

  const tabUrl = ss.getUrl() + '#gid=' + sheet.getSheetId();
  const LABELS = [
    ['P1 · Cotizador (/cotizar/) y video 35 s', fmtCell('P1')],
    ['P2 · Personal en nómina', fmtCell('P2')],
    ['P3 · Sigla ARAA (altura)', fmtCell('P3')],
    ['P4 · Página /certificacion-iso/', fmtCell('P4')],
    ['P5 · Línea 0810-333-UNION', fmtCell('P5')],
    ['P6 · Datos técnicos reales', fmtCell('P6')],
    ['F1 · Plantas industriales y logística', fmtCell('F1')],
    ['F2 · Edificios de oficinas', fmtCell('F2')],
    ['F3 · Universidades, colegios y clubes', fmtCell('F3')],
    ['F4 · Consorcios y torres', fmtCell('F4')],
    ['F5 · Clínicas, hospitales y laboratorios', fmtCell('F5')],
    ['F6 · Certificación ISO 9001:2015', fmtCell('F6')]
  ];

  const rowsHtml = LABELS.map(function (pair) {
    return filaHtml(pair[0], pair[1]);
  }).join('');

  const bodyTxt = 'Respuestas de Mauro — Cierre Sitio Web Star Union (' + fechaAr + ')\n\n' +
    (resumen || LABELS.map(function (p) { return '- ' + p[0] + ': ' + p[1]; }).join('\n')) +
    '\n\nPlanilla (solapa ' + CONFIG.MAURO_SHEET_NAME + '): ' + tabUrl;

  const bodyHtml = '<link href="https://fonts.googleapis.com/css2?family=Open+Sans:wght@400;600;700;800&display=swap" rel="stylesheet">' +
    '<div style="font-family:\'Open Sans\',-apple-system,BlinkMacSystemFont,\'Segoe UI\',sans-serif;max-width:640px;color:#111827;line-height:1.5;">' +
    '<div style="background:#03582d;color:#ffffff;padding:16px 20px;border-radius:12px 12px 0 0;">' +
    '<div style="font-size:11px;text-transform:uppercase;letter-spacing:1px;opacity:0.9;">Star Union S.R.L. · Cierre Sitio Web</div>' +
    '<div style="font-size:19px;font-weight:bold;margin-top:4px;">Respuestas de Mauro guardadas (' + esc(fechaAr) + ')</div></div>' +
    '<div style="border:1px solid #e5e7eb;border-top:none;padding:20px;border-radius:0 0 12px 12px;background:#ffffff;">' +
    '<table style="width:100%;border-collapse:collapse;font-size:13.5px;">' + rowsHtml + '</table>' +
    (resumen ? ('<div style="margin-top:14px;padding:12px;background:#f4f7f5;border-radius:8px;font-size:12.5px;white-space:pre-wrap;">' + esc(resumen) + '</div>') : '') +
    '<div style="margin-top:18px;padding-top:14px;border-top:1px solid #e5e7eb;">' +
    '<a href="' + tabUrl + '" style="display:inline-block;background:#03582d;color:#ffffff;text-decoration:none;font-weight:bold;padding:10px 16px;border-radius:8px;font-size:13px;">Abrir planilla (solapa 2. Respuestas Mauro Sitio) →</a>' +
    '</div></div></div>';

  const mailOpts = { htmlBody: bodyHtml, name: 'Cierre Sitio Web Star Union' };
  if (CONFIG.MAIL_RESPUESTAS_MAURO_CC) mailOpts.cc = CONFIG.MAIL_RESPUESTAS_MAURO_CC;
  MailApp.sendEmail(CONFIG.MAIL_RESPUESTAS_MAURO_TO, '[RESPUESTAS MAURO · CIERRE SITIO WEB STAR UNION]', bodyTxt, mailOpts);

  return jsonOut({ ok: true, saved_mauro: true, sheet: CONFIG.MAURO_SHEET_NAME, mail_sent: true });
}

function activarPermisos() {
  SpreadsheetApp.openById('1cw_tDx8zbKNCV5ufPrYcMi_UO19KfFnAri6h65WRAxk').getName();
  DriveApp.getFolderById('1Ej5GKIBQZs2HExQgUopGc3OU95uwibNH').getName();
  MailApp.getRemainingDailyQuota();
}
