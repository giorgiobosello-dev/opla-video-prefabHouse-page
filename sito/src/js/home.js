import '../css/base.css';
import '../css/home.css';
import { $, $$, ROOT, reduced, initCommon, pic, imgUrl, icon, track, loadConfig, saveConfig, waLink, initLeadForm, leadFormHTML } from './common.js';
import { PHASES, SPECS, ROOMS, OPTIONALS, INCLUDED, EXCLUDED, FAQ, VIDEOS, VERSIONS, CONTACT } from './data.js';
import { openPlayer, thumb } from './player.js';
import planSvg from '../plan.svg?raw';

initCommon();
const saved = loadConfig();

// ---------- hero intro (short, never blocks interaction)
const hero = $('.hero');
requestAnimationFrame(() => document.body.classList.add('ready'));
setTimeout(() => hero.classList.add('intro-done'), reduced ? 0 : 1500);
$('.hero-t').classList.add('in');

// ---------- WhatsApp links
const waText = 'Ciao, vorrei informazioni su Oplà – La casa che si apre.';
$$('[data-wa]').forEach(a => a.href = waLink(waText));

// ---------- 3D stage (lazy: three.js loads only when a 3D section approaches)
let stage = null, stageMod = null, stageReady = null;
const slots = [];
function loadStage() {
  if (stageReady) return stageReady;
  stageReady = (async () => {
    stageMod = await import('./stage.js');
    if (!stageMod.webglAvailable()) throw new Error('no webgl');
    stage = new stageMod.Stage({ version: 'luxury', pageScroll: true });
    await stage.init();
    stage.setLook({ ...stageMod.VERSION_DEFAULTS.luxury, floor: 'medio' });
    window.__stage = stage;
    stageMod.bindSlots(stage, slots);
    stage.on('frame', onFrame);
    stage.on('interact', () => track('model_interaction'));
    setupAR();
    return stage;
  })().catch(e => { console.warn('3D non disponibile, uso le immagini', e); return null; });
  return stageReady;
}
const nearIO = new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)) { loadStage(); nearIO.disconnect(); } }, { rootMargin: '900px 0px' });
nearIO.observe($('#esplora'));
if ('requestIdleCallback' in window) requestIdleCallback(() => loadStage(), { timeout: 4500 }); else setTimeout(loadStage, 3500);

// ---- slot: 360° exploration
let exploreVer = 'luxury', exploreOpen = 4, rotOn = !reduced;
slots.push({
  el: $('#slot-explore'),
  preset: () => ({ controls: true, autoRotate: rotOn, camera: innerWidth < 760 ? [-12.5, 4.2, -11] : [-10.5, 3.4, -9], target: [0, 1.15, 0], minDistance: 6.5, maxDistance: 22 }),
  onEnter: () => { stage.setSplit(null); stage.setRoofOff(false); stage.setFurniture(true); stage.setExploded(0); stage.setVersion(exploreVer).then(() => { stage.setLook(stageMod.VERSION_DEFAULTS[exploreVer]); stage.setOpen(exploreOpen); }); },
});
$$('#esplora [data-ver]').forEach(b => b.addEventListener('click', async () => {
  exploreVer = b.dataset.ver; $$('#esplora [data-ver]').forEach(x => x.setAttribute('aria-pressed', x === b));
  track('version_select', { version: exploreVer, from: '3d' });
  const s = await loadStage(); if (!s) return;
  await s.setVersion(exploreVer); s.setLook(stageMod.VERSION_DEFAULTS[exploreVer]); updateAR();
}));
$$('#esplora [data-open]').forEach(b => b.addEventListener('click', async () => {
  $$('#esplora [data-open]').forEach(x => x.setAttribute('aria-pressed', x === b));
  const s = await loadStage(); if (!s) return;
  const from = s.state.t, to = +b.dataset.open; exploreOpen = to;
  animate(1600, k => s.setOpen(from + (to - from) * k));
}));
$('#rot-toggle').addEventListener('click', async () => {
  rotOn = !rotOn; const b = $('#rot-toggle'); b.setAttribute('aria-pressed', rotOn);
  $('.rot-l', b).textContent = rotOn ? 'Pausa rotazione' : 'Riprendi rotazione';
  const s = await loadStage(); if (s) { s.autoRotate = rotOn; if (rotOn) s.autoSpeedT = 0; }
});
if (reduced) { $('#rot-toggle').setAttribute('aria-pressed', 'false'); $('.rot-l').textContent = 'Avvia rotazione'; }

