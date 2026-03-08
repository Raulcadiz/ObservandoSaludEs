"""
Scheduler: actualización periódica de datos desde fuentes oficiales.
Ejecutar como proceso independiente: python scheduler.py
"""

import logging
from apscheduler.schedulers.blocking import BlockingScheduler
from database import SessionLocal, init_db
from processors.dependencia import cargar_dependencia
from processors.sanidad import cargar_sanidad
from processors.contratos import cargar_contratos

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

scheduler = BlockingScheduler()


@scheduler.scheduled_job("cron", day_of_week="mon", hour=3, minute=0)
def actualizar_datos():
    """Se ejecuta cada lunes a las 3:00 AM."""
    logger.info("Iniciando actualización programada de datos...")
    db = SessionLocal()
    try:
        dep = cargar_dependencia(db)
        san = cargar_sanidad(db)
        con = cargar_contratos(db)
        logger.info(f"Actualización completada — dep:{dep} san:{san} con:{con}")
    except Exception as e:
        logger.error(f"Error en actualización: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
    logger.info("Scheduler iniciado. Actualización semanal (lunes 3:00 AM).")
    scheduler.start()
