import '../css/base.css';
import '../css/config.css';
import { $, $$, ROOT, reduced, initCommon, pic, imgUrl, icon, track, loadConfig, saveConfig, waLink, initLeadForm, leadFormHTML, brandTransition } from './common.js';
import { OPTIONALS, ROOMS, PRICE, CONTACT } from './data.js';
import { Sound, bindSoundButtons } from './audio.js';
import planSvg from '../plan.svg?raw';

initCommon(); bindSoundButtons();
track('configurator_open');

// ---------------- options (labels shown to the client)
const SIZES = [
  { id: '37', t: 'Oplà 37 m²', d: 'Il modello di riferimento: 2 camere, bagno, cucina living.', visual: true },
  { id: '50', t: 'Oplà 50–55 m²', d: 'Su richiesta: progetto personalizzato.' },
  { id: '70', t: 'Oplà 70 m²', d: 'Su richiesta: progetto personalizzato.' },
  { id: 'custom', t: 'Configurazione personalizzata', d: 'Distribuzione e dimensioni su misura.' },
  { id: 'due', t: 'Due livelli', d: 'Da valutare su progetto e autorizzazioni.' },
];
const VERS = [{ id: 'luxury', t: 'Luxury', d: 'Struttura nera, grandi superfici vetrate, rivestimento effetto legno.', img: 'ver-luxury' },
  { id: 'standard', t: 'Standard', d: 'Struttura bianca, finestre tradizionali, rivestimento effetto legno.', img: 'ver-standard' }];
const FRAMES = [{ id: 'bianco', t: 'Bianco', c: '#DCDCD7' }, { id: 'nero', t: 'Nero', c: '#141516' }, { id: 'antracite', t: 'Antracite', c: '#2C2F33' }];
const CLADS = [{ id: 'bianco', t: 'Bianco', img: 'sw-clad-bianco' }, { id: 'legno_chiaro', t: 'Legno chiaro', img: 'sw-clad-legno-chiaro' }, { id: 'legno_scuro', t: 'Legno scuro', img: 'sw-clad-legno-scuro' }, { id: 'antracite', t: 'Antracite', img: 'sw-clad-antracite' }];
const CLAD_EXTRA = [{ id: 'noce', t: 'Noce', tex: 'clad_noce' }, { id: 'ebano', t: 'Ebano', tex: 'clad_ebano' }, { id: 'acero', t: 'Acero', tex: 'clad_acero' }, { id: 'pietra_chiara', t: 'Pietra chiara', tex: 'clad_pietra_chiara' }, { id: 'pietra_antracite', t: 'Pietra antracite', tex: 'clad_pietra_antracite' }];
const FLOORS = [{ id: 'chiaro', t: 'Legno chiaro', img: 'sw-spc-chiaro' }, { id: 'medio', t: 'Legno medio', img: 'sw-spc-medio' }, { id: 'scuro', t: 'Legno scuro', img: 'sw-spc-scuro' }];
const BATHS = [{ id: 'marmo_bianco', t: 'Effetto marmo bianco', img: 'sw-bagno-marmo-bianco' }, { id: 'marmo_grigio', t: 'Effetto marmo grigio', img: 'sw-bagno-marmo-grigio' }, { id: 'marmo_scuro', t: 'Effetto marmo scuro', img: 'sw-bagno-marmo-scuro' },
  { id: 'pietra', t: 'Effetto pietra', img: 'sw-bagno-pietra' }, { id: 'resina_grigia', t: 'Effetto resina grigia', img: 'sw-bagno-resina-g' }, { id: 'resina_beige', t: 'Effetto resina beige', img: 'sw-bagno-resina-b' }];
const ANTES = [{ id: 'bianco', t: 'Bianco', img: 'sw-ante-bianco' }, { id: 'rovere', t: 'Rovere', img: 'sw-ante-rovere' }, { id: 'salvia', t: 'Verde salvia', img: 'sw-ante-salvia' }, { id: 'cemento', t: 'Grigio cemento', img: 'sw-ante-cemento' }];
const TOPS = [{ id: 'marmo', t: 'Effetto marmo bianco', img: 'sw-top-marmo' }, { id: 'quarzo', t: 'Quarzo grigio', img: 'sw-top-quarzo' }];
const WALLS = [{ id: 'bianco', t: 'Bianco (di serie)', c: '#ECE9E2' }, { id: 'perla', t: 'Grigio perla', c: '#D9D9D4' }, { id: 'tortora', t: 'Tortora', c: '#CBBFAF' }, { id: 'salvia', t: 'Salvia', c: '#BFC8B4' }, { id: 'sabbia', t: 'Sabbia', c: '#E3D6BE' }];
const STEPS = [
  ['dimensione', 'Dimensione'], ['versione', 'Versione'], ['struttura', 'Struttura'], ['rivestimento', 'Rivestimento'], ['pavimenti', 'Pavimenti'],
  ['layout', 'Pianta'], ['interni', 'Bagno e cucina'], ['optional', 'Optional'], ['riepilogo', 'Riepilogo'],
];
const VD = { luxury: { frame: 'nero', clad: 'legno_chiaro' }, standard: { frame: 'bianco', clad: 'legno_scuro' } };

