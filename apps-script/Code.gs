/**
 * CotizaSalud.cl — Backend de cotizaciones (Google Apps Script)
 *
 * Versión lista para copiar y pegar directamente en el editor de Apps Script
 * (Extensiones > Apps Script). Es el mismo código que Code.ts, sin tipos,
 * porque el editor del navegador solo ejecuta JavaScript.
 *
 * Si prefieres mantener el código en TypeScript, usa Code.ts + clasp
 * (ver instrucciones aparte) en vez de este archivo.
 */

var TARGET_SPREADSHEET_ID = '14LiY2PQUtkN8CaomnkZTxG9uPrRzz5tmEzw2UOaPT-k';
var SHEET_COTIZACIONES = 'LeadsWeb';

var COTIZACIONES_HEADERS = [
  'Fecha',
  'Origen',
  'Nombre',
  'Teléfono',
  'Correo',
  'Sistema de salud',
  'Plan de interés',
  'Mensaje',
  'Estado',
];

var CONFIG_DEFAULTS = {
  adminEmail: 'segurosbupa23@gmail.com',
  remitenteNombre: 'CotizaSalud.cl — Bupa Seguros',
  asuntoCliente: 'Tu cotización de seguro de salud Bupa',
  asuntoAdmin: 'Nueva cotización recibida en CotizaSalud.cl',
  celular: '+56 9 8593 7193',
};

function doPost(e) {
  try {
    var raw = e && e.postData && e.postData.contents ? e.postData.contents : '{}';
    var input = JSON.parse(raw);

    var verdict = checkSubmission(input);
    if (verdict.silent) return jsonResponse({ ok: true });
    if (verdict.error) return jsonResponse({ ok: false, error: verdict.error });

    var config = getConfig();
    // El aviso al correo va primero y no depende del Sheet: si el registro falla, el correo igual llega.
    sendAdminEmail(input, config);
    try { appendCotizacion(input); } catch (errSheet) { console.error('No se pudo registrar en el Sheet: ' + errSheet); }
    try { sendClientEmail(input, config); } catch (errCliente) { console.error('No se pudo enviar el correo al cliente: ' + errCliente); }

    return jsonResponse({ ok: true });
  } catch (err) {
    return jsonResponse({ ok: false, error: String(err) });
  }
}

function doGet() {
  var config = getConfig();
  return jsonResponse({
    ok: true,
    service: 'CotizaSalud cotizaciones',
    status: 'online',
    celular: config.celular,
    ejecutiva: getEjecutivaPublica(),
  });
}

// doGet es publico: solo se entrega lo que muestra la pagina (nunca password_hash, id, etc.).
var EJECUTIVA_CAMPOS_PUBLICOS = ['nombre', 'cargo', 'telefono'];

function getEjecutivaPublica() {
  var full = getEjecutiva();
  if (!full) return null;
  var pub = {};
  EJECUTIVA_CAMPOS_PUBLICOS.forEach(function (k) { pub[k] = full[k] || ''; });
  return pub;
}

// Abrir la hoja y leerla es lo mas lento del script: se hace una vez por ejecucion
// y el resultado se guarda 10 minutos en cache (los cambios en el Sheet tardan hasta 10 min).
var CACHE_SEGUNDOS = 600;
// Datos fijos de la ejecutiva (ya no se leen de la hoja "Ejecutivos" del Sheet).
var EJECUTIVA_FIJA = {
  nombre: 'Verónica Palacios',
  cargo: 'Ejecutiva de Ventas',
  correo: 'segurosbupa23@gmail.com',
  telefono: '+56 9 8593 7193',
  instagram: 'cotizaseguros23',
};

function getEjecutiva() {
  return EJECUTIVA_FIJA;
}

function jsonResponse(body) {
  return ContentService.createTextOutput(JSON.stringify(body)).setMimeType(
    ContentService.MimeType.JSON
  );
}

/**
 * Defensa contra bots y abuso del formulario (el endpoint es publico):
 * - Campo trampa (hp) lleno o envio en menos de MIN_FILL_MS: se descarta sin avisar (silent).
 * - Sin marca de tiempo (t): no viene de nuestro formulario.
 * - Validacion y largos de cada campo.
 * - Limites con CacheService: un mismo correo cada 10 min y un tope global por hora.
 */
var MIN_FILL_MS = 2500;
var MAX_POR_HORA = 40;

