(function () {
  const data = window.DRON_MAP;
  const container = document.getElementById('airspaceMap');
  if (!data || !container || !window.L) return;

  const map = L.map(container, {zoomControl: false, scrollWheelZoom: true});
  L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {
    maxZoom: 18,
    attribution: 'Tiles &copy; Esri — Source: Esri, Maxar, Earthstar Geographics, and the GIS User Community'
  }).addTo(map);
  L.control.zoom({position: 'topright'}).addTo(map);
  L.control.scale({imperial: false, position: 'bottomright'}).addTo(map);
  map.attributionControl.setPrefix('<a href="https://leafletjs.com" title="A JavaScript library for interactive maps">Leaflet</a>');
  map.attributionControl.addAttribution('Granica: Natural Earth · Zone: CAD KMZ 11.10.2021');

  const esc = (value) => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  let boundaryLayer = null;
  if (data.boundary) {
    boundaryLayer = L.geoJSON(data.boundary, {
      interactive: false,
      style: {color: '#F7FAF4', weight: 2.2, fillOpacity: 0}
    }).addTo(map);
  }
  const countryLabel = (lat, lng, text, className) => {
    const width = text.length > 12 ? 190 : 100;
    return L.marker([lat, lng], {
      interactive: false,
      keyboard: false,
      icon: L.divIcon({className: 'map-country-label ' + (className || ''), html: '<span>' + text + '</span>', iconSize: [width, 24], iconAnchor: [width / 2, 12]}),
      zIndexOffset: 1000
    }).addTo(map);
  };
  const norm = (value) => String(value ?? '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  const layerOrder = Object.keys(data.layers).sort((a, b) => data.layers[a].order - data.layers[b].order);
  const defaultLayers = new Set(['zone', 'radius5', 'airport', 'airspace']);
  const groups = {};
  const featureLayers = {};
  const featureMeta = {};

  function styleFor(layer) {
    switch (layer) {
      case 'zone': return {color: '#B94A27', weight: 2, fillColor: '#E9B7A8', fillOpacity: .28, dashArray: '7 4'};
      case 'radius5': return {color: '#9A7A22', weight: 1.5, fillColor: '#F3E4B8', fillOpacity: .12};
      case 'radius1_5': return {color: '#9A7A22', weight: 1.2, dashArray: '4 4', fill: false};
      case 'ctr': return {color: '#1D6F6A', weight: 1.3, fillColor: '#CFE3DE', fillOpacity: .12};
      default: return {color: '#536B6F', weight: 1, fillColor: '#EAF0E9', fillOpacity: .1};
    }
  }

  function pointToLayer(feature, latlng) {
    const layer = feature.properties.layer;
    if (layer === 'airport') {
      return L.circleMarker(latlng, {radius: 5.5, color: '#0B3B39', weight: 2.4, fillColor: '#FFFFFF', fillOpacity: 1, className: 'map-dot'});
    }
    if (layer === 'airspace') {
      return L.circleMarker(latlng, {radius: 4.2, color: '#0B3B39', weight: 1.8, fillColor: '#FFFFFF', fillOpacity: .96, dashArray: '2 2', className: 'map-dot'});
    }
    return L.circleMarker(latlng, {radius: 4.2, color: '#0B3B39', weight: 1.8, fillColor: '#FFFFFF', fillOpacity: 1, className: 'map-dot'});
  }

  function popupFor(p) {
    let note = '';
    if (p.layer === 'zone') note = 'Uslovno zabranjena zona. Za let proveri AIP i NOTAM.';
    else if (p.layer === 'radius5') note = 'Krug od 5 km od referentne tačke aerodroma.';
    else if (p.layer === 'radius1_5') note = 'Krug od 1,5 km od referentne tačke aerodroma.';
    else if (p.layer === 'ctr') note = 'Kontrolisana zona vazdušnog prostora.';
    else if (p.layer === 'airport') note = 'Aerodrom ili referentna tačka aerodroma.';
    else if (p.layer === 'airspace') note = 'Oznaka klase vazdušnog prostora iz KMZ izdanja.';
    return `<div class="map-popup"><strong>${esc(p.name)}</strong><span>${esc(data.layers[p.layer]?.label || '')}</span><p>${esc(note)}</p></div>`;
  }

  layerOrder.forEach(key => {
    groups[key] = L.layerGroup();
  });

  data.features.forEach(feature => {
    const p = feature.properties;
    const isPoint = feature.geometry.type === 'Point' || feature.geometry.type === 'MultiPoint';
    const layer = L.geoJSON(feature, {
      style: isPoint ? undefined : () => styleFor(p.layer),
      pointToLayer
    });
    layer.bindPopup(popupFor(p));
    if (p.layer === 'zone') {
      const dir = p.code === 'LYR-10' ? 'top' : p.code === 'LYR-12' ? 'bottom' : 'center';
      layer.bindTooltip(esc(p.code || p.name), {permanent: true, direction: dir, className: 'zone-tooltip'});
    }
    layer.addTo(groups[p.layer]);
    featureLayers[p.id] = layer;
    featureMeta[p.id] = feature;
  });

  if (boundaryLayer) map.fitBounds(boundaryLayer.getBounds(), {padding: [26, 26], maxZoom: 7});
  else map.setView([44.05, 20.8], 7);

  countryLabel(44.28, 20.68, 'Srbija', '');
  countryLabel(42.62, 20.88, 'Kosovo i Metohija', 'region');

  layerOrder.forEach(key => {
    if (defaultLayers.has(key)) groups[key].addTo(map);
  });

  const layerControls = document.getElementById('layerControls');
  layerControls.innerHTML = layerOrder.map(key => {
    const meta = data.layers[key];
    const count = data.features.filter(f => f.properties.layer === key).length;
    const checked = defaultLayers.has(key) ? ' checked' : '';
    return `<label class="layer-row"><input type="checkbox" data-layer-toggle="${esc(key)}"${checked}><i class="layer-swatch" style="background:${esc(meta.color)}"></i><span>${esc(meta.label)}</span><span class="layer-count">${count}</span></label>`;
  }).join('');

  layerControls.querySelectorAll('[data-layer-toggle]').forEach(input => {
    input.addEventListener('change', () => {
      const key = input.dataset.layerToggle;
      if (input.checked) groups[key].addTo(map);
      else map.removeLayer(groups[key]);
    });
  });

  const list = document.getElementById('featureList');
  list.innerHTML = data.features.map(f => {
    const p = f.properties;
    return `<button type="button" data-feature="${esc(p.id)}"><i class="dot" style="background:${esc(data.layers[p.layer]?.color || '#536B6F')}"></i><span class="ft">${esc(p.name)}</span></button>`;
  }).join('');

  const search = document.getElementById('mapSearch');
  const listCount = document.getElementById('mapListCount');

  function filterList() {
    const needle = norm(search.value);
    let shown = 0;
    list.querySelectorAll('button').forEach(button => {
      const text = norm(button.textContent);
      const show = !needle || text.includes(needle);
      button.hidden = !show;
      if (show) shown++;
    });
    listCount.textContent = `${shown} / ${data.features.length}`;
  }

  function ensureLayerVisible(layerKey) {
    const input = layerControls.querySelector(`[data-layer-toggle="${CSS.escape(layerKey)}"]`);
    if (input && !input.checked) {
      input.checked = true;
      groups[layerKey].addTo(map);
    }
  }

  function flyToFeature(id) {
    const layer = featureLayers[id];
    const feature = featureMeta[id];
    if (!layer || !feature) return;
    ensureLayerVisible(feature.properties.layer);
    if (layer.getBounds && layer.getBounds().isValid()) {
      map.flyToBounds(layer.getBounds().pad(.18), {maxZoom: 13, duration: .7});
    } else if (layer.getLatLng) {
      map.flyTo(layer.getLatLng(), 12, {duration: .7});
    }
    layer.openPopup();
    list.querySelectorAll('button').forEach(b => b.classList.toggle('active', b.dataset.feature === id));
  }

  list.addEventListener('click', (event) => {
    const button = event.target.closest('[data-feature]');
    if (button) flyToFeature(button.dataset.feature);
  });
  search.addEventListener('input', filterList);
  document.getElementById('mapFit').addEventListener('click', () => {
    let bounds = L.latLngBounds([]);
    if (boundaryLayer) bounds.extend(boundaryLayer.getBounds());
    layerOrder.forEach(key => {
      if (!map.hasLayer(groups[key])) return;
      groups[key].eachLayer(layer => {
        if (layer.getBounds && layer.getBounds().isValid()) bounds.extend(layer.getBounds());
        else if (layer.getLatLng) bounds.extend(layer.getLatLng());
      });
    });
    if (bounds.isValid()) map.flyToBounds(bounds.pad(.04), {duration: .6});
  });

  filterList();
  window.airspaceMap = map;
  map.whenReady(() => {
    map.invalidateSize();
    let bounds = L.latLngBounds([]);
    if (boundaryLayer) bounds.extend(boundaryLayer.getBounds());
    layerOrder.forEach(key => {
      if (!defaultLayers.has(key)) return;
      groups[key].eachLayer(layer => {
        if (layer.getBounds && layer.getBounds().isValid()) bounds.extend(layer.getBounds());
        else if (layer.getLatLng) bounds.extend(layer.getLatLng());
      });
    });
    if (bounds.isValid()) map.fitBounds(bounds.pad(.04));
    setTimeout(() => { map.invalidateSize(); if (bounds.isValid()) map.fitBounds(bounds.pad(.04)); }, 250);
  });
})();
