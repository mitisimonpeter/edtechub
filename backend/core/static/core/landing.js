(() => {
  const carousel = document.querySelector('.hub-carousel');
  if (!carousel) return;
  const slides = Array.from(carousel.querySelectorAll('.hub-slide'));
  const dots = Array.from(carousel.querySelectorAll('[data-slide]'));
  const pause = carousel.querySelector('[data-pause]');
  const status = carousel.querySelector('.carousel-status');
  const motion = window.matchMedia('(prefers-reduced-motion: reduce)');
  const connection = navigator.connection;
  let current = 0, request = 0, timer, preload;
  let paused = motion.matches || Boolean(connection && connection.saveData);
  carousel.querySelector('.carousel-controls').hidden = false;

  async function load(index) {
    const image = slides[index].querySelector('img');
    if (image.dataset.src && (!image.getAttribute('src') || (image.complete && !image.naturalWidth))) {
      image.loading = 'eager';
      image.srcset = image.dataset.srcset;
      image.src = image.dataset.src;
    }
    try {
      await image.decode();
      delete image.dataset.src;
      delete image.dataset.srcset;
      return true;
    }
    catch (_) { return image.complete && image.naturalWidth > 0; }
  }
  function clearTimers() { clearTimeout(timer); clearTimeout(preload); }
  function schedule() {
    clearTimers();
    pause.textContent = paused ? 'Play' : 'Pause';
    pause.setAttribute('aria-label', paused ? 'Play slideshow' : 'Pause slideshow');
    if (paused || document.hidden || carousel.matches(':hover') || carousel.contains(document.activeElement)) return;
    const next = (current + 1) % slides.length;
    preload = setTimeout(() => load(next), 4500);
    timer = setTimeout(() => show(next), 6500);
  }
  async function show(index, announce = false) {
    clearTimers();
    const target = (index + slides.length) % slides.length;
    const token = ++request;
    const ready = await load(target);
    if (token !== request) return;
    if (ready) {
      current = target;
      slides.forEach((slide,i) => { slide.hidden = i !== current; });
      dots.forEach((dot,i) => dot.setAttribute('aria-pressed', String(i === current)));
      if (announce) status.textContent = `Slide ${current + 1} of ${slides.length}: ${slides[current].querySelector('[data-slide-title]').textContent}`;
    }
    schedule();
  }
  carousel.querySelector('[data-previous]').addEventListener('click', () => show(current - 1, true));
  carousel.querySelector('[data-next]').addEventListener('click', () => show(current + 1, true));
  dots.forEach((dot,i) => dot.addEventListener('click', () => show(i, true)));
  pause.addEventListener('click', () => { paused = !paused; schedule(); });
  ['mouseenter','mouseleave','focusin'].forEach(event => carousel.addEventListener(event, schedule));
  carousel.addEventListener('focusout', () => setTimeout(schedule,0));
  document.addEventListener('visibilitychange', schedule);
  motion.addEventListener('change', event => { paused = event.matches; schedule(); });
  carousel.addEventListener('keydown', event => {
    if (!['ArrowLeft','ArrowRight'].includes(event.key)) return;
    event.preventDefault(); show(current + (event.key === 'ArrowRight' ? 1 : -1), true);
  });
  let start;
  carousel.addEventListener('touchstart', event => { start = event.changedTouches[0].clientX; }, {passive:true});
  carousel.addEventListener('touchend', event => {
    if (start === undefined) return;
    const distance = start - event.changedTouches[0].clientX;
    if (Math.abs(distance) > 50) show(current + (distance > 0 ? 1 : -1), true);
    start = undefined;
  }, {passive:true});
  load(0).then(schedule);
})();
