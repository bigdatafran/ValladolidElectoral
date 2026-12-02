# CLAUDE.md

Este archivo da instrucciones a Claude Code (claude.ai/code) para trabajar con el código de este repositorio.

## Qué es este proyecto

Una app Streamlit con los resultados electorales de la provincia de Valladolid (España), titulada **"Elecciones Generales en Valladolid 2026"**. Cubre tanto el **Congreso de los Diputados** como el **Senado**, incluyendo la aplicación del **método D'Hondt** al reparto de escaños.

Objetivo de despliegue: repositorio de GitHub `ValladolidElectoral`, desplegado en **Streamlit Community Cloud** (streamlit.io/cloud).

## Estructura del proyecto

```
src/streamlitvalladolid/
  app.py              # punto de entrada de la app Streamlit (menú + enrutado)
  __init__.py          # placeholder original de `uv init`, sin relación con la app
  datos/
    DatEscrut_2026_47 CONGRESO.xls   # datos de escrutinio del Congreso
    DatEscrut_2026_47SENADO.xls      # datos de escrutinio del Senado
    PobValladolid.xlsx               # población por municipio a 1-1-2025 (último dato publicado)
  congreso/
    resultadosgenerales.py   # hoja "Resultados generales": gráfico de barras de votos por partido
    mapas.py                 # hoja "Mapa electoral": selectbox de partido + coropleto municipal (pydeck)
    votoxtamu.py              # hoja "Voto por tamaño municipio": tablas de voto x tramo de población
  senado/
    resultadosgenerales.py   # hoja "Resultados generales": top 10 candidatos + Resto
    mapa.py                  # hoja "Mapa electoral": selectbox de candidato + coropleto municipal
  utils/
    datos.py             # carga y cacheo (`st.cache_data`) de los ficheros .xls
  mapas/
    SECC_CE_20260101.*              # shapefile INE original, nacional (106 MB) — en .gitignore, no se sube
    SECC_CE_20260101_VALLADOLID.*   # el mismo, filtrado a CPRO==47; este sí se sube y es el que usa la app
  img/
    logo.png             # cartel de portada ("Inicio"), editado con Pillow a partir de una plantilla
```

- `app.py` define el diccionario `PAGES`, que mapea cada sección del menú principal (`Congreso Diputados`, `Elecciones al Senado`) a sus hojas (`hoja-1`, `hoja-2`) y a la función `render()` de cada módulo correspondiente.
- La página "Inicio" (`render_inicio()` en `app.py`) solo muestra `img/logo.png` centrado con `st.image`; no lleva texto ni otro contenido — si se cambia, no reintroducir el bloque de texto de bienvenida que había antes.
- **Cada hoja del menú vive en su propio fichero**, dentro de la carpeta de su sección (`congreso/` o `senado/`), y expone una función `render()` sin argumentos que dibuja el contenido. `app.py` las importa y las invoca según la selección del menú lateral — no debe contener el contenido de las hojas directamente.
- Para añadir una hoja nueva: crear el fichero en `congreso/` o `senado/` con su `render()`, y añadir la entrada correspondiente al diccionario `PAGES` en `app.py`.
- Los datos de origen (ficheros `.xls` del escrutinio oficial) están en `src/streamlitvalladolid/datos/`:
  - `DatEscrut_2026_47 CONGRESO.xls` — resultados del Congreso. Hoja `Municipios`: una fila por municipio más una fila de totales (`Codcir == "Total"`), con una columna por candidatura.
  - `DatEscrut_2026_47SENADO.xls` — resultados del Senado. Hoja `Municipios`: igual que en Congreso, pero las columnas de candidatura son por candidato individual (no por partido), con el nombre ya formateado como `"Nombre (SIGLAS)"`, y empiezan justo después de la columna `"Papeletas a candidaturas"`.
  - `PobValladolid.xlsx` — población por municipio de la provincia a 1-1-2025 (último dato publicado por el INE; no hay de 2026). Una sola hoja, `tabla-2904` (nombre de tabla del INE). Dos filas de cabecera (`" "`/`"Total"` y `" "`/`"2025"`), luego 225 filas de datos y una fila final en blanco a descartar. Columna A: código de municipio + nombre juntos en un solo texto (p. ej. `"47001 Adalia"`, 5 dígitos: `47` + el mismo código de 3 dígitos que `CMUN` del shapefile y que `Codmun` del `.xls` de escrutinio, sin el cero inicial de provincia). Columna B: población total. Se lee con `utils.datos.cargar_poblacion_municipios()`.
