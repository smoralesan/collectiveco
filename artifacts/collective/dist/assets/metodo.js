(()=>{
  const wrap=document.querySelector('[data-metodo]');
  if(!wrap)return;
  const root=document.documentElement;
  const sections=[...wrap.querySelectorAll('.metodo-section')];
  const links=[...wrap.querySelectorAll('.metodo-contents a[href^="#"]')];
  const article=wrap.querySelector('.metodo-article');
  if(!article||!sections.length)return;
  const reduce=window.matchMedia('(prefers-reduced-motion: reduce)');
  const canObserve='IntersectionObserver' in window;
  let observer=null;

  sections.forEach(section=>{
    [...section.querySelectorAll(':scope>h2,:scope>p,:scope>h3,.metodo-criteria>div')].forEach((el,i)=>el.style.setProperty('--i',String(Math.min(i,10))));
  });

  const reveal=section=>section.classList.add('is-seen');
  function applyMotion(){
    if(observer){observer.disconnect();observer=null}
    if(reduce.matches||!canObserve){
      root.classList.remove('metodo-motion');
      sections.forEach(reveal);
      return;
    }
    root.classList.add('metodo-motion');
    observer=new IntersectionObserver(entries=>entries.forEach(entry=>{
      if(entry.isIntersecting){reveal(entry.target);observer.unobserve(entry.target)}
    }),{rootMargin:'0px 0px -12% 0px',threshold:.08});
    sections.forEach(section=>{
      const r=section.getBoundingClientRect();
      if(r.top<window.innerHeight*.9)reveal(section);else observer.observe(section);
    });
  }

  // Reading progress and current step (passive, rAF-throttled, never hijacks scroll).
  let ticking=false;
  function update(){
    ticking=false;
    const rect=article.getBoundingClientRect();
    const view=window.innerHeight;
    const p=Math.min(1,Math.max(0,(view*.5-rect.top)/Math.max(1,rect.height)));
    wrap.style.setProperty('--metodo-p',p.toFixed(4));
    let current=null;
    sections.forEach(s=>{const t=s.getBoundingClientRect().top;if(t<view*.45)current=s});
    sections.forEach(s=>{
      s.classList.toggle('is-current',s===current);
      s.classList.toggle('is-past',!!current&&s!==current&&s.compareDocumentPosition(current)&Node.DOCUMENT_POSITION_FOLLOWING);
    });
    links.forEach(a=>{
      if(current&&a.getAttribute('href')==='#'+current.id)a.setAttribute('aria-current','true');
      else a.removeAttribute('aria-current');
    });
  }
  const request=()=>{if(!ticking){ticking=true;requestAnimationFrame(update)}};
  window.addEventListener('scroll',request,{passive:true});
  window.addEventListener('resize',request);

  // Keyboard/hash navigation: ensure targeted content is never left hidden.
  const showHash=()=>{
    let id;
    try{id=decodeURIComponent(location.hash.slice(1))}catch{return}
    const t=id&&document.getElementById(id);
    if(t&&t.classList.contains('metodo-section'))reveal(t);
  };
  window.addEventListener('hashchange',showHash);
  links.forEach(a=>a.addEventListener('click',()=>{const t=document.getElementById(a.getAttribute('href').slice(1));if(t)reveal(t)}));
  wrap.addEventListener('focusin',e=>{const s=e.target.closest&&e.target.closest('.metodo-section');if(s)reveal(s)});

  if(reduce.addEventListener)reduce.addEventListener('change',applyMotion);else if(reduce.addListener)reduce.addListener(applyMotion);
  applyMotion();showHash();update();
  window.addEventListener('beforeprint',()=>sections.forEach(reveal));
})();
