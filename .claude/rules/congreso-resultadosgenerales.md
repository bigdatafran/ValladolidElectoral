---
paths: src/streamlitvalladolid/congreso/resultadosgenerales.py
---

# Hoja: Congreso Diputados / Resultados generales

- Usa `utils.datos.cargar_votos_congreso()`, que lee la hoja `Municipios` del `.xls` del Congreso y toma la fila de totales (`Codcir == "Total"`) para dar los votos de cada partido en toda la provincia, ya ordenados de más a menos votos.
- Dibuja un `st.echarts_chart` de barras (eje de categorías = partido, eje de valores = votos), pasando el `DataFrame` de `cargar_votos_congreso()` directamente en `dataset.source` para conservar ese orden descendente.
- No debe leer el `.xls` directamente ni repetir esa lógica: cualquier cambio en qué columnas se consideran "partido" se hace en `COLUMNAS_NO_PARTIDO`, dentro de `utils/datos.py`.
