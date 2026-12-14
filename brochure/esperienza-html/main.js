import { createOpening } from './house3d.js';
const D = window.OPLA, I = D.img;
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const WA = 'https://wa.me/393356529853';
let reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
try { if (localStorage.getItem('opla_rm') === '1') reduced = true; } catch (e) {}
if (reduced) document.body.classList.add('rm');

// ---------- nav, hero, reveal
const nav = $('#nav'), hero = $('#hero');
requestAnimationFrame(() => setTimeout(() => hero.classList.add('ready'), 60));
const onScroll = () => { nav.classList.toggle('solid', scrollY > innerHeight * 0.6); $('#fab').classList.toggle('on', scrollY > innerHeight); };
addEventListener('scroll', onScroll, { passive: true }); onScroll();
$('#menu').onclick = () => { const o = $('#links').classList.toggle('open'); $('#menu').setAttribute('aria-expanded', o); };
$$('#links a').forEach(a => a.onclick = () => $('#links').classList.remove('open'));
const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { threshold: 0.12 });
$$('.rv').forEach(el => reduced ? el.classList.add('in') : io.observe(el));
const secs = $$('main section, header');
const so = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) $$('#links a').forEach(a => a.classList.toggle('on', a.getAttribute('href') === '#' + e.target.id)); }), { rootMargin: '-45% 0px -50% 0px' });
secs.forEach(s => so.observe(s));
$('#totop').onclick = () => scrollTo({ top: 0, behavior: reduced ? 'auto' : 'smooth' });
$('#fs').onclick = () => { if (!document.fullscreenElement) document.documentElement.requestFullscreen?.(); else document.exitFullscreen?.(); };
if (!document.documentElement.requestFullscreen) $('#fs').style.display = 'none';
$('#rm').setAttribute('aria-pressed', reduced); $('#rm').textContent = reduced ? 'Riattiva le animazioni' : 'Riduci il movimento';
$('#rm').onclick = () => { try { localStorage.setItem('opla_rm', reduced ? '0' : '1'); } catch (e) {} location.reload(); };
// keyboard: PageDown / PageUp, or j/k between sections
const order = ['hero', 'modello', 'versioni', 'apertura', 'dettagli', 'pianta', 'interni', 'configuratore', 'gamma', 'incluso', 'contatti'];
addEventListener('keydown', e => {
  if ($('#lb').classList.contains('on') || /INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)) return;
  if (!['PageDown', 'PageUp', 'j', 'k'].includes(e.key)) return;
  e.preventDefault();
  const cur = order.findIndex(id => { const r = document.getElementById(id).getBoundingClientRect(); return r.top <= 80 && r.bottom > 80; });
  const nx = order[Math.max(0, Math.min(order.length - 1, cur + (e.key === 'PageDown' || e.key === 'j' ? 1 : -1)))];
  document.getElementById(nx).scrollIntoView({ behavior: reduced ? 'auto' : 'smooth' });
});
const waMsg = 'Ciao, vorrei informazioni su Oplà 37 m² e un preventivo personalizzato.';
$('#wa-main').href = $('#wa-fab').href = WA + '?text=' + encodeURIComponent(waMsg);

// ---------- in-page buttons: reliable on phones (tap) and desktop
function jump(id) { const el = document.getElementById(id); if (!el) return; const y = el.getBoundingClientRect().top + scrollY - (id === 'hero' ? 0 : 58); scrollTo({ top: y, behavior: reduced ? 'auto' : 'smooth' }); }
document.addEventListener('click', e => {
  const a = e.target.closest('a[href^="#"]'); if (!a) return; const id = a.getAttribute('href').slice(1); if (!id || !document.getElementById(id)) return;
  e.preventDefault(); $('#links').classList.remove('open'); jump(id); try { history.replaceState(null, '', '#' + id); } catch (x) {}
});

// arriving from the video page / QR with #configuratore: land exactly on the section
if (location.hash.length > 1) { const h = location.hash.slice(1); addEventListener('load', () => setTimeout(() => jump(h), 250)); setTimeout(() => jump(h), 400); }

