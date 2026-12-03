import json
import warnings

import pandas as pd
import pydeck as pdk
import streamlit as st

from streamlitvalladolid.utils.datos import (
    cargar_secciones_censales_capital,
    cargar_votos_seccion_senado_capital,
)

N_CATEGORIAS = 5
ALPHA_RELLENO = 200
ALTO_MAPA = 900
ZOOM_CAPITAL = 12.0

# Solo reduce el popup en pantallas estrechas (móvil); en pantallas más anchas
# no cambia nada. Va dentro del propio "html" del tooltip (única clave que
# funciona de forma fiable) en vez de como "style" aparte, que ya se probó
# y rompía el popup por completo (ver .claude/rules/senado-mapa.md).
TOOLTIP_ESTILO_MOVIL = (
    "<style>@media (max-width: 600px) {"
    ".popup-mapa{max-width:220px;font-size:11px;white-space:normal;}"
    "}</style>"
)

RAMPA_PP = ["#eff3ff", "#bdd7e7", "#6baed6", "#3182bd", "#08519c"]  # azul
RAMPA_PSOE = ["#fee5d9", "#fcae91", "#fb6a4a", "#de2d26", "#a50f15"]  # rojo
RAMPA_VOX = ["#edf8e9", "#bae4b3", "#74c476", "#31a354", "#006d2c"]  # verde
RAMPA_RESTO = ["#ffffd4", "#fed98e", "#fe9929", "#d95f0e", "#993404"]  # marrón


def _rampa_para_candidato(nombre_candidato: str) -> list[str]:
    if "(PP)" in nombre_candidato:
        return RAMPA_PP
    if "PSOE" in nombre_candidato:
        return RAMPA_PSOE
    if "(VOX)" in nombre_candidato:
        return RAMPA_VOX
    return RAMPA_RESTO


def _hex_a_rgb(color_hex: str) -> list[int]:
    color_hex = color_hex.lstrip("#")
    return [int(color_hex[i : i + 2], 16) for i in (0, 2, 4)]


def _formatear_votos(votos: pd.Series) -> pd.Series:
    return votos.map(lambda v: f"{v:,.0f}".replace(",", "."))


def render() -> None:
    st.title("Elecciones al Senado (capital)")
    st.subheader("Mapa")

    votos = cargar_votos_seccion_senado_capital()
    candidatos = [c for c in votos.columns if c not in ("CUSEC", "VotosTotales") and not c.endswith("_pct")]

    columna_selector, _ = st.columns([0.45, 0.55])
    candidato = columna_selector.selectbox("Candidato a representar", options=candidatos, width="stretch")
    rampa = _rampa_para_candidato(candidato)

    secciones = cargar_secciones_censales_capital()
    datos = secciones.merge(votos, on="CUSEC", how="inner")

    columna_pct = f"{candidato}_pct"
    datos["categoria"] = pd.qcut(datos[columna_pct].rank(method="first"), N_CATEGORIAS, labels=False)
    colores_rgb = [_hex_a_rgb(c) for c in rampa]
    datos["color"] = datos["categoria"].map(lambda c: [*colores_rgb[c], ALPHA_RELLENO])

    for i, nombre_cand in enumerate(candidatos, start=1):
        datos[f"votos_cand{i}_fmt"] = _formatear_votos(datos[nombre_cand])

    geojson = json.loads(datos.to_json())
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

    lineas_tooltip = "".join(
        f"{nombre_cand}: {{votos_cand{i}_fmt}}<br/>" for i, nombre_cand in enumerate(candidatos, start=1)
    )

    st.pydeck_chart(
        pdk.Deck(
            layers=[capa],
            initial_view_state=vista,
            tooltip={
                "html": (
                    f"{TOOLTIP_ESTILO_MOVIL}<div class='popup-mapa'>"
                    f"<b>Sección {{CUSEC}}</b><br/><br/>{lineas_tooltip}</div>"
                )
            },
        ),
        height=ALTO_MAPA,
        alt=f"Votos a {candidato} por sección censal en la capital, Valladolid",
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
