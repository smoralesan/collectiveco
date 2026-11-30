(function () {
  window.CollectiveAtlas = {
    mount: function (root, configPromise) {
      var container = root.querySelector('[data-contact-map]');
      var atlas = JSON.parse(root.querySelector('[data-contact-atlas]').textContent);
      var state = root.querySelector('[data-map-state]');
      var note = root.querySelector('[data-map-selection-note]');
      var filters = Array.from(root.querySelectorAll('[data-city-filter]'));
      var groups = Array.from(root.querySelectorAll('[data-city-group]'));
      var rows = Array.from(root.querySelectorAll('[data-atlas-project]'));
      var projects = atlas.projects;
      var located = projects.filter(function (p) {
        return Array.isArray(p.coords) && p.coords.length === 2 && p.coords.every(Number.isFinite);
      });
      var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      var map, popup, ready = false, activeCity = 'all', queuedProject = null;
      var sdk = window.mapboxgl;

      function collection(items) {
        return { type: 'FeatureCollection', features: items.map(function (p) {
          return { type: 'Feature', geometry: { type: 'Point', coordinates: p.coords },
            properties: { id: p.id, name: p.name, city: p.city } };
        }) };
      }
      function subset() {
        return located.filter(function (p) { return activeCity === 'all' || p.city === activeCity; });
      }
      function closePopup() { if (popup) popup.remove(); }
      function fail(message) {
        state.hidden = false;
        state.classList.add('is-error');
        state.querySelector('p').textContent = message + ' Las direcciones y enlaces de Google Maps siguen disponibles en la lista.';
      }
      function fit(items) {
        if (!items.length) return;
        if (items.length === 1) {
          map.flyTo({ center: items[0].coords, zoom: 15.5, duration: reduce ? 0 : 900 });
        } else {
          var bounds = new sdk.LngLatBounds();
          items.forEach(function (p) { bounds.extend(p.coords); });
          map.fitBounds(bounds, { padding: { top: 90, bottom: 75, left: 55, right: 55 },
            maxZoom: 14.5, duration: reduce ? 0 : 1000 });
        }
      }
      function selectCity(id) {
        activeCity = id; queuedProject = null;
        closePopup();
        filters.forEach(function (button) { button.setAttribute('aria-pressed', String(button.dataset.cityFilter === id)); });
        groups.forEach(function (group) { group.classList.toggle('is-dimmed', id !== 'all' && group.dataset.cityGroup !== id); });
        rows.forEach(function (row) { row.classList.remove('is-active'); });
        var items = subset();
        var pending = projects.filter(function (p) { return !p.coords && (id === 'all' || p.city === id); });
        note.textContent = items.length + (items.length === 1 ? ' ubicación en el mapa.' : ' ubicaciones en el mapa.') +
          (pending.length ? ' Pendiente de confirmación: ' + pending.map(function (p) { return p.name; }).join(', ') + '.' : ' Selecciona un marcador para ver el edificio.');
        if (ready) { map.getSource('collective-projects').setData(collection(items)); fit(items); }
      }
      function link(url, text) {
        var a = document.createElement('a');
        a.href = url; a.textContent = text;
        return a;
      }
      function focusProject(id) {
        var project = located.find(function (p) { return p.id === id; });
        if (!project) return;
        if (activeCity !== project.city) selectCity(project.city);
        rows.forEach(function (row) { row.classList.toggle('is-active', row.dataset.atlasProject === id); });
        note.textContent = project.name + ' · ' + project.address;
        if (!ready) { queuedProject = id; return; }
        closePopup();
        var content = document.createElement('div'); content.className = 'cx-pop';
        var title = document.createElement('h3'); title.textContent = project.name;
        var meta = document.createElement('small'); meta.textContent = project.meta;
        var address = document.createElement('p'); address.textContent = project.address;
        var source = document.createElement('small');
        source.textContent = project.sourceType === 'user_confirmed' ? 'Ubicación confirmada del proyecto' : 'Ubicación consultada en Google Maps';
        var links = document.createElement('div'); links.className = 'cx-pop-links';
        links.appendChild(link(project.href, 'Ver proyecto'));
        var google = link(project.mapsUrl, 'Google Maps ↗');
        google.target = '_blank'; google.rel = 'noopener noreferrer';
        google.setAttribute('aria-label', 'Ver ' + project.name + ' en Google Maps (nueva pestaña)');
        links.appendChild(google);
        content.append(title, meta, address, source, links);
        popup = new sdk.Popup({ offset: 18, maxWidth: '300px', focusAfterOpen: false })
          .setLngLat(project.coords).setDOMContent(content).addTo(map);
        map.flyTo({ center: project.coords, zoom: 16, duration: reduce ? 0 : 1000 });
      }

      filters.forEach(function (button) { button.addEventListener('click', function () { selectCity(button.dataset.cityFilter); }); });
      root.querySelectorAll('[data-project-focus]').forEach(function (button) {
        button.addEventListener('click', function () { focusProject(button.dataset.projectFocus); });
      });
      selectCity('all');
      Promise.resolve(configPromise).then(function (config) {
        if (!sdk || (sdk.supported && !sdk.supported())) { fail('Tu navegador no puede mostrar el mapa interactivo.'); return; }
        if (!config.mapboxToken) { fail('El mapa no está disponible en este momento.'); return; }
        map = new sdk.Map({ container: container, accessToken: config.mapboxToken,
          style: 'mapbox://styles/mapbox/light-v11', center: [-74.07, 4.67], zoom: 10,
          cooperativeGestures: true, attributionControl: true });
        map.addControl(new sdk.NavigationControl({ showCompass: false }), 'top-right');
        map.on('error', function () { if (!ready) fail('No pudimos cargar el mapa.'); });
        map.on('load', function () {
          map.addSource('collective-projects', { type: 'geojson', data: collection(subset()),
            cluster: true, clusterRadius: 36, clusterMaxZoom: 13 });
          map.addLayer({ id: 'project-clusters', type: 'circle', source: 'collective-projects',
            filter: ['has', 'point_count'], paint: {
              'circle-color': '#1e352b', 'circle-radius': 21, 'circle-stroke-color': '#f5f2e9', 'circle-stroke-width': 2,
            } });
          map.addLayer({ id: 'project-counts', type: 'symbol', source: 'collective-projects',
            filter: ['has', 'point_count'], layout: { 'text-field': ['get', 'point_count_abbreviated'], 'text-size': 13 },
            paint: { 'text-color': '#f5f2e9' } });
          map.addLayer({ id: 'project-points', type: 'circle', source: 'collective-projects',
            filter: ['!', ['has', 'point_count']], paint: {
              'circle-color': '#1e352b', 'circle-radius': 9, 'circle-stroke-color': '#f5f2e9', 'circle-stroke-width': 3,
            } });
          map.addLayer({ id: 'project-names', type: 'symbol', source: 'collective-projects',
            filter: ['!', ['has', 'point_count']], layout: {
              'text-field': ['get', 'name'], 'text-size': 12, 'text-offset': [0, 1.4], 'text-anchor': 'top',
            }, paint: { 'text-color': '#1e352b', 'text-halo-color': '#faf8f1', 'text-halo-width': 2 } });
          map.on('click', 'project-clusters', function (event) {
            var feature = event.features && event.features[0];
            if (!feature) return;
            map.getSource('collective-projects').getClusterExpansionZoom(feature.properties.cluster_id, function (error, zoom) {
              if (!error) map.easeTo({ center: feature.geometry.coordinates, zoom: zoom, duration: reduce ? 0 : 700 });
            });
          });
          map.on('click', 'project-points', function (event) {
            if (event.features && event.features[0]) focusProject(event.features[0].properties.id);
          });
          ['project-clusters', 'project-points'].forEach(function (layer) {
            map.on('mouseenter', layer, function () { map.getCanvas().style.cursor = 'pointer'; });
            map.on('mouseleave', layer, function () { map.getCanvas().style.cursor = ''; });
          });
          ready = true; state.hidden = true;
          var selected = queuedProject;
          fit(subset());
          if (selected) focusProject(selected);
        });
      }).catch(function () { fail('No pudimos cargar el mapa en este momento.'); });
    },
  };
})();
