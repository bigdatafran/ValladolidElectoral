from pathlib import Path

import streamlit as st

from streamlitvalladolid.congreso import distribucionescanios as congreso_distribucionescanios
from streamlitvalladolid.congreso import mapa_congreso_capital as congreso_mapa_capital
from streamlitvalladolid.congreso import mapas as congreso_mapas
from streamlitvalladolid.congreso import resultadosgenerales as congreso_resultadosgenerales
from streamlitvalladolid.congreso import votoxtamu as congreso_votoxtamu
from streamlitvalladolid.senado import mapa as senado_mapa
from streamlitvalladolid.senado import mapa_senado_capital as senado_mapa_capital
from streamlitvalladolid.senado import resultadosgenerales as senado_resultadosgenerales

PAGES = {
    "Congreso Diputados": {
        "Resultados generales": congreso_resultadosgenerales.render,
        "Mapa electoral": congreso_mapas.render,
        "Voto por tamaño municipio": congreso_votoxtamu.render,
        "Distribución de escaños": congreso_distribucionescanios.render,
    },
    "Congreso Diputados (capital)": {
        "Mapa": congreso_mapa_capital.render,
    },
    "Elecciones al Senado": {
        "Resultados generales": senado_resultadosgenerales.render,
        "Mapa electoral": senado_mapa.render,
    },
    "Elecciones al Senado (capital)": {
        "Mapa": senado_mapa_capital.render,
    },
}


LOGO = Path(__file__).resolve().parent / "img" / "logo.png"


def render_inicio() -> None:
    _, columna_centro, _ = st.columns([1, 2, 1])
    with columna_centro:
        st.image(
            str(LOGO),
            width="stretch",
            alt="Elecciones Generales, 29N, Noviembre 2026, Provincia de Valladolid",
        )


def render_footer() -> None:
    st.divider()
    st.caption("© Francisco Rodríguez Redondo")


def render_sidebar() -> tuple[str | None, str | None]:
    st.sidebar.title("Elecciones generales")
    st.sidebar.caption("29 de Noviembre 2026")
    seccion = st.sidebar.radio(
        "Elección",
        options=["Inicio", *PAGES.keys()],
        index=0,
        label_visibility="collapsed",
    )

    if seccion == "Inicio":
        return None, None

    hoja = st.sidebar.radio(seccion, options=list(PAGES[seccion].keys()))
    return seccion, hoja


def main() -> None:
    st.set_page_config(
        page_title="Elecciones Generales en Valladolid 2026",
        page_icon="🗳️",
        layout="wide",
    )

    seccion, hoja = render_sidebar()

    if seccion is None:
        render_inicio()
    else:
        PAGES[seccion][hoja]()

    render_footer()


if __name__ == "__main__":
    main()
