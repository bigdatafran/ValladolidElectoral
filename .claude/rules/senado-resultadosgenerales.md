---
paths: src/streamlitvalladolid/senado/resultadosgenerales.py
---

# Hoja: Elecciones al Senado / Resultados generales

- Usa `utils.datos.cargar_votos_senado_candidatos()`, que lee la hoja `Municipios` del `.xls` del Senado y toma la fila de totales (`Codcir == "Total"`). Las columnas de candidato en ese `.xls` ya vienen formateadas como `"Nombre (SIGLAS)"`; no reformatear ese texto, se usa tal cual.
- Se quedan los 10 candidatos con más votos (parámetro `top_n` de esa función, por defecto 10); el resto se agrupa en una única fila `"Resto"`, sin siglas entre paréntesis.
- Las columnas de candidato se localizan dinámicamente a partir de `"Papeletas a candidaturas"` (todo lo que viene después en el `.xls`), no por una lista fija de nombres — el Senado tiene muchos más candidatos que partidos, y la lista cambia de una convocatoria a otra.
- Gráfico de barras con `st.echarts_chart`; los nombres son largos, así que el eje de categorías lleva `axisLabel.rotate: 45` y el gráfico usa más alto (`height=600`) y más margen inferior (`grid.bottom`) que el de `congreso/resultadosgenerales.py` para que no se corten las etiquetas.