- La carga de los `.xls` se centraliza en `utils/datos.py` (funciones cacheadas con `@st.cache_data`); las hojas de `congreso/` y `senado/` no deben leer los ficheros directamente, sino importar de ahí.
- El shapefile de secciones censales del INE (año 2026) lo descargó el usuario manualmente desde la web del INE, con ámbito nacional (36.669 secciones, 106 MB) — ese original (`SECC_CE_20260101.*`) está en `.gitignore` porque supera el límite de 100 MB de GitHub. Lo que usa la app, y lo que sí está en el repo, es `SECC_CE_20260101_VALLADOLID.*`: el mismo shapefile ya filtrado a `CPRO == "47"` (566 secciones, <1 MB en total), generado una sola vez con geopandas. `utils/datos.cargar_secciones_censales_valladolid()` lee ese fichero ya filtrado (el filtro por `CPRO` que aplica es ahora redundante pero se deja por seguridad) y reproyecta de ETRS89 UTM 30N (EPSG:25830) a WGS84 (EPSG:4326) para el mapa. Columnas relevantes: `CUSEC` (código de sección), `CMUN`/`NMUN` (municipio), `CPRO`/`NPRO` (provincia). Si se necesitara volver a generar este fichero (por ejemplo, con una versión más reciente del INE), repetir el filtrado por `CPRO` sobre el shapefile nacional y guardar el resultado con el mismo sufijo `_VALLADOLID`.
- El mapa se dibuja con `st.pydeck_chart` (`pydeck.Layer("GeoJsonLayer", ...)`), no con `st.map`, porque son polígonos y no puntos.
- `utils/datos.cargar_municipios_valladolid()` obtiene los límites municipales fusionando (`dissolve`) las secciones censales por `CMUN`, ya que el shapefile del INE solo trae secciones, no municipios.
- `utils/datos.cargar_votos_municipio_congreso()` da, por municipio, la participación y los 4 partidos de `PARTIDOS_DESTACADOS` (Partido Popular → `PP`, PSOE → `PSOE`, VOX → `VOX`, Frente Amplio → `FA`): votos absolutos y % sobre `Votos Totales`, más el resto de partidos agrupado (`Votos Candidaturas` menos esos 4). El cruce con la geometría se hace por `CMUN` (código INE de municipio a 3 dígitos, derivado de `Codmun` en el `.xls`).

## Reglas por hoja (`.claude/rules/`)

El detalle de cómo está construida cada hoja del menú (qué widgets usa, qué columnas espera, qué no se debe romper al tocarla) **no vive en este archivo**, para no cargar el contexto con detalle de UI de cada hoja a medida que se añadan más. Vive en `.claude/rules/<sección>-<hoja>.md`, un fichero por hoja, con frontmatter `paths:` apuntando al `.py` de esa hoja — se carga automáticamente al tocar ese fichero.

Al crear una hoja nueva: además de añadirla a `PAGES` en `app.py` (ver más arriba), crear su `.claude/rules/<sección>-<hoja>.md` con el mismo frontmatter `paths:`.

Las decisiones de estilo visual (colores, tipografía, tamaños) de toda la app, no de una hoja en concreto, viven en `.claude/rules/estilos.md` (frontmatter `paths:` apuntando a `.streamlit/config.toml` y `app.py`). Cualquier cambio de estilo nuevo se añade ahí, no en este archivo ni repartido en las reglas de cada hoja.

## Cómo ejecutar la app

```
uv run streamlit run src/streamlitvalladolid/app.py
```

El punto de entrada `streamlitvalladolid` definido en `pyproject.toml` (`[project.scripts]`) solo imprime un mensaje de saludo; no tiene relación con la ejecución de la app Streamlit.

## Convenciones de trabajo

- **El gestor de paquetes es `uv`** — usar `uv add <paquete>`, `uv run`, `uv sync`, etc. No usar pip ni poetry directamente.
- **Nunca añadir una dependencia Python (`uv add` o editar `pyproject.toml`) sin pedir autorización explícita al usuario primero.** Ya están instalados `pandas` y `xlrd` (lectura de los `.xls` del escrutinio), `openpyxl` (lectura de `.xlsx`, para `PobValladolid.xlsx`) y `geopandas` (con `shapely`, `pyproj`, `pyogrio`, para el shapefile de secciones censales); para cualquier otro paquete pedir permiso antes.
- Versión de Python fijada en `.python-version` a 3.13 (`requires-python = ">=3.13"` en `pyproject.toml`).
- `.venv/` está en `.gitignore` y nunca debe subirse al repositorio.

## Idioma

El contenido de la app (títulos, menús, textos) debe escribirse en español, acorde al público objetivo.