// ---------- open/closed toggle
$$('[data-oc]').forEach(b => b.onclick = () => {
  $$('[data-oc]').forEach(x => x.setAttribute('aria-pressed', x === b));
  const o = b.dataset.oc === 'o'; $('#oc-o').style.opacity = o ? 1 : 0; $('#oc-c').style.opacity = o ? 0 : 1;
});

// ---------- versions tabs
$$('.vtabs button').forEach(b => b.onclick = () => {
  $$('.vtabs button').forEach(x => x.setAttribute('aria-selected', x === b));
  $('#vp-l').classList.toggle('on', b.dataset.ver === 'luxury'); $('#vp-s').classList.toggle('on', b.dataset.ver === 'standard');
});
$$('.vtabs button').forEach((b, i, all) => b.onkeydown = e => { if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { const n = all[(i + 1) % 2]; n.focus(); n.click(); } });

// ---------- 3D opening
const PH = [
  ['01', 'Posizionamento', 'Il modulo chiuso viene posizionato sulla platea in cemento predisposta.', 0],
  ['02', 'Apertura del tetto', 'Le falde laterali della copertura vengono sollevate.', 1],
  ['03', 'Apertura dei pavimenti', 'Le piattaforme laterali vengono abbassate.', 2],
  ['04', 'Apertura delle pareti', 'Le pareti perimetrali vengono dispiegate e fissate.', 3],
  ['05', 'Struttura aperta', 'La casa assume la configurazione finale: le falde laterali restano inclinate verso l’esterno, parallele tra loro. Seguono installazione, fissaggio, sigillatura e allacci.', 4]];
const phasesEl = $('#phases');
PH.forEach(([n, t], i) => { const b = document.createElement('button'); b.className = 'phase'; b.setAttribute('role', 'tab'); b.innerHTML = `<b>${n}</b><span>${t}</span>`; b.onclick = () => go(PH[i][3]); phasesEl.appendChild(b); });
let H3 = null; const fb = $('#fallback'), fbimg = $('#fbimg');
const stepImgs = [I.step_closed, I.step_roof, I.step_floor, I.step_walls, I.step_open];
function updUI(t) {
  $('#pbar').style.width = (t / 4 * 100) + '%'; $('#pknob').style.left = (t / 4 * 100) + '%'; $('#scrub').value = Math.round(t * 100);
  const idx = Math.min(4, Math.round(t)); $$('.phase').forEach((b, i) => b.setAttribute('aria-current', i === idx));
  $('#pdesc').textContent = PH[idx][2];
  if (!H3) fbimg.src = stepImgs[idx];
}
function webglOK() { try { const c = document.createElement('canvas'); return !!(c.getContext('webgl2') || c.getContext('webgl')); } catch (e) { return false; } }
if (webglOK()) {
  try { H3 = createOpening($('#stage'), { textures: { luxury: I.clad, standard: I.clad_std }, config: 'luxury', reducedMotion: () => reduced }); H3.onChange = updUI; }
  catch (e) { H3 = null; }
}
if (!H3) { fb.style.display = 'block'; $('.stage3d .hint').style.display = 'none'; }
$$('[data-v3]').forEach(b => b.onclick = () => { $$('[data-v3]').forEach(x => x.setAttribute('aria-pressed', x === b)); if (H3) H3.setConfig(b.dataset.v3); });
if (!H3) $('.cfgseg').style.display = 'none';
let playing = null, tCur = 0;
function go(v) { if (H3) H3.goTo(v); else { tCur = v; updUI(v); } }
$('#b-open').onclick = () => { stopPlay(); go(4); };
$('#b-close').onclick = () => { stopPlay(); go(0); };
function stopPlay() { if (playing) { clearTimeout(playing); playing = null; } }
$('#b-play').onclick = () => {
  stopPlay(); if (H3) H3.goTo(0, true); else updUI(0);
  let i = 1; const nxt = () => { go(i); i++; if (i <= 4) playing = setTimeout(nxt, reduced ? 1200 : 1700); else playing = null; };
  playing = setTimeout(nxt, 500);
};
$('#scrub').oninput = e => { stopPlay(); const v = e.target.value / 100; if (H3) { H3.goTo(v, true); } else { tCur = v; updUI(v); } };
updUI(0);
// auto-open once when section first visible
const ao = new IntersectionObserver(es => { if (es[0].isIntersecting) { setTimeout(() => $('#b-play').click(), 400); ao.disconnect(); } }, { threshold: 0.5 });
if (!reduced) ao.observe($('#stage'));

