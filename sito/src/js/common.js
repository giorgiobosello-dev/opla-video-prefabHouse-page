import manifest from './img-manifest.json';
import { CONTACT } from './data.js';

export const ROOT = window.SITE_ROOT || './';
export const $ = (s, el = document) => el.querySelector(s);
export const $$ = (s, el = document) => [...el.querySelectorAll(s)];
export const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;

export const ICONS = {
  water: '<path d="M12 3s-6 7-6 11a6 6 0 0 0 12 0c0-4-6-11-6-11z"/>',
  sewer: '<path d="M4 6h10v5H9v9H4z"/><path d="M14 8h6M17 11v9"/>',
  bolt: '<path d="M13 2 5 14h6l-1 8 8-12h-6z"/>',
  door: '<rect x="6" y="3" width="12" height="18" rx="1"/><circle cx="15" cy="12" r=".8"/>',
  mesh: '<rect x="4" y="4" width="16" height="16" rx="1"/><path d="M4 9h16M4 14h16M9 4v16M14 4v16"/>',
  ceiling: '<path d="M5 9h14"/><path d="M7 9a5 5 0 0 0 10 0"/><path d="M12 3v6M9 18l-1 2M12 18v3M15 18l1 2"/>',
  bulb: '<path d="M9 18h6M10 21h4"/><path d="M12 3a6 6 0 0 0-3.5 10.9c.8.6 1.2 1.4 1.2 2.1h4.6c0-.7.4-1.5 1.2-2.1A6 6 0 0 0 12 3z"/>',
  socket: '<rect x="4" y="4" width="16" height="16" rx="3"/><circle cx="12" cy="12" r="4"/><path d="M10.5 12h.01M13.5 12h.01"/>',
  panel: '<rect x="4" y="3" width="16" height="18" rx="1.5"/><path d="M7 8h10M8 12v4M11 12v4M14 12v4M17 12v4"/>',
  bath: '<path d="M4 12h16v3a4 4 0 0 1-4 4H8a4 4 0 0 1-4-4z"/><path d="M6 12V6a2 2 0 0 1 4 0"/><path d="M7 19l-1 2M17 19l1 2"/>',
  kitchen: '<rect x="3" y="9" width="18" height="11" rx="1"/><path d="M3 13h18M12 13v7"/><path d="M15 9V5h3"/>',
  noapp: '<rect x="6" y="3" width="12" height="18" rx="1.5"/><path d="M6 9h12"/><path d="M3 3l18 18"/>',
  truck: '<path d="M3 6h11v9H3z"/><path d="M14 9h4l3 3v3h-7"/><circle cx="7" cy="17.5" r="1.8"/><circle cx="17" cy="17.5" r="1.8"/>',
  tool: '<path d="M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 0 0 5.4-5.4l-2.5 2.5-2.4-.6-.6-2.4z"/>',
  plug: '<path d="M9 2v6M15 2v6"/><path d="M6 8h12v3a6 6 0 0 1-12 0z"/><path d="M12 17v5"/>',
  doc: '<path d="M6 2h9l4 4v16H6z"/><path d="M14 2v5h5M9 12h7M9 16h7"/>',
  slab: '<path d="M2 15l10-5 10 5-10 5z"/><path d="M2 15v3l10 5 10-5v-3"/>',
  cert: '<circle cx="12" cy="9" r="5"/><path d="M9 13l-2 8 5-3 5 3-2-8"/>',
  struttura: '<path d="M3 21V9l9-6 9 6v12"/><path d="M3 9h18M8 21V9M16 21V9"/>',
  pareti: '<rect x="3" y="4" width="18" height="16" rx="1"/><path d="M8 4v16M3 9h5M3 14h5"/>',
  floor: '<path d="M3 17l9-5 9 5-9 5z"/><path d="M7.5 14.5l9 5M12 12l4.5 2.5"/>',
  window: '<rect x="4" y="3" width="16" height="18" rx="1"/><path d="M12 3v18M4 12h16"/>',
  ac: '<rect x="3" y="5" width="18" height="8" rx="2"/><path d="M6 10h12"/><path d="M8 16q1 2 0 4M12 16q1 2 0 4M16 16q1 2 0 4"/>',
  wa: '<path d="M12 3a9 9 0 0 0-7.8 13.4L3 21l4.7-1.2A9 9 0 1 0 12 3z"/><path d="M9 8.5c0 3.5 3 6.5 6.5 6.5l1-1.6-2-1-1 .9a4.6 4.6 0 0 1-2.4-2.4l.9-1-1-2z"/>',
  phone: '<path d="M5 3h4l2 5-2.5 1.5a11 11 0 0 0 6 6L16 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 5a2 2 0 0 1 2-2z"/>',
  mail: '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
  arrow: '<path d="M5 12h14M13 6l6 6-6 6"/>',
  play: '<path d="M8 5v14l11-7z"/>',
  cube: '<path d="M12 2l9 5v10l-9 5-9-5V7z"/><path d="M12 22V12M3 7l9 5 9-5"/>',
  ar: '<path d="M4 8V5a1 1 0 0 1 1-1h3M16 4h3a1 1 0 0 1 1 1v3M20 16v3a1 1 0 0 1-1 1h-3M8 20H5a1 1 0 0 1-1-1v-3"/><path d="M12 7l5 3v5l-5 3-5-3v-5z"/>',
  pdf: '<path d="M6 2h9l4 4v16H6z"/><path d="M14 2v5h5"/><path d="M9 14h6M9 17h4"/>',
};
export const icon = (k, cls = '') => `<svg class="ic ${cls}" viewBox="0 0 24 24" aria-hidden="true">${ICONS[k] || ''}</svg>`;

