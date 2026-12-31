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
    preload = setTimeout(() => load(next), 13000);
    timer = setTimeout(() => show(next), 15000);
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

(() => {
  if (!document.querySelector('.hub-home')) return;
  document.documentElement.classList.add('screen-layout');
  const header = document.querySelector('.company-header');
  const measureHeader = () => document.documentElement.style.setProperty('--site-header-height', `${Math.ceil(header.getBoundingClientRect().height)}px`);
  if (header) { measureHeader(); new ResizeObserver(measureHeader).observe(header); }
  const deck = document.querySelector('#homepage-programmes');
  if (!deck) return;
  const cards = Array.from(deck.querySelectorAll('.programme-card'));
  const controls = document.querySelector('.deck-controls');
  const previous = controls.querySelector('[data-deck-previous]');
  const next = controls.querySelector('[data-deck-next]');
  const status = controls.querySelector('[data-deck-status]');
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  const update = () => {
    const bounds = deck.getBoundingClientRect();
    const visible = cards.map((card,index) => ({index,rect:card.getBoundingClientRect()})).filter(({rect}) => rect.left >= bounds.left - 8 && rect.right <= bounds.right + 8);
    if (visible.length) status.textContent = `${visible[0].index + 1}${visible.length > 1 ? `–${visible.at(-1).index + 1}` : ''} of ${cards.length}`;
    previous.disabled = deck.scrollLeft < 5;
    next.disabled = deck.scrollLeft + deck.clientWidth >= deck.scrollWidth - 5;
  };
  const move = direction => deck.scrollBy({left:direction * (cards[0].getBoundingClientRect().width + parseFloat(getComputedStyle(cards[0].parentElement).gap)),behavior:reduced.matches?'instant':'smooth'});
  previous.addEventListener('click',()=>move(-1)); next.addEventListener('click',()=>move(1));
  deck.addEventListener('scroll',update,{passive:true});
  deck.addEventListener('keydown',event=>{
    if (event.target !== deck || !['ArrowLeft','ArrowRight','Home','End'].includes(event.key)) return;
    event.preventDefault();
    if(event.key === 'Home' || event.key === 'End') deck.scrollTo({left:event.key === 'Home'?0:deck.scrollWidth,behavior:'instant'});
    else move(event.key === 'ArrowRight'?1:-1);
  });
  new ResizeObserver(update).observe(deck);
  const revealHash = () => {
    const card = cards.find(item => '#' + item.id === location.hash);
    if (card) { deck.scrollLeft = card.offsetLeft - cards[0].offsetLeft; card.closest('section').scrollIntoView({block:'start'}); }
  };
  window.addEventListener('hashchange',revealHash);
  const play = controls.querySelector('[data-deck-pause]');
  let deckPaused = reduced.matches || Boolean(navigator.connection && navigator.connection.saveData);
  let deckTimer;
  const scheduleDeck = () => {
    clearTimeout(deckTimer);
    play.textContent = deckPaused ? 'Play' : 'Pause';
    play.setAttribute('aria-label', deckPaused ? 'Play programme carousel' : 'Pause programme carousel');
    if (deckPaused || document.hidden || deck.closest('.programme-deck').matches(':hover') || deck.closest('.programme-deck').contains(document.activeElement)) return;
    deckTimer = setTimeout(() => {
      if (deck.scrollLeft + deck.clientWidth >= deck.scrollWidth - 5) deck.scrollTo({left:0,behavior:reduced.matches?'instant':'smooth'});
      else move(1);
      scheduleDeck();
    },15000);
  };
  play.addEventListener('click',()=>{deckPaused=!deckPaused;scheduleDeck();});
  ['mouseenter','mouseleave','focusin'].forEach(type=>deck.closest('.programme-deck').addEventListener(type,scheduleDeck));
  deck.closest('.programme-deck').addEventListener('focusout',()=>setTimeout(scheduleDeck,0));
  deck.addEventListener('pointerdown',scheduleDeck,{passive:true});
  previous.addEventListener('click',scheduleDeck);next.addEventListener('click',scheduleDeck);
  document.addEventListener('visibilitychange',scheduleDeck);
  reduced.addEventListener('change',event=>{deckPaused=event.matches;scheduleDeck();});
  controls.hidden = false; update(); revealHash(); scheduleDeck();
  document.querySelectorAll('[data-news-step]').forEach(button=>button.addEventListener('click',()=>{
    const news=document.querySelector('.hub-news');
    news.scrollBy({left:Number(button.dataset.newsStep)*news.clientWidth,behavior:reduced.matches?'instant':'smooth'});
  }));

  document.querySelectorAll('.hub-faq details').forEach(item => item.addEventListener('toggle',()=>{
    if(item.open) document.querySelectorAll('.hub-faq details').forEach(other => {if(other!==item) other.open=false;});
  }));
})();