// ---------- hotspots
const HS = [
  ['01', 'Struttura portante', 'Telaio in ferro zincato con verniciatura a polveri.', I.h01],
  ['02', 'Pareti coibentate', 'Doppia parete coibentata con isolamento in EPS da 70 mm.', I.h02],
  ['03', 'Copertura', 'Copertura con doppia impermeabilizzazione; falde laterali inclinate verso l’esterno.', I.h03],
  ['10', 'Tetto coibentato', 'Tetto in pannello coibentato EPS, spessore 55 mm.', I.h10],
  ['04', 'Infissi', 'Infissi in alluminio a taglio termico.', I.h04],
  ['05', 'Vetri', 'Vetrocamera con vetri a controllo solare, tecnologia Stop Sol.', I.h05],
  ['06', 'Zanzariere', 'Zanzariere integrate negli infissi previsti dalla configurazione.', I.h06],
  ['07', 'Pavimentazione', 'Pavimento SPC effetto legno, in diverse finiture.', I.h07],
  ['08', 'Impianti', 'Predisposizione degli impianti elettrico, idraulico e fognario, con quadro elettrico, prese, luci e plafoniere.', I.h08],
  ['09', 'Climatizzazione', 'Predisposizione per climatizzatori.', null]];
const hs = $('#hs'); const card = document.createElement('div'); card.className = 'hcard'; card.setAttribute('role', 'dialog'); hs.appendChild(card);
let openHot = null;
HS.forEach(([k, t, d, im]) => {
  const [x, y] = D.proj[k]; const b = document.createElement('button'); b.className = 'hot'; b.textContent = k;
  b.style.left = (x * 100) + '%'; b.style.top = (y * 100) + '%'; b.setAttribute('aria-label', t); b.setAttribute('aria-expanded', 'false');
  b.onclick = ev => {
    ev.stopPropagation();
    if (openHot === b) { closeCard(); return; }
    $$('.hot').forEach(h => h.setAttribute('aria-expanded', 'false')); b.setAttribute('aria-expanded', 'true'); openHot = b;
    card.innerHTML = (im ? `<img src="${im}" alt="">` : `<div style="height:150px;display:grid;place-items:center;background:linear-gradient(160deg,#E9EEF7,#F7F4EE)"><svg width="120" height="64" viewBox="0 0 52 28"><rect x="1" y="2" width="50" height="16" rx="3" fill="#fff" stroke="#21428F"/><line x1="8" y1="13" x2="44" y2="13" stroke="#21428F" stroke-width=".8"/><path d="M14 21q3 3 0 6M26 21q3 3 0 6M38 21q3 3 0 6" fill="none" stroke="#8CCB3A" stroke-width="1.2" stroke-linecap="round"/></svg></div>`) +
      `<button class="x" aria-label="Chiudi">✕</button><div class="t"><b>${k}</b><h3 style="margin-top:4px">${t}</h3><p class="muted" style="margin-top:6px;font-size:15px">${d}</p></div>`;
    card.querySelector('.x').onclick = closeCard;
    const r = hs.getBoundingClientRect(); const cw = Math.min(320, innerWidth * .86);
    let left = x * r.width + 24; if (left + cw > r.width) left = x * r.width - cw - 24; left = Math.max(0, left);
    let top = y * r.height - 90; top = Math.max(0, Math.min(top, r.height - 320));
    card.style.left = left + 'px'; card.style.top = top + 'px'; card.classList.add('on');
  };
  hs.appendChild(b);
});
function closeCard() { card.classList.remove('on'); $$('.hot').forEach(h => h.setAttribute('aria-expanded', 'false')); openHot = null; }
document.addEventListener('click', e => { if (openHot && !card.contains(e.target)) closeCard(); });
addEventListener('keydown', e => { if (e.key === 'Escape') closeCard(); });

