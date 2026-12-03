---
paths: src/streamlitvalladolid/congreso/mapas.py
---

# Hoja: Congreso Diputados / Mapa electoral

- Selector (`st.selectbox`, en la primera columna de `st.columns([0.45, 0.55])` con `width="stretch"`, para no ocupar todo el ancho de la página) con las opciones de `OPCIONES_MAPA`: mismo patrón que `senado/mapa.py`, no un ancho fijo en píxeles (`ANCHO_SELECTOR` fijo en 420px desbordaba la pantalla en móvil; se quitó por eso). los 4 partidos destacados (Partido Popular, Partido Socialista Obrero Español, VOX, Frente Amplio) y, al final de la lista, "Participación". Cada opción define su columna de porcentaje (`columna_pct`) y su degradado de 5 tonos (`rampa`, claro -> oscuro): azul para Partido Popular y para Participación, rojo para PSOE, verde para VOX, marrón para Frente Amplio. El orden del diccionario es el orden que ve el usuario en el desplegable — no reordenar sin que te lo pidan.
- Datos a nivel municipal: `utils.datos.cargar_votos_municipio_congreso()` (participación, votos y % de los 4 partidos sobre `Votos Totales`, resto de partidos agrupado) cruzado por `CMUN` con `utils.datos.cargar_municipios_valladolid()` (geometría municipal, obtenida fusionando las secciones censales del shapefile del INE).
- Categorización en 5 tramos (quintiles) con `pd.qcut(serie.rank(method="first"), 5, labels=False)`. El `rank` es necesario: sin él, los municipios con 0 votos en un partido pequeño (p. ej. Frente Amplio) generan empates que `qcut` no puede repartir en 5 tramos distintos.
- El popup (`tooltip` de `pdk.Deck`) es siempre el mismo con independencia de la opción elegida en el selector: participación, votos y % de los 4 partidos destacados, y el resto de partidos agrupado.
- El `tooltip` de `pdk.Deck` solo debe llevar la clave `"html"`. Se probó a añadir `"style"` (p. ej. con `transform` para anclar el popup por encima del cursor y evitar que se corte cerca del borde inferior del mapa) y rompió el tooltip por completo en el navegador — deja de verse incluso lejos del borde. Si se vuelve a intentar solucionar el recorte del popup, verificarlo primero en un navegador real, no solo con el agent API (que no detecta este tipo de fallo porque es puramente del lado del cliente).
- Altura del mapa fijada en `ALTO_MAPA` (por encima de los 500 px por defecto de `st.pydeck_chart`) para que se vea la provincia completa; no quitar ni reducir sin que se pida explícitamente.
- Usa `st.pydeck_chart` con un `pydeck.Layer("GeoJsonLayer", ...)`, no `st.map`, porque son polígonos municipales, no puntos.