// ---------------- state (restored from local storage, URL or share link)
const saved = loadConfig();
const S = Object.assign({ size: '37', version: 'luxury', frame: 'nero', clad: 'legno_chiaro', floor: 'medio', layout: 'A', bath: 'marmo_bianco', ante: 'bianco', top: 'marmo', wall: 'bianco', opts: [], light: 'calda' }, saved.state || {});
const q = new URLSearchParams(location.search);
if (q.get('c')) { try { Object.assign(S, JSON.parse(decodeURIComponent(escape(atob(q.get('c')))))); } catch (e) { } }
if (q.get('versione') && VD[q.get('versione')]) { S.version = q.get('versione'); Object.assign(S, VD[S.version]); }
if (q.get('struttura')) S.frame = q.get('struttura');
if (q.get('rivestimento')) S.clad = q.get('rivestimento');
if (q.get('pavimento')) S.floor = q.get('pavimento');
if (q.get('optional') && OPTIONALS.some(o => o.id === q.get('optional')) && !S.opts.includes(q.get('optional'))) S.opts.push(q.get('optional'));
let step = 0;
if (location.hash === '#optional') step = 7; else if (location.hash === '#interni') step = 6; else if (location.hash === '#riepilogo') step = 8;
else if (q.get('versione')) step = 1;

const lbl = (arr, id) => (arr.find(x => x.id === id) || CLAD_EXTRA.find(x => x.id === id) || {}).t || id;
function summary() {
  const sz = SIZES.find(x => x.id === S.size);
  return {
    modelloLabel: sz.t, versioneLabel: 'Versione ' + lbl(VERS, S.version), struttura: lbl(FRAMES, S.frame),
    rivestimento: lbl(CLADS, S.clad) + (CLAD_EXTRA.some(x => x.id === S.clad) ? ' (finitura su richiesta)' : ''),
    pavimento: 'SPC ' + lbl(FLOORS, S.floor).toLowerCase(), layout: 'Disposizione standard', bagno: lbl(BATHS, S.bath),
    ante: lbl(ANTES, S.ante), piano: lbl(TOPS, S.top), pareti: lbl(WALLS, S.wall),
    optional: S.opts.length ? S.opts.map(id => OPTIONALS.find(o => o.id === id).t).join(', ') : 'nessuno',
  };
}
function persist() { saveConfig({ ...loadConfig(), state: S, summary: summary(), version: S.version, frame: S.frame, clad: S.clad, floor: S.floor }); }

// ---------------- UI builders
const prog = $('#cfg-progress');
STEPS.forEach(([id, t], i) => prog.insertAdjacentHTML('beforeend', `<li><button data-step="${i}" aria-label="Fase ${i + 1}: ${t}"><span>${String(i + 1).padStart(2, '0')}</span><b>${t}</b></button></li>`));
prog.insertAdjacentHTML('afterend', '<p class="cfg-now" id="cfg-now" aria-live="polite"></p>');
$$('button', prog).forEach(b => b.addEventListener('click', () => go(+b.dataset.step)));
const host = $('#steps');
const sw = (group, items, kind = 'img') => `<div class="opts ${kind}" data-group="${group}" role="radiogroup">${items.map(o => `
  <button class="opt" role="radio" data-v="${o.id}" aria-checked="${S[group] === o.id}">
    ${kind === 'color' ? `<i style="background:${o.c}"></i>` : kind === 'card' ? `<span class="oc-img">${o.img ? pic(o.img, '', { sizes: '300px' }) : ''}</span>` : kind === 'list' ? '' : `<i class="sw-img" style="background-image:url(${o.tex ? ROOT + 'models/tex/' + o.tex + '.webp' : imgUrl(o.img)})"></i>`}
    <span><b>${o.t}</b>${o.d ? `<small>${o.d}</small>` : ''}</span></button>`).join('')}</div>`;
