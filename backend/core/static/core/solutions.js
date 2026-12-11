document.addEventListener('DOMContentLoaded', function() {
  // Reveal animations on scroll
  const sections = document.querySelectorAll('.solution-showcase');
  const observerOptions = { threshold: 0.15 };
  
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add('visible');
      }
    });
  }, observerOptions);

  sections.forEach(section => {
    section.classList.add('hidden-section');
    observer.observe(section);
  });

  // Stat counter animations
  const statsObserver = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const stats = entry.target.querySelectorAll('.stat-value');
        stats.forEach(stat => {
          if (!stat.classList.contains('counted')) {
            stat.classList.add('counted');
            animateCounter(stat);
          }
        });
        statsObserver.unobserve(entry.target);
      }
    });
  }, { threshold: 0.5 });

  document.querySelectorAll('.solution-showcase').forEach(showcase => {
    statsObserver.observe(showcase);
  });

  // Button interactions
  document.querySelectorAll('.button').forEach(button => {
    button.addEventListener('click', function() {
      this.style.transform = 'scale(0.98)';
      setTimeout(() => {
        this.style.transform = 'scale(1)';
      }, 100);
    });
  });
});

function animateCounter(element) {
  const text = element.textContent.trim();
  const number = parseFloat(text.replace(/[^0-9.]/g, ''));
  const suffix = text.replace(/[0-9.]/g, '');
  const duration = 1500;
  const start = Date.now();

  function update() {
    const now = Date.now();
    const progress = Math.min((now - start) / duration, 1);
    const value = Math.floor(number * progress);
    
    if (text.includes('K')) {
      element.textContent = (value / 1000).toFixed(1).replace(/\.0$/, '') + 'K' + (number % 1000 > 0 ? '+' : '');
    } else if (text.includes('M')) {
      element.textContent = (value / 1000000).toFixed(1) + 'M';
    } else if (text.includes('%')) {
      element.textContent = value + '%';
    } else if (text.includes('.')) {
      element.textContent = (value / 10).toFixed(1);
    } else {
      element.textContent = value.toLocaleString();
    }
    
    if (progress < 1) requestAnimationFrame(update);
  }
  update();
}
