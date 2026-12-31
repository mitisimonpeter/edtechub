(() => {
  const updateYear = () => {
    const year = new Date().getFullYear();
    document.querySelectorAll('[data-current-year]').forEach(element => { element.textContent = year; });
  };
  updateYear();
  document.addEventListener('visibilitychange', updateYear);
  setInterval(updateYear, 60000);
})();