// ---------- plan
const ZONES = { giorno: [I.r_kit2, 'Cucina living'], cucina: [I.r_living, 'Mobile cucina e porte'], camera1: [I.r_room, 'Camera matrimoniale'], camera2: [I.r_room2, 'Seconda camera'], bagno: [I.r_bath2, 'Bagno'] };
function selZone(z) {
  $$('#zones .chip').forEach(c => c.setAttribute('aria-pressed', c.dataset.z === z));
  $$('.plan-box .zone').forEach(p => p.classList.toggle('sel', p.id === 'z-' + z));
  const im = $('#zimg'); im.style.opacity = 0;
  setTimeout(() => { im.src = ZONES[z][0]; im.alt = ZONES[z][1]; $('#ztag').textContent = 'Foto reale · ' + ZONES[z][1].toLowerCase(); im.style.opacity = 1; }, reduced ? 0 : 180);
}
$$('#zones .chip').forEach(c => c.onclick = () => selZone(c.dataset.z));
$$('.plan-box .zone').forEach(p => p.addEventListener('click', () => selZone(p.id.slice(2))));
let pv = 'tech';
$$('#pviews .chip').forEach(c => c.onclick = () => { pv = c.dataset.v; $$('#pviews .chip').forEach(x => x.setAttribute('aria-pressed', x === c)); $$('.plan-views').forEach(v => v.classList.toggle('on', v.dataset.pv === pv)); });
selZone('giorno');

// ---------- lightbox with zoom/pan
const lb = $('#lb'), wrap = $('#lbwrap'); let set = [], li = 0, sc = 1, tx = 0, ty = 0;
function lbOpen(items, i) { set = items; li = i; show(); lb.classList.add('on'); document.body.style.overflow = 'hidden'; $('#lbx').focus(); }
function show() {
  sc = 1; tx = ty = 0; const it = set[li]; wrap.innerHTML = '';
  let el;
  if (it.svg) { const d = document.createElement('div'); d.innerHTML = it.svg; el = d.firstElementChild; el.classList.add('planbig'); el.removeAttribute('width'); el.removeAttribute('height'); el.style.width = 'min(94vw,84vh)'; el.style.height = 'auto'; el.style.padding = '12px'; }
  else { el = new Image(); el.src = it.src; el.alt = it.cap || ''; }
  wrap.appendChild(el); $('#lbc').textContent = it.cap || ''; tr();
  $('#lbp').style.display = $('#lbn').style.display = set.length > 1 ? 'grid' : 'none';
}
function tr() { const el = wrap.firstElementChild; if (el) el.style.transform = `translate(${tx}px,${ty}px) scale(${sc})`; }
function lbClose() { lb.classList.remove('on'); document.body.style.overflow = ''; }
$('#lbx').onclick = lbClose; $('#lbp').onclick = () => { li = (li - 1 + set.length) % set.length; show(); }; $('#lbn').onclick = () => { li = (li + 1) % set.length; show(); };
$('#zin').onclick = () => { sc = Math.min(5, sc * 1.4); tr(); }; $('#zout').onclick = () => { sc = Math.max(1, sc / 1.4); if (sc === 1) tx = ty = 0; tr(); };
wrap.addEventListener('wheel', e => { e.preventDefault(); sc = Math.max(1, Math.min(5, sc * (e.deltaY < 0 ? 1.12 : 0.89))); if (sc === 1) tx = ty = 0; tr(); }, { passive: false });
let pts = new Map(), pd = 0, ps = 1, drag = null;
wrap.addEventListener('pointerdown', e => { wrap.setPointerCapture(e.pointerId); pts.set(e.pointerId, [e.clientX, e.clientY]); if (pts.size === 2) { const [a, b] = [...pts.values()]; pd = Math.hypot(a[0] - b[0], a[1] - b[1]); ps = sc; } else drag = [e.clientX - tx, e.clientY - ty, e.clientX]; });
wrap.addEventListener('pointermove', e => { if (!pts.has(e.pointerId)) return; pts.set(e.pointerId, [e.clientX, e.clientY]);
  if (pts.size === 2) { const [a, b] = [...pts.values()]; sc = Math.max(1, Math.min(5, ps * Math.hypot(a[0] - b[0], a[1] - b[1]) / pd)); tr(); }
  else if (drag && sc > 1) { tx = e.clientX - drag[0]; ty = e.clientY - drag[1]; tr(); } });
