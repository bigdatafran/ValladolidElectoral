---
paths: src/streamlitvalladolid/senado/mapa.py
---

# Hoja: Elecciones al Senado / Mapa electoral

- Selector (`st.selectbox`) con los mismos 10 candidatos con más votos que la hoja "Resultados generales" (`utils.datos.cargar_votos_municipio_senado_candidatos()`, con el mismo `top_n=10` por defecto); no incluye "Resto", solo los 10 nombres.
- El selector ocupa el 45% del ancho de la página: se coloca en la primera columna de `st.columns([0.45, 0.55])` con `width="stretch"`, en vez de un ancho fijo en píxeles (los nombres de candidato son demasiado variables en longitud para fijar un ancho como se hizo en `congreso/mapas.py`).
- El color del degradado depende del partido que lleve el candidato seleccionado entre paréntesis en su propio nombre de columna, detectado por substring en `_rampa_para_candidato()`: `"(PP)"` → azul, `"PSOE"` → rojo (cubre `"SDP (PSOE-IU-MS)"`), `"(VOX)"` → verde; cualquier otro candidato (p. ej. PACMA) → marrón ("resto"). Si una convocatoria futura cambia los candidatos del top 10, revisar que esas comprobaciones de substring sigan siendo correctas.
- El coropleto se calcula igual que en `congreso/mapas.py`: `pd.qcut(serie.rank(method="first"), 5, labels=False)` sobre el % de voto del candidato respecto a `Votos Totales` del municipio (no sobre el recuento absoluto), para 5 categorías siempre completas aunque haya empates en 0.
- El popup (`tooltip` de `pdk.Deck`) muestra el municipio y los votos absolutos de los 10 candidatos, siempre los mismos 10 con independencia del candidato elegido en el selector — no solo el seleccionado.
- El `tooltip` de `pdk.Deck` solo debe llevar la clave `"html"` — ver la nota equivalente en `.claude/rules/congreso-mapas.md` sobre por qué no añadir `"style"` sin probarlo antes en un navegador real.
- El popup se reduce en pantallas estrechas (móvil) con `TOOLTIP_ESTILO_MOVIL` (un `<style>` con `@media (max-width: 600px)` embebido al principio del propio `"html"`, no como clave `"style"` aparte) — mismo mecanismo que en `congreso/mapas.py`, explicado ahí con más detalle.
- Reutiliza `utils.datos.cargar_municipios_valladolid()` para la geometría municipal (la misma que usa el mapa del Congreso).
- Altura del mapa fijada en `ALTO_MAPA` (900 px), igual que en `congreso/mapas.py`, para que se vea la provincia completa.
