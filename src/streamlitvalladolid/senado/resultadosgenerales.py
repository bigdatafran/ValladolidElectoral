import streamlit as st

from streamlitvalladolid.utils.datos import cargar_votos_senado_candidatos


def render() -> None:
    st.title("Elecciones al Senado")
    st.subheader("Resultados generales")

    votos = cargar_votos_senado_candidatos()

    st.echarts_chart(
        {
            "tooltip": {"trigger": "axis"},
            "grid": {"containLabel": True, "bottom": 160},
            "dataset": {"source": votos},
            "xAxis": {"type": "category", "axisLabel": {"rotate": 45}},
            "yAxis": {},
            "series": [{"type": "bar", "encode": {"x": "Candidato", "y": "Votos"}}],
        },
        height=600,
        alt=f"Votos a candidatos al Senado en Valladolid, {votos.iloc[0]['Candidato']} en cabeza",
    )