function animate(ms, f, done) {
  if (reduced) { f(1); done && done(); return; }
  const t0 = performance.now();
  const step = now => { const k = Math.min(1, (now - t0) / ms); f(k); if (k < 1) requestAnimationFrame(step); else done && done(); };
  requestAnimationFrame(step);
}

// ---- AR: Android Scene Viewer / iOS Quick Look, with real-world scale
function setupAR() { updateAR(); }
function updateAR() {
  const a = $('#ar-btn'); if (!a) return;
  const ua = navigator.userAgent, ios = /iPhone|iPad|iPod/.test(ua) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1), android = /Android/.test(ua);
  const abs = p => new URL(ROOT + p, location.href).href;
  if (ios) { a.href = abs(`models/opla_${exploreVer}.usdz`); a.rel = 'ar'; a.hidden = false; if (!a.querySelector('img')) a.insertAdjacentHTML('afterbegin', '<img alt="" src="data:image/gif;base64,R0lGODlhAQABAAAAACw=" width="1" height="1">'); }
  else if (android) {
    const glb = abs(`models/opla_${exploreVer}_ar.glb`);
    a.href = `intent://arvr.google.com/scene-viewer/1.0?file=${encodeURIComponent(glb)}&mode=ar_preferred&resizable=false&title=${encodeURIComponent('Oplà ' + exploreVer)}#Intent;scheme=https;package=com.google.ar.core;action=android.intent.action.VIEW;S.browser_fallback_url=${encodeURIComponent(location.href.split('#')[0] + '#esplora')};end;`;
    a.hidden = false;
  } else a.hidden = true;
  a.onclick = () => track('ar_open', { version: exploreVer });
}

// ---------- 04 scrollytelling: the house opens while you scroll
const story = $('#apertura'), sNum = $('#story-num'), sTitle = $('#story-title'), sText = $('#story-text'), sProg = $('#story-prog');
const sNav = $('.story-nav');
PHASES.forEach((p, i) => sNav.insertAdjacentHTML('beforeend', `<button class="chip" data-i="${i}" aria-label="Fase ${p[0]}: ${p[1]}">${p[0]}</button>`));
let storyPhase = -1, storyT = 0;
function storyProgress() {
  const r = story.getBoundingClientRect(), total = story.offsetHeight - innerHeight;
  return Math.min(1, Math.max(0, -r.top / Math.max(1, total)));
}
function setPhase(i) {
  if (i === storyPhase) return; storyPhase = i;
  const p = PHASES[i];
  sNum.textContent = p[0]; sTitle.textContent = p[1]; sText.textContent = p[2];
  $$('.story-steps', story).forEach(el => { el.classList.remove('flip'); void el.offsetWidth; el.classList.add('flip'); });
  $$('button', sNav).forEach((b, k) => b.setAttribute('aria-pressed', k === i));
}
const CAM_A = [-8.5, 2.4, -9.5], CAM_B = [-11, 6.5, -7.5], CAM_C = [-9.5, 3.1, 8.5];
function storyCam(p) {
  // closed side view -> high three-quarter while opening -> emotional front view at the end
  const lerp3 = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);
  if (p < 0.6) return lerp3(CAM_A, CAM_B, p / 0.6);
  return lerp3(CAM_B, CAM_C, (p - 0.6) / 0.4);
}
slots.push({
  el: $('#slot-story'),
  preset: () => ({ controls: false, autoRotate: false, camera: storyCam(storyProgress()), target: [0, 1.1, 0], duration: 0.6 }),
  onEnter: () => { stage.setSplit(null); stage.setRoofOff(false); stage.setFurniture(true); stage.setExploded(0); stage.house.rotation.y = 0; stage.blob.rotation.z = 0; stage.setVersion('luxury').then(() => { stage.setLook(stageMod.VERSION_DEFAULTS.luxury); updateStory(true); }); },
});
let storyRaf = 0;
function updateStory(force) {
  const p = storyProgress();
  const t = Math.min(4, Math.max(0, (p - 0.04) / 0.86 * 4));
  sProg.style.transform = `scaleX(${p})`;
  setPhase(Math.min(4, Math.floor(t + 0.08)));
  if (stage && stage.slot === $('#slot-story')) {
    if (force || Math.abs(t - storyT) > 0.001) { stage.setOpen(t); }
    const c = storyCam(p); stage.camera.position.set(...c); stage.controls.target.set(0, 1.1 + p * 0.2, 0); stage.camera.lookAt(stage.controls.target); stage.dirty = true;
  }
  storyT = t;
}
addEventListener('scroll', () => { if (!storyRaf) storyRaf = requestAnimationFrame(() => { storyRaf = 0; const r = story.getBoundingClientRect(); if (r.bottom > 0 && r.top < innerHeight) updateStory(); }); }, { passive: true });
$$('button', sNav).forEach(b => b.addEventListener('click', () => {
  const i = +b.dataset.i, total = story.offsetHeight - innerHeight;
  const p = 0.04 + (i / 4) * 0.86 * (i === 4 ? 1.02 : 1) + 0.005;
  scrollTo({ top: story.offsetTop + p * total, behavior: reduced ? 'auto' : 'smooth' });
}));
setPhase(0);

