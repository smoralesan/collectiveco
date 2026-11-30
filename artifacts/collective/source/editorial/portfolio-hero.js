(() => {
  const root = document.querySelector('.portfolio-hero');
  if (!root) return;
  const slides = [...root.querySelectorAll('[data-portfolio-slide]')];
  if (slides.length < 2) return;
  const get = selector => root.querySelector(selector);
  const controls = get('.portfolio-controls'), dots = [...root.querySelectorAll('[data-portfolio-dot]')];
  const play = get('[data-portfolio-play]'), status = get('[data-portfolio-status]');
  const project = get('[data-portfolio-project]'), name = get('[data-portfolio-name]');
  const meta = get('[data-portfolio-meta]'), count = get('[data-portfolio-count]');
  const credit = get('.image-credit'), motion = matchMedia('(prefers-reduced-motion: reduce)');
  const jobs = new WeakMap();
  let current = 0, requested = 0, revision = 0, timer;
  let paused = motion.matches, hovered = false, focusSuspended = false, visible = true;

  function load(image) {
    if (image.complete && image.naturalWidth > 0) return Promise.resolve(true);
    if (jobs.has(image)) return jobs.get(image);
    const job = new Promise(resolve => {
      let settled = false;
      const timeout = setTimeout(() => finish(false), 15000);
      function finish(ok) {
        if (settled) return;
        settled = true;
        clearTimeout(timeout);
        image.removeEventListener('load', loaded);
        image.removeEventListener('error', failed);
        resolve(ok);
      }
      const loaded = () => finish(image.naturalWidth > 0), failed = () => finish(false);
      image.addEventListener('load', loaded);
      image.addEventListener('error', failed);
      if (image.dataset.src) image.src = image.dataset.src;
      if (image.complete) finish(image.naturalWidth > 0);
    });
    jobs.set(image, job);
    job.then(ok => { if (!ok && jobs.get(image) === job) jobs.delete(image); });
    return job;
  }
  function stop() { clearTimeout(timer); }
  function schedule() {
    stop();
    if (!paused && !hovered && !focusSuspended && visible && !document.hidden) {
      timer = setTimeout(() => show(current + 1, false), 10000);
    }
  }
  function setPaused(value) {
    paused = value;
    play.classList.toggle('is-paused', paused);
    play.setAttribute('aria-pressed', String(paused));
    play.setAttribute('aria-label', paused ? 'Reproducir presentación' : 'Pausar presentación');
    schedule();
  }
  async function show(index, manual) {
    stop();
    const ticket = ++revision;
    requested = (index + slides.length) % slides.length;
    const target = requested;
    if (manual) setPaused(true);
    if (target === current) { status.textContent = ''; schedule(); return; }
    if (manual) status.textContent = 'Cargando imagen…';
    const ready = await load(slides[target].querySelector('img'));
    if (ticket !== revision) return;
    if (!ready) {
      requested = current;
      setPaused(true);
      status.textContent = 'No se pudo cargar la imagen. Puedes elegir otro proyecto o reintentar.';
      return;
    }
    current = target;
    slides.forEach((slide, i) => {
      slide.classList.toggle('is-active', i === current);
      slide.setAttribute('aria-hidden', String(i !== current));
      dots[i].setAttribute('aria-pressed', String(i === current));
    });
    const data = slides[current].dataset;
    project.href = data.projectUrl;
    name.textContent = data.projectName;
    meta.textContent = data.projectMeta;
    if (credit) credit.textContent = data.credit;
    count.textContent = String(current + 1).padStart(2, '0') + ' / ' + String(slides.length).padStart(2, '0');
    status.textContent = manual ? data.projectName + ', ' + data.projectMeta + '. Imagen ' + (current + 1) + ' de ' + slides.length + '.' : '';
    load(slides[(current + 1) % slides.length].querySelector('img'));
    schedule();
  }
  get('[data-portfolio-prev]').addEventListener('click', () => show(requested - 1, true));
  get('[data-portfolio-next]').addEventListener('click', () => show(requested + 1, true));
  dots.forEach((dot, i) => dot.addEventListener('click', () => show(i, true)));
  play.addEventListener('click', () => {
    ++revision; requested = current; status.textContent = '';
    focusSuspended = false; setPaused(!paused);
  });
  controls.addEventListener('keydown', event => {
    if (!['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(event.key)) return;
    event.preventDefault();
    show(event.key === 'Home' ? 0 : event.key === 'End' ? slides.length - 1 : requested + (event.key === 'ArrowRight' ? 1 : -1), true);
  });
  root.addEventListener('mouseenter', () => { hovered = true; stop(); });
  root.addEventListener('mouseleave', () => { hovered = false; schedule(); });
  root.addEventListener('focusin', () => { focusSuspended = true; stop(); });
  root.addEventListener('focusout', event => { if (!root.contains(event.relatedTarget)) { focusSuspended = false; schedule(); } });
  document.addEventListener('visibilitychange', schedule);
  window.addEventListener('pageshow', schedule);
  motion.addEventListener('change', () => { if (motion.matches) setPaused(true); });
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(entries => { visible = entries[0].isIntersecting; schedule(); }, { threshold: 0.05 }).observe(root);
  }
  controls.hidden = false;
  setPaused(paused);
  load(slides[1].querySelector('img'));
})();