wrap.addEventListener('pointerup', e => { if (pts.size === 1 && drag && sc === 1 && set.length > 1) { const dx = e.clientX - drag[2]; if (Math.abs(dx) > 60) (dx < 0 ? $('#lbn') : $('#lbp')).click(); } pts.delete(e.pointerId); drag = null; });
wrap.addEventListener('click', e => { if (e.target === wrap) lbClose(); });
addEventListener('keydown', e => { if (!lb.classList.contains('on')) return; if (e.key === 'Escape') lbClose(); if (e.key === 'ArrowRight') $('#lbn').click(); if (e.key === 'ArrowLeft') $('#lbp').click(); if (e.key === '+') $('#zin').click(); if (e.key === '-') $('#zout').click(); });
$('#pzoom').onclick = () => {
  const items = [{ svg: D.planSvg, cap: 'Pianta tecnica · quote in mm · ingresso in basso' }, { src: I.top, cap: 'Vista dall’alto · esempio di arredamento' }, { src: I.alt1, cap: 'Layout B' }, { src: I.alt2, cap: 'Layout C' }, { src: I.alt3, cap: 'Layout D' }];
  lbOpen(items, ['tech', 'top', 'la', 'lb', 'lc'].indexOf(pv));
};

// ---------- gallery
const G = [[I.r_kit2, 'Foto reale · cucina living'], [I.r_bath2, 'Foto reale · bagno'], [I.r_entry, 'Foto reale · ingresso vetrato'], [I.r_living, 'Foto reale · mobile cucina e porte'], [I.r_room, 'Foto reale · camera'], [I.r_doors, 'Foto reale · porte e plafoniera'], [I.r_bath, 'Foto reale · box doccia']];
const gal = $('#gal'); G.forEach(([s, c], i) => { const b = document.createElement('button'); b.innerHTML = `<img src="${s}" alt="${c}" loading="lazy"><span>${c}</span>`; b.onclick = () => lbOpen(G.map(([src, cap]) => ({ src, cap })), i); gal.appendChild(b); });

// ---------- accessories
const A = [[I.acc_pv, 'Impianto fotovoltaico', 'Anche già configurato'], [I.acc_heat, 'Riscaldamento a pavimento', 'Anche già configurato'], [I.acc_clima, 'Climatizzazione', 'Climatizzatori su richiesta'], [I.acc_terr, 'Terrazza e tettoia', 'Spazi esterni coperti'],
  [I.acc_glass, 'Vetrate panoramiche', 'Più luce e vista'], [I.acc_light, 'Illuminazione personalizzata', 'Interna ed esterna'], [I.acc_roof, 'Coperture alternative', 'A due falde o inclinate'], [I.acc_smart, 'Soluzioni smart', 'Es. serratura smart']];
$('#acc').innerHTML = A.map(([s, t, d]) => `<figure class="rv in"><img src="${s}" alt="" loading="lazy"><figcaption>${t}<small>${d}</small></figcaption></figure>`).join('');