// ---------- 05 Standard / Luxury
let ver = 'luxury';
function showVersion(v, user) {
  ver = v; const d = VERSIONS[v];
  $$('.v-switch [data-v]').forEach(b => b.setAttribute('aria-selected', b.dataset.v === v));
  $('.v-switch').dataset.v = v;
  $('.v-lux').classList.toggle('on', v === 'luxury'); $('.v-std').classList.toggle('on', v === 'standard');
  const info = $('.v-info'); info.classList.remove('swap'); void info.offsetWidth; info.classList.add('swap');
  $('#v-name').textContent = d.name; $('#v-tagline').textContent = d.tag; $('#v-text').textContent = d.text;
  $('#v-cta').href = `./configuratore/?versione=${v}`;
  $('.versions').dataset.v = v;
  if (stage && stage.slot === $('#slot-versions')) stage.setVersion(v).then(() => stage.setLook(stageMod.VERSION_DEFAULTS[v]));
  if (user) { track('version_select', { version: v, from: 'versioni' }); const c = loadConfig(); c.version = v; saveConfig(c); }
}
$$('.v-switch [data-v]').forEach(b => b.addEventListener('click', () => showVersion(b.dataset.v, true)));
showVersion('luxury');
slots.push({
  el: $('#slot-versions'),
  preset: () => ({ controls: true, autoRotate: !reduced, zoom: false, camera: [-10.5, 2.6, -6.5], target: [0, 1.1, 0] }),
  onEnter: () => { stage.setSplit(null); stage.setRoofOff(false); stage.setFurniture(true); stage.setExploded(0); stage.setVersion(ver).then(() => { stage.setLook(stageMod.VERSION_DEFAULTS[ver]); stage.setOpen(4); }); },
});

