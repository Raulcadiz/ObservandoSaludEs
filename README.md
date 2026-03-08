# 🔍 ObservatorioES

**Observatorio ciudadano de servicios públicos en España**

Plataforma de análisis y visualización de datos oficiales sobre sanidad pública, dependencia, contratos a empresas privadas y presupuesto autonómico. Datos por comunidad autónoma con comparativa por partido gobernante (2019–2024).

> Objetivo: transparencia ciudadana y data journalism basado en fuentes oficiales.

---

## 📸 Capturas

| Dashboard nacional | Contratos y empresas |
|---|---|
| Mapa interactivo de España con indicadores por CCAA | Ranking de empresas por importe adjudicado |

---

## 📊 Qué incluye

### Módulos de análisis

| Módulo | Descripción |
|--------|-------------|
| 🗺️ **Mapa interactivo** | España coloreada por indicador seleccionable: fallecidos, espera quirúrgica, privatización |
| ⚠️ **Dependencia** | Personas fallecidas esperando prestación del SAAD por CCAA y año |
| 🏥 **Sanidad** | Listas de espera quirúrgicas, días de espera, gasto en conciertos privados |
| 📋 **Contratos** | Buscador de contratos públicos sanitarios con ranking de empresas beneficiadas |
| 📊 **Comparativa** | Indicadores cruzados con partido gobernante por CCAA |

### Fuentes de datos oficiales

