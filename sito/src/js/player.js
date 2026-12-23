import '../css/player.css';
// Elegant overlay player: one video at a time, custom controls, keyboard + touch friendly.
import { ROOT, icon, track, reduced } from './common.js';
import { VIDEO_CATS } from './data.js';

export const VIDEO_BASE = '/video/';                 // the existing public video folder (QR-linked site)
export const thumb = v => `${ROOT}img/v/${v.id}.webp`;
export const src = v => v.url ? ROOT + v.url : `${VIDEO_BASE}${v.file}.mp4`;
const fmt = s => { if (!isFinite(s)) return '0:00'; const m = Math.floor(s / 60), x = Math.floor(s % 60); return `${m}:${String(x).padStart(2, '0')}`; };

let el, vid, list = [], idx = 0, hideT;
function build() {
  el = document.createElement('div'); el.className = 'player'; el.setAttribute('role', 'dialog'); el.setAttribute('aria-modal', 'true'); el.setAttribute('aria-label', 'Lettore video');
  el.innerHTML = `<div class="pl-stage"><video playsinline preload="metadata"></video><button class="pl-big" aria-label="Riproduci">${icon('play')}</button></div>
  <div class="pl-top"><div><p class="mono pl-cat"></p><h3 class="pl-t"></h3><p class="pl-d"></p></div><button class="pl-x" aria-label="Chiudi il video">×</button></div>
  <div class="pl-ctrl">
    <button class="pl-pp" aria-label="Riproduci o metti in pausa">${icon('play')}</button>
    <button class="pl-prev" aria-label="Video precedente"><svg class="ic" viewBox="0 0 24 24"><path d="M6 5v14M19 5l-10 7 10 7z"/></svg></button>
    <button class="pl-next" aria-label="Video successivo"><svg class="ic" viewBox="0 0 24 24"><path d="M18 5v14M5 5l10 7-10 7z"/></svg></button>
    <span class="pl-time mono">0:00 / 0:00</span>
    <input class="pl-seek" type="range" min="0" max="1000" value="0" aria-label="Avanzamento">
    <button class="pl-mute" aria-label="Audio"><svg class="ic" viewBox="0 0 24 24"><path d="M4 9h4l5-4v14l-5-4H4z"/><path class="w" d="M16 9a4 4 0 0 1 0 6M18.5 6.5a8 8 0 0 1 0 11"/></svg></button>
    <input class="pl-vol" type="range" min="0" max="1" step="0.05" value="1" aria-label="Volume">
    <button class="pl-fs" aria-label="Schermo intero"><svg class="ic" viewBox="0 0 24 24"><path d="M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5"/></svg></button>
  </div>`;
  document.body.appendChild(el);
  vid = el.querySelector('video');
  const q = s => el.querySelector(s);
  const pp = () => vid.paused ? vid.play() : vid.pause();
  q('.pl-pp').onclick = pp; q('.pl-big').onclick = pp; vid.onclick = pp;
  q('.pl-x').onclick = close;
  q('.pl-prev').onclick = () => go(idx - 1); q('.pl-next').onclick = () => go(idx + 1);
  q('.pl-mute').onclick = () => { vid.muted = !vid.muted; el.classList.toggle('muted', vid.muted); };
  q('.pl-vol').oninput = e => { vid.volume = +e.target.value; vid.muted = vid.volume === 0; el.classList.toggle('muted', vid.muted); };
  q('.pl-seek').oninput = e => { if (vid.duration) vid.currentTime = vid.duration * e.target.value / 1000; };
  q('.pl-fs').onclick = () => { const s = q('.pl-stage'); if (document.fullscreenElement) document.exitFullscreen(); else if (s.requestFullscreen) s.requestFullscreen(); else if (vid.webkitEnterFullscreen) vid.webkitEnterFullscreen(); };
  vid.addEventListener('play', () => { el.classList.add('playing'); q('.pl-pp').innerHTML = '<svg class="ic" viewBox="0 0 24 24"><path d="M7 5h3v14H7zM14 5h3v14h-3z"/></svg>'; track('video_play', { id: list[idx].id }); });
  vid.addEventListener('pause', () => { el.classList.remove('playing'); q('.pl-pp').innerHTML = icon('play'); });
  vid.addEventListener('timeupdate', () => { q('.pl-time').textContent = `${fmt(vid.currentTime)} / ${fmt(vid.duration)}`; if (vid.duration) q('.pl-seek').value = 1000 * vid.currentTime / vid.duration; });
  vid.addEventListener('loadedmetadata', () => q('.pl-time').textContent = `0:00 / ${fmt(vid.duration)}`);
  vid.addEventListener('ended', () => { if (idx < list.length - 1) go(idx + 1); });
  el.addEventListener('pointermove', () => { el.classList.remove('idle'); clearTimeout(hideT); hideT = setTimeout(() => el.classList.add('idle'), 2600); });
  addEventListener('keydown', e => {
    if (!el.classList.contains('open')) return;
    if (e.key === 'Escape') close(); else if (e.key === ' ') { e.preventDefault(); pp(); }
    else if (e.key === 'ArrowRight') vid.currentTime += 5; else if (e.key === 'ArrowLeft') vid.currentTime -= 5;
  });
}
function go(i) {
  if (i < 0 || i >= list.length) return;
  idx = i; const v = list[i];
  el.querySelector('.pl-t').textContent = v.t; el.querySelector('.pl-d').textContent = v.d;
  el.querySelector('.pl-cat').textContent = (v.cats || []).map(c => (VIDEO_CATS.find(x => x[0] === c) || [, c])[1]).join(' · ') + ` · ${v.dur}`;
  el.classList.toggle('vertical', !!v.v);
  vid.poster = thumb(v); vid.src = src(v); vid.load();
  vid.play().catch(() => { });
  el.querySelector('.pl-prev').disabled = i === 0; el.querySelector('.pl-next').disabled = i === list.length - 1;
}
let lastFocus = null;
export function openPlayer(videos, i) {
  if (!el) build();
  list = videos; lastFocus = document.activeElement;
  // pause every other video on the page: never two at a time
  document.querySelectorAll('video').forEach(x => { if (x !== vid) x.pause(); });
  el.classList.add('open'); document.body.style.overflow = 'hidden';
  go(i); el.querySelector('.pl-x').focus();
}
export function close() {
  if (!el) return; vid.pause(); vid.removeAttribute('src'); vid.load();
  el.classList.remove('open'); document.body.style.overflow = '';
  if (document.fullscreenElement) document.exitFullscreen();
  lastFocus && lastFocus.focus && lastFocus.focus();
}
