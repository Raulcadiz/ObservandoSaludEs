/* ============================================================
   MAP.JS — Mapa coroplético de España con Leaflet
   GeoJSON de comunidades autónomas (IGN / Natural Earth)
   ============================================================ */

let leafletMap = null;
let geojsonLayer = null;
let mapaData = [];
let indicadorActual = "fallecidos_dependencia";

const GEOJSON_URL = "https://raw.githubusercontent.com/codeforgermany/click_that_hood/main/public/data/spain-communities.geojson";

// Normalización de nombres CCAA entre el GeoJSON y la BD
const NORMALIZE_CCAA = {
  "Andalusia": "Andalucía",
  "Aragon": "Aragón",
  "Asturias": "Asturias",
  "Balearic Islands": "Baleares",
  "Canary Islands": "Canarias",
  "Cantabria": "Cantabria",
  "Castile and León": "Castilla y León",
  "Castile-La Mancha": "Castilla-La Mancha",
  "Catalonia": "Cataluña",
  "Extremadura": "Extremadura",
  "Galicia": "Galicia",
  "Community of Madrid": "Madrid",
  "Region of Murcia": "Murcia",
  "Navarre": "Navarra",
  "Basque Country": "País Vasco",
  "La Rioja": "La Rioja",
  "Valencian Community": "Valencia",
  "Ceuta": "Ceuta",
  "Melilla": "Melilla",
};

const INDICADORES = {
  fallecidos_dependencia: {
    label: "Fallecidos esperando dependencia",
    format: v => `${Number(v).toLocaleString("es-ES")} personas`,
    breaks: [500, 1500, 2500, 3500, 5000],
    colors: ["#fee2e2","#fca5a5","#f87171","#ef4444","#dc2626","#991b1b"],
  },
  tasa_fallecidos_100k: {
    label: "Tasa fallecidos por 100.000 hab.",
    format: v => `${Number(v).toFixed(1)} / 100k`,
    breaks: [20, 35, 50, 65, 80],
    colors: ["#fee2e2","#fca5a5","#f87171","#ef4444","#dc2626","#991b1b"],
  },
  personas_espera_cirugia: {
    label: "Personas en lista de espera quirúrgica",
    format: v => `${Number(v).toLocaleString("es-ES")} personas`,
    breaks: [30000, 80000, 150000, 250000, 400000],
    colors: ["#dbeafe","#93c5fd","#60a5fa","#3b82f6","#2563eb","#1d4ed8"],
  },
  gasto_conciertos_millones: {
    label: "Gasto en sanidad privada concertada (M€)",
    format: v => `${Number(v).toFixed(0)} M€`,
    breaks: [100, 300, 600, 1200, 2000],
    colors: ["#fef3c7","#fcd34d","#f59e0b","#d97706","#b45309","#92400e"],
  },
};

function getColor(value, indicador) {
  const ind = INDICADORES[indicador];
  if (!ind) return "#e2e8f0";
  const { breaks, colors } = ind;
  for (let i = 0; i < breaks.length; i++) {
    if (value <= breaks[i]) return colors[i];
  }
  return colors[colors.length - 1];
}

async function initMap(containerId, anyo = 2024) {
  if (leafletMap) {
    leafletMap.remove();
    leafletMap = null;
  }

  leafletMap = L.map(containerId, {
    center: [40.4, -3.7],
    zoom: 5.5,
    zoomControl: true,
    attributionControl: true,
  });

  L.tileLayer("https://{s}.basemaps.cartocdn.com/light_nolabels/{z}/{x}/{y}{r}.png", {
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> &copy; <a href="https://carto.com/">CARTO</a>',
    subdomains: "abcd",
    maxZoom: 18,
  }).addTo(leafletMap);

  // Cargar datos API
  try {
    mapaData = await api.mapa.resumen(anyo);
  } catch {
    console.warn("No se pudieron cargar datos del mapa");
  }

  // Cargar GeoJSON
  try {
    const resp = await fetch(GEOJSON_URL);
    const geojson = await resp.json();
    renderGeoJSON(geojson);
  } catch (e) {
    console.error("Error cargando GeoJSON:", e);
  }

  return leafletMap;
}

