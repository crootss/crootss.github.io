import { croot } from 'https://cdn.jsdelivr.net/gh/crootss/crootss@v0.7.0/croot.min.js';

const deck = croot('[data-croot]');
const hud = document.querySelector('.hud');
const pos = document.querySelector('.hud-pos');

function showPos() {
  pos.textContent = deck.isOverview ? 'semua' : `${deck.index + 1} / ${deck.steps.length}`;
}
deck.root.addEventListener('croot:enter', showPos);
deck.root.addEventListener('croot:overview', showPos);
showPos();

hud.addEventListener('click', (e) => {
  const button = e.target.closest('button');
  if (!button) return;
  deck[button.dataset.act]();
  button.blur();
});

// Slide "Susunan": ganti tata letak saat presentasi berjalan.
document.getElementById('susunan').addEventListener('click', (e) => {
  const button = e.target.closest('[data-layout]');
  if (!button) return;
  deck.layout(button.dataset.layout);
  document.getElementById('nama-susunan').textContent = button.dataset.layout;
  document.querySelectorAll('[data-layout]').forEach((b) => b.classList.toggle('ghost', b !== button));
  button.blur();
});

// Bilah navigasi hilang saat penonton diam (gaya .hud-idle dari tema).
let idleTimer = 0;
function wakeHud() {
  hud.classList.remove('hud-idle');
  clearTimeout(idleTimer);
  idleTimer = setTimeout(() => hud.classList.add('hud-idle'), 2500);
}
document.addEventListener('pointermove', wakeHud, { passive: true });
document.addEventListener('pointerdown', wakeHud, { passive: true });
wakeHud();
