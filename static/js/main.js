// ---- copy to clipboard (keeps old behavior) ----
function copyToClipboard(selector) {
  const el = document.querySelector(selector);
  if (!el) return;
  el.select?.();
  navigator.clipboard.writeText(el.value || el.innerText || el.getAttribute('value')).then(()=> {
    // gentle toast
    showToast('Link copied to clipboard');
  }).catch(() => {
    try { document.execCommand('copy'); showToast('Copied'); } catch(e){}
  });
}

function showToast(text){
  const t = document.createElement('div');
  t.className = 'toast align-items-center text-bg-dark border-0';
  t.style.position = 'fixed'; t.style.right = '20px'; t.style.bottom = '20px'; t.style.zIndex = 9999;
  t.innerHTML = `<div class="d-flex"><div class="toast-body">${text}</div><button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button></div>`;
  document.body.appendChild(t);
  new bootstrap.Toast(t).show();
  setTimeout(()=> t.remove(), 3200);
}

// ---- simple slideshow for hero ----
(function heroSlideshow(){
  const container = document.querySelector('.slideshow');
  if(!container) return;
  const slides = Array.from(container.querySelectorAll('.slide'));
  let i = 0;
  slides[i].classList.add('active');
  setInterval(()=>{
    slides[i].classList.remove('active');
    i = (i+1) % slides.length;
    slides[i].classList.add('active');
  }, 4500);
})();

// ---- reveal on scroll (IntersectionObserver) ----
(function revealOnScroll(){
  const items = document.querySelectorAll('.reveal');
  if(!items.length) return;
  const io = new IntersectionObserver(entries =>{
    entries.forEach(e=>{
      if(e.isIntersecting) e.target.classList.add('visible');
    });
  }, {threshold: 0.15});
  items.forEach(i=>io.observe(i));
})();

// ---- animated counters ----
function animateNumber(el, to, duration=1200){
  if(!el) return;
  const start = 0;
  const startTime = performance.now();
  (function loop(now){
    const t = Math.min(1, (now - startTime) / duration);
    const eased = t<0.5 ? 2*t*t : -1 + (4 - 2*t)*t; // ease
    el.innerText = Math.floor(start + (to - start) * eased);
    if(t < 1) requestAnimationFrame(loop);
  })(startTime);
}
document.addEventListener('DOMContentLoaded', ()=>{
  document.querySelectorAll('[data-count]').forEach(el=>{
    const val = parseInt(el.getAttribute('data-count') || '0',10);
    // animate when visible
    const io = new IntersectionObserver(entries=>{
      entries.forEach(ent=>{
        if(ent.isIntersecting){
          animateNumber(el, val, 1400);
          io.disconnect();
        }
      });
    }, {threshold:0.2});
    io.observe(el);
  });
});