// <picture> with AVIF + WebP from the generated manifest
export function pic(name, alt, { sizes = '100vw', cls = '', lazy = true, priority = false } = {}) {
  const m = manifest[name]; if (!m) return '';
  const ws = m.widths; const src = t => ws.map(w => `${ROOT}img/${name}-${w}.${t} ${w}w`).join(', ');
  const big = ws[ws.length - 1];
  return `<picture class="${cls}"><source type="image/avif" srcset="${src('avif')}" sizes="${sizes}"><img src="${ROOT}img/${name}-${big}.webp" srcset="${src('webp')}" sizes="${sizes}" width="${m.w}" height="${m.h}" alt="${alt}" ${lazy && !priority ? 'loading="lazy" decoding="async"' : ''} ${priority ? 'fetchpriority="high"' : ''}></picture>`;
}
export const imgUrl = (name, w) => { const m = manifest[name]; if (!m) return ''; const ws = m.widths; const ww = w ? ws.find(x => x >= w) || ws[ws.length - 1] : ws[ws.length - 1]; return `${ROOT}img/${name}-${ww}.webp`; };

// ---- analytics hook: no third-party tracking is installed. Events are only pushed to a
// dataLayer if the site owner adds a consent-managed tag later.
export function track(name, data = {}) {
  try {
    if (window.OPLA_ANALYTICS_CONSENT === true && Array.isArray(window.dataLayer)) window.dataLayer.push({ event: 'opla_' + name, ...data });
  } catch (e) { }
}

// ---- saved configuration (local only)
const KEY = 'opla-config-v2';
export function loadConfig() { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } }
export function saveConfig(c) { try { localStorage.setItem(KEY, JSON.stringify(c)); } catch (e) { } }

export function waLink(text) { return `https://wa.me/${CONTACT.wa}?text=${encodeURIComponent(text)}`; }