// ---------- 06 exploded view & construction details
const tl = $('#tech-list'), co = $('#callouts'), det = $('#tech-detail');
SPECS.forEach((s, i) => {
  tl.insertAdjacentHTML('beforeend', `<li><button data-cat="${s.cat}"><span class="n mono">${s.n}</span><span><b>${s.t}</b><small>${s.d}</small></span></button></li>`);
  co.insertAdjacentHTML('beforeend', `<button class="co" data-cat="${s.cat}" tabindex="-1">${s.n}</button>`);
});
let exploded = 0;
async function setExplode(on) {
  const s = await loadStage(); if (!s) return;
  const from = exploded, to = on ? 1 : 0; exploded = to;
  $('#explode-btn').setAttribute('aria-pressed', on); $('#explode-btn').textContent = on ? 'Ricomponi la casa' : 'Scomponi la casa';
  animate(1500, k => s.setExploded(from + (to - from) * k));
}
$('#explode-btn').addEventListener('click', () => setExplode(!exploded));
async function focusCat(cat) {
  const s = await loadStage(); if (!s) return;
  if (!exploded) await setExplode(true);
  setTimeout(() => {
    const a = s.categoryAnchor(cat); if (!a) return;
    const dir = s.camera.position.clone().sub(s.controls.target).normalize();
    s.autoRotate = false;
    s.flyTo([a.x + dir.x * 5.2, a.y + dir.y * 5.2 + 0.6, a.z + dir.z * 5.2], [a.x, a.y, a.z], 1.2);
  }, exploded ? 0 : 1500);
  const sp = SPECS.find(x => x.cat === cat);
  det.innerHTML = `<div class="td-img">${pic(sp.img, sp.t, { sizes: '320px' })}</div><div><p class="mono">${sp.n} · componente</p><h3>${sp.t}</h3><p>${sp.d}</p><button class="chip td-x">Chiudi</button></div>`;
  det.hidden = false; $('.td-x', det).onclick = () => { det.hidden = true; resetTech(); };
  $$('[data-cat]', tl).forEach(b => b.classList.toggle('on', b.dataset.cat === cat));
  $('#explode-reset').hidden = false;
}
async function resetTech() {
  const s = await loadStage(); if (!s) return;
  s.flyTo([-11, 5.5, -10], [0, 1.4, 0], 1.1); $('#explode-reset').hidden = true; det.hidden = true;
  $$('[data-cat]', tl).forEach(b => b.classList.remove('on'));
}
$('#explode-reset').addEventListener('click', resetTech);
$$('[data-cat]').forEach(b => b.addEventListener('click', () => focusCat(b.dataset.cat)));
slots.push({
  el: $('#slot-tech'),
  preset: () => ({ controls: true, autoRotate: false, zoom: true, camera: [-11, 5.5, -10], target: [0, 1.4, 0], minDistance: 3, maxDistance: 24 }),
  onEnter: () => { stage.setSplit(null); stage.setRoofOff(false); stage.setFurniture(true); stage.house.rotation.y = 0; stage.blob.rotation.z = 0; stage.setVersion('luxury').then(() => { stage.setLook(stageMod.VERSION_DEFAULTS.luxury); stage.setOpen(4); stage.setExploded(exploded); }); },
});
const coBtns = () => $$('.co', co);
function onFrame() {
  if (!stage) return;
  if (stage.slot === $('#slot-tech') && stage.state.exploded > 0.3) {
    co.classList.add('show');
    coBtns().forEach(b => {
      const a = stage.categoryAnchor(b.dataset.cat); if (!a) { b.style.opacity = 0; return; }
      const p = stage.project(a); b.style.transform = `translate(${p.x}px, ${p.y}px)`; b.style.opacity = p.behind ? 0 : 1;
    });
  } else co.classList.remove('show');
}
// scroll also scrubs the exploded view (desktop), buttons remain available
const techSec = $('#tecnologia');
addEventListener('scroll', () => {
  if (!stage || stage.slot !== $('#slot-tech') || det.hidden === false) return;
  const r = techSec.getBoundingClientRect(); const p = (innerHeight * 0.55 - r.top) / (r.height * 0.6);
  if (p > 0.15 && p < 1.2 && !exploded && !techSec.dataset.auto) { techSec.dataset.auto = '1'; setExplode(true); }
}, { passive: true });

