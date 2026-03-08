from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from database import get_db
from models import SanidadRecord

router = APIRouter(prefix="/api/sanidad", tags=["sanidad"])


@router.get("")
def get_sanidad(
    comunidad: Optional[str] = Query(None),
    anyo: Optional[int] = Query(None),
    db: Session = Depends(get_db),
):
    q = db.query(SanidadRecord)
    if comunidad:
        q = q.filter(SanidadRecord.comunidad.ilike(f"%{comunidad}%"))
    if anyo:
        q = q.filter(SanidadRecord.anyo == anyo)
    registros = q.order_by(SanidadRecord.anyo, SanidadRecord.comunidad).all()
    return [_to_dict(r) for r in registros]


@router.get("/espera/ranking")
def ranking_espera(
    anyo: Optional[int] = Query(None),
    db: Session = Depends(get_db),
):
    """Ranking de CCAA por personas en lista de espera quirúrgica."""
    q = db.query(SanidadRecord)
    if anyo:
        q = q.filter(SanidadRecord.anyo == anyo)
    registros = q.order_by(SanidadRecord.personas_espera_quirurgica.desc()).all()
    return [_to_dict(r) for r in registros]


@router.get("/conciertos")
def evolucion_conciertos(db: Session = Depends(get_db)):
    """Evolución del gasto en conciertos sanitarios por año (total nacional)."""
    result = (
        db.query(
            SanidadRecord.anyo,
            func.sum(SanidadRecord.gasto_conciertos_millones).label("total_conciertos"),
            func.sum(SanidadRecord.gasto_publico_millones).label("total_publico"),
        )
        .group_by(SanidadRecord.anyo)
        .order_by(SanidadRecord.anyo)
        .all()
    )
    return [
        {
            "anyo": r.anyo,
            "total_conciertos_millones": round(r.total_conciertos or 0, 1),
            "total_publico_millones": round(r.total_publico or 0, 1),
            "porcentaje_privatizacion": round(
                (r.total_conciertos / r.total_publico * 100) if r.total_publico else 0, 1
            ),
        }
        for r in result
    ]


def _to_dict(r: SanidadRecord) -> dict:
    return {
        "id": r.id,
        "anyo": r.anyo,
        "comunidad": r.comunidad,
        "personas_espera_quirurgica": r.personas_espera_quirurgica,
        "personas_espera_consulta": r.personas_espera_consulta,
        "dias_espera_cirugia": r.dias_espera_cirugia,
        "dias_espera_consulta": r.dias_espera_consulta,
        "gasto_conciertos_millones": r.gasto_conciertos_millones,
        "gasto_publico_millones": r.gasto_publico_millones,
        "fuente": r.fuente,
    }