// ---------- configurator
const C = D.cfg;
const st = { ver: 0, model: 0, layout: 0, frame: 1, clad: 1, floor: 1, bath: 0, kdoor: 0, ktop: 0, opt: new Set() };
let lastPreview = 'ver';
const form = $('#cform');
function grp(title, key, list, sub = '') {
  return `<div class="grp"><h3>${title}<small>${sub}</small></h3><div class="opts" role="group" aria-label="${title}">` +
    list.map((o, i) => `<button class="opt${o.sw ? '' : ' txt'}" data-k="${key}" data-i="${i}" aria-pressed="${st[key] === i}">${o.sw ? `<i style="background-image:url('${o.sw}')"></i>` : ''}${o.n}${o.s ? ` <small>${o.s}</small>` : ''}</button>`).join('') + `</div></div>`;
}
form.innerHTML =
  grp('Versione', 'ver', C.ver) + grp('Modello', 'model', C.model) + grp('Layout interno', 'layout', C.layout, 'catalogo Oplà') +
  grp('Colore della struttura', 'frame', C.frame) + grp('Rivestimento murale', 'clad', C.clad, 'altre finiture su richiesta') +
  grp('Pavimento SPC', 'floor', C.floor, 'effetto parquet') + grp('Rivestimenti del bagno', 'bath', C.bath) +
  grp('Cucina · ante', 'kdoor', C.kdoor) + grp('Cucina · piano di lavoro', 'ktop', C.ktop) +
  `<div class="grp"><h3>Optional<small>su richiesta</small></h3><div class="chk">${C.opt.map((o, i) => `<label><input type="checkbox" data-o="${i}"> ${o}</label>`).join('')}</div></div>` +
  `<div class="summary"><h3>Riepilogo delle tue preferenze</h3><pre id="sumtxt"></pre>` +
  (`<form id="lead" class="lead-form" novalidate>
    <h3 style="margin-top:22px;font-size:21px;color:var(--blue)">Richiedi questa configurazione</h3>
    <p class="note" style="margin-top:4px">Inserisci i tuoi dati: riceviamo la configurazione e ti ricontattiamo con il preventivo personalizzato.</p>
    <div class="lf"><label>Nome e cognome*<input name="nome" autocomplete="name" required></label>
    <label>Telefono**<input name="telefono" type="tel" autocomplete="tel" inputmode="tel"></label>
    <label>Email**<input name="email" type="email" autocomplete="email"></label>
    <label>Comune di installazione<input name="comune" autocomplete="address-level2"></label>
    <label>Preferisci essere contattato via<select name="contatto"><option>Telefono</option><option>WhatsApp</option><option>Email</option></select></label>
    <label class="full">Note<textarea name="note" rows="2" placeholder="Tempi, utilizzo previsto, domande…"></textarea></label>
    <input name="website" tabindex="-1" autocomplete="off" style="position:absolute;left:-9999px" aria-hidden="true"></div>
    <label class="consent"><input type="checkbox" name="consenso" required> <span>Acconsento al trattamento dei miei dati personali da parte di Bosello Srl (Via Croce, 96010 Melilli – SR), titolare del trattamento, al solo fine di essere ricontattato in merito a questa richiesta, ai sensi del Regolamento UE 2016/679 (GDPR).*</span></label>
    <p class="note" style="margin-top:6px">* obbligatorio · ** indica almeno un recapito, telefono o email</p><p class="ferr" id="ferr" role="alert"></p>
    <div class="btns"><button class="btn g sendbig" type="submit" id="sendlead">Richiedi questa configurazione <svg viewBox="0 0 24 24"><path d="M2 21 23 12 2 3v7l15 2-15 2z"/></svg></button></div><p class="note" style="text-align:center;margin-top:8px">Nessun impegno: ti ricontatteremo noi con il preventivo personalizzato.</p></form>
    <div id="leadok" class="leadok" hidden><h3>Richiesta inviata! Ti ricontatteremo al più presto.</h3><p class="note" style="margin-top:6px">Abbiamo ricevuto i tuoi dati e la configurazione scelta. Se vuoi, puoi anche parlare con noi direttamente su WhatsApp.</p></div>`) +
  `<p class="note" style="margin-top:18px">Vuoi parlare con noi direttamente?</p><div class="btns" style="margin-top:8px"><a class="btn ol" id="sendwa" target="_blank" rel="noopener"><svg viewBox="0 0 24 24"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2z"/></svg>Parla con noi su WhatsApp</a><a class="btn ol" id="sendmail">Invia via email</a><button class="btn ol" id="copy" type="button">Copia riepilogo</button></div><p class="note" style="margin-top:10px">Oplà 37 m² a partire da 16.000 € + IVA*. *Prezzo variabile in base alle personalizzazioni richieste; il preventivo dipende da configurazione, dimensioni, finiture e accessori.</p></div>`;