host.innerHTML = `
<section class="step" data-step="0"><h2>Quanto spazio ti serve?</h2>
  ${sw('size', SIZES, 'list')}<p class="note" id="size-note"></p></section>
<section class="step" data-step="1"><h2>Standard o Luxury?</h2>
  ${sw('version', VERS, 'card')}<p class="note">Cambia la facciata e l’immagine; superficie, distribuzione e apertura restano identiche. Il modello 3D si aggiorna in tempo reale.</p></section>
<section class="step" data-step="2"><h2>Il colore della struttura</h2>${sw('frame', FRAMES, 'color')}</section>
<section class="step" data-step="3"><h2>Il rivestimento</h2>${sw('clad', CLADS)}
  <details class="more"><summary>Altre finiture su richiesta <small>esempi da provare sul modello</small></summary>${sw('clad', CLAD_EXTRA)}<p class="note">Finiture d’esempio: disponibilità e prezzo da verificare in showroom.</p></details></section>
<section class="step" data-step="4"><h2>Il pavimento</h2>${sw('floor', FLOORS)}<p class="note">Ti mostriamo l’interno: guarda il pavimento cambiare.</p></section>
<section class="step" data-step="5"><h2>La pianta</h2>
  <div class="cfg-plan">${planSvg}</div>
  <p class="note"><b>Questa è la disposizione standard</b>: due camere, bagno, cucina living. Può cambiare in base alla casa e alle tue esigenze: scrivicelo nel messaggio finale e la definiamo insieme.</p></section>
<section class="step" data-step="6"><h2>Le finiture interne</h2>
  <h3>Rivestimento del bagno</h3>${sw('bath', BATHS)}
  <h3>Ante della cucina</h3>${sw('ante', ANTES)}
  <h3>Piano di lavoro</h3>${sw('top', TOPS)}
  <h3>Pareti interne <small>simulazione</small></h3>${sw('wall', WALLS, 'color')}
  <p class="note">Le pareti interne sono bianche di serie: le altre tinte sono una simulazione, da verificare in showroom.</p></section>
<section class="step" data-step="7" id="optional"><h2>Gli optional</h2>
  <div class="optl">${OPTIONALS.map(o => `<label class="oo"><input type="checkbox" value="${o.id}" ${S.opts.includes(o.id) ? 'checked' : ''}><span class="oo-img">${o.img ? pic(o.img, '', { sizes: '200px' }) : `<span class="oo-ill">${icon(o.id === 'climatizzazione' ? 'ac' : 'bulb')}</span>`}</span><span class="oo-t"><b>${o.t}</b><small>${o.d}${o.model ? ' <em>Visibile sul modello 3D</em>' : ''}</small></span><i class="oo-check"></i></label>`).join('')}</div>
  <div class="lightctl"><h3>Atmosfera luci interne</h3><div class="opts color" data-group="light">${[['calda', 'Calda', '#ffd6a8'], ['neutra', 'Neutra', '#fff1e0'], ['fredda', 'Fredda', '#e6f0ff']].map(([id, t, c]) => `<button class="opt" data-v="${id}" aria-checked="${S.light === id}"><i style="background:${c}"></i><span><b>${t}</b></span></button>`).join('')}</div></div>
  <p class="note">Gli optional comportano un costo aggiuntivo, definito nel preventivo. Nessun prezzo degli optional viene mostrato qui.</p></section>
<section class="step" data-step="8" id="riepilogo"><h2>La tua Oplà</h2>
  <figure class="snap" id="snap"><span class="tag">Anteprima della tua configurazione · render 3D</span></figure>
  <dl class="sum" id="sum"></dl>
  <div class="conds"><p class="mono">Condizioni commerciali</p><p><b>${PRICE.from}*</b> per Oplà 37 m², modello di riferimento.</p><p>*${PRICE.note} Consegna prevista 4–5 mesi dall’ordine. Il prezzo finale si determina con un preventivo personalizzato.</p></div>
  <div class="sum-act">
    <button class="chip" id="act-save">${icon('cube')}Salva</button><button class="chip" id="act-print">Stampa</button><button class="chip" id="act-pdf">${icon('pdf')}Scarica PDF</button><button class="chip" id="act-share">Condividi link</button><button class="chip" id="act-reset">Ricomincia</button>
  </div>
  <div class="quote" id="invia">
    <p class="mono q-k">Ultimo passo</p>
    <h3>Invia la tua configurazione</h3>
    <p class="small">Lasciaci nome e un recapito: riceviamo tutte le tue scelte e <b>ti ricontattiamo noi</b> con il preventivo personalizzato. Nessun impegno.</p>
    <div class="q-form" id="q-form"></div>
    <div class="q-alt"><span>Preferisci scriverci subito?</span><a class="btn btn-ghost" href="#" id="q-wa" target="_blank" rel="noopener">${icon('wa')}Invia su WhatsApp</a></div>
  </div></div></section>`;

