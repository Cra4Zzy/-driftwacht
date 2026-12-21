import { openOrion } from './orion.js?v=1';

const worlds = {
  mars: ['Mars', 'Rote Werft', 24, 'Die ersten Siedler bauten ihre Werften im roten Staub. Heute schmiedet Mars dort eine Flotte, die sich niemandem beugt.'],
  erde: ['Erde', 'Orbitalkommando', 21, 'Von der Erde aus wacht die Flotte über die alten Sprungrouten. Ihr Auftrag ist der Schutz der Heimat.'],
  venus: ['Venus', 'Wolkenkonsortium', 20, 'Zwischen den Wolken der Venus schweben die Labore des Konsortiums. Ihre Piloten erkunden, was jenseits der bekannten Routen liegt.']
};
const byId = id => document.getElementById(id);
const choice = byId('wahl'), buttons = document.querySelectorAll('[data-planet]');
const play = byId('play'), time = byId('dauer'), progress = document.querySelector('progress');
let selected = 'erde', sound = null;
const seconds = n => '0:' + String(Math.ceil(n)).padStart(2, '0');

function stop() {
  sound?.pause();
  sound = null;
  play.innerHTML = '<span aria-hidden="true">▶</span> Funksignal abspielen';
  progress.value = 0;
  time.textContent = seconds(worlds[selected][2]);
}
function select(key) {
  selected = key;
  stop();
  const [name, group, , description] = worlds[key];
  for (const b of buttons) b.setAttribute('aria-pressed', String(b.dataset.planet === key));
  byId('titel').textContent = group + ' // ' + name;
  byId('text').textContent = description;
  byId('beitritt').textContent = name + ' wählen';
}
for (const b of buttons) b.onclick = () => select(b.dataset.planet);
play.onclick = async () => {
  if (sound) return stop();
  const track = sound = new Audio('assets/classic/' + selected + '.mp3');
  play.innerHTML = '<span aria-hidden="true">■</span> Funksignal stoppen';
  track.ontimeupdate = () => {
    if (sound !== track || !Number.isFinite(track.duration) || !track.duration) return;
    progress.value = track.currentTime / track.duration;
    time.textContent = seconds(track.duration - track.currentTime);
  };
  track.onended = () => { if (track === sound) stop(); };
  try { await track.play(); }
  catch {
    if (sound !== track) return;
    stop();
    play.textContent = 'Erneut abspielen';
  }
};
byId('beitritt').onclick = () => {
  stop();
  choice.hidden = true;
  openOrion(selected);
};
window.addEventListener('keydown', e => {
  if (e.key !== 'Escape') return;
  stop();
  byId('orion').hidden = true;
  choice.hidden = false;
  document.querySelector('[aria-pressed="true"]').focus();
});
window.addEventListener('pagehide', stop);
