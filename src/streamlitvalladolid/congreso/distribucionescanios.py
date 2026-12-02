import streamlit as st

from streamlitvalladolid.utils.datos import (
    cargar_poblacion_municipios,
    cargar_votos_tamano_municipio_congreso,
)

ESCANOS_VALLADOLID = 5
UMBRAL_PCT = 3.0


def _reparto_dhondt(votos: dict[str, int], escanos: int) -> dict[str, int]:
    """Reparto de escaños por la Ley D'Hondt: los `escanos` cocientes más
    altos entre todos los partidos, de entre votos/1, votos/2, ..., votos/escanos."""
    cocientes = [
        (voto / divisor, partido)
        for partido, voto in votos.items()
        for divisor in range(1, escanos + 1)
    ]
    cocientes.sort(key=lambda c: c[0], reverse=True)

    resultado = dict.fromkeys(votos, 0)
    for _, partido in cocientes[:escanos]:
        resultado[partido] += 1
    return resultado


def render() -> None:
    st.title("Congreso Diputados")
    st.subheader("Distribución de escaños")

    st.info(
        "En este apartado se va a hacer una simulación de distribución de escaños "
        "teniendo solamente en cuenta los votos de los municipios que tienen una "
        "población entre los dos datos que a continuación debe seleccionar el usuario." \
        " El máximo debe ser menor o igual que 302.614 que es la población de Valladolid capital"
    )

    poblacion_maxima = int(cargar_poblacion_municipios()["Poblacion"].max())

    if "poblacion_desde" not in st.session_state:
        st.session_state["poblacion_desde"] = 0
    if "poblacion_hasta" not in st.session_state:
        st.session_state["poblacion_hasta"] = poblacion_maxima

    columna_desde, columna_hasta = st.columns(2)
    with columna_desde:
        st.number_input(
            "Población desde:",
            min_value=0,
            max_value=st.session_state["poblacion_hasta"] - 1,
            step=1,
            key="poblacion_desde",
        )
    with columna_hasta:
        st.number_input(
            "Población hasta (máximo: 302.614):",
            min_value=st.session_state["poblacion_desde"] + 1,
            max_value=poblacion_maxima,
            step=1,
            key="poblacion_hasta",
        )

    _, columna_boton, _ = st.columns([1, 1, 1])
    with columna_boton:
        calcular = st.button("Calcular", width="stretch")

    if calcular:
        poblacion_desde = st.session_state["poblacion_desde"]
        poblacion_hasta = st.session_state["poblacion_hasta"]

        datos = cargar_votos_tamano_municipio_congreso()
        seleccion = datos[datos["Poblacion"].between(poblacion_desde, poblacion_hasta)]
        votos_partido = seleccion.groupby("Partido")["Votos"].sum()
        total_votos = int(votos_partido.sum())

        if total_votos == 0:
            st.warning("No hay ningún municipio con población en ese rango.")
            return

        pct_partido = votos_partido / total_votos * 100
        votos_validos = votos_partido[pct_partido >= UMBRAL_PCT].astype(int).to_dict()

        escanos = _reparto_dhondt(votos_validos, ESCANOS_VALLADOLID)
        escanos_ordenados = sorted(escanos.items(), key=lambda kv: kv[1], reverse=True)

        desde_fmt = f"{poblacion_desde:,}".replace(",", ".")
        hasta_fmt = f"{poblacion_hasta:,}".replace(",", ".")
        st.markdown(
            f"Teniendo en cuenta solo los municipios que tienen entre "
            f"{desde_fmt} y {hasta_fmt} habitantes, la distribución "
            f"de escaños para la provincia de Valladolid sería la siguiente:"
        )
        for partido, n_escanos in escanos_ordenados:
            st.write(f"- **{partido}**: {n_escanos} escaño{'s' if n_escanos != 1 else ''}")