// ---------------- 3D
// exterior camera: further back when the viewer is narrow, so the whole house stays in frame
function extCam() {
  const el = $('#slot-cfg'), a = el.clientWidth / Math.max(1, el.clientHeight);
  const k = a >= 1.45 ? 1 : a >= 1 ? 1 + (1.45 - a) * 0.7 : a >= 0.75 ? 1.32 : 1.15;
  return [-11.2 * k, 1.9 * k + 0.3, 8.6 * k];
}
let stage = null, mod = null;
(async () => {
  try {
    mod = await import('./stage.js');
    if (!mod.webglAvailable()) throw new Error('no webgl');
    stage = new mod.Stage({ version: S.version });
    await stage.init();
    window.__stage = stage;
    const slot = $('#slot-cfg');
    stage.attach(slot, { controls: true, autoRotate: !reduced, camera: extCam(), target: [0, 1.1, 0], minDistance: 6, maxDistance: 26 });
    stage.setVisible(true); await stage.setScenery(true); stage.setEnv('giorno');
    new IntersectionObserver(([e]) => stage.setVisible(e.isIntersecting)).observe(slot);
    applyAll(); setupAR();
    stage.on('interact', () => { if (mode === 'interior') $('#view-hint').classList.add('gone'); });
    render(); // re-apply current step view
  } catch (e) { console.warn('3D non disponibile', e); no3d(); }
})();
// senza 3D: fotografie di prodotto e render, il configuratore resta completo
let flat = false;
function no3d() {
  flat = true; document.body.classList.add('no3d'); $('#cfg-notice').hidden = false; $('#cfg-notice').textContent = 'Su questo dispositivo ti mostriamo le fotografie al posto del modello 3D. Tutte le scelte funzionano e vengono salvate.'; setTimeout(() => $('#cfg-notice').hidden = true, 9000); flatImg();
}
function flatImg() { if (!flat) return; const id = STEPS[step][0], f = $('#slot-cfg .fallback'), n = id === 'pavimenti' ? 'real-living' : id === 'interni' ? 'real-kitchen2' : id === 'layout' ? 'real-entry' : S.version === 'luxury' ? 'ver-luxury' : 'ver-standard'; if (f.dataset.n !== n) { f.dataset.n = n; f.innerHTML = pic(n, 'Oplà', { sizes: '70vw', priority: true }); } }
function applyAll() {
  flatImg(); if (!stage) return;
  stage.setVersion(S.version).then(() => {
    stage.setLook({ frame: S.frame, clad: S.clad, floor: S.floor, wall: S.wall, ante: S.ante, top: S.top, bath: S.bath });
    stage.setOptionals(S.opts);
    stage.setLighting(1, { calda: 0xffd6a8, neutra: 0xfff1e0, fredda: 0xe6f0ff }[S.light]);
  });
}