// ---- navigation: transparent over the hero, solid on scroll, current section indicator
export function initNav() {
  const nav = $('.nav'); if (!nav) return;
  const onScroll = () => nav.classList.toggle('solid', scrollY > 40);
  onScroll(); addEventListener('scroll', onScroll, { passive: true });
  const btn = $('.nav-toggle'), menu = $('.nav-menu');
  if (btn) btn.addEventListener('click', () => { const o = !document.body.classList.contains('menu-open'); document.body.classList.toggle('menu-open', o); btn.setAttribute('aria-expanded', o); });
  $$('.nav-menu a').forEach(a => a.addEventListener('click', () => { document.body.classList.remove('menu-open'); btn && btn.setAttribute('aria-expanded', 'false'); }));
  // current section
  const links = $$('.nav-menu a[href*="#"]');
  const map = new Map(); links.forEach(a => { const id = a.getAttribute('href').split('#')[1]; const el = id && document.getElementById(id); if (el) map.set(el, a); });
  if (map.size) {
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { links.forEach(l => l.classList.remove('on')); map.get(e.target).classList.add('on'); } }), { rootMargin: '-45% 0px -50% 0px' });
    map.forEach((a, el) => io.observe(el));
  }
}

// ---- reveal-on-scroll (masks, typography, fades)
export function initReveal() {
  const els = $$('[data-reveal]');
  if (reduced || !('IntersectionObserver' in window)) { els.forEach(e => e.classList.add('in')); return; }
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -12% 0px' });
  els.forEach(e => io.observe(e));
}

// ---- signature transition: two panels that open sideways, like the house
export function brandTransition(href) {
  if (reduced) { location.href = href; return; }
  const t = $('.brand-trans'); if (!t) { location.href = href; return; }
  t.classList.add('closing');
  setTimeout(() => { location.href = href; }, 620);
}
export function initTransitions() {
  const t = $('.brand-trans');
  if (t) { requestAnimationFrame(() => t.classList.add('opening')); setTimeout(() => t.classList.remove('opening', 'closing'), 1200); }
  $$('a[data-trans]').forEach(a => a.addEventListener('click', e => {
    if (e.metaKey || e.ctrlKey || e.shiftKey) return;
    e.preventDefault(); brandTransition(a.href);
  }));
  addEventListener('pageshow', e => { if (e.persisted && t) t.classList.remove('closing'); });
}

// ---- sticky commercial bar (appears after the hero)
export function initBar() {
  const bar = $('.cbar'); if (!bar) return;
  const hero = $('.hero');
  const io = new IntersectionObserver(([e]) => bar.classList.toggle('show', !e.isIntersecting), { threshold: 0.05 });
  if (hero) io.observe(hero); else bar.classList.add('show');
  $$('[data-wa]').forEach(a => a.addEventListener('click', () => track('whatsapp_click', { from: a.dataset.wa })));
  $$('a[href$=".pdf"]').forEach(a => a.addEventListener('click', () => track('brochure_download')));
}

// ---- lead form → Google Sheets (Apps Script web app) + WhatsApp alternative
export async function endpoint() {
  if (window.__opla_ep !== undefined) return window.__opla_ep;
  try { const j = await fetch(ROOT + 'opla-config.json', { cache: 'no-store' }).then(r => r.json()); window.__opla_ep = j.endpoint || ''; }
  catch (e) { window.__opla_ep = ''; }
  return window.__opla_ep;
}
export function initLeadForm(form, getConfig = () => null) {
  if (!form) return;
  const err = $('.ferr', form), ok = form.parentElement.querySelector('.leadok');
  form.addEventListener('submit', async e => {
    e.preventDefault(); err.textContent = '';
    const f = new FormData(form); const v = k => (f.get(k) || '').toString().trim();
    if (!v('nome')) return err.textContent = 'Inserisci nome e cognome.';
    if (!v('telefono') && !v('email')) return err.textContent = 'Inserisci almeno un telefono o un’email.';
    if (v('email') && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v('email'))) return err.textContent = 'Controlla l’indirizzo email.';
    if (!form.consenso.checked) return err.textContent = 'Per inviare la richiesta serve il consenso al trattamento dei dati.';
    const cfg = getConfig() || {};
    const note = [v('appuntamento') ? '[Richiesta appuntamento in showroom]' : '', cfg.pareti ? `[Pareti interne: ${cfg.pareti}]` : '', v('messaggio')].filter(Boolean).join(' ');
    const payload = {
      nome: v('nome'), telefono: v('telefono'), email: v('email'), comune: v('comune'), contatto: v('contatto') || 'Telefono',
      versione: cfg.versioneLabel || v('versione'), modello: cfg.modelloLabel || v('modello'), layout: cfg.layout || '', struttura: cfg.struttura || '',
      rivestimento: cfg.rivestimento || '', pavimento: cfg.pavimento || '', bagno: cfg.bagno || '', ante: cfg.ante || '', piano: cfg.piano || '',
      optional: cfg.optional || '', note, website: v('website'), consenso: true, pagina: location.href.split('#')[0],
    };
    const btn = $('button[type=submit]', form); const label = btn.innerHTML; btn.disabled = true; btn.textContent = 'Invio in corso…';
    const ep = await endpoint();
    if (!ep) { // no receiving system configured: never pretend it was sent
      err.innerHTML = 'Il modulo online non è al momento disponibile: usa WhatsApp, il telefono o l’email qui accanto.'; btn.disabled = false; btn.innerHTML = label; return;
    }
    try {
      await fetch(ep, { method: 'POST', mode: 'no-cors', headers: { 'Content-Type': 'text/plain;charset=utf-8' }, body: JSON.stringify(payload) });
      track('lead_submit', { versione: payload.versione, modello: payload.modello });
      form.hidden = true; if (ok) { ok.hidden = false; ok.scrollIntoView({ block: 'center', behavior: reduced ? 'auto' : 'smooth' }); }
    } catch (x) {
      err.textContent = 'Invio non riuscito: controlla la connessione oppure scrivici su WhatsApp.'; btn.disabled = false; btn.innerHTML = label;
    }
  });
}