// ---------- 07 interior tour
const tm = $('#tour-map'); tm.innerHTML = planSvg;
const svg = $('svg', tm); svg.removeAttribute('width'); svg.removeAttribute('height'); svg.setAttribute('role', 'img'); svg.setAttribute('aria-label', 'Planimetria di Oplà 37 m²');
const ROOM_XY = { ingresso: [3235, 4700], living: [1300, 2500], master: [5155, 1500], second: [5155, 4550], bagno: [3220, 1100] };
const ns = 'http://www.w3.org/2000/svg';
const you = document.createElementNS(ns, 'g'); you.setAttribute('class', 'you');
you.innerHTML = '<circle r="420" class="you-halo"/><circle r="170" class="you-dot"/>'; svg.appendChild(you);
ROOMS.forEach(r => {
  const g = document.createElementNS(ns, 'g'); g.setAttribute('class', 'rm'); g.setAttribute('tabindex', '0'); g.setAttribute('role', 'button'); g.setAttribute('aria-label', r.t);
  const [x, y] = ROOM_XY[r.id]; g.setAttribute('transform', `translate(${x} ${y})`);
  g.innerHTML = '<circle r="240"/><circle r="90" class="in"/>'; g.addEventListener('click', () => showRoom(r.id)); g.addEventListener('keydown', e => { if (e.key === 'Enter') showRoom(r.id); });
  svg.appendChild(g);
  $('#tour-rooms').insertAdjacentHTML('beforeend', `<button class="chip" role="tab" data-room="${r.id}">${r.t}</button>`);
  $('#tour-photos').insertAdjacentHTML('beforeend', `<figure data-room="${r.id}">${pic(r.img, r.t + ' – foto reale', { sizes: '(max-width: 900px) 100vw, 60vw' })}<span class="tag real">Foto reale · ${r.t}</span></figure>`);
});
$$('#tour-rooms [data-room]').forEach(b => b.addEventListener('click', () => showRoom(b.dataset.room)));
function showRoom(id) {
  const r = ROOMS.find(x => x.id === id);
  $$('#tour-photos figure').forEach(f => f.classList.toggle('on', f.dataset.room === id));
  $$('#tour-rooms [data-room]').forEach(b => b.setAttribute('aria-selected', b.dataset.room === id));
  $('#tour-name').textContent = r.t; $('#tour-desc').textContent = r.d;
  const [x, y] = ROOM_XY[id]; you.setAttribute('transform', `translate(${x} ${y})`);
}
showRoom('ingresso');

// comparison (3D split): camera distance computed so the whole house (≈ 6.4 × 5.9 m) is always in frame
function cmpCam() {
  const el = $('#slot-cmp'), a = el.clientWidth / Math.max(1, el.clientHeight);
  const fov = (a < 0.8 ? 44 : a < 1.2 ? 38 : 32) * Math.PI / 180, t = Math.tan(fov / 2);
  const d = Math.max(9.5 / (2 * t), 9.2 / (2 * t * a));
  const dir = [0.02, 1, 0.36], n = Math.hypot(...dir);
  return dir.map((v, i) => +(v / n * d + [0, 0.2, 0.2][i]).toFixed(2));
}
// comparison (3D split)
const cr = $('#cmp-range'), cl = $('#cmp-line');
function setCmp() { const v = cr.value / 100; cl.style.left = (v * 100) + '%'; if (stage && stage.slot === $('#slot-cmp')) stage.setSplit(v); }
cr.addEventListener('input', setCmp);
slots.push({
  el: $('#slot-cmp'),
  preset: () => ({ controls: false, autoRotate: false, camera: cmpCam(), target: [0, 0.2, 0.2], duration: 0 }),
  onEnter: () => { stage.house.rotation.y = 0; stage.blob.rotation.z = 0; stage.setExploded(0); stage.setVersion('luxury').then(() => { stage.setLook(stageMod.VERSION_DEFAULTS.luxury); stage.setOpen(4); stage.setRoofOff(true); setCmp(); }); },
});

