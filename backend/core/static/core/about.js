document.addEventListener('DOMContentLoaded', function() {
  // Reveal animations on scroll
  const sections = document.querySelectorAll('section');
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add('visible');
      }
    });
  }, { threshold: 0.15 });

  sections.forEach(section => {
    section.classList.add('hidden-section');
    observer.observe(section);
  });

  // Timeline card stagger animation
  const timelineCards = document.querySelectorAll('.timeline-card');
  timelineCards.forEach((card, index) => {
    card.style.animationDelay = `${index * 0.1}s`;
  });

  // Count up animation for stats
  const statNumbers = document.querySelectorAll('.stat-number');
  const observeStats = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting && !entry.target.classList.contains('counted')) {
        const target = entry.target;
        target.classList.add('counted');
        animateCounter(target);
      }
    });
  }, { threshold: 0.5 });

  statNumbers.forEach(stat => observeStats.observe(stat));
});

function animateCounter(element) {
  const text = element.textContent.trim();
  const number = parseFloat(text.replace(/[^0-9.]/g, ''));
  const suffix = text.replace(/[0-9.]/g, '');
  const duration = 2000;
  const start = Date.now();

  function update() {
    const now = Date.now();
    const progress = Math.min((now - start) / duration, 1);
    const value = Math.floor(number * progress);
    element.textContent = value.toLocaleString() + suffix;
    if (progress < 1) requestAnimationFrame(update);
  }
  update();
}
