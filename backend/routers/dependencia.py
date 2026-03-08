from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from database import get_db
from models import DependenciaRecord

router = APIRouter(prefix="/api/dependencia", tags=["dependencia"])


@router.get("")
def get_dependencia(
    comunidad: Optional[str] = Query(None, description="Filtrar por CCAA"),
    anyo: Optional[int] = Query(None, description="Filtrar por año"),
    db: Session = Depends(get_db),
):
    q = db.query(DependenciaRecord)
    if comunidad:
        q = q.filter(DependenciaRecord.comunidad.ilike(f"%{comunidad}%"))
    if anyo:
        q = q.filter(DependenciaRecord.anyo == anyo)
    registros = q.order_by(DependenciaRecord.anyo, DependenciaRecord.comunidad).all()
    return [_to_dict(r) for r in registros]


@router.get("/ranking")
def ranking_fallecidos(
    anyo: Optional[int] = Query(None),
    db: Session = Depends(get_db),
):
    """Ranking de CCAA por fallecidos (o tasa por 100k) en un año dado."""
    q = db.query(DependenciaRecord)
    if anyo:
        q = q.filter(DependenciaRecord.anyo == anyo)
    registros = q.order_by(DependenciaRecord.fallecidos.desc()).all()
    return [_to_dict(r) for r in registros]


@router.get("/totales")
def totales_nacionales(db: Session = Depends(get_db)):
    """Devuelve el total nacional acumulado de fallecidos por año."""
    result = (
        db.query(
            DependenciaRecord.anyo,
            func.sum(DependenciaRecord.fallecidos).label("fallecidos_total"),
            func.sum(DependenciaRecord.personas_espera).label("espera_total"),
        )
        .group_by(DependenciaRecord.anyo)
        .order_by(DependenciaRecord.anyo)
        .all()
    )
    return [
        {"anyo": r.anyo, "fallecidos_total": r.fallecidos_total, "espera_total": r.espera_total}
        for r in result
    ]


def _to_dict(r: DependenciaRecord) -> dict:
    return {
        "id": r.id,
        "anyo": r.anyo,
        "comunidad": r.comunidad,
        "fallecidos": r.fallecidos,
        "personas_espera": r.personas_espera,
        "tiempo_medio_dias": r.tiempo_medio_dias,
        "beneficiarios": r.beneficiarios,
        "tasa_por_100k": r.tasa_por_100k,
        "fuente": r.fuente,
    }