// ---------- 08 plans
const TABS = [['tecnica', 'Pianta tecnica'], ['arredata', 'Vista arredata'], ['3d', 'Vista 3D dall’alto'], ['A', 'Layout A'], ['B', 'Layout B'], ['C', 'Layout C'], ['D', 'Layout D']];
const ptabs = $('.plans-tabs');
TABS.forEach(([k, l], i) => ptabs.insertAdjacentHTML('beforeend', `<button class="chip" role="tab" aria-selected="${i === 0}" data-tab="${k}">${l}</button>`));
$('#plan-svg').innerHTML = planSvg;
const psvg = $('#plan-svg svg'); psvg.removeAttribute('width'); psvg.removeAttribute('height');
$$('[data-tab]', ptabs).forEach(b => b.addEventListener('click', () => {
  const k = b.dataset.tab === 'A' ? 'tecnica' : b.dataset.tab;
  $$('[data-tab]', ptabs).forEach(x => x.setAttribute('aria-selected', x === b));
  $$('.plan-pane').forEach(p => p.classList.toggle('on', p.dataset.pane === k));
  if (k === '3d') loadStage();
}));
const ZONE_ROOM = { 'z-camera1': 'master', 'z-camera2': 'second', 'z-bagno': 'bagno', 'z-giorno': 'living', 'z-cucina': 'living' };
const pop = $('#plan-pop');
$$('.zone', psvg).forEach(z => {
  const r = ROOMS.find(x => x.id === ZONE_ROOM[z.id]); if (!r) return;
  z.setAttribute('tabindex', '0');
  const show = () => { pop.innerHTML = `${pic(r.img, r.t, { sizes: '280px' })}<p><b>${r.t}</b><span>Foto reale</span></p>`; pop.hidden = false; const b = z.getBoundingClientRect(), pb = $('#plan-svg').getBoundingClientRect(); pop.style.left = Math.min(pb.width - 290, Math.max(0, b.left - pb.left + b.width / 2 - 140)) + 'px'; pop.style.top = (b.top - pb.top + b.height / 2) + 'px'; };
  z.addEventListener('mouseenter', show); z.addEventListener('focus', show); z.addEventListener('click', show);
  z.addEventListener('mouseleave', () => pop.hidden = true); z.addEventListener('blur', () => pop.hidden = true);
});
slots.push({
  el: $('#slot-plan'),
  preset: () => ({ controls: true, autoRotate: false, camera: [0.01, 13, 0.6], target: [0, 0, 0.3], minDistance: 6, maxDistance: 18 }),
  onEnter: () => { stage.house.rotation.y = 0; stage.blob.rotation.z = 0; stage.setSplit(null); stage.setExploded(0); stage.setFurniture(true); stage.setVersion('luxury').then(() => { stage.setOpen(4); stage.setRoofOff(true); }); },
});
// zoomable lightbox (pinch / wheel / drag)
const lb = $('#lightbox'), lbIn = $('#lb-in');
$('#plan-zoom').addEventListener('click', () => {
  const pane = $('.plan-pane.on'); if (pane.dataset.pane === '3d') return;
  lbIn.innerHTML = pane.dataset.pane === 'tecnica' ? planSvg : pane.querySelector('picture').outerHTML;
  lb.hidden = false; document.body.style.overflow = 'hidden'; zoomable(lbIn);
});
$('.lb-x', lb).addEventListener('click', closeLb); lb.addEventListener('click', e => { if (e.target === lb) closeLb(); });
addEventListener('keydown', e => { if (e.key === 'Escape' && !lb.hidden) closeLb(); });
function closeLb() { lb.hidden = true; document.body.style.overflow = ''; }
function zoomable(el) {
  let s = 1, x = 0, y = 0, pts = new Map(), d0 = 0, s0 = 1;
  const apply = () => el.style.transform = `translate(${x}px, ${y}px) scale(${s})`;
  el.style.transform = ''; apply();
  el.onwheel = e => { e.preventDefault(); s = Math.min(5, Math.max(1, s * (e.deltaY < 0 ? 1.12 : 0.89))); apply(); };
  el.onpointerdown = e => { el.setPointerCapture(e.pointerId); pts.set(e.pointerId, [e.clientX, e.clientY]); if (pts.size === 2) { const [a, b] = [...pts.values()]; d0 = Math.hypot(a[0] - b[0], a[1] - b[1]); s0 = s; } };
  el.onpointermove = e => {
    if (!pts.has(e.pointerId)) return; const p = pts.get(e.pointerId);
    if (pts.size === 1) { x += e.clientX - p[0]; y += e.clientY - p[1]; }
    pts.set(e.pointerId, [e.clientX, e.clientY]);
    if (pts.size === 2) { const [a, b] = [...pts.values()]; s = Math.min(5, Math.max(1, s0 * Math.hypot(a[0] - b[0], a[1] - b[1]) / d0)); }
    apply();
  };
  el.onpointerup = el.onpointercancel = e => pts.delete(e.pointerId);
}

