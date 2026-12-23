// Suono originale di Oplà: tutto sintetizzato nel browser (nessun campione di terzi).
// Parte solo dopo un clic dell'utente sul pulsante audio.
let C = null, out, music, amb, fx, verb, on = false, sched = null, beat = 0, layers = {}, mech = null, scene = 'campagna', mood = 'tramonto', lastTick = 0;
const subs = new Set();
const now = () => C.currentTime;
const N = m => 440 * Math.pow(2, (m - 69) / 12);

function noise(sec, kind) {
  const b = C.createBuffer(2, C.sampleRate * sec, C.sampleRate);
  for (let ch = 0; ch < 2; ch++) {
    const d = b.getChannelData(ch); let l = 0;
    for (let i = 0; i < d.length; i++) { const w = Math.random() * 2 - 1; if (kind === 'brown') { l = (l + 0.02 * w) / 1.02; d[i] = l * 3.4; } else d[i] = w; }
    const f = Math.floor(C.sampleRate * 0.5); for (let i = 0; i < f; i++) { const k = i / f; d[i] = d[i] * k + d[d.length - f + i] * (1 - k); }
  }
  return b;
}
function init() {
  C = new (window.AudioContext || window.webkitAudioContext)();
  out = C.createGain(); out.gain.value = 0;
  const comp = C.createDynamicsCompressor(); comp.threshold.value = -16; comp.ratio.value = 3; out.connect(comp).connect(C.destination);
  verb = C.createConvolver(); const ir = C.createBuffer(2, C.sampleRate * 3.2, C.sampleRate);
  for (let ch = 0; ch < 2; ch++) { const d = ir.getChannelData(ch); for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / d.length, 2.8); }
  verb.buffer = ir; const vg = C.createGain(); vg.gain.value = 0.5; verb.connect(vg).connect(out);
  music = C.createGain(); music.gain.value = 0.5; music.connect(out); music.connect(verb);
  amb = C.createGain(); amb.gain.value = 0.55; amb.connect(out);
  fx = C.createGain(); fx.gain.value = 0.8; fx.connect(out); const fs = C.createGain(); fs.gain.value = 0.35; fx.connect(fs).connect(verb);
  // vento
  const bn = noise(9, 'brown'), wn = noise(7, 'white');
  const src = (buf, type, freq, q) => { const s = C.createBufferSource(); s.buffer = buf; s.loop = true; const f = C.createBiquadFilter(); f.type = type; f.frequency.value = freq; f.Q.value = q; const g = C.createGain(); g.gain.value = 0; s.connect(f).connect(g).connect(amb); s.start(0, Math.random() * 5); return { f, g }; };
  const lfo = (param, rate, depth) => { const o = C.createOscillator(), g = C.createGain(); o.frequency.value = rate; g.gain.value = depth; o.connect(g).connect(param); o.start(); };
  layers.wind = src(bn, 'bandpass', 420, 0.5); lfo(layers.wind.f.frequency, 0.07, 170); lfo(layers.wind.g.gain, 0.11, 0.10);
  layers.leaves = src(wn, 'bandpass', 5200, 0.7); lfo(layers.leaves.g.gain, 0.13, 0.006);
  layers.sea = src(bn, 'lowpass', 900, 0.3); lfo(layers.sea.g.gain, 0.095, 0.26); lfo(layers.sea.f.frequency, 0.095, 420);
  layers.foam = src(wn, 'highpass', 3000, 0.4); lfo(layers.foam.g.gain, 0.095, 0.010);
  layers.stream = src(wn, 'bandpass', 1500, 0.8);
}
function setLayers() {
  if (!C) return;
  const night = mood === 'notte', T = { wind: 0.16, leaves: 0.007, sea: 0, foam: 0, stream: 0 };
  if (scene === 'mare') Object.assign(T, { wind: 0.12, sea: 0.42, foam: 0.012, leaves: 0.002 });
  if (scene === 'montagna') Object.assign(T, { wind: 0.26, stream: 0.010, leaves: 0.004 });
  if (scene === 'giardino') Object.assign(T, { wind: 0.09, leaves: 0.008, stream: 0.005 });
  if (scene === 'interno') Object.assign(T, { wind: 0.035, leaves: 0 });
  if (night) T.leaves *= 0.5;
  for (const k in T) layers[k].g.gain.setTargetAtTime(T[k], now(), 1.4);
}
function tone(f, t, dur, g, { type = 'sine', a = 0.01, to = music, pan = 0, slide = 0 } = {}) {
  const o = C.createOscillator(), v = C.createGain(), p = C.createStereoPanner ? C.createStereoPanner() : null;
  o.type = type; o.frequency.setValueAtTime(f, t); if (slide) o.frequency.exponentialRampToValueAtTime(f * slide, t + dur);
  v.gain.setValueAtTime(0.0001, t); v.gain.exponentialRampToValueAtTime(Math.max(0.0002, g), t + a); v.gain.exponentialRampToValueAtTime(0.0001, t + dur);
  o.connect(v); if (p) { p.pan.value = pan; v.connect(p).connect(to); } else v.connect(to); o.start(t); o.stop(t + dur + 0.05);
}
// piano in feltro: poche armoniche, attacco morbido
function felt(m, t, g = 0.09, pan = 0) { const f = N(m); tone(f, t, 3.6, g, { a: 0.018, pan }); tone(f * 2.001, t, 1.9, g * 0.30, { a: 0.014, pan }); tone(f * 3.003, t, 0.9, g * 0.09, { a: 0.01, pan }); }
function pad(ms, t, dur, g = 0.028) {
  ms.forEach((m, i) => [-5, 6].forEach((c, k) => {
    const o = C.createOscillator(), f = C.createBiquadFilter(), v = C.createGain(); o.type = 'triangle'; o.frequency.value = N(m); o.detune.value = c;
    f.type = 'lowpass'; f.frequency.setValueAtTime(320, t); f.frequency.linearRampToValueAtTime(1100, t + dur * 0.5); f.frequency.linearRampToValueAtTime(340, t + dur);
    v.gain.setValueAtTime(0, t); v.gain.linearRampToValueAtTime(g, t + dur * 0.4); v.gain.linearRampToValueAtTime(0, t + dur * 1.15);
    o.connect(f).connect(v).connect(music); o.start(t); o.stop(t + dur * 1.2);
  }));
}
// progressione originale, 60 bpm circa, un accordo ogni 8 secondi
const CH = [[50, 57, 61, 64, 66], [47, 54, 57, 61, 64], [43, 50, 54, 57, 61], [45, 52, 54, 59, 61]];
const MEL = [[74, 78, 81], [73, 78, 76], [71, 74, 78], [69, 76, 73]];
function bar() {
  const t = now() + 0.08, c = CH[beat % 4], m = MEL[beat % 4]; pad(c, t, 8.2); tone(N(c[0] - 12), t, 7.6, 0.05, { a: 1.2 });
  if (beat % 2 === 0 || Math.random() < 0.6) m.forEach((n, i) => { if (Math.random() < 0.82) felt(n, t + 0.9 + i * 1.65 + Math.random() * 0.06, 0.05 + Math.random() * 0.02, (i - 1) * 0.3); });
  life(); beat++;
}
function life() { // piccole presenze naturali
  const t = now();
  if (scene === 'interno') return;
  if (mood === 'notte') for (let k = 0; k < 5; k++) { const s = t + k * 1.55 + Math.random() * 0.4, f = 4150 + Math.random() * 260, p = Math.random() * 1.6 - 0.8; for (let i = 0; i < 4; i++) tone(f, s + i * 0.055, 0.045, 0.0055, { a: 0.008, to: amb, pan: p }); }
  else if (mood !== 'tramonto' || Math.random() < 0.5) { const n = scene === 'mare' ? 1 : 2; for (let k = 0; k < n; k++) { const s = t + 1 + Math.random() * 6, p = Math.random() * 1.6 - 0.8, f = scene === 'mare' ? 1150 : 2700 + Math.random() * 900; for (let i = 0; i < 3; i++) tone(f * (1 + i * 0.05), s + i * 0.15, 0.11, 0.010, { a: 0.02, to: amb, pan: p, slide: i % 2 ? 0.8 : 1.22 }); } }
}
function burst(t, dur, g, type, f0, f1, q = 1) {
  const s = C.createBufferSource(); s.buffer = noise(Math.max(0.6, dur), 'white'); const f = C.createBiquadFilter(), v = C.createGain(); f.type = type; f.Q.value = q; f.frequency.setValueAtTime(f0, t); f.frequency.exponentialRampToValueAtTime(f1, t + dur);
  v.gain.setValueAtTime(0.0001, t); v.gain.exponentialRampToValueAtTime(g, t + dur * 0.25); v.gain.exponentialRampToValueAtTime(0.0001, t + dur); s.connect(f).connect(v).connect(fx); s.start(t); s.stop(t + dur + 0.05);
}
export const Sound = {
  get on() { return on; },
  subscribe(f) { subs.add(f); f(on); },
  async toggle(v = !on) {
    if (v === on) return; if (!C) init(); if (C.state !== 'running') await C.resume();
    on = v; out.gain.cancelScheduledValues(now()); out.gain.setTargetAtTime(on ? 2.1 : 0, now(), on ? 0.5 : 0.15);
    if (on) { setLayers(); this.logo(); clearInterval(sched); setTimeout(() => { if (on) { bar(); sched = setInterval(() => { if (!document.hidden) bar(); }, 8000); } }, 2600); } else { clearInterval(sched); this.mech(0); }
    subs.forEach(f => f(on));
  },
  scene(s, m) { scene = s || scene; mood = m || mood; if (on) setLayers(); },
  // firma sonora, 2,4 s: "O" (nota bassa che si carica) – "plà" (salto e apertura dell'accordo)
  logo() {
    if (!on && !C) return; const t = now() + 0.06;
    tone(N(38), t, 1.0, 0.16, { a: 0.10, to: fx }); tone(N(57), t, 0.62, 0.075, { a: 0.09, to: fx, type: 'triangle' });
    burst(t + 0.18, 0.46, 0.022, 'bandpass', 500, 3800, 1.2);
    const k = t + 0.62; tone(N(50), k, 1.9, 0.12, { a: 0.012, to: fx }); [66, 69, 74, 78].forEach((n, i) => { felt2(n, k + i * 0.045, 0.085 - i * 0.012, (i - 1.5) * 0.35); });
    tone(N(90), k + 0.2, 1.6, 0.010, { a: 0.2, to: fx });
  },
  // fuori dalla sequenza il suono sfuma, rientrando riprende
  duck(v) { if (C && on) { out.gain.cancelScheduledValues(now()); out.gain.setTargetAtTime(v ? 0 : 2.1, now(), 0.6); } },
  tick() { if (!on || now() - lastTick < 0.04) return; lastTick = now(); tone(1850, now(), 0.045, 0.016, { a: 0.003, to: fx, type: 'triangle' }); },
  pick(i = 0) { if (!on) return; const n = [74, 76, 78, 81, 83][i % 5]; felt2(n, now(), 0.055, 0); },   // cambio finitura
  whoosh() { if (on) burst(now(), 0.9, 0.05, 'bandpass', 260, 1700, 0.9); },
  light() { if (!on) return; const t = now(); tone(2350, t, 0.05, 0.02, { to: fx, a: 0.002, type: 'square' }); felt2(81, t + 0.04, 0.045); felt2(85, t + 0.14, 0.03); },
  clunk() { if (!on) return; const t = now(); tone(86, t, 0.34, 0.30, { a: 0.004, to: fx, slide: 0.55 }); burst(t, 0.12, 0.10, 'bandpass', 900, 380, 2); tone(612, t, 0.20, 0.022, { to: fx, a: 0.002, type: 'triangle' }); tone(1371, t, 0.14, 0.010, { to: fx, a: 0.002 }); },
  door() { if (!on) return; const t = now(); tone(420, t, 0.07, 0.05, { to: fx, a: 0.002, type: 'triangle' }); burst(t + 0.05, 0.9, 0.030, 'bandpass', 300, 900, 1.5); },
  // movimento meccanico continuo: v = velocità 0..1
  mech(v) {
    if (!C) return;
    if (!mech) { const g = C.createGain(); g.gain.value = 0; const f = C.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 260; const a = C.createOscillator(), b = C.createOscillator(); a.type = 'sawtooth'; b.type = 'triangle'; a.frequency.value = 47; b.frequency.value = 94.6; const s = C.createBufferSource(); s.buffer = noise(4, 'brown'); s.loop = true; const sg = C.createGain(); sg.gain.value = 0.7; a.connect(f); b.connect(f); s.connect(sg).connect(f); f.connect(g).connect(fx); a.start(); b.start(); s.start(); mech = { g, f, a, b }; }
    const t = now(), k = on ? Math.min(1, v) : 0; mech.g.gain.setTargetAtTime(k * 0.075, t, 0.12); mech.f.frequency.setTargetAtTime(200 + 420 * k, t, 0.15); mech.a.frequency.setTargetAtTime(44 + 12 * k, t, 0.2);
  },
  // progressione musicale a casa aperta
  finale() { if (!on) return; const t = now(); pad([50, 57, 62, 66, 69, 74], t, 7, 0.040); [62, 66, 69, 74, 78, 81].forEach((n, i) => felt(n, t + 0.25 + i * 0.30, 0.085 - i * 0.006, (i - 2.5) * 0.22)); tone(N(38), t, 6, 0.09, { a: 0.8 }); },
};
function felt2(m, t, g, pan = 0) { const f = N(m); tone(f, t, 1.8, g, { a: 0.01, pan, to: fx }); tone(f * 2.002, t, 1.0, g * 0.28, { a: 0.008, pan, to: fx }); }
export function bindSoundButtons() {
  const bs = [...document.querySelectorAll('[data-sound]')];
  bs.forEach(b => { if (!b.querySelector('.eq')) b.insertAdjacentHTML('afterbegin', '<span class="eq" aria-hidden="true"><i></i><i></i><i></i><i></i></span>'); b.addEventListener('click', () => Sound.toggle()); });
  Sound.subscribe(v => { bs.forEach(b => { b.setAttribute('aria-pressed', v); b.setAttribute('aria-label', v ? 'Disattiva l’audio' : 'Attiva l’audio'); const l = b.querySelector('.snd-l'); if (l) l.textContent = v ? 'Audio attivo' : 'Attiva l’audio'; }); document.documentElement.classList.toggle('sound-on', v); });
  document.addEventListener('pointerdown', e => { if (on && e.target.closest('.chip, .btn, .nav-menu a')) Sound.tick(); }, { passive: true });
  document.addEventListener('visibilitychange', () => { if (C && on) document.hidden ? C.suspend() : C.resume(); });
}
