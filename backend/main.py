"""
ObservatorioES – Backend principal (FastAPI)
Documentación automática disponible en: http://localhost:8000/docs
"""

import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from database import init_db, SessionLocal
from routers import dependencia, sanidad, contratos, presupuesto, mapa
from processors.dependencia import cargar_dependencia
from processors.sanidad import cargar_sanidad
from processors.contratos import cargar_contratos

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s – %(message)s",
)
logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"
DATA_DIR = BASE_DIR / "data"


def seed_database():
    """Carga datos iniciales si la BD está vacía."""
    db = SessionLocal()
    try:
        from models import DependenciaRecord
        if db.query(DependenciaRecord).count() == 0:
            logger.info("Base de datos vacía — cargando datos iniciales...")
            cargar_dependencia(db)
            cargar_sanidad(db)
            cargar_contratos(db)
            logger.info("Datos iniciales cargados correctamente")
        else:
            logger.info("Base de datos ya contiene datos — omitiendo seed")
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    os.makedirs(DATA_DIR / "cache", exist_ok=True)
    init_db()
    seed_database()
    yield
    # Shutdown (nada que limpiar por ahora)


app = FastAPI(
    title="ObservatorioES",
    description=(
        "Observatorio Nacional de Servicios Públicos en España. "
        "Datos de dependencia, sanidad, contratos públicos y presupuesto "
        "por comunidad autónoma (2019-2024)."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

# Routers de la API
app.include_router(dependencia.router)
app.include_router(sanidad.router)
app.include_router(contratos.router)
app.include_router(presupuesto.router)
app.include_router(mapa.router)


@app.get("/api/update")
def forzar_actualizacion():
    """Fuerza la descarga y actualización de todos los datos desde fuentes oficiales."""
    db = SessionLocal()
    try:
        dep = cargar_dependencia(db)
        san = cargar_sanidad(db)
        con = cargar_contratos(db)
        return {
            "status": "ok",
            "dependencia_nuevos": dep,
            "sanidad_nuevos": san,
            "contratos_nuevos": con,
        }
    finally:
        db.close()


@app.get("/api/status")
def status():
    """Estado del servicio y estadísticas básicas."""
    db = SessionLocal()
    try:
        from models import DependenciaRecord, SanidadRecord, ContratoRecord
        return {
            "status": "online",
            "registros": {
                "dependencia": db.query(DependenciaRecord).count(),
                "sanidad": db.query(SanidadRecord).count(),
                "contratos": db.query(ContratoRecord).count(),
            },
        }
    finally:
        db.close()


# Servir el frontend estático
# Montamos css/ y js/ directamente en sus rutas para que el HTML
# pueda referenciarlos como /css/base.css y /js/api.js
if FRONTEND_DIR.exists():
    app.mount("/css", StaticFiles(directory=str(FRONTEND_DIR / "css")), name="css")
    app.mount("/js",  StaticFiles(directory=str(FRONTEND_DIR / "js")),  name="js")

    @app.get("/")
    def serve_index():
        return FileResponse(str(FRONTEND_DIR / "index.html"))

    @app.get("/{page}.html")
    def serve_page(page: str):
        filepath = FRONTEND_DIR / f"{page}.html"
        if filepath.exists():
            return FileResponse(str(filepath))
        return FileResponse(str(FRONTEND_DIR / "index.html"))