form.addEventListener('click', e => {
  const b = e.target.closest('.opt'); if (!b) return;
  const k = b.dataset.k, i = +b.dataset.i; st[k] = i;
  $$(`.opt[data-k="${k}"]`).forEach(x => x.setAttribute('aria-pressed', x === b));
  if (k === 'clad') lastPreview = 'clad'; if (k === 'frame') lastPreview = 'frame';
  if (k === 'model') lastPreview = 'model'; if (k === 'ver') { lastPreview = 'ver'; const d = C.ver[i].def; ['frame', 'clad'].forEach(q => { st[q] = d[q]; $$(`.opt[data-k="${q}"]`).forEach(x => x.setAttribute('aria-pressed', +x.dataset.i === d[q])); }); }
  render();
});
form.addEventListener('change', e => { const o = e.target.dataset.o; if (o === undefined) return; e.target.checked ? st.opt.add(+o) : st.opt.delete(+o); render(); });
function render() {
  let src;
  if (lastPreview === 'ver') src = C.ver[st.ver].img;
  else if (lastPreview === 'model' && C.model[st.model].img) src = C.model[st.model].img;
  else if (lastPreview === 'frame') src = C.frame[st.frame].img;
  else src = C.clad[st.clad].img;
  const isPhoto = lastPreview === 'ver' || (lastPreview === 'model' && st.model === 0); $('#ctag').textContent = isPhoto ? 'Foto di prodotto' : 'Render illustrativo';
  const im = $('#cimg'); if (im.dataset.src !== src) { im.style.opacity = 0; setTimeout(() => { im.src = src; im.dataset.src = src; im.style.opacity = 1; }, reduced ? 0 : 200); }
  const chips = [['frame', 'Struttura'], ['clad', 'Rivestimento'], ['floor', 'Pavimento'], ['bath', 'Bagno'], ['kdoor', 'Ante cucina'], ['ktop', 'Piano']];
  $('#csum').innerHTML = `<span style="padding-left:11px">${C.ver[st.ver].n}</span><span style="padding-left:11px">${C.model[st.model].n}</span>` + chips.map(([k, l]) => { const o = C[k][st[k]]; return `<span>${o.sw ? `<i style="background-image:url('${o.sw}')"></i>` : ''}${l}: ${o.n}</span>`; }).join('');
  const lines = [
    'Richiesta di preventivo personalizzato – Oplà', '',
    'Versione: ' + C.ver[st.ver].n, 'Modello: ' + C.model[st.model].n, 'Layout interno: ' + C.layout[st.layout].n,
    'Colore struttura: ' + C.frame[st.frame].n, 'Rivestimento murale: ' + C.clad[st.clad].n,
    'Pavimento SPC: ' + C.floor[st.floor].n + ' (' + C.floor[st.floor].s + ')', 'Rivestimenti bagno: ' + C.bath[st.bath].n,
    'Cucina – ante: ' + C.kdoor[st.kdoor].n, 'Cucina – piano: ' + C.ktop[st.ktop].n,
    'Optional: ' + (st.opt.size ? [...st.opt].sort((a, b) => a - b).map(i => C.opt[i]).join(', ') : 'nessuno'), '',
    'Vorrei ricevere un preventivo personalizzato. Grazie!'];
  const txt = lines.join('\n'); $('#sumtxt').textContent = txt;
  $('#sendwa').href = WA + '?text=' + encodeURIComponent(txt);
  $('#sendmail').href = 'mailto:alessandro.bosello@oasibosello.it?subject=' + encodeURIComponent('Richiesta preventivo Oplà – ' + C.model[st.model].n + ' – ' + C.ver[st.ver].n) + '&body=' + encodeURIComponent(txt);
}
$('#copy') && form.addEventListener('click', e => { if (e.target.id === 'copy') { navigator.clipboard?.writeText($('#sumtxt').textContent).then(() => { e.target.textContent = 'Copiato ✓'; setTimeout(() => e.target.textContent = 'Copia riepilogo', 1600); }); } });
render();

