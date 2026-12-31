(() => {
  const filters = document.querySelector('.programme-filters');
  if (!filters) return;
  const cards = Array.from(document.querySelectorAll('.programme-card'));
  const status = document.querySelector('.programme-filter-status');
  filters.hidden = false;
  filters.querySelectorAll('button').forEach(button => {
    button.addEventListener('click', () => {
      filters.querySelectorAll('button').forEach(item => item.setAttribute('aria-pressed', String(item === button)));
      cards.forEach(card => { card.hidden = button.dataset.filter !== 'all' && card.dataset.category !== button.dataset.filter; });
      status.textContent = `${cards.filter(card => !card.hidden).length} programmes shown`;
    });
  });
})();