// ---------------- view modes: exterior / interior walk
let mode = 'exterior';
const roomsEl = $('#rooms');
ROOMS.forEach(r => roomsEl.insertAdjacentHTML('beforeend', `<button class="chip" data-room="${r.id}">${r.t}</button>`));
$$('[data-room]', roomsEl).forEach(b => b.addEventListener('click', () => goRoom(b.dataset.room)));
async function setMode(m, room) {
  mode = m;
  $$('[data-mode]').forEach(b => b.setAttribute('aria-selected', b.dataset.mode === m));
  roomsEl.hidden = m !== 'interior'; $('#ext-tools').hidden = m === 'interior'; $('.mood').hidden = m === 'interior';
  $('#view-hint').textContent = m === 'interior' ? 'Trascina per guardarti intorno · scegli una stanza' : 'Trascina per ruotare · rotella o pizzica per ingrandire';
  $('#view-tag').textContent = m === 'interior' ? 'Simulazione 3D degli interni · arredi d’esempio non inclusi' : 'Modello 3D illustrativo';
  if (!stage) return;
  if (m === 'interior') { await stage.setInteriorMode(true); if (mode !== 'interior') return; goRoom(room || 'living', 0); track('interior_walk'); }
  else { await stage.setInteriorMode(false); if (mode !== 'exterior') return; stage.autoRotate = rotOn; stage.flyTo(extCam(), [0, 1.1, 0], 1.2); }
}
function goRoom(id, dur = 1.3) {
  const r = ROOMS.find(x => x.id === id); if (!r || !stage) return;
  $$('[data-room]', roomsEl).forEach(b => b.setAttribute('aria-pressed', b.dataset.room === id));
  stage.goRoom(r.cam, dur);
}
$$('[data-mode]').forEach(b => b.addEventListener('click', () => setMode(b.dataset.mode)));
function setMoodUI(m) { $$('[data-mood]').forEach(x => x.setAttribute('aria-pressed', x.dataset.mood === m)); document.body.classList.remove('mood-giorno', 'mood-tramonto', 'mood-sera'); document.body.classList.add('mood-' + m); if (stage) { stage.setMood(m); stage.setEnv(m); } }
$$('[data-mood]').forEach(b => b.addEventListener('click', () => setMoodUI(b.dataset.mood)));
let rotOn = !reduced;
$('#cfg-rot').setAttribute('aria-pressed', rotOn);
$('#cfg-rot').addEventListener('click', e => { rotOn = !rotOn; e.currentTarget.setAttribute('aria-pressed', rotOn); if (stage) { stage.autoRotate = rotOn; stage.autoSpeedT = 0; } });
$('#cfg-open').addEventListener('click', e => {
  if (!stage) return; const b = e.currentTarget; const open = b.getAttribute('aria-pressed') !== 'true';
  b.setAttribute('aria-pressed', open); b.textContent = open ? 'Aperta' : 'Chiusa';
  const from = stage.state.t, to = open ? 4 : 0, t0 = performance.now();
  const f = now => { const k = Math.min(1, (now - t0) / 1600); stage.setOpen(from + (to - from) * k); if (k < 1) requestAnimationFrame(f); }; requestAnimationFrame(f);
});
function setupAR() {
  const a = $('#cfg-ar'); const ua = navigator.userAgent;
  const ios = /iPhone|iPad|iPod/.test(ua) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1), android = /Android/.test(ua);
  const abs = p => new URL(ROOT + p, location.href).href;
  if (ios) { a.href = abs(`models/opla_${S.version}.usdz`); a.rel = 'ar'; a.hidden = false; a.insertAdjacentHTML('afterbegin', '<img alt="" src="data:image/gif;base64,R0lGODlhAQABAAAAACw=" width="1" height="1">'); }
  else if (android) { a.href = `intent://arvr.google.com/scene-viewer/1.0?file=${encodeURIComponent(abs(`models/opla_${S.version}_ar.glb`))}&mode=ar_preferred&resizable=false#Intent;scheme=https;package=com.google.ar.core;action=android.intent.action.VIEW;S.browser_fallback_url=${encodeURIComponent(location.href)};end;`; a.hidden = false; }
}

// ---------------- step navigation
function go(i) { step = Math.max(0, Math.min(STEPS.length - 1, i)); render(true); }
$('#prev').addEventListener('click', () => go(step - 1));
$('#next').addEventListener('click', () => {
  if (step < STEPS.length - 1) return go(step + 1);
  host.scrollTo({ top: $('#invia').offsetTop - 12, behavior: reduced ? 'auto' : 'smooth' });
  setTimeout(() => { const i = $('#lead-cfg input[name=nome]'); i && i.focus({ preventScroll: true }); }, reduced ? 0 : 600);
});
$('#nav-quote').addEventListener('click', e => { e.preventDefault(); go(8); });
function render(user) {
  $$('.step', host).forEach(s => s.classList.toggle('on', +s.dataset.step === step));
  $$('button', prog).forEach((b, i) => { b.setAttribute('aria-current', i === step ? 'step' : 'false'); b.classList.toggle('done', i < step); });
  $('#cfg-now').innerHTML = `<b>${STEPS[step][1]}</b> <span>${step + 1} di ${STEPS.length}</span>`;
  const last = step === STEPS.length - 1;
  $('.cfg-foot').classList.toggle('last', last);
  $('#prev').disabled = step === 0;
  $('#next').innerHTML = last ? `<span>Invia<span class="l-long"> la configurazione</span></span> ${icon('arrow')}` : step === STEPS.length - 2 ? `Vai al riepilogo ${icon('arrow')}` : `Avanti ${icon('arrow')}`;
  const cur = $('button[aria-current=step]', prog);
  if (cur) prog.scrollTo({ left: cur.parentElement.offsetLeft - prog.clientWidth / 2 + cur.offsetWidth / 2, behavior: user && !reduced ? 'smooth' : 'auto' });
  if (user) host.scrollTo({ top: 0, behavior: 'auto' });
  // the viewer follows the step: interior steps walk you inside
  const id = STEPS[step][0];
  if (stage) {
    if (id === 'pavimenti') setMode('interior', 'living');
    else if (id === 'interni') setMode('interior', 'living');
    else if (['versione', 'struttura', 'rivestimento', 'optional', 'dimensione'].includes(id) && mode === 'interior') setMode('exterior');
    if (id === 'riepilogo') setTimeout(snap, mode === 'interior' ? 1400 : 300);
  }
  if (id === 'riepilogo') { renderSummary(); track('configuration_complete', summary()); }
  sizeNote(); flatImg();
}

