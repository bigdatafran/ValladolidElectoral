import streamlit as st

from streamlitvalladolid.utils.datos import TAMANO_MUNICIPIO_LABELS, cargar_votos_tamano_municipio_congreso

FORMATO_VOTOS = "%,d"
FORMATO_PCT = "%.1f%%"


def render() -> None:
    st.title("Congreso Diputados")
    st.subheader("Distribución del voto por tamaño de población municipal y partido político")

    datos = cargar_votos_tamano_municipio_congreso()

    tabla_abs = datos.pivot_table(
        index="Tamano", columns="Partido", values="Votos", aggfunc="sum", observed=False
    )
    tabla_abs = tabla_abs.reindex(TAMANO_MUNICIPIO_LABELS)
    orden_partidos = tabla_abs.sum(axis=0).sort_values(ascending=False).index
    tabla_abs = tabla_abs[orden_partidos]
    tabla_abs.index.name = "Tamaño de municipio"

    tabla_pct_columnas = tabla_abs.div(tabla_abs.sum(axis=0), axis=1) * 100
    tabla_pct_filas = tabla_abs.div(tabla_abs.sum(axis=1), axis=0) * 100

    config_abs = {partido: st.column_config.NumberColumn(format=FORMATO_VOTOS) for partido in tabla_abs.columns}
    config_pct = {partido: st.column_config.NumberColumn(format=FORMATO_PCT) for partido in tabla_abs.columns}

    st.markdown("#### Cantidad absoluta de votos obtenidos por tamaño municipio")
    st.dataframe(
        tabla_abs,
        column_config=config_abs,
        alt="Votos absolutos al Congreso por tramo de tamaño de municipio y partido",
    )

    st.markdown("#### Porcentaje de votos (por columnas) por tamaño municipio")
    st.dataframe(
        tabla_pct_columnas,
        column_config=config_pct,
        alt="Reparto del voto de cada partido entre los tramos de tamaño de municipio, cada columna suma 100%",
    )

    st.markdown("#### Porcentaje de votos (por filas) por tamaño municipio")
    st.dataframe(
        tabla_pct_filas,
        column_config=config_pct,
        alt="Reparto del voto dentro de cada tramo de tamaño de municipio entre partidos, cada fila suma 100%",
    )
