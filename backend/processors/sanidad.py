"""
Processor: Sanidad
Normaliza y carga datos del Ministerio de Sanidad en la base de datos.
"""

import logging
from sqlalchemy.orm import Session
from models import SanidadRecord
from fetchers.ministerio_sanidad import get_sanidad_por_ccaa

logger = logging.getLogger(__name__)


def cargar_sanidad(db: Session) -> int:
    """
    Descarga, procesa y guarda datos de sanidad en BD.
    Devuelve el número de registros insertados.
    """
    registros_raw = get_sanidad_por_ccaa()
    count = 0

    for rec in registros_raw:
        anyo = rec.get("anyo")
        comunidad = rec.get("comunidad")
        if not anyo or not comunidad:
            continue

        existente = db.query(SanidadRecord).filter_by(
            anyo=anyo, comunidad=comunidad
        ).first()
        if existente:
            continue

        registro = SanidadRecord(
            anyo=anyo,
            comunidad=comunidad,
            personas_espera_quirurgica=rec.get("personas_espera_quirurgica", 0),
            personas_espera_consulta=rec.get("personas_espera_consulta", 0),
            dias_espera_cirugia=rec.get("dias_espera_cirugia", 0),
            dias_espera_consulta=rec.get("dias_espera_consulta", 0),
            gasto_conciertos_millones=rec.get("gasto_conciertos", 0),
            gasto_publico_millones=rec.get("gasto_publico", 0),
            fuente="Ministerio de Sanidad - SNS (datos basados en informes publicados)",
        )
        db.add(registro)
        count += 1

    db.commit()
    logger.info(f"Sanidad: {count} registros cargados")
    return count
