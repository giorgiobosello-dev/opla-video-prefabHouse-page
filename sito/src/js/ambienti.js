// Ambientazioni intercambiabili: stessa casa, stessa inquadratura, il mondo cambia intorno.
import { $, $$, ROOT } from './common.js';
import { Sound } from './audio.js';
export const SETTINGS = { campagna: ['Campagna', 'Tra vigneti e ulivi'], mare: ['Mare', 'Terrazza sulla costa'], montagna: ['Montagna', 'Radura tra gli abeti'], giardino: ['Giardino', 'Nel parco di una villa'] };
export const MOODS = { mattina: 'Mattina', giorno: 'Giorno', tramonto: 'Tramonto', notte: 'Notte' };
export async function initAmbienti(box, { onchange } = {}) {
  let av; try { av = await fetch(ROOT + 'scene/ambienti/meta.json').then(r => { if (!r.ok) throw 0; return r.json(); }); } catch (e) { box.hidden = true; return null; }
  const view = $('.am-view', box), sEl = $('.am-set', box), mEl = $('.am-mood', box), cap = $('.am-cap', box); let s = av.start?.[0] || 'campagna', m = av.start?.[1] || 'tramonto', tok = 0;
  const url = (a, b, w) => `${ROOT}scene/ambienti/${a}-${b}-${w}.webp`;
  const chips = () => { sEl.innerHTML = Object.keys(SETTINGS).filter(k => av.list[k]).map(k => `<button class="chip" data-s="${k}" aria-pressed="${k === s}">${SETTINGS[k][0]}</button>`).join(''); mEl.innerHTML = Object.keys(MOODS).filter(k => av.list[s].includes(k)).map(k => `<button class="chip" data-m="${k}" aria-pressed="${k === m}">${MOODS[k]}</button>`).join(''); };
  async function show(ns, nm, first) {
    if (!av.list[ns].includes(nm)) nm = av.list[ns].includes('tramonto') ? 'tramonto' : av.list[ns][0]; s = ns; m = nm; const t = ++tok; chips();
    const im = new Image(); im.alt = `Oplà Luxury, ${SETTINGS[s][0].toLowerCase()}, ${MOODS[m].toLowerCase()} – render illustrativo`; im.sizes = '100vw'; im.srcset = [960, 1600].map(w => `${url(s, m, w)} ${w}w`).join(', '); im.src = url(s, m, 1600);
    try { await im.decode(); } catch (e) { } if (t !== tok) return;
    im.className = 'am-img'; view.appendChild(im); void im.offsetWidth; im.classList.add('on'); setTimeout(() => $$('.am-img', view).slice(0, -1).forEach(x => x.remove()), 1300);
    if (cap) cap.textContent = SETTINGS[s][1]; box.dataset.mood = m; box.dataset.set = s; if (!first) { Sound.scene(s, m); m === 'notte' ? Sound.light() : Sound.whoosh(); } onchange && onchange(s, m);
  }
  box.addEventListener('click', e => { const a = e.target.closest('[data-s]'), b = e.target.closest('[data-m]'); if (a && box.contains(a)) show(a.dataset.s, m); else if (b && box.contains(b)) show(s, b.dataset.m); });
  await show(s, m, true); return { show, get state() { return [s, m]; }, next() { const k = Object.keys(SETTINGS).filter(x => av.list[x]); show(k[(k.indexOf(s) + 1) % k.length], m); } };
}
