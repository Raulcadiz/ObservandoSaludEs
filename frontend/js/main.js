/* ============================================================
   MAIN.JS — Inicialización de cada página
   ============================================================ */

document.addEventListener("DOMContentLoaded", () => {
  setActiveNav();
  const page = getCurrentPage();

  if (page === "index")       initIndexPage();
  if (page === "dependencia") initDependenciaPage();
  if (page === "sanidad")     initSanidadPage();
  if (page === "contratos")   initContratosPage();
  if (page === "comparativa") initComparativaPage();
});

function getCurrentPage() {
  const path = window.location.pathname;
  if (path.includes("dependencia")) return "dependencia";
  if (path.includes("sanidad"))     return "sanidad";
  if (path.includes("contratos"))   return "contratos";
  if (path.includes("comparativa")) return "comparativa";
  return "index";
}

function setActiveNav() {
  const page = getCurrentPage();
  document.querySelectorAll(".main-nav a").forEach(a => {
    a.classList.remove("active");
    if (a.dataset.page === page) a.classList.add("active");
  });
}

/* ============================================================
   INDEX — Dashboard principal
   ============================================================ */
async function initIndexPage() {
  const anyo = 2024;

  // KPIs nacionales
  try {
    const [totales, conciertos] = await Promise.all([
      api.dependencia.totales(),
      api.sanidad.conciertos(),
    ]);

    const ultimo = totales.find(t => t.anyo === anyo) || totales.at(-1);
    const acumulado = totales.reduce((s, t) => s + (t.fallecidos_total || 0), 0);
    const concAnyo = conciertos.find(c => c.anyo === anyo) || conciertos.at(-1);

    setKPI("kpi-fallecidos", Number(acumulado).toLocaleString("es-ES"), "Total acumulado 2019–2024");
    setKPI("kpi-fallecidos-anyo", Number(ultimo?.fallecidos_total || 0).toLocaleString("es-ES"), `Solo en ${anyo}`);
    setKPI("kpi-conciertos", `${concAnyo?.total_conciertos_millones?.toFixed(0) || "–"} M€`, `Gasto en sanidad privada ${anyo}`);
    setKPI("kpi-privatizacion", `${concAnyo?.porcentaje_privatizacion?.toFixed(1) || "–"}%`, "Del gasto sanitario en privada");

    // Gráfico evolución fallecidos nacional
    const anyos = totales.map(t => t.anyo);
    const valores = totales.map(t => t.fallecidos_total);
    createLineChart("chart-fallecidos-nacional", "Fallecidos esperando dependencia", anyos, valores, {
      color: "#dc2626", fill: true,
    });

    // Gráfico conciertos
    const anyosC = conciertos.map(c => c.anyo);
    const concData = conciertos.map(c => c.total_conciertos_millones);
    const publData = conciertos.map(c => c.total_publico_millones);
    createGroupedBarChart("chart-conciertos-nacional",
      anyosC,
      [
        { label: "Gasto público sanitario (M€)", data: publData, color: "#2563eb" },
        { label: "Gasto en sanidad privada (M€)", data: concData, color: "#dc2626" },
      ],
    );
  } catch (e) {
    console.error("Error cargando KPIs:", e);
  }

  // Mapa
  try {
    await initMap("map", anyo);
    actualizarLeyenda();

    document.getElementById("indicador-select")?.addEventListener("change", e => {
      cambiarIndicador(e.target.value);
    });
    document.getElementById("anyo-mapa")?.addEventListener("change", async e => {
      mapaData = await api.mapa.resumen(parseInt(e.target.value));
      if (geojsonLayer) geojsonLayer.setStyle(f => styleCCAA(f));
    });
  } catch (e) {
    console.error("Error inicializando mapa:", e);
  }
}

/* ============================================================
   DEPENDENCIA
   ============================================================ */
async function initDependenciaPage() {
  try {
    const [ranking, totales] = await Promise.all([
      api.dependencia.ranking(2024),
      api.dependencia.totales(),
    ]);

    // KPIs
    const total2024 = totales.find(t => t.anyo === 2024);
    const acum = totales.reduce((s, t) => s + (t.fallecidos_total || 0), 0);
    setKPI("kpi-fallecidos-dep", Number(acum).toLocaleString("es-ES"), "Fallecidos acumulados 2019–2024");
    setKPI("kpi-ritmo", Math.round((total2024?.fallecidos_total || 0) / 365).toLocaleString("es-ES"), "Por día en 2024");
    setKPI("kpi-peor-ccaa", ranking[0]?.comunidad || "–", "CCAA con más fallecidos (2024)");
    setKPI("kpi-peor-tasa", `${ranking.sort((a,b) => b.tasa_por_100k - a.tasa_por_100k)[0]?.tasa_por_100k?.toFixed(1) || "–"}`, "Mayor tasa por 100.000 hab.");

    // Gráfico evolución nacional
    createLineChart("chart-dep-nacional", "Fallecidos nacionales", totales.map(t=>t.anyo), totales.map(t=>t.fallecidos_total), { color: "#dc2626" });

    // Ranking CCAA
    const top10 = [...ranking].sort((a,b) => b.fallecidos - a.fallecidos).slice(0, 10);
    createBarRanking("chart-dep-ranking", top10.map(r => r.comunidad), top10.map(r => r.fallecidos), { label: "Fallecidos 2024" });

    // Multilinea por CCAA
    const ccaas = await cargarSeriesPorCCAA("dependencia");
    if (ccaas) {
      createMultiLineChart("chart-dep-ccaa", ccaas.datasets, ccaas.anyos);
    }
  } catch (e) {
    console.error("Error en página dependencia:", e);
  }
}

