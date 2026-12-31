(() => {
  const header = document.querySelector('.company-header');
  const button = header?.querySelector('.menu-toggle');
  if (!button) return;
  const mobile = matchMedia('(max-width: 700px)');
  header.classList.add('navigation-ready');
  button.hidden = false;
  const close = () => button.setAttribute('aria-expanded', 'false');
  button.addEventListener('click', () => button.setAttribute('aria-expanded', String(button.getAttribute('aria-expanded') !== 'true')));
  document.addEventListener('keydown', event => { if (event.key === 'Escape' && button.getAttribute('aria-expanded') === 'true') { close(); button.focus(); } });
  document.addEventListener('click', event => { if (!header.contains(event.target)) close(); });
  header.querySelectorAll('nav a').forEach(link => link.addEventListener('click', close));
  mobile.addEventListener('change', close);
})();
