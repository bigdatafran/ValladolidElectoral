import json
import warnings

import pandas as pd
import pydeck as pdk
import streamlit as st

from streamlitvalladolid.utils.datos import (
    PARTIDOS_DESTACADOS,
    cargar_secciones_censales_capital,
    cargar_votos_seccion_congreso_capital,
)

N_CATEGORIAS = 5
ALPHA_RELLENO = 200
ALTO_MAPA = 900
ZOOM_CAPITAL = 12.0

# Solo reduce el popup en pantallas estrechas (móvil); en pantallas más anchas
# no cambia nada. Va dentro del propio "html" del tooltip (única clave que
# funciona de forma fiable) en vez de como "style" aparte, que ya se probó
# y rompía el popup por completo (ver .claude/rules/congreso-mapas.md).
TOOLTIP_ESTILO_MOVIL = (
    "<style>@media (max-width: 600px) {"
    ".popup-mapa{max-width:220px;font-size:11px;white-space:normal;}"
    "}</style>"
)

# Opciones del selector: columna de porcentaje a representar y su degradado
# de 5 tonos (claro -> oscuro). Misma paleta que congreso/mapas.py.
OPCIONES_MAPA = {
    "Partido Popular": {
        "columna_pct": "PP_pct",
        "rampa": ["#eff3ff", "#bdd7e7", "#6baed6", "#3182bd", "#08519c"],  # azul
    },
    "Partido Socialista Obrero Español": {
        "columna_pct": "PSOE_pct",
        "rampa": ["#fee5d9", "#fcae91", "#fb6a4a", "#de2d26", "#a50f15"],  # rojo
    },
    "VOX": {
        "columna_pct": "VOX_pct",
        "rampa": ["#edf8e9", "#bae4b3", "#74c476", "#31a354", "#006d2c"],  # verde
    },
    "Frente Amplio": {
        "columna_pct": "FA_pct",
        "rampa": ["#ffffd4", "#fed98e", "#fe9929", "#d95f0e", "#993404"],  # marrón
    },
    "Participación": {
        "columna_pct": "Participacion_pct",
        "rampa": ["#f7fbff", "#c6dbef", "#6baed6", "#2171b5", "#084594"],  # azul
    },
}


def _hex_a_rgb(color_hex: str) -> list[int]:
    color_hex = color_hex.lstrip("#")
    return [int(color_hex[i : i + 2], 16) for i in (0, 2, 4)]


def _formatear_votos(votos: pd.Series) -> pd.Series:
    return votos.map(lambda v: f"{v:,.0f}".replace(",", "."))


def _formatear_pct(pct: pd.Series) -> pd.Series:
    return pct.map(lambda v: f"{v:.1f} %")


def render() -> None:
    st.title("Congreso Diputados (capital)")
    st.subheader("Mapa")

    columna_selector, _ = st.columns([0.45, 0.55])
    opcion = columna_selector.selectbox(
        "Dato a representar", options=list(OPCIONES_MAPA.keys()), width="stretch"
    )
    columna_pct = OPCIONES_MAPA[opcion]["columna_pct"]
    rampa = OPCIONES_MAPA[opcion]["rampa"]

    votos = cargar_votos_seccion_congreso_capital()
    secciones = cargar_secciones_censales_capital()
    datos = secciones.merge(votos, on="CUSEC", how="inner")

    datos["categoria"] = pd.qcut(datos[columna_pct].rank(method="first"), N_CATEGORIAS, labels=False)
    colores_rgb = [_hex_a_rgb(c) for c in rampa]
    datos["color"] = datos["categoria"].map(lambda c: [*colores_rgb[c], ALPHA_RELLENO])

    datos["Participacion_fmt"] = _formatear_pct(datos["Participacion_pct"])
    datos["Resto_votos_fmt"] = _formatear_votos(datos["Resto_votos"])
    datos["Resto_pct_fmt"] = _formatear_pct(datos["Resto_pct"])
    for columna in PARTIDOS_DESTACADOS.values():
        datos[f"{columna}_votos_fmt"] = _formatear_votos(datos[f"{columna}_votos"])
        datos[f"{columna}_pct_fmt"] = _formatear_pct(datos[f"{columna}_pct"])

    geojson = json.loads(datos.to_json())
    # Centrado robusto: la mediana de los centroides evita que alguna sección
    # periférica muy grande (pero poco poblada) descentre la vista inicial.
    with warnings.catch_warnings():
        # El aviso de geopandas sobre CRS geográfico no aplica aquí: solo se
        # usa para centrar la cámara, no se necesita precisión geométrica.
        warnings.simplefilter("ignore", category=UserWarning)
        centroides = datos.geometry.centroid
    centro_lon, centro_lat = centroides.x.median(), centroides.y.median()

    capa = pdk.Layer(
        "GeoJsonLayer",
        data=geojson,
        stroked=True,
        filled=True,
        get_fill_color="properties.color",
        get_line_color=[90, 90, 90, 180],
        line_width_min_pixels=1,
        pickable=True,
    )
    vista = pdk.ViewState(latitude=centro_lat, longitude=centro_lon, zoom=ZOOM_CAPITAL)

    st.pydeck_chart(
        pdk.Deck(
            layers=[capa],
            initial_view_state=vista,
            tooltip={
                "html": (
                    TOOLTIP_ESTILO_MOVIL + "<div class='popup-mapa'>"
                    "<b>Sección {CUSEC}</b><br/>"
                    "Participación: {Participacion_fmt}<br/><br/>"
                    "Partido Popular: {PP_votos_fmt} ({PP_pct_fmt})<br/>"
                    "PSOE: {PSOE_votos_fmt} ({PSOE_pct_fmt})<br/>"
                    "VOX: {VOX_votos_fmt} ({VOX_pct_fmt})<br/>"
                    "Frente Amplio: {FA_votos_fmt} ({FA_pct_fmt})<br/>"
                    "Resto de partidos: {Resto_votos_fmt} ({Resto_pct_fmt})"
                    "</div>"
                )
            },
        ),
        height=ALTO_MAPA,
        alt=f"{opcion} por sección censal en la capital, Valladolid",
    )

    limites = datos.groupby("categoria")[columna_pct].agg(["min", "max"]).sort_index()
    leyenda = "".join(
        f'<div style="display:flex;align-items:center;gap:6px;margin-right:16px;">'
        f'<span style="width:14px;height:14px;border-radius:3px;background:{rampa[i]};'
        f'display:inline-block;"></span>'
        f"<span>{limites.loc[i, 'min']:.1f} % – {limites.loc[i, 'max']:.1f} %</span>"
        f"</div>"
        for i in range(N_CATEGORIAS)
    )
    st.html(f'<div style="display:flex;flex-wrap:wrap;margin-top:8px;">{leyenda}</div>')
