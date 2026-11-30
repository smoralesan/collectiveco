(() => {
  'use strict';
  const root = document.querySelector('[data-philosophy]');
  if (!root) return;
  const find = selector => root.querySelector(selector);
  const all = selector => [...root.querySelectorAll(selector)];
  const pressed = (selector, value, attribute) => all(selector).forEach(button => button.setAttribute('aria-pressed', String(button.dataset[attribute] === value)));
  const city = {
    recorridos: ['Caminar para comprender.', 'Los caminos elegidos, los bordes y los accesos revelan cómo un proyecto puede dar continuidad a la vida del barrio.'],
    naturaleza: ['Conservar antes de añadir.', 'Árboles, agua, sombra y vegetación forman parte de la identidad del lugar. Reconocer lo valioso ayuda a decidir dónde intervenir y dónde dejar crecer.'],
    encuentros: ['Reconocer la vida que ya existe.', 'Una esquina, una banca o un comercio pueden sostener encuentros cotidianos. Integrarlos con dignidad es una manera de aportar a la ciudad.']
  };
  function setCity(key) {
    pressed('button[data-city]', key, 'city');
    all('[data-city-visual]').forEach(layer => layer.classList.toggle('is-active', layer.dataset.cityVisual === key));
    find('[data-city-title]').textContent = city[key][0];
    find('[data-city-copy]').textContent = city[key][1];
  }
  all('button[data-city]').forEach(button => button.addEventListener('click', () => setCity(button.dataset.city)));
  setCity('recorridos');

  const personas = {
    propietario: ['¿Qué puede llegar a ser este lugar?', 'Transformar sin perder el origen.', 'Para quien aporta tierra, desarrollar puede preservar identidad y abrir posibilidades de legado. El punto de partida es comprender el potencial y lo que merece permanecer.'],
    inversionista: ['¿Qué hace sostenible esta oportunidad?', 'Hacer posible y cuidar el valor.', 'La inversión necesita una propuesta pertinente, demanda contrastada, riesgos comprendidos y una operación viable. Las decisiones se apoyan en supuestos prudentes y evidencia.'],
    habitante: ['¿Por qué querría volver aquí?', 'Dar calidad a cada día.', 'Luz, privacidad, autonomía, encuentro y relación con el barrio construyen la experiencia cotidiana. Comprender a quien habita orienta aquello que vale la pena desarrollar.']
  };
  function setPersona(key) {
    pressed('button[data-persona]', key, 'persona');
    find('[data-persona-view]').dataset.personaView = key;
    all('[data-persona-node]').forEach(node => node.classList.toggle('is-active', node.dataset.personaNode === key));
    ['question', 'title', 'copy'].forEach((field, index) => { find(`[data-persona-${field}]`).textContent = personas[key][index]; });
  }
  all('button[data-persona]').forEach(button => button.addEventListener('click', () => setPersona(button.dataset.persona)));
  setPersona('propietario');

  const room = find('.phi-room-frame');
  const slider = find('#phi-daylight');
  let social = 'encuentro';
  const palettes = [
    { hour: 7, top: '#a9c2c4', bottom: '#ece2c2', wall: '#dddccd', ceiling: '#efecdd', floor: '#c9ba9d' },
    { hour: 12, top: '#8fb7c0', bottom: '#e0e6d6', wall: '#e2dece', ceiling: '#f2eede', floor: '#cabc9e' },
    { hour: 16, top: '#b5c4b9', bottom: '#efcf9e', wall: '#dcd6c3', ceiling: '#e9e3d2', floor: '#c8ae86' },
    { hour: 18, top: '#929ba7', bottom: '#e1b28b', wall: '#bdb7a6', ceiling: '#d0c8b3', floor: '#b09b7b' },
    { hour: 21, top: '#253e50', bottom: '#71817b', wall: '#858b79', ceiling: '#9d9f89', floor: '#9b896d' }
  ];
  const rgb = hex => hex.match(/[0-9a-f]{2}/gi).map(value => parseInt(value, 16));
  function mix(a, b, t) { const from = rgb(a), to = rgb(b); return `rgb(${from.map((value, i) => Math.round(value + (to[i] - value) * t)).join(',')})`; }
  function setTime() {
    const hour = Number(slider.value);
    let index = palettes.findIndex(palette => palette.hour >= hour);
    if (index < 1) index = 1;
    const a = palettes[index - 1], b = palettes[index], progress = (hour - a.hour) / (b.hour - a.hour);
    for (const [field, variable] of Object.entries({ top: 'sky-top', bottom: 'sky-bottom', wall: 'wall', ceiling: 'ceiling', floor: 'floor' })) {
      room.style.setProperty(`--room-${variable}`, mix(a[field], b[field], progress));
    }
    const moment = hour < 12 ? 'Mañana' : hour < 19 ? 'Tarde' : 'Noche';
    const time = `${String(hour).padStart(2, '0')}:00`;
    find('#phi-daylight-output').value = time;
    find('[data-time-label]').textContent = `${moment} · ${time}`;
    slider.setAttribute('aria-valuetext', `${time}, ${moment.toLowerCase()}`);
    find('[data-light-reading]').textContent = hour < 12 ? 'La mañana abre posibilidades: una lectura, un café o el comienzo del día.' : hour < 19 ? 'La luz se vuelve cálida. Una pausa puede convertirse en un ritual.' : 'La noche invita a otro ritmo. Iluminación elegida, descanso y privacidad.';
    find('.phi-room-sun').style.transform = `translate(${(16 - hour) * 12}px,${Math.abs(hour - 12) * 10 - 40}px)`;
    find('.phi-room-sun').style.opacity = hour >= 19 ? '0' : '1';
    find('.phi-room-sunlight').style.opacity = String(Math.max(0, 1 - Math.max(0, hour - 16) / 3));
    find('.phi-room-lamp').style.opacity = String(Math.max(0, (hour - 17) / 4));
    find('.phi-room-night').setAttribute('opacity', String(Math.max(0, (hour - 18) / 3) * .17));
    find('#phi-room-desc').textContent = `${moment}, ${time}. ${social === 'encuentro' ? 'Dos personas comparten un espacio junto a la ventana.' : 'Una persona disfruta un momento propio; un filtro espacial ofrece mayor intimidad.'}`;
  }
  slider.addEventListener('input', setTime);
  function setSocial(value) {
    social = value;
    pressed('button[data-social]', value, 'social');
    room.dataset.social = value;
    find('[data-social-label]').textContent = value === 'encuentro' ? 'Un lugar para conversar' : 'Un momento para estar contigo';
    find('[data-social-reading]').textContent = value === 'encuentro' ? 'Un espacio compartido permite conversar, encontrarse y elegir compañía.' : 'Poder retirarse también es parte de habitar. Un filtro espacial y la libertad de estar a solas preservan la intimidad.';
    setTime();
  }
  all('button[data-social]').forEach(button => button.addEventListener('click', () => setSocial(button.dataset.social)));
  setTime();

  // Short, opt-in synthesized soundscape. No network, recording or microphone access.
  const soundCopy = {
    calle: 'La ciudad tiene ritmo y actividad. Escuchar el lugar es el primer paso.',
    umbral: 'El acceso puede graduar el paso de la actividad pública a un lugar de refugio.',
    interior: 'La intimidad permite que aparezcan sonidos más suaves. El silencio también se diseña.'
  };
  const settings = { calle: [1500, .075, .009], umbral: [650, .035, .003], interior: [220, .012, .0006] };
  let zone = 'calle', audio = null, nodes = null, stopTimer = null, generation = 0;
  const toggle = find('[data-sound-toggle]');
  const soundStatus = find('[data-sound-status]');
  function soundState(playing, message) {
    toggle.setAttribute('aria-pressed', String(playing));
    toggle.querySelector('span').textContent = playing ? 'Detener escucha' : 'Escuchar atmósfera';
    find('.phi-sound-wave').classList.toggle('is-playing', playing);
    soundStatus.textContent = message;
  }
  function stopAudio(message = 'Audio detenido. Puedes volver a escuchar cuando quieras.') {
    generation++;
    clearTimeout(stopTimer);
    if (nodes) {
      nodes.noise.stop(); nodes.tone.stop();
      nodes.noise.disconnect(); nodes.tone.disconnect(); nodes = null;
    }
    if (audio && audio.state === 'running') audio.suspend().catch(() => {});
    soundState(false, message);
  }
  function updateAudio() {
    if (!nodes || !audio) return;
    const [cutoff, volume, tone] = settings[zone];
    nodes.filter.frequency.setTargetAtTime(cutoff, audio.currentTime, .2);
    nodes.gain.gain.setTargetAtTime(volume, audio.currentTime, .2);
    nodes.toneGain.gain.setTargetAtTime(tone, audio.currentTime, .2);
  }
  function setSoundZone(value) {
    zone = value;
    pressed('button[data-sound-zone]', value, 'soundZone');
    find('[data-sound-reading]').textContent = soundCopy[value];
    updateAudio();
    if (nodes) soundStatus.textContent = `Escuchando ${zone}. Interpretación sonora ilustrativa.`;
  }
  all('button[data-sound-zone]').forEach(button => button.addEventListener('click', () => setSoundZone(button.dataset.soundZone)));
  toggle.addEventListener('click', async () => {
    if (toggle.getAttribute('aria-pressed') === 'true') { stopAudio(); return; }
    const Audio = window.AudioContext || window.webkitAudioContext;
    if (!Audio) { soundStatus.textContent = 'La escucha no está disponible en este navegador. Puedes explorar la explicación de cada ambiente.'; return; }
    const current = ++generation;
    soundState(true, 'Preparando la escucha…');
    try {
      if (!audio || audio.state === 'closed') audio = new Audio();
      await audio.resume();
      if (current !== generation) return;
      const buffer = audio.createBuffer(1, audio.sampleRate * 2, audio.sampleRate);
      const samples = buffer.getChannelData(0);
      let previous = 0;
      for (let i = 0; i < samples.length; i++) { previous = (previous + (Math.random() * 2 - 1) * .035) / 1.035; samples[i] = previous * 4; }
      const noise = audio.createBufferSource(); noise.buffer = buffer; noise.loop = true;
      const filter = audio.createBiquadFilter(); filter.type = 'lowpass';
      const gain = audio.createGain(); gain.gain.value = 0;
      const tone = audio.createOscillator(); tone.type = 'sine'; tone.frequency.value = 110;
      const toneGain = audio.createGain(); toneGain.gain.value = 0;
      noise.connect(filter).connect(gain).connect(audio.destination);
      tone.connect(toneGain).connect(audio.destination);
      nodes = { noise, filter, gain, tone, toneGain }; updateAudio(); noise.start(); tone.start();
      soundState(true, `Escuchando ${zone}. Interpretación sonora ilustrativa.`);
      stopTimer = setTimeout(() => stopAudio('Escucha finalizada. Explora otra transición o vuelve a escuchar.'), 8000);
    } catch {
      stopAudio('No se pudo activar el audio. La explicación visual sigue disponible.');
    }
  });
  document.addEventListener('visibilitychange', () => { if (document.hidden && (nodes || toggle.getAttribute('aria-pressed') === 'true')) stopAudio(); });
  window.addEventListener('pagehide', () => { stopAudio(); if (audio) audio.close().catch(() => {}); });
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(entries => { if (!entries[0].isIntersecting && (nodes || toggle.getAttribute('aria-pressed') === 'true')) stopAudio(); }).observe(find('#habitar'));
  }

  const chapters = all('[data-phi-chapter]');
  const nav = all('.phi-chapter-links a');
  let queued = false;
  function updateProgress() {
    queued = false;
    const top = root.getBoundingClientRect().top;
    const distance = root.offsetHeight - window.innerHeight;
    const progress = Math.min(1, Math.max(0, -top / Math.max(1, distance)));
    find('.phi-progress span').style.transform = `scaleX(${progress})`;
    const focusLine = window.innerHeight * .38;
    let active = chapters[0];
    chapters.forEach(chapter => { if (chapter.getBoundingClientRect().top <= focusLine) active = chapter; });
    nav.forEach(anchor => {
      if (anchor.hash === `#${active.id}`) anchor.setAttribute('aria-current', 'location');
      else anchor.removeAttribute('aria-current');
    });
  }
  window.addEventListener('scroll', () => { if (!queued) { queued = true; requestAnimationFrame(updateProgress); } }, { passive: true });
  window.addEventListener('resize', updateProgress);
  all('.phi-depth').forEach(details => details.addEventListener('toggle', () => { updateProgress(); if (window.ScrollTrigger) window.ScrollTrigger.refresh(); }));
  updateProgress();
  // Preserve direct chapter links after fonts and scroll animation measurements settle.
  if (window.location?.hash) {
    window.addEventListener('load', () => Promise.resolve(document.fonts?.ready).then(() => {
      requestAnimationFrame(() => {
        const target = chapters.find(chapter => `#${chapter.id}` === window.location.hash);
        if (target) target.scrollIntoView({ block: 'start', behavior: 'instant' });
      });
    }), { once: true });
  }

  if (window.gsap && window.ScrollTrigger) {
    gsap.registerPlugin(ScrollTrigger);
    const media = gsap.matchMedia();
    media.add('(prefers-reduced-motion: no-preference)', () => {
      gsap.fromTo('.phi-page .hero>img', { scale: 1.04 }, { scale: 1.12, yPercent: 7, ease: 'none', scrollTrigger: { trigger: '.phi-page .hero', start: 'top top', end: 'bottom top', scrub: 1 } });
      all('.phi-image-reveal').forEach(image => {
        gsap.from(image, { clipPath: 'inset(12% 0 10% 0)', y: 25, duration: 1.2, ease: 'power2.out', scrollTrigger: { trigger: image, start: 'top 88%', once: true } });
      });
      all('.phi-section h2').forEach(title => {
        gsap.from(title, { y: 25, opacity: .25, duration: 1, ease: 'power2.out', scrollTrigger: { trigger: title, start: 'top 90%', once: true } });
      });
      const path = find('.phi-purpose-line path');
      const length = path.getTotalLength();
      gsap.fromTo(path, { strokeDasharray: length, strokeDashoffset: length }, { strokeDashoffset: 0, ease: 'none', scrollTrigger: { trigger: '.phi-purpose', start: 'top 65%', end: 'bottom 65%', scrub: .5 } });
      gsap.to('.phi-route-line', { strokeDashoffset: -60, ease: 'none', scrollTrigger: { trigger: '#ciudad', start: 'top bottom', end: 'bottom top', scrub: 1 } });
      return () => {};
    });
    document.fonts.ready.then(() => ScrollTrigger.refresh());
  }
})();
