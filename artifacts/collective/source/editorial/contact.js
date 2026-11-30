(function(){
  var root=document.querySelector('[data-contact-page]');
  if(!root)return;
  var base=root.getAttribute('data-service-root')||'../';
  var reduce=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var configPromise=fetch(base+'contacto/config',{credentials:'same-origin',headers:{Accept:'application/json'}})
    .then(function(r){if(!r.ok)throw new Error('config');return r.json();})
    .catch(function(){return {mapboxToken:null,deliveryAvailable:false};});

  /* Reveal */
  if(!reduce&&'IntersectionObserver' in window){
    var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('is-in');io.unobserve(e.target);}});},{threshold:.12});
    root.querySelectorAll('.cx-section-head,.cx-atlas-city,.cx-fieldset,.cx-aside').forEach(function(el){el.classList.add('cx-reveal');io.observe(el);});
  }

  /* Delivery notice */
  configPromise.then(function(c){
    if(!c.deliveryAvailable){var n=root.querySelector('[data-delivery-notice]');if(n)n.hidden=false;}
  });

  /* ---------- Map ---------- */
  var mapEl=root.querySelector('[data-contact-map]');
  if(mapEl){
    if(window.CollectiveAtlas)window.CollectiveAtlas.mount(root,configPromise);
    else root.querySelector('[data-map-state] p').textContent='No pudimos cargar el mapa. Las direcciones están disponibles en la lista.';
  }

  /* ---------- Form ---------- */
  var form=root.querySelector('[data-contact-form]');
  if(!form)return;
  var status=form.querySelector('[data-form-status]');
  var submit=form.querySelector('.cx-submit');
  var label=submit.querySelector('.cx-submit-label');
  var idle=label.textContent;
  var pending=false;
  var lastPayload='',requestKey='';
  var isLand=form.elements.kind.value==='land';
  var mail='juan.rojas@collectivedevelopers.co';
  var emailRe=/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

  var rules={
    name:function(v){return v.trim().length<2?'Escribe tu nombre.':'';},
    email:function(v){return !v.trim()?'Necesitamos un correo para responderte.':!emailRe.test(v.trim())?'Revisa el formato del correo.':'';},
    city:function(v){return v.trim().length<2?'Cuéntanos en qué ciudad vives.':'';},
    message:function(v){var n=v.trim().length;return n>4000?'El mensaje puede tener máximo 4000 caracteres.':n<10?(n?'Faltan '+(10-n)+' caracteres.':'Escribe tu mensaje (mínimo 10 caracteres).'):'';},
    consent:function(v,el){return el.checked?'':'Necesitamos tu autorización para responder.';}
  };
  if(isLand){
    rules.landLocation=function(v){return !v.trim()?'Indica dónde está el lote.':'';};
    rules.landArea=function(v){var n=Number(String(v).replace(',','.'));return !v||!isFinite(n)||n<=0?'Indica un área mayor a 0 m².':'';};
    rules.landRelationship=function(v){return !v?'Selecciona tu relación con el lote.':'';};
  }
  var wrapOf=function(name){return form.querySelector('[data-field="'+name+'"]');};
  var projectSummary=form.querySelector('[data-project-summary]');
  if(projectSummary&&form.elements.project){
    var updateProject=function(){
      var select=form.elements.project,option=select.selectedOptions&&select.selectedOptions[0];
      var description=option?option.getAttribute('data-description'):'';
      projectSummary.textContent=description||'';
      projectSummary.hidden=!description;
    };
    form.elements.project.addEventListener('change',updateProject);
    form.addEventListener('reset',function(){projectSummary.hidden=true;projectSummary.textContent='';});
    updateProject();
  }
  var messageHint=form.querySelector('#cx-message-hint');
  if(messageHint&&form.elements.message){
    var updateCount=function(){messageHint.textContent=form.elements.message.value.length+' / 4000 caracteres · Mínimo 10.';};
    form.elements.message.addEventListener('input',updateCount);
    form.addEventListener('reset',function(){messageHint.textContent='0 / 4000 caracteres · Mínimo 10.';});
    updateCount();
  }
  var setError=function(name,msg){
    var w=wrapOf(name),el=form.elements[name];if(!w||!el)return;
    var err=w.querySelector('.cx-error');if(err)err.textContent=msg||'';
    w.classList.toggle('is-invalid',!!msg);
    w.classList.toggle('is-valid',!msg&&el.type!=='checkbox'&&!!String(el.value).trim());
    el.setAttribute('aria-invalid',msg?'true':'false');
  };
  var check=function(name){var el=form.elements[name];var m=rules[name](el.value,el);setError(name,m);return m;};
  Object.keys(rules).forEach(function(name){
    var el=form.elements[name];if(!el)return;
    var touched=false;
    el.addEventListener('blur',function(){touched=true;check(name);});
    el.addEventListener(el.type==='checkbox'||el.tagName==='SELECT'?'change':'input',function(){if(touched||wrapOf(name).classList.contains('is-invalid'))check(name);});
  });
  form.addEventListener('input',function(){if(form.classList.contains('is-sent')){form.classList.remove('is-sent');}});

  var say=function(text,kind,withMail){
    status.className='cx-status'+(kind?' is-'+kind:'');
    status.textContent=text;
    if(withMail){
      status.appendChild(document.createTextNode(' Tus datos siguen en el formulario; también puedes escribir a '));
      var a=document.createElement('a');a.href='mailto:'+mail;a.textContent=mail;status.appendChild(a);
      status.appendChild(document.createTextNode('.'));
    }
  };
  var setPending=function(on){
    pending=on;submit.setAttribute('aria-disabled',on?'true':'false');
    submit.disabled=on;
    form.setAttribute('aria-busy',on?'true':'false');
    label.textContent=on?'Enviando…':idle;
  };

  form.addEventListener('submit',function(ev){
    ev.preventDefault();
    if(pending)return;
    var first=null;
    Object.keys(rules).forEach(function(n){if(form.elements[n]&&check(n)&&!first)first=form.elements[n];});
    if(first){say('Revisa los campos marcados antes de enviar.','error');first.focus();return;}
    var f=form.elements,val=function(n){return f[n]?String(f[n].value).trim():'';};
    var payload={kind:isLand?'land':'contact',name:val('name'),email:val('email'),phone:val('phone'),city:val('city'),
      interest:val('interest'),project:val('project'),message:val('message'),consent:f.consent.checked,website:f.website.value};
    if(isLand){payload.landLocation=val('landLocation');payload.landArea=Number(val('landArea').replace(',','.'));
      payload.landRelationship=val('landRelationship');payload.landExpectation=val('landExpectation');}
    setPending(true);say('Enviando tu '+(isLand?'propuesta':'mensaje')+'…','');
    var serialized=JSON.stringify(payload);
    if(serialized!==lastPayload){lastPayload=serialized;requestKey=window.crypto&&crypto.randomUUID?crypto.randomUUID():Date.now().toString(36)+'-'+Math.random().toString(36).slice(2)+'-'+Math.random().toString(36).slice(2);}
    var controller=new AbortController(),timeout=setTimeout(function(){controller.abort();},20000);
    fetch(base+'contacto/enviar',{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json',Accept:'application/json','Idempotency-Key':requestKey},body:serialized,signal:controller.signal})
      .then(function(r){return r.json().catch(function(){return {};}).then(function(body){return {r:r,body:body||{}};});})
      .then(function(x){
        if(x.r.ok&&x.body.ok===true){
          lastPayload='';requestKey='';
          say(x.body.message||'Gracias. Recibimos tu '+(isLand?'propuesta':'mensaje')+' y te responderemos pronto.','success');
          form.reset();form.classList.add('is-sent');
          form.querySelectorAll('.is-valid').forEach(function(w){w.classList.remove('is-valid');});
          return;
        }
        var fields=x.body.fields||{};var firstBad=null;
        Object.keys(fields).forEach(function(n){if(form.elements[n]&&wrapOf(n)){setError(n,String(fields[n]));if(!firstBad)firstBad=form.elements[n];}});
        var fallback={400:'Revisa la información enviada.',403:'No pudimos validar el envío.',413:'El mensaje es demasiado largo.',429:'Recibimos varios intentos seguidos. Espera un momento antes de reintentar.',502:'No logramos entregar tu mensaje.',503:'El envío en línea no está disponible ahora.'}[x.r.status]||'No logramos enviar tu mensaje.';
        say(x.body.message||fallback,'error',x.r.status>=500||x.r.status===429||x.r.status===403);
        if(firstBad)firstBad.focus();
      })
      .catch(function(){say('No hay conexión con el servidor.','error',true);})
      .then(function(){clearTimeout(timeout);setPending(false);});
  });
})();
