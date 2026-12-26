// Manual exhibition. Keep the current photograph in place until its successor is ready.
(() => {
  const stage = document.querySelector('.exhibition');
  const slides = [...stage.querySelectorAll('.plate')];
  const tools = stage.querySelector('.plate-tools');
  const progress = stage.querySelector('.plate-progress');
  const reduced = () => document.documentElement.classList.contains('reduced-motion');
  let active = 0, wanted = 0, version = 0;
  function select(i) {
    slides[active].hidden = true;
    active = i;
    stage.dataset.activeIndex = i;
    slides[i].hidden = false;
    progress.style.width = (100 * (i + 1) / slides.length) + '%';
  }
  const saved = Number(history.state?.plate);
  if (slides[saved]) {
    slides[saved].querySelector('img').loading = 'eager';
    select(wanted = saved);
  } else select(0);
  tools.hidden = false;
  async function step(direction, attempts = 0) {
    const token = ++version;
    wanted = (wanted + direction + slides.length) % slides.length;
    if (wanted === active) return;
    const photo = slides[wanted].querySelector('img');
    photo.loading = 'eager';
    try { await photo.decode() } catch {
      if (token === version && attempts < slides.length - 1) step(direction, attempts+1);
      return;
    }
    if (token !== version) return;
    const old = slides[active].querySelector('img');
    const moveFocus = slides[active].contains(document.activeElement);
    if (!reduced() && old.animate) {
      const ghost = old.cloneNode();
      ghost.alt = '';
      ghost.className = 'previous-plate';
      stage.append(ghost);
      const fade = ghost.animate([{opacity:1},{opacity:0}],{duration:650,easing:'ease-in-out'});
      fade.onfinish = fade.oncancel = () => ghost.remove();
    }
    select(wanted);
    if (moveFocus) slides[active].querySelector('a').focus({preventScroll:true});
    try { history.replaceState({...history.state,plate:active},'') } catch {}
  }
  tools.firstElementChild.onclick = () => step(-1);
  tools.lastElementChild.onclick = () => step(1);
  stage.addEventListener('keydown',e=>{
    if (e.altKey || e.metaKey || e.ctrlKey) return;
    if (e.key === 'ArrowRight') step(1);
    if (e.key === 'ArrowLeft') step(-1);
  });
  let down;
  stage.addEventListener('touchstart',e=>{down = e.touches.length === 1 ? e.touches[0] : null},{passive:true});
  stage.addEventListener('touchend',e=>{
    if (!down) return;
    const dx = e.changedTouches[0].clientX-down.clientX;
    const dy = e.changedTouches[0].clientY-down.clientY;
    if (Math.abs(dx)>50 && Math.abs(dx)>Math.abs(dy)*1.6) step(dx<0 ? 1 : -1);
    down=null;
  },{passive:true});
})();