// ---------------- option handling
host.addEventListener('click', e => {
  const b = e.target.closest('[data-v]'); if (!b) return;
  const g = b.closest('[data-group]'); if (!g) return;
  const k = g.dataset.group;
  S[k] = b.dataset.v; Sound.pick([...b.parentElement.children].indexOf(b));
  $$(`[data-group="${k}"] [data-v]`, host).forEach(x => x.setAttribute('aria-checked', x.dataset.v === S[k]));
  if (k === 'version') { Object.assign(S, VD[S.version]); repaint(['frame', 'clad']); track('version_select', { version: S.version, from: 'configuratore' }); setupAR(); }
  if (k === 'bath' && stage && mode === 'interior') goRoom('bagno');
  if (k === 'ante' || k === 'top') { if (stage && mode === 'interior') goRoom('living'); }
  if (k === 'size') sizeNote();
  applyAll(); persist();
});
host.addEventListener('change', e => {
  if (!e.target.matches('.optl input')) return;
  S.opts = $$('.optl input:checked', host).map(i => i.value);
  const id = e.target.value;
  if (e.target.checked && stage) {
    if (id === 'illuminazione_esterna') setMoodUI('sera');
    if (id === 'luce_interna' && mode !== 'interior') setMode('interior', 'living');
    if (['fotovoltaico', 'terrazza'].includes(id) && mode === 'interior') setMode('exterior');
  }
  applyAll(); persist();
});
function repaint(keys) { keys.forEach(k => $$(`[data-group="${k}"] [data-v]`, host).forEach(x => x.setAttribute('aria-checked', x.dataset.v === S[k]))); }
function sizeNote() {
  const n = $('#size-note'), sz = SIZES.find(x => x.id === S.size);
  n.innerHTML = sz.visual ? 'Il modello 3D rappresenta Oplà 37 m², la configurazione di riferimento.' : `<b>${sz.t}</b> non è ancora configurabile in 3D: la tua richiesta diventerà una <b>richiesta di progetto personalizzato</b>. Le altre scelte restano valide come preferenze.`;
  $('.cf-price b').textContent = sz.visual ? 'da 16.000 € + IVA*' : 'Prezzo su progetto';
}

