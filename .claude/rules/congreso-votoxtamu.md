---
paths: src/streamlitvalladolid/congreso/votoxtamu.py
---

# Hoja: Congreso Diputados / Voto por tamaño municipio

- Usa `utils.datos.cargar_votos_tamano_municipio_congreso()`, que da el voto al Congreso en formato largo (una fila por municipio y partido) con una columna `Tamano` ya calculada: el tramo de tamaño poblacional del municipio, según `utils.datos.TAMANO_MUNICIPIO_BINS`/`TAMANO_MUNICIPIO_LABELS` (`"0 a 250"`, `"251 a 500"`, `"501 a 1000"`, `"1001 a 5000"`, `"5001 a 25000"`, `"Capital"`). La categoría `"Capital"` no está ligada al municipio de Valladolid por código: es simplemente todo lo que supera 25.000 habitantes, que en la práctica solo incluye a la capital (el segundo municipio más poblado, Laguna de Duero, tiene ~23.000). Si en el futuro otro municipio superase los 25.000 habitantes, también caería en "Capital" aunque no lo sea — revisar si eso sigue siendo aceptable.
- La población viene de `utils.datos.cargar_poblacion_municipios()` (lee `datos/PobValladolid.xlsx`, hoja `tabla-2904`), cruzada por `CMUN`. Es un dato de población de 2025 (el más reciente publicado), no de 2026; no hay un fichero de población para 2026.
- Se muestran 3 tablas de doble entrada (filas = tramo de tamaño, columnas = siglas de partido, en el mismo orden en los tres casos — de más a menos votos totales):
  1. "Cantidad absoluta de votos obtenidos por tamaño municipio" — votos absolutos.
  2. "Porcentaje de votos (por columnas) por tamaño municipio" — cada columna (partido) suma 100%; muestra cómo se reparte el electorado de ese partido entre tamaños de municipio.
  3. "Porcentaje de votos (por filas) por tamaño municipio" — cada fila (tramo) suma 100%; muestra el reparto de voto entre partidos dentro de ese tramo.
- Las tres tablas parten de la misma `tabla_abs` (pivot_table de `Tamano` x `Partido`), para que el orden de filas y columnas sea idéntico en las tres. No recalcular cada tabla por separado.
- Formato con `column_config.NumberColumn`: `"%,d"` para votos absolutos, `"%.1f%%"` para porcentajes — no usar Pandas Styler para esto (ver `references/data-display.md` del skill de Streamlit: Styler es solo para color, no para formato, con `st.dataframe`).
