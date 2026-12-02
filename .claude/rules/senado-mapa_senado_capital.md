---
paths: src/streamlitvalladolid/senado/mapa_senado_capital.py
---

# Elemento de menú principal: Elecciones al Senado (capital) / Mapa

Esta es una **sección propia del menú principal** (al mismo nivel que "Elecciones al Senado" en el diccionario `PAGES` de `app.py`), colocada justo después de "Elecciones al Senado", con una única hoja llamada "Mapa". No es una hoja más dentro de la sección "Elecciones al Senado". Es el equivalente, para el Senado, de "Congreso Diputados (capital)" (ver `.claude/rules/congreso-mapa_congreso_capital.md`, que explica el mismo patrón con más detalle sobre el origen de los datos).

- El fichero se llama con guion bajo (`mapa_senado_capital.py`), no con guion: un nombre de módulo Python no puede llevar guiones.
- **Solo representa el municipio capital (Valladolid, `CODIGO_MUNICIPIO_CAPITAL = "186"`), nunca el resto de municipios.** El resto de municipios no deben aparecer en el mapa ni en el selector de candidato.
- Nivel de **sección censal** (no municipio), construido a partir de la hoja `Mesas` del `.xls` del Senado (`utils.datos.cargar_votos_seccion_senado_capital()`), con el mismo truco de reconstrucción de `CUSEC` a partir de la columna `Mesa` (`"<distrito>-<sección>-<letra>"`) que en el Congreso.
- Los candidatos representados son los mismos 10 que en `senado/mapa.py` (el top 10 de toda la provincia, calculado una sola vez en `cargar_votos_senado_candidatos()` y reutilizado aquí) — no se recalcula un top 10 distinto solo con los votos de la capital. Si el top 10 provincial cambia de una convocatoria a otra, este mapa cambia con él automáticamente.
- Igual que en el Congreso, hay secciones que aparecen en `Mesas` pero no en el shapefile (mismas 4: probablemente nuevas de 2026 aún no cartografiadas); el `merge` con la geometría es `how="inner"`, así que esas secciones simplemente no se pintan.
- Resto de la estructura igual que `senado/mapa.py`: selector de candidato (columna estrecha, 45% del ancho), color según el partido del candidato detectado por substring en `_rampa_para_candidato()` (`"(PP)"` azul, `"PSOE"` rojo, `"(VOX)"` verde, cualquier otro marrón), 5 categorías por `qcut(rank(method="first"))`, popup con los votos absolutos de los 10 candidatos (siempre los mismos 10, no solo el elegido).
- Centrado del mapa con la **mediana** de los centroides de las secciones (no `union_all().centroid`), por la misma razón que en `congreso/mapa_congreso_capital.py`: hay una sección periférica grande que desplazaría el centro. El `UserWarning` de geopandas por CRS geográfico al calcular esos centroides se silencia a propósito.
