/* ============================================================
   API.JS — Todas las llamadas fetch al backend FastAPI
   Base URL configurable para local y producción
   ============================================================ */

const API_BASE = window.location.hostname === "localhost"
  ? "http://localhost:8000"
  : "";

async function apiFetch(path) {
  const url = `${API_BASE}${path}`;
  try {
    const res = await fetch(url);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return await res.json();
  } catch (err) {
    console.error(`API error [${path}]:`, err);
    throw err;
  }
}

// ---- Dependencia ----
const api = {
  dependencia: {
    all: (params = {}) => apiFetch("/api/dependencia?" + new URLSearchParams(params)),
    ranking: (anyo) => apiFetch(`/api/dependencia/ranking?anyo=${anyo}`),
    totales: () => apiFetch("/api/dependencia/totales"),
  },

  // ---- Sanidad ----
  sanidad: {
    all: (params = {}) => apiFetch("/api/sanidad?" + new URLSearchParams(params)),
    ranking: (anyo) => apiFetch(`/api/sanidad/espera/ranking?anyo=${anyo}`),
    conciertos: () => apiFetch("/api/sanidad/conciertos"),
  },

  // ---- Contratos ----
  contratos: {
    all: (params = {}) => apiFetch("/api/contratos?" + new URLSearchParams(params)),
    rankingEmpresas: (comunidad = "") => apiFetch(
      "/api/contratos/empresas/ranking" + (comunidad ? `?comunidad=${encodeURIComponent(comunidad)}` : "")
    ),
    porComunidad: () => apiFetch("/api/contratos/por-comunidad"),
  },

  // ---- Presupuesto ----
  presupuesto: {
    all: (params = {}) => apiFetch("/api/presupuesto?" + new URLSearchParams(params)),
    porPartido: () => apiFetch("/api/presupuesto/partidos"),
    partidosMapa: (anyo = 2024) => apiFetch(`/api/presupuesto/partidos/mapa?anyo=${anyo}`),
  },

  // ---- Mapa ----
  mapa: {
    resumen: (anyo = 2024) => apiFetch(`/api/mapa?anyo=${anyo}`),
  },

  // ---- Estado ----
  status: () => apiFetch("/api/status"),
};