// ---------- 09 materials
const look = { frame: saved.frame || 'nero', clad: saved.clad || 'legno_chiaro', floor: saved.floor || 'medio' };
$$('.swl i[data-img]').forEach(i => i.style.backgroundImage = `url(${imgUrl(i.dataset.img)})`);
function paintSw() { $$('.swl').forEach(g => $$('.sw', g).forEach(b => b.setAttribute('aria-pressed', look[g.dataset.group] === b.dataset.v))); $('#mats-go').href = `./configuratore/?struttura=${look.frame}&rivestimento=${look.clad}&pavimento=${look.floor}`; }
$$('.swl .sw').forEach(b => b.addEventListener('click', () => { look[b.closest('.swl').dataset.group] = b.dataset.v; paintSw(); const c = loadConfig(); Object.assign(c, look); saveConfig(c); }));
paintSw();

// ---------- 10 range: proportional areas
const rs = $('#range-scale');
new IntersectionObserver(([e], o) => { if (e.isIntersecting) { rs.classList.add('in'); o.disconnect(); } }, { threshold: .3 }).observe(rs);
$$('.rs', rs).forEach(d => d.style.setProperty('--s', Math.sqrt(+d.dataset.a / 70)));

// ---------- 12 optionals mosaic
$('#opts-mosaic').innerHTML = OPTIONALS.map((o, i) => `<a class="om om${i}" href="./configuratore/?optional=${o.id}#optional" data-trans>
  ${o.img ? pic(o.img, o.t, { sizes: '(max-width: 760px) 100vw, 40vw' }) : `<div class="om-ill">${icon(o.id === 'climatizzazione' ? 'ac' : 'bulb')}</div>`}
  <span class="om-t"><b>${o.t}</b><small>${o.d}</small></span><span class="om-add">${icon('arrow')}</span></a>`).join('');
$$('#opts-mosaic a[data-trans]').forEach(a => a.addEventListener('click', e => { e.preventDefault(); import('./common.js').then(m => m.brandTransition(a.href)); }));

// ---------- 13 cinema
const trailer = VIDEOS.find(v => v.hero);
$('#cin-hero').innerHTML = `<button class="cin-main" aria-label="Guarda il trailer di Oplà"><img src="${thumb(trailer)}" alt="" loading="lazy"><span class="cin-play">${icon('play')}</span><span class="cin-cap"><span class="mono">Trailer · ${trailer.dur}</span><b>${trailer.t}</b></span></button>`;
$('#cin-hero .cin-main').addEventListener('click', () => openPlayer(VIDEOS, VIDEOS.indexOf(trailer)));
const featured = ['389', '404', '394', '408', '409', '390'].map(id => VIDEOS.find(v => v.id === id));
$('#cin-rail').innerHTML = featured.map(v => `<button class="cin-it" data-id="${v.id}"><span class="ci-img"><img src="${thumb(v)}" alt="" loading="lazy"><span class="ci-d mono">${v.dur}</span></span><b>${v.t}</b></button>`).join('');
$$('#cin-rail .cin-it').forEach(b => b.addEventListener('click', () => openPlayer(VIDEOS, VIDEOS.findIndex(v => v.id === b.dataset.id))));

// ---------- 14 included / excluded / FAQ
$('#incl-list').innerHTML = INCLUDED.map(([k, t]) => `<li>${icon(k)}<span>${t}</span></li>`).join('');
$('#excl-list').innerHTML = EXCLUDED.map(([k, t]) => `<li>${icon(k)}<span>${t}</span></li>`).join('');
$('#faq-list').innerHTML = FAQ.map(([q, a]) => `<details><summary><span>${q}</span><i aria-hidden="true"></i></summary><div><p>${a}</p></div></details>`).join('');

// ---------- 15 contact form (attaches the saved configuration if any)
$('#contact-form').innerHTML = leadFormHTML({ id: 'lead-home' });
const cfgSaved = loadConfig();
if (cfgSaved.summary) $('#contact-form').insertAdjacentHTML('afterbegin', `<p class="attached">${icon('cube')} La tua configurazione salvata verrà allegata alla richiesta: <b>${cfgSaved.summary.modelloLabel} · ${cfgSaved.summary.versioneLabel}</b></p>`);
initLeadForm($('#lead-home'), () => loadConfig().summary || null);
