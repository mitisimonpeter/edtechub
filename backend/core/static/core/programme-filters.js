(() => {
  const filters = document.querySelector('.programme-filters');
  if (!filters) return;
  const cards = Array.from(document.querySelectorAll('.programme-card'));
  const status = document.querySelector('.programme-filter-status');
  const select = filters.querySelector('select');
  function apply(value) {
    filters.querySelectorAll('button').forEach(item => item.setAttribute('aria-pressed', String(item.dataset.filter === value)));
    select.value = value;
    cards.forEach(card => { card.hidden = value !== 'all' && card.dataset.category !== value; });
    status.textContent = `${cards.filter(card => !card.hidden).length} solutions shown`;
  }
  filters.querySelectorAll('button').forEach(button => button.addEventListener('click', () => apply(button.dataset.filter)));
  select.addEventListener('change', () => apply(select.value));
  filters.hidden = false;
})();
