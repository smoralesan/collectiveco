const {test}=require('node:test');
const assert=require('node:assert/strict');
const {readFileSync}=require('node:fs');
const {resolve}=require('node:path');
const vm=require('node:vm');
const source=readFileSync(resolve(__dirname,'../source/editorial/philosophy/philosophy.js'),'utf8');

function fixture({audio=false,hash=''}={}){
  function element(dataset={}){
    const classes=new Set();
    return {dataset,attributes:{},listeners:{},value:'',textContent:'',
      style:{setProperty(key,value){this[key]=value}},
      classList:{toggle(key,enabled){enabled?classes.add(key):classes.delete(key)},contains(key){return classes.has(key)}},
      addEventListener(name,callback){this.listeners[name]=callback},
      setAttribute(name,value){this.attributes[name]=value},
      getAttribute(name){return this.attributes[name]},
      removeAttribute(name){delete this.attributes[name]},
      getBoundingClientRect(){return {top:0}},offsetHeight:7000,
      scrollIntoView(options){this.scrolled=options},
      querySelector(){return element()},
    };
  }
  const fields=new Map(),groups=new Map();
  const find=selector=>{if(!fields.has(selector))fields.set(selector,element());return fields.get(selector)};
  const group=(selector,attribute,values)=>{
    const elements=values.map(value=>element({[attribute]:value}));groups.set(selector,elements);return elements;
  };
  group('button[data-city]','city',['recorridos','naturaleza','encuentros']);
  group('[data-city-visual]','cityVisual',['recorridos','naturaleza','encuentros']);
  group('button[data-persona]','persona',['propietario','inversionista','habitante']);
  group('[data-persona-node]','personaNode',['propietario','inversionista','habitante']);
  group('button[data-social]','social',['encuentro','intimidad']);
  group('button[data-sound-zone]','soundZone',['calle','umbral','interior']);
  group('.phi-depth','id',['proposito','ciudad','valor','habitar','identidad']);
  const chapters=group('[data-phi-chapter]','id',['proposito','ciudad','valor','habitar','identidad']);
  chapters.forEach((el,index)=>{el.id=el.dataset.id;el.getBoundingClientRect=()=>({top:index*1300})});
  groups.set('.phi-chapter-links a',chapters.map(chapter=>{const el=element();el.hash='#'+chapter.id;return el}));
  find('#phi-daylight').value='16';
  const root=element();root.querySelector=find;root.querySelectorAll=selector=>groups.get(selector)||[];
  const doc=element();doc.querySelector=()=>root;
  const win=element();win.innerHeight=1000;win.location={hash};
  const timers=new Map();let nextTimer=0,stops=0;
  const node=()=>({connect(target){return target},start(){},stop(){stops++},disconnect(){},
    frequency:{setTargetAtTime(){}},gain:{setTargetAtTime(){}}});
  if(audio)win.AudioContext=class{
    state='suspended';sampleRate=10;currentTime=0;destination={};
    async resume(){this.state='running'}async suspend(){this.state='suspended'}async close(){this.state='closed'}
    createBuffer(channels,length){return {getChannelData:()=>new Float32Array(length)}}
    createBufferSource(){return node()}createBiquadFilter(){return node()}
    createGain(){return node()}createOscillator(){return node()}
  };
  vm.runInNewContext(source,{window:win,document:doc,requestAnimationFrame:fn=>fn(),
    setTimeout(fn,delay){timers.set(++nextTimer,{fn,delay});return nextTimer},
    clearTimeout(id){timers.delete(id)}});
  return {find,groups,doc,win,timers,get stops(){return stops}};
}

test('city layers and audience controls update selected states and copy',()=>{
  const f=fixture();
  const nature=f.groups.get('button[data-city]')[1];nature.listeners.click();
  assert.equal(nature.getAttribute('aria-pressed'),'true');
  assert.equal(f.find('[data-city-title]').textContent,'Conservar antes de añadir.');
  assert.ok(f.groups.get('[data-city-visual]')[1].classList.contains('is-active'));
  const investor=f.groups.get('button[data-persona]')[1];investor.listeners.click();
  assert.equal(investor.getAttribute('aria-pressed'),'true');
  assert.equal(f.find('[data-persona-view]').dataset.personaView,'inversionista');
  assert.equal(f.find('[data-persona-title]').textContent,'Hacer posible y cuidar el valor.');
});

test('time and privacy controls change the room and its accessible description',()=>{
  const f=fixture(),slider=f.find('#phi-daylight');
  slider.value='21';slider.listeners.input();
  assert.equal(f.find('#phi-daylight-output').value,'21:00');
  assert.equal(slider.getAttribute('aria-valuetext'),'21:00, noche');
  assert.equal(f.find('.phi-room-sun').style.opacity,'0');
  assert.ok(f.find('.phi-room-frame').style['--room-sky-top']);
  f.groups.get('button[data-social]')[1].listeners.click();
  assert.equal(f.find('.phi-room-frame').dataset.social,'intimidad');
  assert.match(f.find('#phi-room-desc').textContent,/Una persona/);
  f.groups.get('button[data-sound-zone]')[2].listeners.click();
  assert.match(f.find('[data-sound-reading]').textContent,/La intimidad/);
});

test('audio is opt-in, stops after eight seconds and on leaving the page',async()=>{
  const f=fixture({audio:true}),toggle=f.find('[data-sound-toggle]');
  assert.equal(f.timers.size,0);
  await toggle.listeners.click();
  assert.equal(toggle.getAttribute('aria-pressed'),'true');
  const timer=[...f.timers.values()][0];assert.equal(timer.delay,8000);
  timer.fn();assert.equal(toggle.getAttribute('aria-pressed'),'false');
  assert.equal(f.stops,2);
  await toggle.listeners.click();f.win.listeners.pagehide();
  assert.equal(toggle.getAttribute('aria-pressed'),'false');
  assert.equal(f.stops,4);
});

test('unsupported audio shows an explicit fallback without disabling visual controls',async()=>{
  const f=fixture();await f.find('[data-sound-toggle]').listeners.click();
  assert.match(f.find('[data-sound-status]').textContent,/no está disponible/);
  f.groups.get('button[data-city]')[2].listeners.click();
  assert.match(f.find('[data-city-title]').textContent,/Reconocer la vida/);
});

test('direct chapter URLs retain their destination after loading',async()=>{
  const f=fixture({hash:'#habitar'});
  await f.win.listeners.load();
  const chapter=f.groups.get('[data-phi-chapter]').find(chapter=>chapter.id==='habitar');
  assert.equal(chapter.scrolled.block,'start');
  assert.equal(chapter.scrolled.behavior,'instant');
});
