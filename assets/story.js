// Marks the chapter being read; the links work without it.
const links = [...document.querySelectorAll('.chapters a')];
const seen = new IntersectionObserver(entries => entries.forEach(e => {
  if (e.isIntersecting) links.forEach(a => a.classList.toggle('on', a.hash === '#' + e.target.id));
}), { rootMargin: '-40% 0px -55% 0px' });
document.querySelectorAll('.ch').forEach(c => seen.observe(c));