// ---------------- summary, share, print, PDF
let snapUrl = '';
function snap() {
  if (!stage) return;
  const wasInt = mode === 'interior';
  const doSnap = () => { snapUrl = stage.snapshot(1400, 900); $('#snap').querySelector('img')?.remove(); $('#snap').insertAdjacentHTML('afterbegin', `<img src="${snapUrl}" alt="Anteprima della tua Oplà configurata">`); };
  if (wasInt) setMode('exterior').then(() => setTimeout(doSnap, 1400)); else doSnap();
}
function textSummary() {
  const s = summary();
  return [`Configurazione Oplà – ${s.modelloLabel}`, s.versioneLabel, `Struttura: ${s.struttura}`, `Rivestimento esterno: ${s.rivestimento}`, `Pavimento: ${s.pavimento}`, `Distribuzione: ${s.layout}`,
    `Bagno: ${s.bagno}`, `Cucina: ante ${s.ante}, piano ${s.piano}`, `Pareti interne: ${s.pareti}`, `Optional: ${s.optional}`, `Link: ${shareUrl()}`].join('\n');
}
function shareUrl() {
  const c = btoa(unescape(encodeURIComponent(JSON.stringify({ size: S.size, version: S.version, frame: S.frame, clad: S.clad, floor: S.floor, layout: S.layout, bath: S.bath, ante: S.ante, top: S.top, wall: S.wall, opts: S.opts, light: S.light }))));
  return location.href.split('?')[0].split('#')[0] + '?c=' + encodeURIComponent(c);
}
function renderSummary() {
  const s = summary();
  $('#sum').innerHTML = [['Modello', s.modelloLabel], ['Versione', s.versioneLabel], ['Struttura', s.struttura], ['Rivestimento', s.rivestimento], ['Pavimento', s.pavimento], ['Distribuzione', s.layout], ['Bagno', s.bagno], ['Cucina', `Ante ${s.ante} · piano ${s.piano}`], ['Pareti interne', s.pareti], ['Optional', s.optional]]
    .map(([k, v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join('');
  $('#q-wa').href = waLink('Ciao, vorrei il preventivo della mia Oplà.\n\n' + textSummary());
  persist();
}
$('#q-wa').addEventListener('click', () => track('whatsapp_click', { from: 'configuratore' }));
$('#act-save').addEventListener('click', () => { persist(); toast('Configurazione salvata su questo dispositivo.'); });
$('#act-reset').addEventListener('click', () => { if (confirm('Vuoi cancellare le scelte e ricominciare da capo?')) { saveConfig({}); location.href = location.pathname; } });
$('#act-print').addEventListener('click', () => { document.body.classList.add('printing'); window.print(); setTimeout(() => document.body.classList.remove('printing'), 500); });
$('#act-share').addEventListener('click', async () => {
  const url = shareUrl();
  try { if (navigator.share) await navigator.share({ title: 'La mia Oplà', text: 'Guarda la mia configurazione Oplà', url }); else { await navigator.clipboard.writeText(url); toast('Link copiato: incollalo dove vuoi.'); } }
  catch (e) { try { await navigator.clipboard.writeText(url); toast('Link copiato.'); } catch (x) { prompt('Copia il link della tua configurazione:', url); } }
});
const raster = (src, w, h, bg = '#fff', fit = 'cover') => new Promise(r => { const im = new Image(); im.crossOrigin = 'anonymous'; im.onload = () => { const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d'); x.fillStyle = bg; x.fillRect(0, 0, w, h); const iw = im.naturalWidth || w, ih = im.naturalHeight || h, k = fit === 'cover' ? Math.max(w / iw, h / ih) : Math.min(w / iw, h / ih); x.drawImage(im, (w - iw * k) / 2, (h - ih * k) / 2, iw * k, ih * k); try { r(c.toDataURL('image/jpeg', .86)); } catch (e) { r(null); } }; im.onerror = () => r(null); im.src = src; });
const wait = ms => new Promise(r => setTimeout(r, ms));
async function interiorShot() { if (!stage) return raster(imgUrl('real-living'), 1400, 900); const was = mode; await setMode('interior', 'living'); await wait(700); const u = stage.snapshot(1400, 900); if (was === 'exterior') { await setMode('exterior'); } return u; }
$('#act-pdf').addEventListener('click', async () => {
  const b = $('#act-pdf'); b.disabled = true; const lab = b.innerHTML; b.textContent = 'Preparo la brochure…';
  try {
    const { jsPDF } = await import('jspdf'); const s = summary(), doc = new jsPDF({ unit: 'mm', format: 'a4', compress: true });
    const T = (t, x, y, z, o = {}) => { doc.setFont('helvetica', o.b ? 'bold' : 'normal'); doc.setFontSize(z); doc.setTextColor(...(o.c || [16, 17, 20])); const l = o.w ? doc.splitTextToSize(String(t), o.w) : [String(t)]; doc.text(l, x, y, { align: o.a || 'left', lineHeightFactor: o.lh || 1.35 }); return l.length; };
    const ext = snapUrl || await raster(imgUrl(S.version === 'luxury' ? 'ver-luxury' : 'ver-standard'), 1400, 900), inn = await interiorShot(), cover = await raster(ROOT + 'film/poster.webp', 1260, 1782), logo = await raster(ROOT + 'img/opla_color_hi.png', 720, 312, '#fff', 'contain');
    // copertina
    if (cover) doc.addImage(cover, 'JPEG', 0, 0, 210, 297); doc.setFillColor(16, 17, 20); doc.rect(0, 214, 210, 83, 'F');
    T('La tua Oplà', 16, 244, 44, { c: [255, 255, 255] }); T(`${s.modelloLabel} · ${s.versioneLabel}`, 16, 256, 15, { c: [255, 255, 255] }); T(new Date().toLocaleDateString('it-IT', { day: 'numeric', month: 'long', year: 'numeric' }), 16, 266, 11, { c: [180, 154, 124] }); T('Ambientazione illustrativa creata digitalmente dalla foto del prodotto', 16, 288, 8, { c: [150, 150, 150] });
    // esterno
    doc.addPage(); if (ext) doc.addImage(ext, 'JPEG', 0, 0, 210, 135); T('Fuori', 16, 156, 26); let y = 168;
    const sw = async (l, v, img, col) => { if (col) { const h = col.slice(1).match(/../g).map(x => parseInt(x, 16)); doc.setFillColor(...h); doc.setDrawColor(200); doc.rect(16, y - 5, 26, 17, 'FD'); } else { const d = await raster(img, 260, 170); d && doc.addImage(d, 'JPEG', 16, y - 5, 26, 17); } T(l, 48, y + 1, 9.5, { c: [110, 110, 110] }); T(v, 48, y + 8, 13, { b: 1, w: 140 }); y += 23; };
    const tx = (arr, id) => { const o = arr.find(x => x.id === id) || CLAD_EXTRA.find(x => x.id === id); return o.tex ? ROOT + 'models/tex/' + o.tex + '.webp' : imgUrl(o.img); };
    await sw('Struttura', s.struttura, null, FRAMES.find(x => x.id === S.frame).c); await sw('Rivestimento esterno', s.rivestimento, tx(CLADS, S.clad));
    T('Optional', 16, y + 2, 9.5, { c: [110, 110, 110] }); T(s.optional, 16, y + 9, 13, { b: 1, w: 178 });
    // interno
    doc.addPage(); if (inn) doc.addImage(inn, 'JPEG', 0, 0, 210, 135); T('Dentro', 16, 156, 26); y = 168;
    await sw('Pavimento', s.pavimento, tx(FLOORS, S.floor)); await sw('Bagno', s.bagno, tx(BATHS, S.bath)); await sw('Ante cucina', s.ante, tx(ANTES, S.ante)); await sw('Piano di lavoro', s.piano, tx(TOPS, S.top)); await sw('Pareti interne (simulazione)', s.pareti, null, WALLS.find(x => x.id === S.wall).c);
    // pianta e condizioni
    doc.addPage(); T('Pianta e condizioni', 16, 26, 26); const pl = await raster('data:image/svg+xml;charset=utf-8,' + encodeURIComponent(planSvg.replace(/width="[^"]*" height="[^"]*"/, 'width="1300" height="1416"')), 1300, 1416, '#fff', 'contain'); if (pl) doc.addImage(pl, 'JPEG', 38, 34, 134, 146);
    T('Disposizione standard, può cambiare in base alla casa. Quote in millimetri.', 105, 187, 9.5, { a: 'center', c: [110, 110, 110] }); T(PRICE.from + '*', 16, 203, 18, { b: 1 }); T('Oplà 37 m², modello di riferimento. *' + PRICE.note + ' Consegna prevista 4–5 mesi dall’ordine. Immagini 3D illustrative, arredi non inclusi. Installazione subordinata a normative e autorizzazioni applicabili.', 16, 211, 9.5, { w: 178, c: [80, 80, 80] });
    if (logo) doc.addImage(logo, 'JPEG', 16, 242, 48, 20.8); T('Bosello Centro Expò Casa', 74, 248, 12, { b: 1 }); T('Via Croce, 96010 Melilli (SR)\n+39 0931 744090 · WhatsApp +39 335 652 9853\nalessandro.bosello@oasibosello.it · www.oplacasa.it', 74, 254, 10, { w: 120 });
    doc.setTextColor(35, 72, 122); doc.setFontSize(11); doc.textWithLink('Riapri e modifica la tua configurazione online', 16, 280, { url: shareUrl() });
    doc.save('Opla_la_mia_configurazione.pdf'); track('configuration_pdf');
  } catch (e) { console.warn(e); toast('Non è stato possibile creare il PDF: usa “Stampa” e scegli “Salva come PDF”.'); }
  b.disabled = false; b.innerHTML = lab;
});
$('#q-form').innerHTML = leadFormHTML({ id: 'lead-cfg', withModel: false, submit: 'Invia la mia configurazione',
  ok: '<span class="ok-ic">✓</span><h3>Configurazione ricevuta!</h3><p>Grazie: abbiamo ricevuto la tua Oplà con tutte le scelte. <b>Ti ricontatteremo al più presto</b> con il preventivo personalizzato.</p>' });
initLeadForm($('#lead-cfg'), () => summary());
let tt; function toast(m) { const t = $('#toast'); t.textContent = m; t.classList.add('on'); clearTimeout(tt); tt = setTimeout(() => t.classList.remove('on'), 3200); }

render(false);
if (saved.state && !q.get('c')) { toast('Abbiamo ripreso la tua configurazione.'); }
persist();
