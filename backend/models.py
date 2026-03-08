from sqlalchemy import Column, Integer, String, Float, Date, Text
from database import Base


class DependenciaRecord(Base):
    __tablename__ = "dependencia"

    id = Column(Integer, primary_key=True, index=True)
    anyo = Column(Integer, nullable=False, index=True)
    comunidad = Column(String(100), nullable=False, index=True)
    comunidad_code = Column(String(10))
    fallecidos = Column(Integer)          # personas fallecidas esperando prestación
    personas_espera = Column(Integer)     # personas en lista sin prestación asignada
    tiempo_medio_dias = Column(Integer)   # días de espera medio para resolución
    beneficiarios = Column(Integer)       # beneficiarios con prestación activa
    tasa_por_100k = Column(Float)         # fallecidos por 100.000 habitantes
    fuente = Column(String(200))


class SanidadRecord(Base):
    __tablename__ = "sanidad"

    id = Column(Integer, primary_key=True, index=True)
    anyo = Column(Integer, nullable=False, index=True)
    comunidad = Column(String(100), nullable=False, index=True)
    comunidad_code = Column(String(10))
    personas_espera_quirurgica = Column(Integer)
    personas_espera_consulta = Column(Integer)
    dias_espera_cirugia = Column(Integer)
    dias_espera_consulta = Column(Integer)
    gasto_conciertos_millones = Column(Float)  # gasto en sanidad privada concertada
    gasto_publico_millones = Column(Float)
    fuente = Column(String(200))


class ContratoRecord(Base):
    __tablename__ = "contratos"

    id = Column(Integer, primary_key=True, index=True)
    expediente = Column(String(100), unique=True, index=True)
    empresa = Column(String(300), nullable=False, index=True)
    cif = Column(String(20))
    importe = Column(Float)
    organismo = Column(String(300))
    comunidad = Column(String(100), index=True)
    fecha_adjudicacion = Column(Date)
    tipo_servicio = Column(String(200))
    descripcion = Column(Text)
    cpv = Column(String(50))  # código CPV (clasificación contratos europeos)
    fuente = Column(String(200))


class PresupuestoRecord(Base):
    __tablename__ = "presupuesto"

    id = Column(Integer, primary_key=True, index=True)
    anyo = Column(Integer, nullable=False, index=True)
    comunidad = Column(String(100), nullable=False, index=True)
    comunidad_code = Column(String(10))
    gasto_sanidad_millones = Column(Float)
    gasto_sanidad_per_capita = Column(Float)
    gasto_servicios_sociales_millones = Column(Float)
    gasto_conciertos_sanitarios_millones = Column(Float)
    porcentaje_privatizacion = Column(Float)   # % gasto en privada sobre total sanidad
    partido_gobernante = Column(String(50))
    fuente = Column(String(200))


class PoblacionRecord(Base):
    __tablename__ = "poblacion"

    id = Column(Integer, primary_key=True, index=True)
    anyo = Column(Integer, nullable=False, index=True)
    comunidad = Column(String(100), nullable=False, index=True)
    comunidad_code = Column(String(10))
    poblacion = Column(Integer)
    fuente = Column(String(200))