/* ============================================================
   SANIDAD
   ============================================================ */
async function initSanidadPage() {
  try {
    const [ranking, conciertos] = await Promise.all([
      api.sanidad.ranking(2024),
      api.sanidad.conciertos(),
    ]);

    const total = ranking.reduce((s, r) => s + (r.personas_espera_quirurgica || 0), 0);
    setKPI("kpi-espera-total", Number(total).toLocaleString("es-ES"), "En lista de espera quirúrgica (2024)");
    setKPI("kpi-dias-espera", ranking[0]?.dias_espera_cirugia || "–", `Días. Mayor: ${ranking[0]?.comunidad}`);

    const lastConc = conciertos.at(-1);
    setKPI("kpi-conc-total", `${lastConc?.total_conciertos_millones?.toFixed(0)} M€`, "Gasto conciertos sanitarios 2024");
    setKPI("kpi-pct-priv", `${lastConc?.porcentaje_privatizacion?.toFixed(1)}%`, "Del presupuesto sanitario en privada");

    const anyos = conciertos.map(c => c.anyo);
    createGroupedBarChart("chart-conciertos",
      anyos,
      [
        { label: "Gasto público (M€)", data: conciertos.map(c => c.total_publico_millones), color: "#2563eb" },
        { label: "Gasto privada (M€)", data: conciertos.map(c => c.total_conciertos_millones), color: "#dc2626" },
      ],
    );

    const top10 = [...ranking].sort((a,b) => b.personas_espera_quirurgica - a.personas_espera_quirurgica).slice(0, 10);
    createBarRanking("chart-espera-ranking", top10.map(r => r.comunidad), top10.map(r => r.personas_espera_quirurgica), { label: "Personas en espera" });

  } catch (e) {
    console.error("Error en página sanidad:", e);
  }
}

/* ============================================================
   CONTRATOS
   ============================================================ */
async function initContratosPage() {
  await Promise.all([
    initContratosTable(),
    initRankingEmpresas(),
  ]);

  document.getElementById("buscar-empresa")?.addEventListener("input", onFiltroChange);
  document.getElementById("filtro-comunidad")?.addEventListener("change", onFiltroChange);
  document.getElementById("filtro-importe")?.addEventListener("input", onFiltroChange);
}

/* ============================================================
   COMPARATIVA
   ============================================================ */
async function initComparativaPage() {
  try {
    const [dep2024, san2024, partidos] = await Promise.all([
      api.dependencia.all({ anyo: 2024 }),
      api.sanidad.all({ anyo: 2024 }),
      api.presupuesto.porPartido(),
    ]);

    // Grafico barras por partido
    createGroupedBarChart("chart-partido-priv",
      partidos.map(p => p.partido),
      [{
        label: "% gasto en sanidad privada",
        data: partidos.map(p => p.media_pct_privatizacion),
        color: "#d97706",
      }],
      { format: "pct" },
    );

    // Dona distribución CCAA por partido
    const partidoCount = {};
    dep2024.forEach(r => {
      const p = r.partido || "otros";
      partidoCount[p] = (partidoCount[p] || 0) + 1;
    });

    const pfetch = await api.presupuesto.partidosMapa(2024);
    const pc = {};
    pfetch.forEach(r => { pc[r.partido] = (pc[r.partido] || 0) + 1; });
    const pkeys = Object.keys(pc);
    const pcolors = pkeys.map(k => {
      const m = { PP:"#1d4ed8",PSOE:"#dc2626",PNV:"#15803d",CC:"#7c3aed",PSC:"#b91c1c",JxC:"#a16207",PSPV:"#b91c1c" };
      return m[k] || "#64748b";
    });
    createDoughnutChart("chart-partidos-dona", pkeys, pkeys.map(k => pc[k]), pcolors);

    // Comparativa per cápita sanidad vs dependencia top CCAA
    const top = dep2024.sort((a,b) => b.tasa_por_100k - a.tasa_por_100k).slice(0, 10);
    const sanMap = Object.fromEntries(san2024.map(s => [s.comunidad, s]));
    const labels = top.map(d => d.comunidad);
    createGroupedBarChart("chart-comparativa",
      labels,
      [
        { label: "Tasa fallecidos dep. x100k", data: top.map(d => d.tasa_por_100k), color: "#dc2626" },
        { label: "Días espera cirugía", data: top.map(d => sanMap[d.comunidad]?.dias_espera_cirugia || 0), color: "#2563eb" },
      ],
    );
  } catch (e) {
    console.error("Error en comparativa:", e);
  }
}

/* ============================================================
   Helpers
   ============================================================ */
function setKPI(id, valor, etiqueta) {
  const el = document.getElementById(id);
  if (!el) return;
  const valEl = el.querySelector(".kpi-card__value");
  const lblEl = el.querySelector(".kpi-card__label");
  if (valEl) valEl.textContent = valor;
  if (lblEl) lblEl.textContent = etiqueta;
}

async function cargarSeriesPorCCAA(tipo) {
  const anyos = [2019, 2020, 2021, 2022, 2023, 2024];
  const ccaasTarget = ["Andalucía", "Madrid", "Cataluña", "Valencia", "Galicia"];

  const todos = await api[tipo].all();
  const datasets = ccaasTarget.map(ccaa => {
    const serie = anyos.map(a => {
      const r = todos.find(d => d.comunidad === ccaa && d.anyo === a);
      return tipo === "dependencia" ? r?.fallecidos : r?.personas_espera_quirurgica;
    });
    return { label: ccaa, data: serie };
  });

  return { datasets, anyos };
}
