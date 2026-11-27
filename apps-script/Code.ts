/// <reference types="google-apps-script" />

/**
 * CotizaSalud.cl — Backend de cotizaciones (Google Apps Script)
 *
 * Guarda los leads en la planilla "LeadsWeb":
 * https://docs.google.com/spreadsheets/d/14LiY2PQUtkN8CaomnkZTxG9uPrRzz5tmEzw2UOaPT-k/edit
 *
 * Qué hace:
 *  1) Recibe cada cotización enviada desde index_13.html (fetch POST).
 *  2) La guarda como una fila nueva en la hoja "LeadsWeb".
 *  3) Envía un correo de confirmación al cliente.
 *  4) Envía un correo de notificación a la ejecutiva (correo parametrizado
 *     fijo en el código; el Sheet solo registra las cotizaciones).
 *
 * Despliegue: Extensiones > Apps Script > pegar/subir este código (transpilado
 * a .gs vía clasp) > Implementar > Aplicación web > Ejecutar como "Yo",
 * Acceso "Cualquier usuario". Ver README de despliegue entregado aparte.
 */

const TARGET_SPREADSHEET_ID = '14LiY2PQUtkN8CaomnkZTxG9uPrRzz5tmEzw2UOaPT-k';
const SHEET_COTIZACIONES = 'LeadsWeb';

const COTIZACIONES_HEADERS = [
  'Fecha',
  'Origen',
  'Nombre',
  'Teléfono',
  'Correo',
  'Sistema de salud',
  'Plan de interés',
  'Mensaje',
  'Estado',
] as const;

interface CotizacionInput {
  origen?: string;
  nombre?: string;
  telefono?: string;
  email?: string;
  sistema?: string;
  interes?: string;
  mensaje?: string;
  hp?: string;
  t?: number;
}

interface ConfigValues {
  adminEmail: string;
  remitenteNombre: string;
  asuntoCliente: string;
  asuntoAdmin: string;
  celular: string;
}

const CONFIG_DEFAULTS: ConfigValues = {
  adminEmail: 'segurosbupa23@gmail.com',
  remitenteNombre: 'CotizaSalud.cl — Bupa Seguros',
  asuntoCliente: 'Tu cotización de seguro de salud Bupa',
  asuntoAdmin: 'Nueva cotización recibida en CotizaSalud.cl',
  celular: '+56 9 8593 7193',
};

/**
 * Punto de entrada HTTP. El frontend hace POST con body en texto plano
 * (Content-Type: text/plain) para evitar el preflight CORS que Apps Script
 * no soporta bien.
 */
function doPost(e: GoogleAppsScript.Events.DoPost): GoogleAppsScript.Content.TextOutput {
  try {
    const raw = e && e.postData && e.postData.contents ? e.postData.contents : '{}';
    const input = JSON.parse(raw) as CotizacionInput;

    const verdict = checkSubmission(input);
    if (verdict.silent) return jsonResponse({ ok: true });
    if (verdict.error) return jsonResponse({ ok: false, error: verdict.error });

    const config = getConfig();
    // El aviso al correo va primero y no depende del Sheet: si el registro falla, el correo igual llega.
    sendAdminEmail(input, config);
    try { appendCotizacion(input); } catch (errSheet) { console.error('No se pudo registrar en el Sheet: ' + errSheet); }
    try { sendClientEmail(input, config); } catch (errCliente) { console.error('No se pudo enviar el correo al cliente: ' + errCliente); }

    return jsonResponse({ ok: true });
  } catch (err) {
    return jsonResponse({ ok: false, error: String(err) });
  }
}

/**
 * Permite verificar que el despliegue está activo abriendo la URL en el
 * navegador.
 */
function doGet(): GoogleAppsScript.Content.TextOutput {
  const config = getConfig();
  return jsonResponse({
    ok: true,
    service: 'CotizaSalud cotizaciones',
    status: 'online',
    celular: config.celular,
    ejecutiva: getEjecutivaPublica(),
  });
}

/**
 * Subconjunto de la fila de la ejecutiva que es seguro publicar: doGet es público (lo lee
 * cualquier visitante), así que NUNCA debe devolver la fila completa (contiene password_hash,
 * id interno y otros datos). Se entrega solo lo que muestra la página.
 */
const EJECUTIVA_CAMPOS_PUBLICOS = ['nombre', 'cargo', 'telefono'];

function getEjecutivaPublica(): Record<string, string> | null {
  const full = getEjecutiva();
  if (!full) return null;
  const pub: Record<string, string> = {};
  EJECUTIVA_CAMPOS_PUBLICOS.forEach((k) => { pub[k] = full[k] || ''; });
  return pub;
}

/**
 * Lee la primera fila de datos de la hoja "Ejecutivos" y la devuelve como
 * objeto usando la fila 1 como nombres de columna (tal cual estén escritos
 * en el Sheet), para que el frontend muestre nombre/cargo/teléfono sin
 * datos hardcodeados. Por ahora se usa solo una ejecutiva (la primera fila).
 */
