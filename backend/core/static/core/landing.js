(() => {
  const carousel = document.querySelector('.hub-carousel');
  if (!carousel) return;
  const slides = Array.from(carousel.querySelectorAll('.hub-slide'));
  const dots = Array.from(carousel.querySelectorAll('[data-slide]'));
  const pause = carousel.querySelector('[data-pause]');
  const status = carousel.querySelector('.carousel-status');
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  let current = 0;
  let paused = reducedMotion.matches;
  let timer;
  let touchStart;
  carousel.querySelector('.carousel-controls').hidden = false;

  function show(index, announce = false) {
    current = (index + slides.length) % slides.length;
    slides.forEach((slide, i) => { slide.hidden = i !== current; });
    dots.forEach((dot, i) => dot.setAttribute('aria-pressed', String(i === current)));
    if (announce) status.textContent = `Image ${current + 1} of ${slides.length}: ${slides[current].querySelector('[data-slide-title]').textContent}`;
  }
  function schedule() {
    window.clearInterval(timer);
    pause.textContent = paused ? 'Play' : 'Pause';
    pause.setAttribute('aria-label', paused ? 'Play slideshow' : 'Pause slideshow');
    if (!paused && !document.hidden && !carousel.matches(':hover') && !carousel.contains(document.activeElement)) {
      timer = window.setInterval(() => show(current + 1), 6500);
    }
  }
  function navigate(index) { show(index, true); schedule(); }
  carousel.querySelector('[data-previous]').addEventListener('click', () => navigate(current - 1));
  carousel.querySelector('[data-next]').addEventListener('click', () => navigate(current + 1));
  dots.forEach((dot, i) => dot.addEventListener('click', () => navigate(i)));
  pause.addEventListener('click', () => { paused = !paused; schedule(); });
  carousel.addEventListener('mouseenter', schedule);
  carousel.addEventListener('mouseleave', schedule);
  carousel.addEventListener('focusin', schedule);
  carousel.addEventListener('focusout', () => window.setTimeout(schedule, 0));
  document.addEventListener('visibilitychange', schedule);
  reducedMotion.addEventListener('change', event => { paused = event.matches; schedule(); });
  carousel.addEventListener('keydown', event => {
    if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
      event.preventDefault();
      navigate(current + (event.key === 'ArrowRight' ? 1 : -1));
    }
  });
  carousel.addEventListener('touchstart', event => { touchStart = event.changedTouches[0].clientX; }, { passive: true });
  carousel.addEventListener('touchend', event => {
    if (touchStart === undefined) return;
    const distance = touchStart - event.changedTouches[0].clientX;
    if (Math.abs(distance) > 50) navigate(current + (distance > 0 ? 1 : -1));
    touchStart = undefined;
  }, { passive: true });
  schedule();
})();
