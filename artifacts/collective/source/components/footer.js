(()=>{
  const footer=document.querySelector('[data-component="SiteFooter"]');
  if(!footer)return;
  function reveal(hash){
    if(!/^#(?:(?:cf-)?era-[1-4]|cf-evolution|evolucion)$/.test(hash))return;
    const target=footer.querySelector(hash);
    if(!target)return;
    (target.matches('details')?target:target.closest('details')).open=true;
    const home=document.getElementById('collective-home-combined');
    if(home&&window.parent!==window)window.parent.postMessage({type:'collective:section-anchor',id:target.id,top:target.getBoundingClientRect().top+window.scrollY,height:home.getBoundingClientRect().height},'*');
    else target.scrollIntoView({block:'start',behavior:'instant'});
  }
  document.addEventListener('click',event=>{
    const anchor=event.target.closest('a[href^="#"]');
    if(!anchor||event.metaKey||event.ctrlKey||event.shiftKey||event.altKey)return;
    const hash=anchor.getAttribute('href');
    if(!/^#(?:(?:cf-)?era-[1-4]|cf-evolution|evolucion)$/.test(hash))return;
    event.preventDefault();reveal(hash);
  });
  window.addEventListener('hashchange',()=>reveal(location.hash));
  reveal(location.hash);
})();
