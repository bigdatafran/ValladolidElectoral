import streamlit as st

from streamlitvalladolid.utils.datos import cargar_votos_congreso


def render() -> None:
    st.title("Congreso Diputados")
    st.subheader("Resultados generales")

    votos = cargar_votos_congreso()

    st.echarts_chart(
        {
            "tooltip": {"trigger": "axis"},
            "dataset": {"source": votos},
            "xAxis": {"type": "category"},
            "yAxis": {},
            "series": [{"type": "bar", "encode": {"x": "Partido", "y": "Votos"}}],
        },
        alt=f"Votos por partido al Congreso en Valladolid, {votos.iloc[0]['Partido']} en cabeza",
    )
