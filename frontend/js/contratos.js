/* ============================================================
   CONTRATOS.JS — Tabla buscable y ranking de empresas
   ============================================================ */

let allContratos = [];
let sortKey = "importe";
let sortDir = "desc";
let currentPage = 0;
const PAGE_SIZE = 20;

async function initContratosTable() {
  renderLoading("contratos-table-body");
  try {
    const res = await api.contratos.all({ limit: 500 });
    allContratos = res.data || res;
    renderTabla(filtrarContratos());
    initSortHeaders();
  } catch (e) {
    document.getElementById("contratos-table-body").innerHTML =
      '<tr><td colspan="7" class="loading">Error cargando datos. ¿Está el servidor corriendo?</td></tr>';
  }
}

function filtrarContratos() {
  const busqueda = (document.getElementById("buscar-empresa")?.value || "").toLowerCase();
  const comunidad = document.getElementById("filtro-comunidad")?.value || "";
  const importeMin = parseFloat(document.getElementById("filtro-importe")?.value || "0") || 0;

  return allContratos.filter(c => {
    const matchEmpresa = !busqueda || c.empresa.toLowerCase().includes(busqueda);
    const matchComunidad = !comunidad || c.comunidad === comunidad;
    const matchImporte = c.importe >= importeMin;
    return matchEmpresa && matchComunidad && matchImporte;
  }).sort((a, b) => {
    const va = a[sortKey] ?? "";
    const vb = b[sortKey] ?? "";
    if (typeof va === "number") return sortDir === "asc" ? va - vb : vb - va;
    return sortDir === "asc"
      ? String(va).localeCompare(String(vb))
      : String(vb).localeCompare(String(va));
  });
}

function renderTabla(datos) {
  const tbody = document.getElementById("contratos-table-body");
  const total = document.getElementById("contratos-total");
  if (!tbody) return;

  if (total) total.textContent = `${datos.length.toLocaleString("es-ES")} contratos`;

  const slice = datos.slice(currentPage * PAGE_SIZE, (currentPage + 1) * PAGE_SIZE);

  tbody.innerHTML = slice.map(c => `
    <tr>
      <td class="td-empresa">${escHtml(c.empresa)}</td>
      <td><code style="font-size:.8rem">${escHtml(c.cif || "–")}</code></td>
      <td class="td-importe">${formatEuros(c.importe)}</td>
      <td>${escHtml(c.comunidad || "–")}</td>
      <td>${escHtml(c.organismo || "–")}</td>
      <td>${c.fecha_adjudicacion ? c.fecha_adjudicacion.slice(0,10) : "–"}</td>
      <td>
        <span title="${escHtml(c.descripcion || "")}">
          ${escHtml((c.tipo_servicio || "–").slice(0, 50))}
        </span>
      </td>
    </tr>
  `).join("");

  renderPaginacion(datos.length);
}

function renderPaginacion(total) {
  const el = document.getElementById("contratos-paginacion");
  if (!el) return;
  const totalPages = Math.ceil(total / PAGE_SIZE);
  el.innerHTML = `
    <button class="btn btn-sm btn-outline" onclick="cambiarPagina(-1)" ${currentPage === 0 ? "disabled" : ""}>← Anterior</button>
    <span>Página ${currentPage + 1} de ${totalPages}</span>
    <button class="btn btn-sm btn-outline" onclick="cambiarPagina(1)" ${currentPage >= totalPages - 1 ? "disabled" : ""}>Siguiente →</button>
  `;
}

function cambiarPagina(delta) {
  currentPage = Math.max(0, currentPage + delta);
  renderTabla(filtrarContratos());
}

function initSortHeaders() {
  document.querySelectorAll("th[data-sort]").forEach(th => {
    th.addEventListener("click", () => {
      const key = th.dataset.sort;
      if (sortKey === key) {
        sortDir = sortDir === "asc" ? "desc" : "asc";
      } else {
        sortKey = key;
        sortDir = "desc";
      }
      document.querySelectorAll("th[data-sort]").forEach(t => {
        t.classList.remove("sort-asc", "sort-desc");
      });
      th.classList.add(sortDir === "asc" ? "sort-asc" : "sort-desc");
      currentPage = 0;
      renderTabla(filtrarContratos());
    });
  });
}

function onFiltroChange() {
  currentPage = 0;
  renderTabla(filtrarContratos());
}

async function initRankingEmpresas() {
  try {
    const datos = await api.contratos.rankingEmpresas();
    renderRankingEmpresas(datos);
    renderRankingChart(datos.slice(0, 10));
  } catch (e) {
    console.error("Error cargando ranking:", e);
  }
}

function renderRankingEmpresas(datos) {
  const el = document.getElementById("ranking-tbody");
  if (!el) return;
  el.innerHTML = datos.map((d, i) => `
    <tr>
      <td class="td-rank">${i + 1}</td>
      <td class="td-empresa">${escHtml(d.empresa)}</td>
      <td><code style="font-size:.8rem">${escHtml(d.cif || "–")}</code></td>
      <td class="td-importe">${formatEuros(d.importe_total)}</td>
      <td style="text-align:center">${d.num_contratos}</td>
    </tr>
  `).join("");
}

function renderRankingChart(datos) {
  const labels = datos.map(d => d.empresa.split(" ").slice(0, 2).join(" "));
  const values = datos.map(d => d.importe_total / 1e6);
  createBarRanking("chart-ranking-empresas", labels, values, {
    label: "Importe total (M€)",
    format: "pct",
  });
}

/* ---- Utilidades ---- */
function escHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function renderLoading(id) {
  const el = document.getElementById(id);
  if (el) el.innerHTML = '<tr><td colspan="7" class="loading"><div class="spinner"></div> Cargando datos...</td></tr>';
}