function checkSubmission(input) {
  if (input.hp && String(input.hp).length > 0) return { silent: true };
  if (typeof input.t !== 'number' || !isFinite(input.t)) {
    return { error: 'Actualiza la página e intenta de nuevo.' };
  }
  if (input.t < MIN_FILL_MS) return { silent: true };

  var nombre = (input.nombre || '').toString().trim();
  var email = (input.email || '').toString().trim();
  var digits = (input.telefono || '').toString().replace(/[^0-9]/g, '');
  if (!nombre || !email) return { error: 'Faltan campos obligatorios: nombre y email.' };
  if (nombre.length < 2 || nombre.length > 100) return { error: 'Revisa tu nombre.' };
  if (email.length > 120 || !/^[^\s@<>"']+@[^\s@<>"']+\.[^\s@<>"']{2,}$/.test(email)) {
    return { error: 'Revisa tu correo electrónico.' };
  }
  if (input.telefono && (digits.length < 8 || digits.length > 15)) return { error: 'Revisa tu teléfono.' };
  if ((input.mensaje || '').toString().length > 1000) return { error: 'El mensaje es demasiado largo.' };
  if ((input.sistema || '').toString().length > 80 || (input.interes || '').toString().length > 80 ||
      (input.origen || '').toString().length > 120) {
    return { error: 'Datos inválidos.' };
  }

  var cache = CacheService.getScriptCache();
  var keyEmail = 'em:' + email.toLowerCase();
  if (cache.get(keyEmail)) return { silent: true };
  var keyHora = 'n:' + Utilities.formatDate(new Date(), 'America/Santiago', 'yyyyMMddHH');
  var count = parseInt(cache.get(keyHora) || '0', 10);
  if (count >= MAX_POR_HORA) {
    return { error: 'Recibimos muchas solicitudes. Escríbenos por WhatsApp y te atendemos de inmediato.' };
  }
  cache.put(keyEmail, '1', 600);
  cache.put(keyHora, String(count + 1), 3600);
  return {};
}