| Fuente | Datos |
|--------|-------|
| [IMSERSO – Panel SAAD](https://imserso.es) | Fallecidos esperando dependencia, tiempos de espera, beneficiarios |
| [Ministerio de Sanidad – SNS](https://www.sanidad.gob.es) | Listas de espera quirúrgicas y de consulta, gasto sanitario |
| [INE API REST](https://www.ine.es/dyngs/DataLab/) | Población por comunidad autónoma |
| [PLACE](https://contrataciondelestado.es) | Contratos públicos: empresa, CIF, importe, organismo |
| Boletines oficiales (BOE, BOJA, BOCM, DOGC…) | Contratos adjudicados a entidades privadas |

---

## 🚀 Instalación y uso

### Requisitos
- Python 3.10 o superior
- pip

### 1. Clonar el repositorio

```bash
git clone https://github.com/Raulcadiz/ObservatorioES.git
cd ObservatorioES
```

### 2. Instalar dependencias

```bash
cd backend
pip install -r requirements.txt
```

### 3. Arrancar el servidor

**Solo local (localhost):**
```bash
uvicorn main:app --reload
```

**Accesible en red local:**
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Al arrancar por primera vez, el sistema carga automáticamente los datos iniciales desde las fuentes oficiales (o desde datos de respaldo si las APIs no están disponibles).

### 4. Acceder a la aplicación

| URL | Descripción |
|-----|-------------|
| `http://localhost:8000` | Dashboard principal |
| `http://localhost:8000/dependencia.html` | Módulo de dependencia |
| `http://localhost:8000/sanidad.html` | Módulo de sanidad |
| `http://localhost:8000/contratos.html` | Contratos y empresas |
| `http://localhost:8000/comparativa.html` | Comparativa política |
| `http://localhost:8000/docs` | Documentación API (Swagger) |

---

## 🏗️ Arquitectura

```
ObservatorioES/
├── backend/
│   ├── main.py                   # FastAPI – entry point
│   ├── database.py               # SQLite + SQLAlchemy
│   ├── models.py                 # Modelos de datos
│   ├── requirements.txt
│   │
│   ├── fetchers/                 # Descarga de fuentes oficiales
│   │   ├── imserso.py            # IMSERSO SAAD (dependencia)
│   │   ├── ministerio_sanidad.py # Ministerio de Sanidad (listas espera)
│   │   ├── ine.py                # INE API REST (población)
│   │   └── place.py              # PLACE (contratos públicos)
│   │
│   ├── processors/               # Limpieza y carga en BD
│   │   ├── dependencia.py
│   │   ├── sanidad.py
│   │   └── contratos.py
│   │
│   ├── routers/                  # Endpoints de la API REST
│   │   ├── dependencia.py        # GET /api/dependencia
│   │   ├── sanidad.py            # GET /api/sanidad
│   │   ├── contratos.py          # GET /api/contratos
│   │   ├── presupuesto.py        # GET /api/presupuesto
│   │   └── mapa.py               # GET /api/mapa
│   │
│   └── scheduler.py              # Actualización automática semanal
│
├── frontend/
│   ├── index.html                # Dashboard + mapa interactivo
│   ├── dependencia.html
│   ├── sanidad.html
│   ├── contratos.html
│   ├── comparativa.html
│   ├── css/                      # Estilos (sin frameworks)
│   └── js/                       # JavaScript vanilla
│
└── data/
    └── observatorio.db           # SQLite (se genera automáticamente)
```

### Stack tecnológico

| Capa | Tecnología | Motivo |
|------|-----------|--------|
| Backend | [FastAPI](https://fastapi.tiangolo.com/) | Async, documentación automática, tipado |
| Base de datos | SQLite + SQLAlchemy | Sin configuración, portable, suficiente para este volumen |
| Frontend | HTML + CSS + JavaScript vanilla | Sin dependencias de build, funciona en cualquier hosting |
| Gráficos | [Chart.js 4](https://www.chartjs.org/) | Ligero, bien documentado |
| Mapa | [Leaflet](https://leafletjs.com/) + GeoJSON | Open source, interactivo |
| Actualización | APScheduler | Refresco semanal automático de datos |

---

## 🔌 API REST

La API está documentada automáticamente en `http://localhost:8000/docs`

### Endpoints principales

```
GET /api/mapa?anyo=2024
    → Todos los indicadores por CCAA para el mapa

GET /api/dependencia?comunidad=Andalucía&anyo=2024
    → Fallecidos y tiempos de espera en dependencia

GET /api/dependencia/totales
    → Total nacional acumulado por año

GET /api/sanidad?anyo=2024
    → Listas de espera y gasto en privada por CCAA

GET /api/sanidad/conciertos
    → Evolución nacional del gasto en sanidad concertada

GET /api/contratos?empresa=Quirónsalud&comunidad=Madrid
    → Contratos filtrados por empresa y/o comunidad

GET /api/contratos/empresas/ranking
    → Top 25 empresas por importe total adjudicado

GET /api/presupuesto/partidos
    → Gasto medio en privada agrupado por partido gobernante

GET /api/presupuesto/partidos/mapa?anyo=2024
    → Partido gobernante por CCAA en un año

GET /api/status
    → Estado del servidor y número de registros en BD

GET /api/update
    → Fuerza actualización de datos desde fuentes oficiales
```

---

## 📅 Actualización de datos

Los datos se actualizan automáticamente cada lunes a las 3:00 AM si se lanza el scheduler:

```bash
python scheduler.py
```

También puedes forzar una actualización manual:
```
http://localhost:8000/api/update
```

---

## ⚖️ Metodología y transparencia

- Los datos de dependencia son estimaciones basadas en los **informes publicados por el IMSERSO** (Panel SAAD), que registra personas fallecidas con resolución pendiente o sin prestación asignada.
- Los datos de sanidad proceden del **Sistema Nacional de Salud (SNS)** del Ministerio de Sanidad.
- Los contratos proceden de **PLACE** y boletines oficiales (BOE, BOJA, BOCM, DOGC...).
- La tabla de partidos gobernantes por CCAA está basada en resultados electorales autonómicos oficiales.
- **Este proyecto tiene carácter informativo y analítico. No constituye acusación ni imputación jurídica contra ninguna institución o persona.**

---

## 🤝 Contribuir

Las contribuciones son bienvenidas, especialmente:

- ✅ Datos más precisos o actualizados de fuentes oficiales
- ✅ Nuevos módulos (empleo, vivienda, pobreza energética...)
- ✅ Mejoras en los fetchers para APIs oficiales adicionales
- ✅ Traducciones y accesibilidad
- ✅ Correcciones metodológicas documentadas

Por favor, abre un issue antes de un pull request para discutir los cambios.

---

## 📄 Licencia

MIT License — libre para usar, modificar y distribuir con atribución.

---

## 🙏 Reconocimientos

Datos procedentes de organismos públicos españoles:
- Instituto Nacional de Estadística (INE)
- Instituto de Mayores y Servicios Sociales (IMSERSO)
- Ministerio de Sanidad, Consumo y Bienestar Social
- Plataforma de Contratación del Sector Público (PLACE)
- Intervención General de la Administración del Estado (IGAE)

---

*ObservatorioES · Proyecto de transparencia ciudadana y data journalism · 2026*
