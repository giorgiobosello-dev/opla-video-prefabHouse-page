// La casa che si apre: sequenza fotorealistica comandata dallo scorrimento (e in automatico).
import { $, $$, ROOT, reduced, track } from './common.js';
import { Sound } from './audio.js';
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), ss = (v, a, b) => { const t = clamp((v - a) / (b - a)); return t * t * (3 - 2 * t); };
const PH = [ // [inizio, titolo, testo]
  [0, 'Compatta.', 'Chiusa misura 5,90 × 2,25 metri: così viaggia e si posa sulla platea già pronta.'],
  [.075, 'Si alza il tetto.', 'Le due falde ruotano sulle cerniere e salgono in posizione.'],
  [.235, 'Scende il pavimento.', 'Le piattaforme laterali si abbassano e diventano le due ali.'],
  [.375, 'Si dispiegano le pareti.', 'Le pareti salgono in verticale, le facciate vetrate si chiudono sui lati.'],
  [.535, 'Oplà è aperta.', '37 m² calpestabili. Due camere, bagno, cucina living.'],
  [.665, 'Si accende.', 'Cala la sera e la casa prende vita dall’interno.'],
  [.80, 'Entra.', ''],
];
export async function initOpening(sec) {
  const cv = $('canvas', sec), cx = cv.getContext('2d', { alpha: false }), track_ = $('.op-track', sec), cap = $('.op-copy', sec), bar = $('.op-bar i', sec), btn = $('.op-play', sec), dots = $('.op-dots', sec);
  let meta; try { meta = await fetch(ROOT + 'scene/apertura/meta.json').then(r => { if (!r.ok) throw 0; return r.json(); }); } catch (e) { sec.classList.add('nojs'); return; }
  const small = Math.min(innerWidth, innerHeight * 1.8) * Math.min(devicePixelRatio || 1, 2) < 1250 || (navigator.connection && navigator.connection.saveData), dir = ROOT + 'scene/apertura/' + (small ? 'm/' : 'd/');
  const N = meta.frames, E = meta.enter || 0, F = new Array(N), G = new Array(E), S = {};
  const load = src => new Promise(r => { const i = new Image(); i.decoding = 'async'; i.onload = () => (i.decode ? i.decode().catch(() => {}) : Promise.resolve()).then(() => r(i)); i.onerror = () => r(null); i.src = src; });
  let W = 0, H = 0, dirty = true, p = 0, pt = 0, phase = -1, vis = false, lastIdx = -1, dpr = 1, started = false;
  const pad = n => String(n).padStart(3, '0');
  async function preload() {
    if (started) return; started = true;
    S.plate = await load(dir + 'plate.webp'); dirty = true;
    const order = []; for (const s of [12, 6, 3, 1]) for (let i = 0; i < N; i += s) if (!order.includes(i)) order.push(i); if (!order.includes(N - 1)) order.splice(6, 0, N - 1);
    const stills = Promise.all(['tramonto', 'notte'].map(async k => { if (meta[k]) { S[k] = await load(dir + k + '.webp'); dirty = true; } }));
    let done = 0; const queue = [...order.map(i => ['F', i])]; const rest = Array.from({ length: E }, (_, i) => ['G', i]);
    const eo = []; for (const s of [4, 2, 1]) for (let i = 0; i < E; i += s) if (!eo.includes(i)) eo.push(i); queue.push(...eo.map(i => ['G', i]));
    const work = async () => { while (queue.length) { const [k, i] = queue.shift(); const im = await load(dir + (k === 'F' ? 'c' : 'e') + pad(i) + '.webp'); (k === 'F' ? F : G)[i] = im; done++; dirty = true; sec.style.setProperty('--load', done / (N + E)); if (done > 12) sec.classList.add('ready'); } };
    await Promise.all(Array.from({ length: small ? 4 : 6 }, work)); await stills; sec.classList.add('ready', 'full');
  }
  const near = (A, i) => { if (A[i]) return A[i]; for (let d = 1; d < A.length; d++) { if (A[i - d]) return A[i - d]; if (A[i + d]) return A[i + d]; } return null; };
  function size() { dpr = Math.min(devicePixelRatio || 1, small ? 1.5 : 2); W = cv.clientWidth; H = cv.clientHeight; cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); dirty = true; }
  function rect(z = 1) { // su schermi verticali la casa intera resta visibile
    const a = W / H, fa = 16 / 9; let w, h, x, y; const cxn = meta.cx, cyn = meta.cy;
    if (a < 1) { w = W / .74 * z; h = w / fa; x = W / 2 - w * cxn; y = H * .36 - h * cyn; }
    else { if (a > fa) { w = W; h = w / fa; } else { h = H; w = h * fa; } w *= z; h *= z; x = clamp(W / 2 - w * .5, W - w, 0); y = clamp(H / 2 - h * .52, H - h, 0); }
    return [x * dpr, y * dpr, w * dpr, h * dpr];
  }
  function draw() {
    const q = clamp((p - .06) / .47), fi = q * (N - 1), i0 = Math.floor(fi), k = fi - i0, z = 1 + .05 * ss(p, 0, .8), [x, y, w, h] = rect(z);
    cx.globalAlpha = 1; cx.fillStyle = '#101114'; cx.fillRect(0, 0, cv.width, cv.height); cx.imageSmoothingQuality = 'high';
    const full = im => im && cx.drawImage(im, x, y, w, h), crop = im => im && cx.drawImage(im, x + meta.crop[0] * w, y + meta.crop[1] * h, meta.crop[2] * w, meta.crop[3] * h);
    const eK = E ? clamp((p - .80) / .17) : 0;
    if (eK > 0 && near(G, 0)) { const gi = eK * (E - 1), g0 = Math.floor(gi), gk = gi - g0; full(near(G, g0)); if (gk > .02 && G[g0 + 1]) { cx.globalAlpha = gk; full(G[g0 + 1]); cx.globalAlpha = 1; } const m = 1 - ss(p, .80, .815); if (m > 0 && S.notte) { cx.globalAlpha = m; full(S.notte); cx.globalAlpha = 1; } }
    else {
      const b1 = S.tramonto ? ss(p, .545, .625) : 0, b2 = S.notte ? ss(p, .665, .765) : 0;
      if (b2 < 1) { if (b1 < 1) { full(S.plate); crop(near(F, i0)); if (k > .02 && F[i0 + 1]) { cx.globalAlpha = k; crop(F[i0 + 1]); cx.globalAlpha = 1; } } if (b1 > 0) { cx.globalAlpha = b1; full(S.tramonto); cx.globalAlpha = 1; } }
      if (b2 > 0) { cx.globalAlpha = b2; full(S.notte); cx.globalAlpha = 1; }
    }
    if (W / H < 1) { // sfuma la banda fotografica nel fondo
      const g = cx.createLinearGradient(0, y, 0, y + h); g.addColorStop(0, '#101114'); g.addColorStop(.14, 'rgba(16,17,20,0)'); g.addColorStop(.80, 'rgba(16,17,20,0)'); g.addColorStop(1, '#101114'); cx.fillStyle = g; cx.fillRect(0, y - 2, cv.width, h + 4);
    }
  }
  function setPhase(i) {
    if (i === phase) return; const up = i > phase, first = phase < 0; phase = i;
    cap.classList.remove('in'); clearTimeout(cap._t); cap._t = setTimeout(() => { $('.op-n', cap).textContent = '0' + (i + 1); $('h3', cap).textContent = PH[i][1]; $('p.op-d', cap).textContent = PH[i][2]; cap.classList.add('in'); }, first ? 0 : 170);
    $$('button', dots).forEach((b, k) => b.setAttribute('aria-current', k === i ? 'step' : 'false')); sec.dataset.phase = i;
    if (!first && vis) { if (i >= 2 && i <= 4 && up) Sound.clunk(); if (i === 4 && up) Sound.finale(); if (i === 5 && up) { Sound.scene('campagna', 'notte'); Sound.light(); } if (i === 5 && !up) Sound.scene('campagna', 'tramonto'); if (i === 6 && up) { Sound.door(); Sound.scene('interno'); } }
  }
  PH.forEach((f, i) => dots.insertAdjacentHTML('beforeend', `<button aria-label="${f[1]}"><span>${f[1].replace('.', '')}</span></button>`));
  const topOf = () => sec.getBoundingClientRect().top + scrollY, total = () => sec.offsetHeight - innerHeight;
  $$('button', dots).forEach((b, i) => b.addEventListener('click', () => { stop(); go([0, .20, .36, .50, .62, .775, 1][i], 1500); }));
  function read() { pt = clamp(-sec.getBoundingClientRect().top / Math.max(1, total())); }
  let tw = null; function go(to, ms, done) { const a = pt, t0 = performance.now(), base = topOf(), T = total(); if (reduced) { scrollTo(0, base + to * T); return done && done(); } tw = { stop: false }; const me = tw; const f = n => { if (me.stop) return; const k = clamp((n - t0) / ms), e = ms > 5000 ? k : k * k * (3 - 2 * k); scrollTo({ top: base + (a + (to - a) * e) * T, behavior: 'instant' }); if (k < 1) requestAnimationFrame(f); else { tw = null; done && done(); } }; requestAnimationFrame(f); }
  function stop() { if (tw) tw.stop = true; tw = null; btn.classList.remove('on'); $('.op-pl', btn).textContent = 'Guarda l’apertura'; }
  btn.addEventListener('click', () => { if (tw) return stop(); read(); btn.classList.add('on'); $('.op-pl', btn).textContent = 'Ferma'; track('opening_play'); const from = pt > .97 ? 0 : pt; if (pt > .97) scrollTo({ top: topOf(), behavior: 'instant' }); pt = from; go(1, 19000 * (1 - from), stop); });
  ['wheel', 'touchstart', 'keydown'].forEach(e => addEventListener(e, ev => { if (tw && !(ev.target.closest && ev.target.closest('.op-play, .op-dots'))) stop(); }, { passive: true }));
  let run = false; function loop() {
    if (!vis) { run = false; Sound.mech(0); return; } run = true; read();
    const d = pt - p; p = Math.abs(d) < .0004 || reduced ? pt : p + d * .16; const v = Math.abs(d);
    if (v > .0004 || dirty) { dirty = false; draw(); bar.style.transform = `scaleX(${p})`; let i = PH.length - 1; while (i > 0 && p < PH[i][0] - .004) i--; setPhase(i); sec.classList.toggle('late', p > .5); }
    Sound.mech(p > .06 && p < .53 ? clamp(v * 22) : 0); requestAnimationFrame(loop);
  }
  new IntersectionObserver(([e]) => { vis = e.isIntersecting; if (vis) { preload(); if (!run) loop(); } }, { rootMargin: '0px' }).observe(sec);
  new IntersectionObserver(([e], o) => { if (e.isIntersecting) { preload(); o.disconnect(); } }, { rootMargin: '1400px 0px' }).observe(sec);
  addEventListener('resize', size); size(); setPhase(0); window.__opening = { draw: v => { p = pt = v; draw(); let i = PH.length - 1; while (i > 0 && p < PH[i][0] - .004) i--; setPhase(i); }, preload, F, G, S };
}
