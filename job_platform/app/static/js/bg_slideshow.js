// Simple background slideshow
(function(){
  // Use server-provided list if available, otherwise fallback to defaults
  const IMAGES = (window.BG_SLIDES && Array.isArray(window.BG_SLIDES) && window.BG_SLIDES.length)
    ? window.BG_SLIDES.slice()
    : ['/static/images/backgrounds/bg-1image.jpg','/static/images/backgrounds/bg-2image.jpg','/static/images/backgrounds/bg-3image.jpg'];
  const INTERVAL = 6000; // ms
  const containerId = 'bg-slideshow';

  function init(){
    const container = document.getElementById(containerId);
    if(!container) return;

    IMAGES.forEach((src,i)=>{
      const div = document.createElement('div');
      div.className = 'bg-slide';
      div.style.backgroundImage = `url(${src})`;

      // Add an <img> fallback for older iOS (some versions have background-image issues)
      const img = document.createElement('img');
      img.className = 'bg-slide-img';
      img.src = src;
      img.alt = '';
      img.decoding = 'async';
      img.setAttribute('aria-hidden', 'true');
      div.appendChild(img);

      if(i===0) div.classList.add('active');
      container.appendChild(div);
    });

    let idx = 0;
    setInterval(()=>{
      const slides = container.querySelectorAll('.bg-slide');
      slides[idx].classList.remove('active');
      idx = (idx+1) % slides.length;
      slides[idx].classList.add('active');
    }, INTERVAL);
  }

  document.addEventListener('DOMContentLoaded', init);
})();
