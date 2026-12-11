document.addEventListener('DOMContentLoaded', function() {
  const sections = document.querySelectorAll('section');
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add('visible');
      }
    });
  }, { threshold: 0.18 });

  sections.forEach(section => {
    section.classList.add('hidden-section');
    observer.observe(section);
  });
});
