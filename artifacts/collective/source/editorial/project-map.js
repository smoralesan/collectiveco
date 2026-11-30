(() => {
  document.querySelectorAll('[data-project-map]').forEach(root => {
    const canvas = root.querySelector('[data-map-canvas]');
    const status = root.querySelector('[data-map-status]');
    const reset = root.querySelector('[data-map-reset]');
    // Mapbox expects longitude first; the confirmed coordinates are stored explicitly.
    const center = [Number(root.dataset.longitude), Number(root.dataset.latitude)];
    const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    let map;
    let ready = false;
    let started = false;
    function fail(message) {
      status.textContent = message + ' Puedes consultar las coordenadas del proyecto arriba.';
      status.hidden = false;
    }
    reset.addEventListener('click', () => {
      if (ready) map.flyTo({ center, zoom: 15.5, duration: reduce ? 0 : 1000 });
    });
    async function start() {
      if (started) return;
      started = true;
      try {
        if (!Number.isFinite(center[0]) || !Number.isFinite(center[1])) throw new Error('coordinates');
        if (!window.mapboxgl || !window.mapboxgl.supported()) {
          fail('Tu navegador no puede mostrar el mapa interactivo.'); return;
        }
        const response = await fetch(root.dataset.mapConfig, { credentials: 'same-origin', signal: AbortSignal.timeout(15000) });
        if (!response.ok) throw new Error('configuration');
        const config = await response.json();
        if (!config.mapboxToken) throw new Error('configuration');
        const sdk = window.mapboxgl;
        map = new sdk.Map({
          accessToken: config.mapboxToken, container: canvas,
          style: 'mapbox://styles/mapbox/light-v11', center, zoom: 15.5,
          cooperativeGestures: true, attributionControl: true,
        });
        map.addControl(new sdk.NavigationControl({ showCompass: false }), 'top-right');
        map.on('error', () => { if (!ready) fail('No pudimos cargar el mapa en este momento.'); });
        map.on('load', () => {
          ready = true;
          status.hidden = true;
          reset.disabled = false;
          const popup = document.createElement('div');
          const title = document.createElement('strong');
          title.textContent = root.dataset.projectName;
          const description = document.createElement('p');
          description.textContent = root.dataset.projectDescription;
          popup.append(title, description);
          new sdk.Marker({ color: '#1e352b' }).setLngLat(center)
            .setPopup(new sdk.Popup({ offset: 25 }).setDOMContent(popup)).addTo(map).togglePopup();
          map.resize();
        });
      } catch {
        fail('No pudimos cargar el mapa en este momento.');
      }
    }
    if ('IntersectionObserver' in window) {
      const observer = new IntersectionObserver(entries => {
        if (entries.some(entry => entry.isIntersecting)) {
          observer.disconnect(); start();
        }
      }, { rootMargin: '240px' });
      observer.observe(root);
    } else start();
  });
})();
