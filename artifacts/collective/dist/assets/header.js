(()=>{
 document.querySelectorAll('[data-collective-header]').forEach(root=>{
  if(root.dataset.headerReady)return;
  root.dataset.headerReady='true';
  const toggle=root.querySelector('.collective-project-toggle'),menu=root.querySelector('.collective-project-menu'),close=root.querySelector('.collective-project-close');
  const mobileToggle=root.querySelector('.collective-mobile-toggle'),panel=root.querySelector('.collective-navigation-panel'),mobileClose=root.querySelector('.collective-mobile-close'),back=root.querySelector('.collective-mobile-back'),body=root.querySelector('.collective-navigation-body');
  const grid=root.querySelector('.collective-project-grid'),cards=[...grid.children],history=root.querySelector('.collective-project-history'),lists={development:root.querySelector('[data-project-list=development]'),history:root.querySelector('[data-project-list=history]')},mobile=matchMedia('(max-width:760px)');
  let measuredHeight=0,locked=false,savedOverflow='',inertElements=[];
  function measure(){const height=Math.ceil(root.getBoundingClientRect().height);if(height===measuredHeight)return;measuredHeight=height;root.parentElement.style.setProperty('--collective-header-height',height+'px');}
  measure();
  if('ResizeObserver' in window)new ResizeObserver(measure).observe(root);else window.addEventListener('resize',measure);
  function setProjects(open,restoreFocus=false){
   menu.hidden=!open;toggle.setAttribute('aria-expanded',String(open));root.dataset.projectView=String(open);
   if(mobile.matches){body.scrollTop=0;history.open=false;if(open)back.focus();}
   if(restoreFocus)toggle.focus();
  }
  function lockBackground(open){
   if(open===locked)return;locked=open;
   if(open){
    savedOverflow=document.documentElement.style.overflow;document.documentElement.style.overflow='hidden';
    for(let branch=panel;branch&&branch!==document.body;branch=branch.parentElement){
     for(const sibling of branch.parentElement.children){if(sibling!==branch&&!['SCRIPT','STYLE','LINK'].includes(sibling.tagName)){inertElements.push([sibling,sibling.inert]);sibling.inert=true;}}
    }
   }else{document.documentElement.style.overflow=savedOverflow;inertElements.forEach(([element,wasInert])=>element.inert=wasInert);inertElements=[];}
   if(window.parent!==window)window.parent.postMessage({type:'collective:menu-state',open},'*');
  }
  function setMobile(open,restoreFocus=false){
   root.dataset.mobileOpen=String(open);mobileToggle.setAttribute('aria-expanded',String(open));
   if(open){panel.setAttribute('role','dialog');panel.setAttribute('aria-modal','true');panel.setAttribute('aria-label','Menú principal');setProjects(false);body.scrollTop=0;lockBackground(true);mobileClose.focus();}
   else{lockBackground(false);panel.removeAttribute('role');panel.removeAttribute('aria-modal');panel.removeAttribute('aria-label');setProjects(false);if(restoreFocus)mobileToggle.focus();}
  }
  function arrange(){const wasOpen=root.dataset.mobileOpen==='true'||!menu.hidden;setMobile(false);cards.sort((a,b)=>Number(a.dataset[mobile.matches?'mobileOrder':'desktopOrder'])-Number(b.dataset[mobile.matches?'mobileOrder':'desktopOrder'])).forEach(card=>(mobile.matches?lists[card.dataset.projectGroup]:grid).append(card));history.open=false;measure();if(wasOpen)(mobile.matches?mobileToggle:toggle).focus();}
  arrange();mobile.addEventListener('change',arrange);
  mobileToggle.addEventListener('click',()=>setMobile(root.dataset.mobileOpen!=='true',true));
  mobileClose.addEventListener('click',()=>setMobile(false,true));
  back.addEventListener('click',()=>setProjects(false,true));
  toggle.addEventListener('click',()=>setProjects(menu.hidden));close.addEventListener('click',()=>setProjects(false,true));
  root.addEventListener('click',event=>{const link=event.target.closest('a[href]');if(!link)return;const href=link.getAttribute('href');if(mobile.matches){setMobile(false);if(window.parent!==window&&['#cf-home','#cf-conversation'].includes(href)){event.preventDefault();event.stopPropagation();const target=document.getElementById(href.slice(1));if(target)window.parent.postMessage({type:'collective:menu-anchor',id:href.slice(1),top:target.getBoundingClientRect().top+window.scrollY,height:document.getElementById('collective-home-combined').getBoundingClientRect().height},'*');}}else setProjects(false);});
  root.addEventListener('keydown',event=>{
   if(event.key==='Escape'){if(mobile.matches&&root.dataset.mobileOpen==='true'){event.preventDefault();setMobile(false,true);}else if(!menu.hidden){event.preventDefault();setProjects(false,true);}}
   if(event.key==='Tab'&&mobile.matches&&root.dataset.mobileOpen==='true'){
    const focusable=[...panel.querySelectorAll('a[href],button,summary,[tabindex="0"]')].filter(el=>el.getClientRects().length&&!el.disabled&&getComputedStyle(el).pointerEvents!=='none');
    const first=focusable[0],last=focusable[focusable.length-1];
    if(event.shiftKey&&document.activeElement===first){event.preventDefault();last.focus();}else if(!event.shiftKey&&document.activeElement===last){event.preventDefault();first.focus();}
   }
  });
  root.addEventListener('collective:close-menu',()=>{if(mobile.matches)setMobile(false);else setProjects(false);});
  document.addEventListener('click',event=>{if(!root.contains(event.target)&&!mobile.matches)setProjects(false);});
  document.addEventListener('focusin',event=>{if(!root.contains(event.target)){if(mobile.matches&&root.dataset.mobileOpen==='true')mobileClose.focus();else setProjects(false);}});
 });
})();
