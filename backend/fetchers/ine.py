"""
Fetcher: INE (Instituto Nacional de Estadística)
API REST oficial: https://servicios.ine.es/wstempus/js/ES/

Tablas usadas:
  - 2915: Población por comunidad autónoma
  - Mortalidad: series por CCAA
"""

import requests
import logging

logger = logging.getLogger(__name__)

INE_BASE = "https://servicios.ine.es/wstempus/js/ES"

# Códigos de tabla INE para población por CCAA (padrón municipal)
TABLA_POBLACION = "2915"

# Mapa código INE → nombre normalizado de CCAA
CCAA_CODES = {
    "01": "Andalucía",
    "02": "Aragón",
    "03": "Asturias",
    "04": "Baleares",
    "05": "Canarias",
    "06": "Cantabria",
    "07": "Castilla y León",
    "08": "Castilla-La Mancha",
    "09": "Cataluña",
    "10": "Extremadura",
    "11": "Galicia",
    "12": "Madrid",
    "13": "Murcia",
    "14": "Navarra",
    "15": "País Vasco",
    "16": "La Rioja",
    "17": "Valencia",
    "18": "Ceuta",
    "19": "Melilla",
}


def get_poblacion_por_ccaa(anyo: int) -> dict[str, int]:
    """
    Obtiene la población por CCAA para un año dado desde la API del INE.
    Devuelve dict {nombre_ccaa: poblacion}.
    """
    url = f"{INE_BASE}/DATOS_TABLA/{TABLA_POBLACION}?nult=10"
    try:
        resp = requests.get(url, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        result = {}
        for serie in data:
            nombre = serie.get("Nombre", "")
            datos = serie.get("Data", [])
            for punto in datos:
                if punto.get("Anyo") == anyo:
                    ccaa = _normalizar_nombre_ccaa(nombre)
                    if ccaa:
                        result[ccaa] = int(punto.get("Valor", 0))
        return result
    except Exception as e:
        logger.warning(f"INE API no disponible: {e}. Usando datos de respaldo.")
        return _poblacion_fallback(anyo)


def _normalizar_nombre_ccaa(nombre: str) -> str | None:
    """Extrae el nombre de la CCAA del nombre de la serie del INE."""
    for code, ccaa in CCAA_CODES.items():
        if ccaa.lower() in nombre.lower():
            return ccaa
    return None


def _poblacion_fallback(anyo: int) -> dict[str, int]:
    """
    Datos de respaldo basados en padrón municipal INE.
    Fuente: INE, Padrón Municipal de Habitantes.
    """
    base_2023 = {
        "Andalucía": 8584145,
        "Aragón": 1345473,
        "Asturias": 1011792,
        "Baleares": 1173008,
        "Canarias": 2227000,
        "Cantabria": 584507,
        "Castilla y León": 2383139,
        "Castilla-La Mancha": 2058852,
        "Cataluña": 7947795,
        "Extremadura": 1056360,
        "Galicia": 2695645,
        "Madrid": 6751251,
        "Murcia": 1522732,
        "Navarra": 661537,
        "País Vasco": 2213993,
        "La Rioja": 322415,
        "Valencia": 5058143,
        "Ceuta": 85144,
        "Melilla": 87076,
    }
    factor = 1.0 + (anyo - 2023) * 0.005
    return {k: int(v * factor) for k, v in base_2023.items()}