function renderGeoJSON(geojson) {
  if (geojsonLayer) geojsonLayer.remove();

  geojsonLayer = L.geoJSON(geojson, {
    style: feature => styleCCAA(feature),
    onEachFeature: onEachFeature,
  }).addTo(leafletMap);
}

function styleCCAA(feature) {
  const nombre = NORMALIZE_CCAA[feature.properties.name] || feature.properties.name;
  const dato = mapaData.find(d => d.comunidad === nombre);
  const valor = dato ? (dato[indicadorActual] || 0) : 0;

  return {
    fillColor: getColor(valor, indicadorActual),
    weight: 1,
    opacity: 1,
    color: "#fff",
    fillOpacity: 0.85,
  };
}

function onEachFeature(feature, layer) {
  const nombre = NORMALIZE_CCAA[feature.properties.name] || feature.properties.name;
  const dato = mapaData.find(d => d.comunidad === nombre);
  const ind = INDICADORES[indicadorActual];

  const valor = dato ? (dato[indicadorActual] || 0) : 0;
  const partido = dato ? dato.partido : "–";
  const badgeClass = `badge-${partido.split("/")[0]}`;

  layer.bindTooltip(
    `<div style="font-family:Inter,sans-serif;min-width:200px">
      <strong style="font-size:14px">${nombre}</strong>
      <span class="badge-partido ${badgeClass}" style="margin-left:8px">${partido}</span>
      <hr style="margin:6px 0;border-color:#e2e8f0">
      <div style="font-size:12px;color:#475569">${ind?.label || indicadorActual}</div>
      <div style="font-size:18px;font-weight:800;color:#1e293b">${ind ? ind.format(valor) : valor}</div>
      ${dato ? `
        <hr style="margin:6px 0;border-color:#e2e8f0">
        <div style="font-size:11px;color:#94a3b8">
          Fallecidos dep.: ${Number(dato.fallecidos_dependencia || 0).toLocaleString("es-ES")}<br>
          Espera cirugía: ${Number(dato.personas_espera_cirugia || 0).toLocaleString("es-ES")}<br>
          Conciertos: ${Number(dato.gasto_conciertos_millones || 0).toFixed(0)} M€
        </div>
      ` : ""}
    </div>`,
    { sticky: true, className: "map-tooltip" }
  );

  layer.on({
    mouseover: e => { e.target.setStyle({ weight: 3, color: "#1e293b" }); },
    mouseout: e => { geojsonLayer.resetStyle(e.target); },
  });
}

function cambiarIndicador(nuevoIndicador) {
  indicadorActual = nuevoIndicador;
  if (geojsonLayer) {
    geojsonLayer.setStyle(feature => styleCCAA(feature));
    // Actualizar tooltips
    geojsonLayer.eachLayer(layer => {
      if (layer.feature) onEachFeature(layer.feature, layer);
    });
  }
  actualizarLeyenda();
}

function actualizarLeyenda() {
  const el = document.getElementById("map-legend");
  if (!el) return;
  const ind = INDICADORES[indicadorActual];
  if (!ind) return;
  const { breaks, colors } = ind;
  el.innerHTML = colors.map((c, i) => {
    const desde = i === 0 ? 0 : breaks[i - 1];
    const hasta = i < breaks.length ? breaks[i] : "más";
    return `<div class="legend-item">
      <span class="legend-swatch" style="background:${c}"></span>
      <span>${Number(desde).toLocaleString("es-ES")} – ${typeof hasta === "number" ? Number(hasta).toLocaleString("es-ES") : hasta}</span>
    </div>`;
  }).join("");
}
