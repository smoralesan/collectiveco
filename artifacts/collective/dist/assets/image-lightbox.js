(() => {
  const images = Array.from(document.querySelectorAll('figure img')).filter(image =>
    image.alt && !image.closest('a,button,[role="button"],[aria-hidden="true"],[hidden]'));
  if (!images.length) return;

  const make = (tag, className, text) => {
    const element = document.createElement(tag);
    element.className = className;
    if (text) element.textContent = text;
    return element;
  };
  const dialog = make('dialog', 'clb-dialog');
  dialog.id = 'collective-image-lightbox';
  dialog.setAttribute('aria-labelledby', 'clb-title');
  const supported = typeof dialog.showModal === 'function';
  const items = images.map(image => {
    const source = image.dataset.lightboxSrc || image.src;
    const caption = image.closest('figure').querySelector('figcaption')?.textContent.trim() || image.alt;
    const trigger = make(supported ? 'button' : 'a', 'clb-trigger');
    trigger.setAttribute('aria-label', 'Ampliar imagen: ' + caption);
    if (supported) {
      trigger.type = 'button';
      trigger.setAttribute('aria-haspopup', 'dialog');
      trigger.setAttribute('aria-controls', dialog.id);
    } else {
      trigger.href = source;
      trigger.target = '_blank';
      trigger.rel = 'noopener noreferrer';
    }
    image.parentNode.insertBefore(trigger, image);
    trigger.appendChild(image);
    const hint = make('span', 'clb-expand', 'Ampliar ↗');
    hint.setAttribute('aria-hidden', 'true');
    trigger.appendChild(hint);
    return { source, caption, alt: image.alt, trigger };
  });
  if (!supported) return;

  const top = make('div', 'clb-top');
  const title = make('h2', 'clb-title', 'Galería de imágenes');
  title.id = 'clb-title';
  const counter = make('span', 'clb-counter');
  counter.setAttribute('aria-live', 'polite');
  counter.setAttribute('aria-atomic', 'true');
  const close = make('button', 'clb-close', 'Cerrar ×');
  close.type = 'button';
  close.setAttribute('aria-label', 'Cerrar galería');
  top.append(title, counter, close);
  const viewer = make('div', items.length < 2 ? 'clb-viewer clb-single' : 'clb-viewer');
  const previous = make('button', 'clb-arrow', '‹');
  previous.type = 'button';
  previous.setAttribute('aria-label', 'Imagen anterior');
  const stage = make('div', 'clb-stage');
  const message = make('p', 'clb-message');
  message.setAttribute('role', 'status');
  const next = make('button', 'clb-arrow', '›');
  next.type = 'button';
  next.setAttribute('aria-label', 'Imagen siguiente');
  previous.hidden = next.hidden = items.length < 2;
  viewer.append(previous, stage, next);
  const bottom = make('div', 'clb-bottom');
  const caption = make('p', 'clb-caption');
  const original = make('a', 'clb-original', 'Abrir imagen original ↗');
  original.target = '_blank';
  original.rel = 'noopener noreferrer';
  original.setAttribute('aria-label', 'Abrir imagen original en una nueva pestaña');
  bottom.append(caption, original);
  dialog.append(top, viewer, bottom);
  document.body.appendChild(dialog);

  let index = 0, opener = null, request = 0;
  const restricted = () => document.documentElement.hasAttribute('data-mobile-restricted') &&
    window.matchMedia('(max-width:700px),(max-height:500px) and (pointer:coarse)').matches;
  function show(position) {
    index = (position + items.length) % items.length;
    const item = items[index], ticket = ++request;
    counter.textContent = `Imagen ${index + 1} de ${items.length}`;
    caption.textContent = item.caption;
    original.href = item.source;
    message.textContent = 'Cargando imagen…';
    message.hidden = false;
    const photo = make('img', 'clb-photo');
    photo.alt = item.alt;
    photo.hidden = true;
    photo.decoding = 'async';
    photo.addEventListener('load', () => {
      if (ticket !== request) return;
      photo.hidden = false;
      message.hidden = true;
    });
    photo.addEventListener('error', () => {
      if (ticket !== request) return;
      message.hidden = false;
      message.textContent = 'No pudimos cargar esta imagen. Puedes abrir el archivo original o pasar a la siguiente.';
    });
    stage.replaceChildren(message, photo);
    photo.src = item.source; // Original URL: no resizing, recompression or thumbnail substitution.
  }
  items.forEach((item, position) => item.trigger.addEventListener('click', () => {
    if (restricted()) return;
    opener = item.trigger;
    show(position);
    dialog.showModal();
    close.focus({ preventScroll: true });
    document.documentElement.classList.add('clb-is-open');
  }));
  const dismiss = () => { if (dialog.open) dialog.close(); };
  close.addEventListener('click', dismiss);
  previous.addEventListener('click', () => show(index - 1));
  next.addEventListener('click', () => show(index + 1));
  dialog.addEventListener('keydown', event => {
    if (event.key === 'ArrowRight' || event.key === 'ArrowLeft') {
      event.preventDefault();
      show(index + (event.key === 'ArrowRight' ? 1 : -1));
    }
  });
  dialog.addEventListener('click', event => {
    if (event.target === dialog || event.target === stage || event.target === viewer) dismiss();
  });
  // Native <dialog> handles Escape, focus trapping and making the background inert.
  dialog.addEventListener('close', () => {
    ++request;
    document.documentElement.classList.remove('clb-is-open');
    stage.replaceChildren();
    if (opener?.isConnected) opener.focus({ preventScroll: true });
  });
  window.addEventListener('resize', () => { if (restricted()) dismiss(); });
  window.addEventListener('pagehide', dismiss);
})();
