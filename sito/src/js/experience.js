import '../css/base.css';
import '../css/experience.css';
import { $, $$, ROOT, reduced, initTransitions, track, imgUrl, loadConfig, saveConfig } from './common.js';
import { ROOMS } from './data.js';
import { Sound, bindSoundButtons } from './audio.js';
import { initAmbienti } from './ambienti.js';
initTransitions(); bindSoundButtons(); track('experience_open');
const body = document.body; let amb = null, stage = null, mod = null, ready = null, view = 'fuori', light = 'giorno', cine = null, rooms = $('#xp-rooms');
initAmbienti($('#ambi')).then(a => amb = a);

// ---------- 3D
async function load3d() {
  if (ready) return ready;
  ready = (async () => {
    mod = await import('./stage.js'); if (!mod.webglAvailable()) throw new Error('no webgl');
    const c = loadConfig(); stage = new mod.Stage({ version: 'luxury' }); await stage.init(); window.__stage = stage;
    stage.attach($('#slot-xp'), { controls: true, autoRotate: !reduced, camera: cam(), target: [0, 1.05, 0], minDistance: 5, maxDistance: 34 });
    stage.setLook({ ...mod.VERSION_DEFAULTS.luxury, floor: 'medio', ...(c.frame ? { frame: c.frame, clad: c.clad, floor: c.floor } : {}) });
    await stage.setScenery(true); stage.setVisible(body.dataset.mode === '3d'); setLight('giorno', true); fin(); setupAR();
    stage.on('interact', () => $('#xp-hint').classList.add('gone')); return stage;
  })().catch(e => { console.warn(e); $('.loader3d').textContent = 'Il 3D non è disponibile su questo dispositivo: esplora le ambientazioni.'; ready = null; return null; });
  return ready;
}
const cam = () => { const a = innerWidth / innerHeight, k = a > 1.4 ? 1 : a > .8 ? 1.3 : 2; return [-9.6 * k, 2.6 * k, 7.4 * k]; };
function mode(m) {
  body.dataset.mode = m; $$('[data-mode]', $('.xp-top')).forEach(b => b.setAttribute('aria-pressed', b.dataset.mode === m)); Sound.whoosh(); stopCine();
  if (m === '3d') load3d().then(s => s && s.setVisible(true)); else { stage && stage.setVisible(false); if (amb) Sound.scene(...amb.state); }
}
$$('.xp-top [data-mode]').forEach(b => b.addEventListener('click', () => mode(b.dataset.mode)));
function press(sel, fn) { $$(sel).forEach(b => b.setAttribute('aria-pressed', fn(b))); }
async function setView(v) {
  const s = await load3d(); if (!s) return; view = v; press('[data-v]', b => b.dataset.v === v); rooms.hidden = v !== 'dentro'; $('#xp-walk').hidden = v !== 'dentro'; s.setSection(v === 'sezione');
  $('#xp-hint').textContent = v === 'dentro' ? (matchMedia('(pointer: coarse)').matches ? 'Trascina per guardarti intorno, tieni premuta la freccia per camminare' : 'Trascina per guardarti intorno, usa le frecce per camminare') : v === 'sezione' ? 'La casa tagliata a metà, per vedere come è distribuita' : 'Trascina per girare intorno alla casa'; $('#xp-hint').classList.remove('gone');
  if (v === 'dentro') { openTo(4); await s.setInteriorMode(true); room('living', 0); Sound.scene('interno'); return; }
  await s.setInteriorMode(false); setLight(light, true); Sound.scene('campagna', light === 'sera' ? 'notte' : light); s.setRoofOff(v === 'alto');
  if (v === 'alto') { openTo(4); s.autoRotate = false; s.flyTo([0.01, innerWidth > innerHeight ? 15.5 : 20, 1.6], [0, 0, 0.55], 1.4); }
  else if (v === 'sezione') { openTo(4); s.autoRotate = false; const k = innerWidth > innerHeight ? 1 : 1.6; s.flyTo([-3.5 * k, 4.6 * k, 9.4 * k], [0, .8, 0], 1.4); }
  else { s.autoRotate = !reduced; s.flyTo(cam(), [0, 1.05, 0], 1.4); }
}
$$('[data-v]', $('.xp-dock-3')).forEach(b => b.addEventListener('click', () => { stopCine(); setView(b.dataset.v); }));
function setLight(l, quiet) { light = l; body.dataset.light = l; press('[data-l]', b => b.dataset.l === l); if (!stage) return; stage.setMood(l); stage.setEnv(l); const on = l === 'sera' || lampOn; stage._interiorLights(on || stage.mode === 'interior'); lampUI(on); if (!quiet) { l === 'sera' ? Sound.light() : Sound.pick(1); if (view !== 'dentro') Sound.scene('campagna', l === 'sera' ? 'notte' : l); } }
$$('[data-l]').forEach(b => b.addEventListener('click', () => setLight(b.dataset.l)));
let lampOn = false; const lampUI = on => { const b = $('#xp-lights'); b.setAttribute('aria-pressed', on); b.textContent = on ? 'Spegni le luci' : 'Accendi le luci'; };
$('#xp-lights').addEventListener('click', async () => { const s = await load3d(); if (!s) return; const on = $('#xp-lights').getAttribute('aria-pressed') !== 'true'; lampOn = on; s._interiorLights(on); lampUI(on); Sound.light(); });
let opening = 0; function openTo(t, ms = 5200) {
  if (!stage || Math.abs(stage.state.t - t) < .01) return Promise.resolve(); const from = stage.state.t, t0 = performance.now(), me = ++opening; const b = $('#xp-open'); b.setAttribute('aria-pressed', t > 2); b.textContent = t > 2 ? 'Chiudi la casa' : 'Apri la casa';
  return new Promise(r => { let ph = Math.floor(from); const f = n => { if (me !== opening) return r(); const k = Math.min(1, (n - t0) / ms), v = from + (t - from) * k; stage.setOpen(v); Sound.mech(k < 1 ? .55 : 0); if (Math.floor(v) !== ph) { ph = Math.floor(v); Sound.clunk(); } if (k < 1) requestAnimationFrame(f); else { if (t > 2) Sound.finale(); r(); } }; requestAnimationFrame(f); });
}
$('#xp-open').addEventListener('click', async () => { const s = await load3d(); if (!s) return; if (view !== 'fuori') await setView('fuori'); openTo(s.state.t > 2 ? 0 : 4); });
// stanze e camminata in prima persona
ROOMS.forEach(r => rooms.insertAdjacentHTML('beforeend', `<button class="chip xb" data-room="${r.id}">${r.t}</button>`));
function room(id, d = 1.4) { press('[data-room]', b => b.dataset.room === id); stage.goRoom(ROOMS.find(r => r.id === id).cam, d); }
rooms.addEventListener('click', e => { const b = e.target.closest('[data-room]'); if (b) { Sound.door(); room(b.dataset.room); } });
const keys = new Set(); addEventListener('keydown', e => { if (view === 'dentro' && /^(Arrow|Key[WASD])/.test(e.code)) { keys.add(e.code); e.preventDefault(); walk(); } if (e.key === 'Escape') stopCine(); }); addEventListener('keyup', e => keys.delete(e.code)); addEventListener('blur', () => keys.clear());
const wb = $('#xp-walk'); wb.addEventListener('pointerdown', e => { wb.setPointerCapture(e.pointerId); keys.add('KeyW'); walk(); }); ['pointerup', 'pointercancel', 'lostpointercapture'].forEach(n => wb.addEventListener(n, () => keys.delete('KeyW')));
let walking = false, wt = 0; function walk() { if (walking || !stage) return; walking = true; wt = performance.now(); const f = n => { if (!keys.size || view !== 'dentro') { walking = false; return; } const dt = Math.min(.05, (n - wt) / 1000); wt = n; const has = (...k) => k.some(x => keys.has(x)); stage.walk((has('KeyW', 'ArrowUp') ? 1 : 0) - (has('KeyS', 'ArrowDown') ? 1 : 0), (has('KeyD') ? 1 : 0) - (has('KeyA') ? 1 : 0), (has('ArrowRight') ? 1 : 0) - (has('ArrowLeft') ? 1 : 0), dt); requestAnimationFrame(f); }; requestAnimationFrame(f); }
// finiture dal vivo
function fin() {
  const G = [['Struttura', 'frame', [['nero', '#141516'], ['bianco', '#DCDCD7'], ['antracite', '#2C2F33']]], ['Rivestimento', 'clad', [['legno_chiaro', 'sw-clad-legno-chiaro'], ['legno_scuro', 'sw-clad-legno-scuro'], ['bianco', 'sw-clad-bianco'], ['antracite', 'sw-clad-antracite']]], ['Pavimento', 'floor', [['chiaro', 'sw-spc-chiaro'], ['medio', 'sw-spc-medio'], ['scuro', 'sw-spc-scuro']]]];
  $('#xp-fin').innerHTML = G.map(([t, k, l]) => `<div><span>${t}</span>${l.map(([id, c]) => `<button data-k="${k}" data-id="${id}" aria-label="${t}: ${id.replace('_', ' ')}" aria-pressed="${stage.look[k] === id}" style="background${c[0] === '#' ? `:${c}` : `-image:url(${imgUrl(c)})`}"></button>`).join('')}</div>`).join('');
}
$('#xp-fin').addEventListener('click', e => { const b = e.target.closest('[data-k]'); if (!b) return; stage.setLook({ [b.dataset.k]: b.dataset.id }); $$(`[data-k="${b.dataset.k}"]`).forEach(x => x.setAttribute('aria-pressed', x === b)); Sound.pick([...b.parentElement.children].indexOf(b)); const c = loadConfig(); c[b.dataset.k] = b.dataset.id; if (c.state) c.state[b.dataset.k] = b.dataset.id; saveConfig(c); });
$('#xp-fbtn').addEventListener('click', async e => { if (!await load3d()) return; const f = $('#xp-fin'); f.hidden = !f.hidden; $('#xp-fbtn').setAttribute('aria-pressed', !f.hidden); });
// modalità cinema
let idle; const wake = () => { body.classList.remove('idle'); clearTimeout(idle); if (cine) idle = setTimeout(() => body.classList.add('idle'), 2600); }; addEventListener('pointermove', wake); addEventListener('pointerdown', wake);
function stopCine() { if (!cine) return; cine.stop = true; cine = null; body.classList.remove('cinema', 'idle'); $('#xp-auto').setAttribute('aria-pressed', false); }
$('#xp-auto').addEventListener('click', async () => {
  if (cine) return stopCine(); const me = cine = { stop: false }; body.classList.add('cinema'); $('#xp-auto').setAttribute('aria-pressed', true); wake(); const wait = ms => new Promise(r => setTimeout(r, ms));
  if (body.dataset.mode === 'foto') { while (!me.stop && amb) { await wait(6500); if (me.stop) break; const [s, m] = amb.state; m === 'notte' ? amb.next() && 0 : await amb.show(s, 'notte'); if (m === 'notte') { await wait(200); await amb.show(amb.state[0], 'tramonto'); } } return; }
  const s = await load3d(); if (!s) return; const k = innerWidth > innerHeight ? 1 : 1.5;
  while (!me.stop) {
    await setView('fuori'); s.autoRotate = false; setLight('tramonto'); s.setOpen(0); s.flyTo([-8 * k, 1.6 * k, 7.5 * k], [0, 1.1, 0], 0); await wait(1200); if (me.stop) break;
    s.flyTo([-10.5 * k, 4.4 * k, 5.5 * k], [0, 1.1, 0], 6); await openTo(4, 7000); if (me.stop) break; s.flyTo([-9 * k, 1.7 * k, -7 * k], [0, 1.2, 0], 7); await wait(3500); if (me.stop) break; setLight('sera'); await wait(5000); if (me.stop) break; s.flyTo([-4.6, 1.6, 0], [0, 1.4, 0], 3.5); await wait(3600); if (me.stop) break; await setView('dentro'); await wait(3500); if (me.stop) break; room('living', 2.4); await wait(4500); if (me.stop) break; room('master', 2.4); await wait(4500);
  }
});
$('#xp-full').addEventListener('click', () => document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen && document.documentElement.requestFullscreen().catch(() => { }));
if (!document.documentElement.requestFullscreen) $('#xp-full').hidden = true;
function setupAR() {
  const a = $('#ar-btn'), ua = navigator.userAgent, ios = /iPhone|iPad|iPod/.test(ua) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1), android = /Android/.test(ua), abs = p => new URL(ROOT + p, location.href).href;
  if (ios) { a.href = abs('models/opla_luxury.usdz'); a.rel = 'ar'; a.hidden = false; a.insertAdjacentHTML('afterbegin', '<img alt="" src="data:image/gif;base64,R0lGODlhAQABAAAAACw=" width="1" height="1">'); }
  else if (android) { a.href = `intent://arvr.google.com/scene-viewer/1.0?file=${encodeURIComponent(abs('models/opla_luxury_ar.glb'))}&mode=ar_preferred&resizable=false&title=${encodeURIComponent('Oplà')}#Intent;scheme=https;package=com.google.ar.core;action=android.intent.action.VIEW;S.browser_fallback_url=${encodeURIComponent(location.href)};end;`; a.hidden = false; }
  a.addEventListener('click', () => track('ar_open'));
}
if (location.hash === '#interni') { mode('3d'); setView('dentro'); } else if (location.hash === '#3d') mode('3d');
