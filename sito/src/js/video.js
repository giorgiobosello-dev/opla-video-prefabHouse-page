import '../css/base.css';
import '../css/video.css';
import { $, $$, initCommon, icon, waLink, track } from './common.js';
import { VIDEOS, VIDEO_CATS } from './data.js';
import { openPlayer, thumb } from './player.js';

initCommon();
$$('[data-wa]').forEach(a => a.href = waLink('Ciao, ho visto i video di Oplà e vorrei informazioni.'));
const tr = VIDEOS.find(v => v.hero);
$('#vt-main').innerHTML = `<button class="vt-feature" aria-label="Guarda lo spot di Oplà"><img src="${thumb(tr)}" alt=""><span class="vt-play">${icon('play')}</span><span class="vt-cap"><span class="mono">Spot · ${tr.dur}</span><b>${tr.t}</b><small>${tr.d}</small></span></button>`;
$('.vt-feature').onclick = () => openPlayer(VIDEOS, VIDEOS.indexOf(tr));
const cats = VIDEO_CATS.filter(([k]) => VIDEOS.some(v => v.cats.includes(k)));   // no empty categories
let cur = 'all';
$('#vt-filters').innerHTML = `<button class="chip" role="tab" aria-selected="true" data-c="all">Tutti <small>${VIDEOS.length}</small></button>` + cats.map(([k, t]) => `<button class="chip" role="tab" aria-selected="false" data-c="${k}">${t} <small>${VIDEOS.filter(v => v.cats.includes(k)).length}</small></button>`).join('');
function list() { return cur === 'all' ? VIDEOS : VIDEOS.filter(v => v.cats.includes(cur)); }
function draw() {
  const L = list(); const g = $('#vt-grid'); g.classList.remove('in'); void g.offsetWidth;
  g.innerHTML = L.map((v, i) => `<button class="vt-card" data-i="${i}"><span class="vt-img"><img src="${thumb(v)}" alt="" loading="lazy"><span class="vt-d mono">${v.dur}</span><span class="vt-p">${icon('play')}</span></span><span class="vt-meta mono">${v.cats.map(c => (VIDEO_CATS.find(x => x[0] === c) || [, c])[1]).join(' · ')}</span><b>${v.t}</b><small>${v.d}</small></button>`).join('');
  g.classList.add('in');
  $$('.vt-card', g).forEach(b => b.onclick = () => openPlayer(L, +b.dataset.i));
}
$$('#vt-filters [data-c]').forEach(b => b.onclick = () => { cur = b.dataset.c; $$('#vt-filters [data-c]').forEach(x => x.setAttribute('aria-selected', x === b)); draw(); track('video_filter', { cat: cur }); });
draw();
const q = new URLSearchParams(location.search).get('v'); if (q) { const i = VIDEOS.findIndex(v => v.id === q); if (i >= 0) openPlayer(VIDEOS, i); }
