// Native details stay usable without script. Keep the desktop spread populated.
const entries = [...document.querySelectorAll('.discipline')];
const spread = matchMedia('(min-width:851px)');
for (const entry of entries) {
  entry.querySelector('summary').addEventListener('click', event => {
    if (entry.open && spread.matches) event.preventDefault();
  });
  entry.addEventListener('toggle', () => {
    if (!entry.open) return;
    for (const other of entries) if (other !== entry) other.open = false;
    if (spread.matches && entry.contains(document.activeElement)) {
      const frame = entry.querySelector('img').getBoundingClientRect();
      if (frame.bottom < 195) entry.closest('.discipline-workspace').scrollIntoView({block:'start',behavior:'instant'});
    }
    if (!spread.matches && entry.contains(document.activeElement)) {
      requestAnimationFrame(() => entry.scrollIntoView({block:'start',behavior:'instant'}));
    }
  });
}
spread.addEventListener('change', () => {
  if (spread.matches && !entries.some(e => e.open)) entries[0].open = true;
});
