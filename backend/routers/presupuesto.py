from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from database import get_db
from models import PresupuestoRecord, SanidadRecord

router = APIRouter(prefix="/api/presupuesto", tags=["presupuesto"])

# Partido gobernante por CCAA y año (datos históricos)
PARTIDOS = {
    "Andalucía":          {2015:"PSOE",2016:"PSOE",2017:"PSOE",2018:"PSOE",2019:"PP",2020:"PP",2021:"PP",2022:"PP",2023:"PP",2024:"PP"},
    "Aragón":             {2015:"PSOE",2016:"PSOE",2017:"PSOE",2018:"PSOE",2019:"PSOE",2020:"PSOE",2021:"PSOE",2022:"PP",2023:"PP",2024:"PP"},
    "Asturias":           {2015:"PSOE",2016:"PSOE",2017:"PSOE",2018:"PSOE",2019:"PSOE",2020:"PSOE",2021:"PSOE",2022:"PSOE",2023:"PSOE",2024:"PSOE"},
    "Baleares":           {2015:"PP",2016:"PSOE",2017:"PSOE",2018:"PSOE",2019:"PSOE",2020:"PSOE",2021:"PSOE",2022:"PP",2023:"PP",2024:"PP"},
    "Canarias":           {2015:"CC",2016:"CC",2017:"CC",2018:"CC",2019:"CC",2020:"CC",2021:"CC",2022:"CC",2023:"CC",2024:"CC"},
    "Cantabria":          {2015:"PP",2016:"PP",2017:"PP",2018:"PP",2019:"PP",2020:"PP",2021:"PP",2022:"PP",2023:"PP",2024:"PP"},
    "Castilla y León":    {2015:"PP",2016:"PP",2017:"PP",2018:"PP",2019:"PP",2020:"PP",2021:"PP",2022:"PP",2023:"PP",2024:"PP"},
    "Castilla-La Mancha": {2015:"PSOE",2016:"PSOE",2017:"PSOE",2018:"PSOE",2019:"PSOE",2020:"PSOE",2021:"PSOE",2022:"PSOE",2023:"PSOE",2024:"PSOE"},
    "Cataluña":           {2015:"CiU/JxC",2016:"CiU/JxC",2017:"JxC",2018:"JxC",2019:"JxC",2020:"JxC",2021:"JxC",2022:"JxC",2023:"JxC",2024:"PSC"},
    "Extremadura":        {2015:"PP",2016:"PSOE",2017:"PSOE",2018:"PSOE",2019:"PSOE",2020:"PSOE",2021:"PSOE",2022:"PSOE",2023:"PP",2024:"PP"},
    "Galicia":            {2015:"PP",2016:"PP",2017:"PP",2018:"PP",2019:"PP",2020:"PP",2021:"PP",2022:"PP",2023:"PP",2024:"PP"},
    "Madrid":             {2015:"PP",2016:"PP",2017:"PP",2018:"PP",2019:"PP",2020:"PP",2021:"PP",2022:"PP",2023:"PP",2024:"PP"},
    "Murcia":             {2015:"PP",2016:"PP",2017:"PP",2018:"PP",2019:"PP",2020:"PP",2021:"PP",2022:"PP",2023:"PP",2024:"PP"},
    "Navarra":            {2015:"UPN",2016:"PSOE",2017:"PSOE",2018:"PSOE",2019:"PSOE",2020:"PSOE",2021:"PSOE",2022:"PSOE",2023:"PSOE",2024:"PSOE"},
    "País Vasco":         {2015:"PNV",2016:"PNV",2017:"PNV",2018:"PNV",2019:"PNV",2020:"PNV",2021:"PNV",2022:"PNV",2023:"PNV",2024:"PNV"},
    "La Rioja":           {2015:"PP",2016:"PP",2017:"PP",2018:"PP",2019:"PSOE",2020:"PSOE",2021:"PSOE",2022:"PSOE",2023:"PP",2024:"PP"},
    "Valencia":           {2015:"PSPV",2016:"PSPV",2017:"PSPV",2018:"PSPV",2019:"PSPV",2020:"PSPV",2021:"PSPV",2022:"PSPV",2023:"PP",2024:"PP"},
    "Ceuta":              {2015:"PP",2016:"PP",2017:"PP",2018:"PP",2019:"PP",2020:"PP",2021:"PP",2022:"PP",2023:"PP",2024:"PP"},
    "Melilla":            {2015:"PP",2016:"PP",2017:"PP",2018:"PP",2019:"PP",2020:"PP",2021:"PP",2022:"PP",2023:"PP",2024:"PP"},
}


@router.get("")
def get_presupuesto(
    comunidad: Optional[str] = Query(None),
    anyo: Optional[int] = Query(None),
    db: Session = Depends(get_db),
):
    """Presupuesto sanitario por CCAA con partido gobernante."""
    # Usamos datos de sanidad como proxy del presupuesto
    q = db.query(SanidadRecord)
    if comunidad:
        q = q.filter(SanidadRecord.comunidad.ilike(f"%{comunidad}%"))
    if anyo:
        q = q.filter(SanidadRecord.anyo == anyo)
    registros = q.order_by(SanidadRecord.anyo, SanidadRecord.comunidad).all()

    resultado = []
    for r in registros:
        partido = PARTIDOS.get(r.comunidad, {}).get(r.anyo, "Desconocido")
        porcentaje = round(
            (r.gasto_conciertos_millones / r.gasto_publico_millones * 100)
            if r.gasto_publico_millones else 0, 1
        )
        resultado.append({
            "anyo": r.anyo,
            "comunidad": r.comunidad,
            "gasto_publico_millones": r.gasto_publico_millones,
            "gasto_conciertos_millones": r.gasto_conciertos_millones,
            "porcentaje_privatizacion": porcentaje,
            "partido_gobernante": partido,
        })
    return resultado


@router.get("/partidos")
def gasto_por_partido(db: Session = Depends(get_db)):
    """Gasto medio en conciertos privados agrupado por partido gobernante."""
    registros = db.query(SanidadRecord).all()
    from collections import defaultdict
    agrupado: dict = defaultdict(lambda: {"conciertos": [], "publico": [], "pct": []})

    for r in registros:
        partido = PARTIDOS.get(r.comunidad, {}).get(r.anyo, "Desconocido")
        if r.gasto_publico_millones:
            pct = r.gasto_conciertos_millones / r.gasto_publico_millones * 100
            agrupado[partido]["conciertos"].append(r.gasto_conciertos_millones or 0)
            agrupado[partido]["publico"].append(r.gasto_publico_millones or 0)
            agrupado[partido]["pct"].append(pct)

    resultado = []
    for partido, vals in agrupado.items():
        n = len(vals["pct"])
        resultado.append({
            "partido": partido,
            "media_gasto_conciertos": round(sum(vals["conciertos"]) / n, 1) if n else 0,
            "media_gasto_publico": round(sum(vals["publico"]) / n, 1) if n else 0,
            "media_pct_privatizacion": round(sum(vals["pct"]) / n, 1) if n else 0,
            "num_registros": n,
        })
    resultado.sort(key=lambda x: x["media_pct_privatizacion"], reverse=True)
    return resultado


@router.get("/partidos/mapa")
def partidos_por_ccaa(anyo: int = Query(2024), db: Session = Depends(get_db)):
    """Devuelve el partido gobernante por CCAA para un año dado."""
    return [
        {"comunidad": ccaa, "partido": anyos.get(anyo, "Desconocido")}
        for ccaa, anyos in PARTIDOS.items()
    ]
