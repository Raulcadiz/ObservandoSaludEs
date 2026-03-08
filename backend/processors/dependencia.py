"""
Processor: Dependencia
Normaliza y carga datos IMSERSO SAAD en la base de datos.
Calcula tasas per cápita usando datos de población del INE.
"""

import logging
from sqlalchemy.orm import Session
from models import DependenciaRecord
from fetchers.imserso import get_dependencia_por_ccaa
from fetchers.ine import get_poblacion_por_ccaa

logger = logging.getLogger(__name__)

ANYOS = list(range(2019, 2025))


def cargar_dependencia(db: Session) -> int:
    """
    Descarga, procesa y guarda datos de dependencia en BD.
    Devuelve el número de registros insertados.
    """
    registros_raw = get_dependencia_por_ccaa()
    count = 0

    # Agrupar por año si los datos ya tienen 'anyo', o usar todos los años base
    registros_con_anyo = [r for r in registros_raw if "anyo" in r]

    for rec in registros_con_anyo:
        anyo = rec["anyo"]
        comunidad = rec["comunidad"]

        # Comprobar si ya existe
        existente = db.query(DependenciaRecord).filter_by(
            anyo=anyo, comunidad=comunidad
        ).first()
        if existente:
            continue

        poblacion = get_poblacion_por_ccaa(anyo).get(comunidad, 1)
        fallecidos = rec.get("fallecidos", 0)
        tasa = round((fallecidos / poblacion) * 100000, 2) if poblacion else 0

        registro = DependenciaRecord(
            anyo=anyo,
            comunidad=comunidad,
            fallecidos=fallecidos,
            personas_espera=rec.get("personas_espera", 0),
            tiempo_medio_dias=rec.get("tiempo_medio_dias", 0),
            beneficiarios=rec.get("beneficiarios", 0),
            tasa_por_100k=tasa,
            fuente="IMSERSO - Panel SAAD (datos basados en informes publicados)",
        )
        db.add(registro)
        count += 1

    db.commit()
    logger.info(f"Dependencia: {count} registros cargados")
    return count
