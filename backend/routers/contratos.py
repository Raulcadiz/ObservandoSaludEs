from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import Optional
from database import get_db
from models import ContratoRecord

router = APIRouter(prefix="/api/contratos", tags=["contratos"])


@router.get("")
def get_contratos(
    empresa: Optional[str] = Query(None, description="Buscar por nombre de empresa"),
    comunidad: Optional[str] = Query(None),
    anyo: Optional[int] = Query(None),
    importe_min: Optional[float] = Query(None, description="Importe mínimo en €"),
    limit: int = Query(100, le=500),
    offset: int = Query(0),
    db: Session = Depends(get_db),
):
    q = db.query(ContratoRecord)
    if empresa:
        q = q.filter(ContratoRecord.empresa.ilike(f"%{empresa}%"))
    if comunidad:
        q = q.filter(ContratoRecord.comunidad.ilike(f"%{comunidad}%"))
    if anyo:
        q = q.filter(
            func.strftime("%Y", ContratoRecord.fecha_adjudicacion) == str(anyo)
        )
    if importe_min:
        q = q.filter(ContratoRecord.importe >= importe_min)

    total = q.count()
    registros = q.order_by(desc(ContratoRecord.importe)).offset(offset).limit(limit).all()
    return {
        "total": total,
        "offset": offset,
        "limit": limit,
        "data": [_to_dict(r) for r in registros],
    }


@router.get("/empresas/ranking")
def ranking_empresas(
    comunidad: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """Top empresas por importe total adjudicado."""
    q = db.query(
        ContratoRecord.empresa,
        ContratoRecord.cif,
        func.sum(ContratoRecord.importe).label("importe_total"),
        func.count(ContratoRecord.id).label("num_contratos"),
    ).group_by(ContratoRecord.empresa, ContratoRecord.cif)

    if comunidad:
        q = q.filter(ContratoRecord.comunidad.ilike(f"%{comunidad}%"))

    result = q.order_by(desc("importe_total")).limit(25).all()
    return [
        {
            "empresa": r.empresa,
            "cif": r.cif,
            "importe_total": round(r.importe_total or 0, 0),
            "num_contratos": r.num_contratos,
        }
        for r in result
    ]


@router.get("/por-comunidad")
def contratos_por_comunidad(db: Session = Depends(get_db)):
    """Total contratado a privadas por CCAA."""
    result = (
        db.query(
            ContratoRecord.comunidad,
            func.sum(ContratoRecord.importe).label("importe_total"),
            func.count(ContratoRecord.id).label("num_contratos"),
        )
        .group_by(ContratoRecord.comunidad)
        .order_by(desc("importe_total"))
        .all()
    )
    return [
        {
            "comunidad": r.comunidad,
            "importe_total": round(r.importe_total or 0, 0),
            "num_contratos": r.num_contratos,
        }
        for r in result
    ]


def _to_dict(r: ContratoRecord) -> dict:
    return {
        "id": r.id,
        "expediente": r.expediente,
        "empresa": r.empresa,
        "cif": r.cif,
        "importe": r.importe,
        "organismo": r.organismo,
        "comunidad": r.comunidad,
        "fecha_adjudicacion": r.fecha_adjudicacion.isoformat() if r.fecha_adjudicacion else None,
        "tipo_servicio": r.tipo_servicio,
        "descripcion": r.descripcion,
        "cpv": r.cpv,
        "fuente": r.fuente,
    }
