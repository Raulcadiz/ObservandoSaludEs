from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import get_db
from models import DependenciaRecord, SanidadRecord, ContratoRecord
from routers.presupuesto import PARTIDOS

router = APIRouter(prefix="/api/mapa", tags=["mapa"])


@router.get("")
def get_mapa(
    anyo: int = Query(2024, description="Año para el resumen"),
    db: Session = Depends(get_db),
):
    """
    Devuelve un resumen por CCAA para colorear el mapa de España.
    Incluye todos los indicadores clave y el partido gobernante.
    """
    dep = {
        r.comunidad: r
        for r in db.query(DependenciaRecord).filter_by(anyo=anyo).all()
    }
    san = {
        r.comunidad: r
        for r in db.query(SanidadRecord).filter_by(anyo=anyo).all()
    }
    contratos = (
        db.query(
            ContratoRecord.comunidad,
            func.sum(ContratoRecord.importe).label("importe_total"),
        )
        .group_by(ContratoRecord.comunidad)
        .all()
    )
    contratos_map = {r.comunidad: r.importe_total or 0 for r in contratos}

    ccaa_list = sorted(set(list(dep.keys()) + list(san.keys())))
    resultado = []
    for ccaa in ccaa_list:
        d = dep.get(ccaa)
        s = san.get(ccaa)
        resultado.append({
            "comunidad": ccaa,
            "partido": PARTIDOS.get(ccaa, {}).get(anyo, "Desconocido"),
            "fallecidos_dependencia": d.fallecidos if d else 0,
            "tasa_fallecidos_100k": d.tasa_por_100k if d else 0,
            "personas_espera_cirugia": s.personas_espera_quirurgica if s else 0,
            "dias_espera_cirugia": s.dias_espera_cirugia if s else 0,
            "gasto_conciertos_millones": s.gasto_conciertos_millones if s else 0,
            "importe_contratos_privados": contratos_map.get(ccaa, 0),
        })
    return resultado