// ---------- lead form -> Google Sheets (Apps Script web app)
let EP = D.endpoint || '';
// endpoint configurabile senza ricostruire la pagina: presentazione/opla-config.json → {"endpoint":"https://script.google.com/macros/s/…/exec"}
if (location.protocol.startsWith('http')) fetch('opla-config.json', { cache: 'no-store' }).then(r => r.ok ? r.json() : {}).then(j => { if (j && j.endpoint) EP = j.endpoint; }).catch(() => {});
const lf = document.getElementById('lead');
if (lf) lf.addEventListener('submit', async e => {
  e.preventDefault();
  const f = new FormData(lf), err = $('#ferr'); err.textContent = '';
  const v = k => (f.get(k) || '').toString().trim();
  if (!v('nome')) { err.textContent = 'Inserisci nome e cognome.'; return; }
  if (!v('telefono') && !v('email')) { err.textContent = 'Inserisci almeno un telefono o un\u2019email.'; return; }
  if (v('email') && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v('email'))) { err.textContent = 'Controlla l\u2019indirizzo email.'; return; }
  if (!lf.consenso.checked) { err.textContent = 'Per inviare la richiesta è necessario il consenso al trattamento dei dati.'; return; }
  const payload = { versione: C.ver[st.ver].n, nome: v('nome'), telefono: v('telefono'), email: v('email'), comune: v('comune'), contatto: v('contatto'), note: v('note'), website: v('website'), consenso: true,
    modello: C.model[st.model].n, layout: C.layout[st.layout].n, struttura: C.frame[st.frame].n, rivestimento: C.clad[st.clad].n,
    pavimento: C.floor[st.floor].n + ' (' + C.floor[st.floor].s + ')', bagno: C.bath[st.bath].n, ante: C.kdoor[st.kdoor].n, piano: C.ktop[st.ktop].n,
    optional: st.opt.size ? [...st.opt].sort((a, b) => a - b).map(i => C.opt[i]).join(', ') : 'nessuno', pagina: location.href.split('#')[0] };
  const btn = $('#sendlead'); btn.disabled = true; btn.textContent = 'Invio in corso…';
  if (!EP) {   // nessun foglio collegato: invio di riserva via email con anagrafica + configurazione
    const body = ['Richiesta di preventivo – Oplà', '', 'Nome: ' + payload.nome, 'Telefono: ' + payload.telefono, 'Email: ' + payload.email, 'Comune: ' + payload.comune, 'Contatto preferito: ' + payload.contatto, 'Note: ' + payload.note, '', $('#sumtxt').textContent].join('\n');
    location.href = 'mailto:alessandro.bosello@oasibosello.it?subject=' + encodeURIComponent('Configurazione Oplà – ' + payload.nome) + '&body=' + encodeURIComponent(body);
    lf.hidden = true; $('#leadok').hidden = false; $('#leadok').querySelector('h3').textContent = 'Completa l\u2019invio dalla tua email'; return;
  }
  try {
    await fetch(EP, { method: 'POST', mode: 'no-cors', headers: { 'Content-Type': 'text/plain;charset=utf-8' }, body: JSON.stringify(payload) });
    lf.hidden = true; $('#leadok').hidden = false; $('#leadok').scrollIntoView({ block: 'center', behavior: reduced ? 'auto' : 'smooth' });
  } catch (x) {
    err.textContent = 'Invio non riuscito: controlla la connessione oppure usa WhatsApp o email qui sotto.'; btn.disabled = false; btn.textContent = 'Richiedi questa configurazione';
  }
});