function escapeHtml(value) {
  return value.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

/** Evita que Sheets interprete como formula un texto que empieza con = + - @ */
function safeCell(value) {
  var v = value || '';
  return /^[=+\-@]/.test(v) ? "'" + v : v;
}

function appendCotizacion(input) {
  var sheet = getOrCreateCotizacionesSheet();
  sheet.appendRow([
    new Date(),
    safeCell(input.origen || 'formulario'),
    safeCell(input.nombre),
    safeCell(input.telefono),
    safeCell(input.email),
    safeCell(input.sistema),
    safeCell(input.interes),
    safeCell(input.mensaje),
    'Nueva',
  ]);
}

function sendClientEmail(input, config) {
  var nombre = input.nombre || 'Cliente';
  var bodyLines = [
    'Hola ' + nombre + ',',
    '',
    'Gracias por cotizar tu seguro de salud con nosotros. Recibimos tus datos y te contactaremos en menos de 24 horas con una propuesta personalizada.',
    '',
    'Resumen de tu solicitud:',
    '- Sistema de salud: ' + (input.sistema || 'No indicado'),
    '- Plan de interés: ' + (input.interes || 'No indicado'),
    input.mensaje ? '- Mensaje: ' + input.mensaje : '',
    '',
    'Si tienes urgencia, puedes escribirnos directo por WhatsApp.',
    '',
    'Saludos,',
  ].filter(function (line) { return line !== ''; });

  var ejecutiva = getEjecutiva();
  var plainSignature = (ejecutiva && ejecutiva['nombre']) ? ejecutiva['nombre'] : config.remitenteNombre;
  var body = bodyLines.concat(plainSignature).join('\n');

  var htmlBody =
    '<div style="font-family:Arial,Helvetica,sans-serif;font-size:14px;color:#0A2A43;line-height:1.55;">' +
    bodyLines.map(function (line) {
      return line === '' ? '<br>' : '<p style="margin:0 0 4px;">' + escapeHtml(line) + '</p>';
    }).join('') +
    buildSignatureHtml(ejecutiva, config) +
    '</div>';

  var logoBlob = Utilities.newBlob(
    Utilities.base64Decode(BUPA_LOGO_BASE64),
    'image/png',
    'bupa-logo.png'
  );
  var instagramIconBlob = Utilities.newBlob(
    Utilities.base64Decode(INSTAGRAM_ICON_BASE64),
    'image/png',
    'instagram-icon.png'
  );
  var fotoBlob = Utilities.newBlob(
    Utilities.base64Decode(VERONICA_FOTO_BASE64),
    'image/jpeg',
    'veronica-palacios.jpg'
  );

  MailApp.sendEmail({
    to: input.email,
    subject: config.asuntoCliente,
    body: body,
    htmlBody: htmlBody,
    name: config.remitenteNombre,
    replyTo: config.adminEmail,
    inlineImages: { bupaLogo: logoBlob, instagramIcon: instagramIconBlob, veronicaFoto: fotoBlob },
  });
}

function buildSignatureHtml(ejecutiva, config) {
  var nombre = (ejecutiva && ejecutiva['nombre']) || config.remitenteNombre;
  var cargo = (ejecutiva && ejecutiva['cargo']) || '';
  var correo = (ejecutiva && ejecutiva['correo']) || config.adminEmail;
  var telefono = (ejecutiva && ejecutiva['telefono']) || config.celular;
  var instagram = (ejecutiva && ejecutiva['instagram']) || 'cotizaseguros23';
  var waDigits = telefono.toString().replace(/[^0-9]/g, '');

  return '' +
    '<table cellpadding="0" cellspacing="0" border="0" style="font-family:Arial,Helvetica,sans-serif;margin-top:22px;border-top:2px solid #0079C8;max-width:420px;">' +
    '<tr>' +
    '<td valign="top" style="padding:14px 16px 0 0;"><img src="cid:veronicaFoto" width="72" height="72" alt="' + nombre + '" style="display:block;border:0;border-radius:50%;"></td>' +
    '<td valign="top" style="padding-top:14px;">' +
    '<table cellpadding="0" cellspacing="0" border="0" style="font-family:Arial,Helvetica,sans-serif;">' +
    '<tr><td style="font-weight:bold;font-size:15px;color:#0A2A43;padding-bottom:2px;">' + nombre + '</td></tr>' +
    (cargo ? '<tr><td style="font-size:11px;letter-spacing:.06em;color:#0079C8;font-weight:bold;padding-bottom:10px;">' + cargo.toUpperCase() + '</td></tr>' : '') +
    '<tr><td style="font-size:13px;color:#4C6478;padding:3px 0;">✉️&nbsp; <a href="mailto:' + correo + '" style="color:#4C6478;text-decoration:none;">' + correo + '</a></td></tr>' +
    '<tr><td style="font-size:13px;color:#25D366;padding:3px 0;">💬&nbsp; <a href="https://wa.me/' + waDigits + '" style="color:#25D366;text-decoration:none;">' + telefono + '</a></td></tr>' +
    '<tr><td style="font-size:13px;color:#C13584;padding:3px 0;"><img src="cid:instagramIcon" width="16" height="16" alt="Instagram" style="vertical-align:middle;border:0;">&nbsp; <a href="https://instagram.com/' + instagram + '" style="color:#C13584;text-decoration:none;">' + instagram + '</a></td></tr>' +
    '<tr><td style="padding:12px 0 4px;"><img src="cid:bupaLogo" width="88" alt="Bupa Seguros" style="display:block;border:0;"></td></tr>' +
    '</table>' +
    '</td>' +
    '</tr>' +
    '</table>';
}

function sendAdminEmail(input, config) {
  var body = [
    'Se recibió una nueva cotización desde CotizaSalud.cl:',
    '',
    'Nombre: ' + (input.nombre || ''),
    'Teléfono: ' + (input.telefono || ''),
    'Correo: ' + (input.email || ''),
    'Sistema de salud: ' + (input.sistema || ''),
    'Plan de interés: ' + (input.interes || ''),
    'Mensaje: ' + (input.mensaje || ''),
    'Origen: ' + (input.origen || 'formulario'),
    'Fecha: ' + new Date().toLocaleString('es-CL'),
  ].join('\n');

  MailApp.sendEmail({
    to: config.adminEmail,
    subject: config.asuntoAdmin,
    body: body,
    name: config.remitenteNombre,
  });
}

// Configuración fija en el código: el correo de aviso y los textos NO se leen del Sheet.
// El Sheet se usa solo para registrar las cotizaciones (hoja LeadsWeb).
function getConfig() {
  return {
    adminEmail: CONFIG_DEFAULTS.adminEmail,
    remitenteNombre: CONFIG_DEFAULTS.remitenteNombre,
    asuntoCliente: CONFIG_DEFAULTS.asuntoCliente,
    asuntoAdmin: CONFIG_DEFAULTS.asuntoAdmin,
    celular: CONFIG_DEFAULTS.celular,
  };
}

var _spreadsheetMemo;

function getTargetSpreadsheet() {
  if (!_spreadsheetMemo) _spreadsheetMemo = SpreadsheetApp.openById(TARGET_SPREADSHEET_ID);
  return _spreadsheetMemo;
}

function getOrCreateCotizacionesSheet() {
  var ss = getTargetSpreadsheet();
  var sheet = ss.getSheetByName(SHEET_COTIZACIONES);
  if (!sheet) {
    sheet = ss.insertSheet(SHEET_COTIZACIONES);
  }
  if (sheet.getLastRow() === 0) {
    sheet.appendRow(COTIZACIONES_HEADERS);
    sheet.getRange(1, 1, 1, COTIZACIONES_HEADERS.length).setFontWeight('bold');
    sheet.setFrozenRows(1);
  }
  return sheet;
}

function setup() {
  getOrCreateCotizacionesSheet();
}
