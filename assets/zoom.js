// Screenshot gallery in a <dialog>; without script the links still open the image.
const zoom = document.querySelector('dialog.zoom');
const shots = [...document.querySelectorAll('.shots figure')];
const img = zoom.querySelector('img');
let at = 0;

function show(i) {
  at = (i + shots.length) % shots.length;
  img.src = shots[at].querySelector('a').href;
  img.alt = shots[at].querySelector('img').alt;
  zoom.querySelector('p').textContent = `${shots[at].querySelector('figcaption').textContent} (${at + 1} of ${shots.length})`;
}

shots.forEach((figure, i) => figure.querySelector('a').addEventListener('click', e => {
  if (e.metaKey || e.ctrlKey || e.shiftKey) return;
  e.preventDefault();
  show(i);
  zoom.showModal();
}));
zoom.querySelector('.zoom-prev').addEventListener('click', () => show(at - 1));
zoom.querySelector('.zoom-next').addEventListener('click', () => show(at + 1));
// close button, the picture itself, or the dark area around it; Escape is native
zoom.addEventListener('click', e => { if (e.target === zoom || e.target === img || e.target.closest('.zoom-close')) zoom.close(); });
zoom.addEventListener('keydown', e => {
  const step = { ArrowLeft: -1, ArrowRight: 1 }[e.key];
  if (!step) return;
  e.preventDefault();
  e.stopPropagation(); // the site also uses arrow keys to move between pages
  show(at + step);
});
