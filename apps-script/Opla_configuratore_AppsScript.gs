/**
 * Oplà – raccolta richieste dal configuratore (Google Sheets + Apps Script)
 * 1) Progetto Apps Script collegato al foglio indicato in SHEET_ID.
 * 2) Esegui una volta la funzione "setup" (autorizza quando richiesto).
 * 3) Distribuisci → Nuova distribuzione → Tipo: App web → Esegui come: Me → Chi ha accesso: Chiunque → Distribuisci.
 * 4) Copia l'URL dell'app web (termina con /exec) e invialo a chi aggiorna la presentazione.
 */
const NOTIFY_TO = 'alessandro.bosello@oasibosello.it';   // chi riceve la notifica email per ogni nuova richiesta
const SHEET_NAME = 'Richieste';
const SHEET_ID = 'INCOLLA_QUI_ID_DEL_FOGLIO';   // foglio "Oplà – Richieste configuratore"
function book() { return SpreadsheetApp.openById(SHEET_ID); }
const HEADERS = ['Data e ora', 'Nome e cognome', 'Telefono', 'Email', 'Comune di installazione', 'Contatto preferito',
  'Versione', 'Modello', 'Layout', 'Colore struttura', 'Rivestimento murale', 'Pavimento SPC', 'Rivestimenti bagno',
  'Ante cucina', 'Piano cucina', 'Optional', 'Note del cliente', 'Consenso privacy', 'Pagina di provenienza', 'Stato', 'Note interne'];

function setup() {
  const ss = book();
  ss.rename('Oplà – Richieste configuratore');
  const first = ss.getSheets()[0]; if (first.getName() !== SHEET_NAME && !ss.getSheetByName(SHEET_NAME)) first.setName(SHEET_NAME);
  let sh = ss.getSheetByName(SHEET_NAME) || ss.insertSheet(SHEET_NAME);
  sh.getRange(1, 1, 1, HEADERS.length).setValues([HEADERS]).setFontWeight('bold').setBackground('#21428F').setFontColor('#FFFFFF');
  sh.setFrozenRows(1);
  sh.setColumnWidths(1, HEADERS.length, 170);
  const rule = SpreadsheetApp.newDataValidation().requireValueInList(['Da contattare', 'Contattato', 'Preventivo inviato', 'Visita showroom', 'Chiuso'], true).build();
  sh.getRange(2, HEADERS.indexOf('Stato') + 1, 1000, 1).setDataValidation(rule);
}

function doPost(e) {
  const lock = LockService.getScriptLock(); lock.waitLock(10000);
  try {
    const d = JSON.parse(e.postData.contents || '{}');
    if (d.website) return out({ ok: true });                // campo trappola anti-spam
    if (!d.nome || !(d.telefono || d.email) || d.consenso !== true) return out({ ok: false, error: 'dati mancanti' });
    const clean = v => String(v || '').replace(/^[=+\-@]/, "'").slice(0, 1000);   // evita formule iniettate
    const sh = book().getSheetByName(SHEET_NAME) || (setup(), book().getSheetByName(SHEET_NAME));
    const row = [Utilities.formatDate(new Date(), 'Europe/Rome', 'dd/MM/yyyy HH:mm'), d.nome, d.telefono ? "'" + String(d.telefono).replace(/^'+/, '') : '', d.email, d.comune, d.contatto, d.versione, d.modello, d.layout, d.struttura, d.rivestimento,
      d.pavimento, d.bagno, d.ante, d.piano, d.optional, d.note, d.consenso ? 'Sì – ' + new Date().toISOString() : 'No', d.pagina, 'Da contattare', ''].map((v, i) => (i === 0 || i === 2) ? v : clean(v));
    sh.appendRow(row);
    if (NOTIFY_TO) {
      MailApp.sendEmail({
        to: NOTIFY_TO,
        subject: 'Nuova richiesta Oplà – ' + clean(d.nome) + ' (' + clean(d.versione) + ')',
        body: 'Nuova configurazione dal sito Oplà\n\n' + HEADERS.slice(1, 18).map((h, i) => h + ': ' + row[i + 1]).join('\n') +
              '\n\nApri il foglio: ' + book().getUrl()
      });
    }
    return out({ ok: true });
  } catch (err) {
    return out({ ok: false, error: String(err) });
  } finally { lock.releaseLock(); }
}
function doGet() { return out({ ok: true, service: 'Oplà configuratore' }); }
function out(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }
