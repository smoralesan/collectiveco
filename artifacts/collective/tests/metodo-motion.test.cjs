const {test}=require('node:test');
const assert=require('node:assert/strict');
const {readFileSync}=require('node:fs');
const {resolve}=require('node:path');
const vm=require('node:vm');
const source=readFileSync(resolve(__dirname,'../source/editorial/metodo.js'),'utf8');

function element(){
  const classes=new Set();
  return {
    listeners:{},attributes:{},styles:{},rect:{top:0,height:1200},
    classList:{
      add(value){classes.add(value)},remove(value){classes.delete(value)},
      contains(value){return classes.has(value)},
      toggle(value,force){if(force)classes.add(value);else classes.delete(value)},
    },
    style:{setProperty(name,value){this.values[name]=value},values:{}},
    getBoundingClientRect(){return this.rect},
    addEventListener(name,callback){(this.listeners[name]??=[]).push(callback)},
    getAttribute(name){return this.attributes[name]},
    setAttribute(name,value){this.attributes[name]=value},
    removeAttribute(name){delete this.attributes[name]},
  };
}

function setup({reduced=false,observe=true,hash='',present=true}={}){
  const ids=['descubrir','reunir','habitar','fundamentos','cuidar','evaluar','controles'];
  const root=element(),wrap=element(),article=element(),win=element();
  const sections=ids.map((id,index)=>{
    const section=element();
    section.id=id;section.index=index;section.rect.top=index*1200+200;
    section.classList.add('metodo-section');
    section.children=[element(),element()];
    section.querySelectorAll=()=>section.children;
    section.compareDocumentPosition=other=>index<other.index?4:2;
    return section;
  });
  const links=ids.map(id=>{const link=element();link.attributes.href='#'+id;return link});
  wrap.querySelectorAll=selector=>selector==='.metodo-section'?sections:links;
  wrap.querySelector=()=>article;
  const media=element();media.matches=reduced;
  const observers=[];
  class Observer{
    constructor(callback){this.callback=callback;this.observed=new Set();observers.push(this)}
    observe(section){this.observed.add(section)}
    unobserve(section){this.observed.delete(section)}
    disconnect(){this.observed.clear();this.disconnected=true}
  }
  win.innerHeight=1000;win.matchMedia=()=>media;
  if(observe)win.IntersectionObserver=Observer;
  const location={hash};
  const context={
    document:{documentElement:root,querySelector:()=>present?wrap:null,getElementById:id=>sections.find(s=>s.id===id)},
    window:win,location,IntersectionObserver:Observer,
    Node:{DOCUMENT_POSITION_FOLLOWING:4},requestAnimationFrame:callback=>callback(),
  };
  vm.runInNewContext(source,context);
  return {root,wrap,article,win,sections,links,media,observers,location};
}

test('scroll reveals steps once and updates the current index without hijacking navigation',()=>{
  const state=setup();
  assert.ok(state.root.classList.contains('metodo-motion'));
  assert.ok(state.sections[0].classList.contains('is-seen'));
  const observer=state.observers[0];
  assert.ok(observer.observed.has(state.sections[1]));
  observer.callback([{target:state.sections[1],isIntersecting:true}]);
  assert.ok(state.sections[1].classList.contains('is-seen'));
  assert.ok(!observer.observed.has(state.sections[1]));
  state.sections.forEach((section,index)=>{section.rect.top=index*1200-2600});
  state.article.rect={top:-2600,height:8400};
  state.win.listeners.scroll[0]();
  assert.equal(state.links[2].getAttribute('aria-current'),'true');
  assert.equal(state.links[0].getAttribute('aria-current'),undefined);
  assert.ok(state.sections[0].classList.contains('is-past'));
  assert.ok(Number(state.wrap.style.values['--metodo-p'])>0);
});

test('reduced motion and unsupported observers keep every step readable',()=>{
  for(const options of [{reduced:true},{observe:false}]){
    const state=setup(options);
    assert.ok(!state.root.classList.contains('metodo-motion'));
    assert.ok(state.sections.every(section=>section.classList.contains('is-seen')));
    assert.equal(state.observers.length,0);
  }
});

test('changing motion preferences disconnects observers and reveals all content',()=>{
  const state=setup();
  state.media.matches=true;
  state.media.listeners.change[0]();
  assert.ok(state.observers[0].disconnected);
  assert.ok(!state.root.classList.contains('metodo-motion'));
  assert.ok(state.sections.every(section=>section.classList.contains('is-seen')));
  state.media.matches=false;
  state.media.listeners.change[0]();
  assert.ok(state.root.classList.contains('metodo-motion'));
  assert.equal(state.observers.length,2);
});

test('anchors, keyboard focus and print never leave targeted content hidden',()=>{
  const state=setup({hash:'#controles'});
  assert.ok(state.sections[6].classList.contains('is-seen'));
  state.links[4].listeners.click[0]();
  assert.ok(state.sections[4].classList.contains('is-seen'));
  state.wrap.listeners.focusin[0]({target:{closest:()=>state.sections[3]}});
  assert.ok(state.sections[3].classList.contains('is-seen'));
  state.location.hash='#evaluar';
  state.win.listeners.hashchange[0]();
  assert.ok(state.sections[5].classList.contains('is-seen'));
  state.win.listeners.beforeprint[0]();
  assert.ok(state.sections.every(section=>section.classList.contains('is-seen')));
});

test('unrelated pages and malformed anchors are safe',()=>{
  assert.doesNotThrow(()=>setup({present:false}));
  assert.doesNotThrow(()=>setup({hash:'#%broken'}));
});
