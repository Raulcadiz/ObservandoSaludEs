"""
Processor: Contratos públicos
Normaliza y carga datos de PLACE en la base de datos.
"""

import logging
from sqlalchemy.orm import Session
from models import ContratoRecord
from fetchers.place import get_contratos_sanidad

logger = logging.getLogger(__name__)


def cargar_contratos(db: Session, paginas: int = 3) -> int:
    """
    Descarga y guarda contratos sanitarios desde PLACE.
    Devuelve el número de registros insertados.
    """
    count = 0
    # Set de expedientes ya procesados en esta ejecución para evitar
    # duplicados cuando el fallback devuelve los mismos datos en cada página
    expedientes_vistos: set[str] = set(
        row[0] for row in db.query(ContratoRecord.expediente).all()
    )

    for pagina in range(1, paginas + 1):
        contratos = get_contratos_sanidad(pagina=pagina)
        for rec in contratos:
            expediente = rec.get("expediente", "")
            if not expediente or expediente in expedientes_vistos:
                continue

            registro = ContratoRecord(
                expediente=expediente,
                empresa=rec.get("empresa", ""),
                cif=rec.get("cif", ""),
                importe=rec.get("importe", 0),
                organismo=rec.get("organismo", ""),
                comunidad=rec.get("comunidad", ""),
                fecha_adjudicacion=rec.get("fecha_adjudicacion"),
                tipo_servicio=rec.get("tipo_servicio", ""),
                descripcion=rec.get("descripcion", ""),
                cpv=rec.get("cpv", ""),
                fuente=rec.get("fuente", "PLACE"),
            )
            db.add(registro)
            expedientes_vistos.add(expediente)
            count += 1

    db.commit()
    logger.info(f"Contratos: {count} registros cargados")
    return count