export function leadFormHTML({ id = 'lead', withModel = true, title = 'Richiedi il preventivo', submit = 'Richiedi il preventivo della tua Oplà', ok = '' } = {}) {
  return `<form class="lead" id="${id}" novalidate>
    <div class="lf-grid">
      <label>Nome e cognome*<input name="nome" autocomplete="name" required></label>
      <label>Telefono**<input name="telefono" type="tel" autocomplete="tel" inputmode="tel"></label>
      <label>Email**<input name="email" type="email" autocomplete="email"></label>
      <label>Comune o provincia di installazione<input name="comune" autocomplete="address-level2"></label>
      ${withModel ? `<label>Modello di interesse<select name="modello"><option>Oplà 37 m²</option><option>Oplà 50–55 m²</option><option>Oplà 70 m²</option><option>Due livelli</option><option>Progetto personalizzato</option></select></label>
      <label>Versione<select name="versione"><option>Versione Luxury</option><option>Versione Standard</option><option>Da valutare</option></select></label>` : ''}
      <label>Preferisci essere ricontattato via<select name="contatto"><option>Telefono</option><option>WhatsApp</option><option>Email</option></select></label>
      <label class="full">Messaggio<textarea name="messaggio" rows="3" placeholder="Tempi, utilizzo previsto, domande…"></textarea></label>
      <input name="website" tabindex="-1" autocomplete="off" class="hp" aria-hidden="true">
    </div>
    <label class="chk"><input type="checkbox" name="appuntamento" value="1"> <span>Vorrei anche un appuntamento in showroom a Melilli</span></label>
    <label class="chk"><input type="checkbox" name="consenso" required> <span>Acconsento al trattamento dei miei dati da parte di Bosello Srl (Via Croce, 96010 Melilli – SR), titolare del trattamento, al solo fine di essere ricontattato per questa richiesta (Reg. UE 2016/679).*</span></label>
    <p class="small">* obbligatorio · ** almeno un recapito. Nessuna registrazione richiesta.</p>
    <p class="ferr" role="alert"></p>
    <button class="btn btn-lime btn-xl" type="submit">${submit} ${icon('arrow')}</button>
  </form>
  <div class="leadok" hidden>${ok || '<h3>Richiesta inviata.</h3><p>Ti ricontatteremo al più presto con il preventivo personalizzato. Se preferisci, scrivici subito su WhatsApp.</p>'}</div>`;
}

export function initCommon() { initNav(); initReveal(); initTransitions(); initBar(); }