// Abrir la hoja y leerla es lo mas lento del script: se hace una vez por ejecucion
// y el resultado se guarda 10 minutos en cache (los cambios en el Sheet tardan hasta 10 min).
const CACHE_SEGUNDOS = 600;
// Datos fijos de la ejecutiva (ya no se leen de la hoja "Ejecutivos" del Sheet).
const EJECUTIVA_FIJA: Record<string, string> = {
  nombre: 'Verónica Palacios',
  cargo: 'Ejecutiva de Ventas',
  correo: 'segurosbupa23@gmail.com',
  telefono: '+56 9 8593 7193',
  instagram: 'cotizaseguros23',
};

function getEjecutiva(): Record<string, string> | null {
  return EJECUTIVA_FIJA;
}

function jsonResponse(body: Record<string, unknown>): GoogleAppsScript.Content.TextOutput {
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
const MIN_FILL_MS = 2500;
const MAX_POR_HORA = 40;

function checkSubmission(input: CotizacionInput): { silent?: boolean; error?: string } {
  if (input.hp && String(input.hp).length > 0) return { silent: true };
  if (typeof input.t !== 'number' || !isFinite(input.t)) {
    return { error: 'Actualiza la página e intenta de nuevo.' };
  }
  if (input.t < MIN_FILL_MS) return { silent: true };

  const nombre = (input.nombre || '').toString().trim();
  const email = (input.email || '').toString().trim();
  const digits = (input.telefono || '').toString().replace(/[^0-9]/g, '');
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

  const cache = CacheService.getScriptCache();
  const keyEmail = 'em:' + email.toLowerCase();
  if (cache.get(keyEmail)) return { silent: true };
  const keyHora = 'n:' + Utilities.formatDate(new Date(), 'America/Santiago', 'yyyyMMddHH');
  const count = parseInt(cache.get(keyHora) || '0', 10);
  if (count >= MAX_POR_HORA) {
    return { error: 'Recibimos muchas solicitudes. Escríbenos por WhatsApp y te atendemos de inmediato.' };
  }
  cache.put(keyEmail, '1', 600);
  cache.put(keyHora, String(count + 1), 3600);
  return {};
}

function escapeHtml(value: string): string {
  return value.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

/** Evita que Sheets interprete como formula un texto que empieza con = + - @ */
function safeCell(value: string | undefined): string {
  const v = value || '';
  return /^[=+\-@]/.test(v) ? "'" + v : v;
}

function appendCotizacion(input: CotizacionInput): void {
  const sheet = getOrCreateCotizacionesSheet();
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

function sendClientEmail(input: CotizacionInput, config: ConfigValues): void {
  const nombre = input.nombre || 'Cliente';
  const bodyLines = [
    `Hola ${nombre},`,
    '',
    'Gracias por cotizar tu seguro de salud con nosotros. Recibimos tus datos y te contactaremos en menos de 24 horas con una propuesta personalizada.',
    '',
    'Resumen de tu solicitud:',
    `- Sistema de salud: ${input.sistema || 'No indicado'}`,
    `- Plan de interés: ${input.interes || 'No indicado'}`,
    input.mensaje ? `- Mensaje: ${input.mensaje}` : '',
    '',
    'Si tienes urgencia, puedes escribirnos directo por WhatsApp.',
    '',
    'Saludos,',
  ].filter((line) => line !== '');

  const ejecutiva = getEjecutiva();
  const plainSignature = ejecutiva && ejecutiva['nombre'] ? ejecutiva['nombre'] : config.remitenteNombre;
  const body = bodyLines.concat(plainSignature).join('\n');

  const htmlBody =
    '<div style="font-family:Arial,Helvetica,sans-serif;font-size:14px;color:#0A2A43;line-height:1.55;">' +
    bodyLines.map((line) => (line === '' ? '<br>' : `<p style="margin:0 0 4px;">${escapeHtml(line)}</p>`)).join('') +
    buildSignatureHtml(ejecutiva, config) +
    '</div>';

  const logoBlob = Utilities.newBlob(
    Utilities.base64Decode(BUPA_LOGO_BASE64),
    'image/png',
    'bupa-logo.png'
  );
  const instagramIconBlob = Utilities.newBlob(
    Utilities.base64Decode(INSTAGRAM_ICON_BASE64),
    'image/png',
    'instagram-icon.png'
  );
  const fotoBlob = Utilities.newBlob(
    Utilities.base64Decode(VERONICA_FOTO_BASE64),
    'image/jpeg',
    'veronica-palacios.jpg'
  );

  MailApp.sendEmail({
    to: input.email as string,
    subject: config.asuntoCliente,
    body,
    htmlBody,
    name: config.remitenteNombre,
    replyTo: config.adminEmail,
    inlineImages: { bupaLogo: logoBlob, instagramIcon: instagramIconBlob, veronicaFoto: fotoBlob },
  });
}

/**
 * Firma en HTML para el correo del cliente, con los datos fijos de la ejecutiva
 * (EJECUTIVA_FIJA), su foto y el logo de Bupa, todo embebido en el correo. La foto
 * (VERONICA_FOTO_BASE64, en Logo.ts) es la de Verónica Palacios.
 */
function buildSignatureHtml(
  ejecutiva: Record<string, string> | null,
  config: ConfigValues
): string {
  const nombre = (ejecutiva && ejecutiva['nombre']) || config.remitenteNombre;
  const cargo = (ejecutiva && ejecutiva['cargo']) || '';
  const correo = (ejecutiva && ejecutiva['correo']) || config.adminEmail;
  const telefono = (ejecutiva && ejecutiva['telefono']) || config.celular;
  const instagram = (ejecutiva && ejecutiva['instagram']) || 'cotizaseguros23';
  const waDigits = telefono.toString().replace(/[^0-9]/g, '');

  return `
    <table cellpadding="0" cellspacing="0" border="0" style="font-family:Arial,Helvetica,sans-serif;margin-top:22px;border-top:2px solid #0079C8;max-width:420px;">
      <tr>
        <td valign="top" style="padding:14px 16px 0 0;"><img src="cid:veronicaFoto" width="72" height="72" alt="${nombre}" style="display:block;border:0;border-radius:50%;"></td>
        <td valign="top" style="padding-top:14px;">
          <table cellpadding="0" cellspacing="0" border="0" style="font-family:Arial,Helvetica,sans-serif;">
            <tr><td style="font-weight:bold;font-size:15px;color:#0A2A43;padding-bottom:2px;">${nombre}</td></tr>
            ${cargo ? `<tr><td style="font-size:11px;letter-spacing:.06em;color:#0079C8;font-weight:bold;padding-bottom:10px;">${cargo.toUpperCase()}</td></tr>` : ''}
            <tr><td style="font-size:13px;color:#4C6478;padding:3px 0;">✉️&nbsp; <a href="mailto:${correo}" style="color:#4C6478;text-decoration:none;">${correo}</a></td></tr>
            <tr><td style="font-size:13px;color:#25D366;padding:3px 0;">💬&nbsp; <a href="https://wa.me/${waDigits}" style="color:#25D366;text-decoration:none;">${telefono}</a></td></tr>
            <tr><td style="font-size:13px;color:#C13584;padding:3px 0;"><img src="cid:instagramIcon" width="16" height="16" alt="Instagram" style="vertical-align:middle;border:0;">&nbsp; <a href="https://instagram.com/${instagram}" style="color:#C13584;text-decoration:none;">${instagram}</a></td></tr>
            <tr><td style="padding:12px 0 4px;"><img src="cid:bupaLogo" width="88" alt="Bupa Seguros" style="display:block;border:0;"></td></tr>
          </table>
        </td>
      </tr>
    </table>
  `;
}

function sendAdminEmail(input: CotizacionInput, config: ConfigValues): void {
  const body = [
    'Se recibió una nueva cotización desde CotizaSalud.cl:',
    '',
    `Nombre: ${input.nombre || ''}`,
    `Teléfono: ${input.telefono || ''}`,
    `Correo: ${input.email || ''}`,
    `Sistema de salud: ${input.sistema || ''}`,
    `Plan de interés: ${input.interes || ''}`,
    `Mensaje: ${input.mensaje || ''}`,
    `Origen: ${input.origen || 'formulario'}`,
    `Fecha: ${new Date().toLocaleString('es-CL')}`,
  ].join('\n');

  MailApp.sendEmail({
    to: config.adminEmail,
    subject: config.asuntoAdmin,
    body,
    name: config.remitenteNombre,
  });
}

/**
 * Configuración fija en el código: el correo de aviso y los textos NO se leen del Sheet.
 * El Sheet se usa solo para registrar las cotizaciones (hoja "LeadsWeb").
 */
function getConfig(): ConfigValues {
  return { ...CONFIG_DEFAULTS };
}

let spreadsheetMemo: GoogleAppsScript.Spreadsheet.Spreadsheet | undefined;

function getTargetSpreadsheet(): GoogleAppsScript.Spreadsheet.Spreadsheet {
  if (!spreadsheetMemo) spreadsheetMemo = SpreadsheetApp.openById(TARGET_SPREADSHEET_ID);
  return spreadsheetMemo;
}

function getOrCreateCotizacionesSheet(): GoogleAppsScript.Spreadsheet.Sheet {
  const ss = getTargetSpreadsheet();
  let sheet = ss.getSheetByName(SHEET_COTIZACIONES);
  if (!sheet) {
    sheet = ss.insertSheet(SHEET_COTIZACIONES);
  }
  if (sheet.getLastRow() === 0) {
    sheet.appendRow(COTIZACIONES_HEADERS as unknown as string[]);
    sheet.getRange(1, 1, 1, COTIZACIONES_HEADERS.length).setFontWeight('bold');
    sheet.setFrozenRows(1);
  }
  return sheet;
}

/**
 * Ejecutar UNA VEZ manualmente desde el editor de Apps Script (▶ Run > setup)
 * para crear la hoja de cotizaciones con sus encabezados.
 */
function setup(): void {
  getOrCreateCotizacionesSheet();
}
