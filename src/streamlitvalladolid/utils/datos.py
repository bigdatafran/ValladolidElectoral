import warnings
from pathlib import Path

import geopandas as gpd
import pandas as pd
import streamlit as st

DATOS_DIR = Path(__file__).resolve().parent.parent / "datos"
FICHERO_CONGRESO = DATOS_DIR / "DatEscrut_2026_47 CONGRESO.xls"
FICHERO_SENADO = DATOS_DIR / "DatEscrut_2026_47SENADO.xls"
FICHERO_POBLACION = DATOS_DIR / "PobValladolid.xlsx"

# Tramos de tamaño poblacional de los municipios (límites superiores de cada
# tramo salvo el último, que agrupa todo lo que queda por encima: en la
# práctica solo la capital, Valladolid, supera los 25.000 habitantes).
TAMANO_MUNICIPIO_BINS = [-1, 250, 500, 1000, 5000, 25000, float("inf")]
TAMANO_MUNICIPIO_LABELS = [
    "0 a 250",
    "251 a 500",
    "501 a 1000",
    "1001 a 5000",
    "5001 a 25000",
    "Capital",
]

MAPAS_DIR = Path(__file__).resolve().parent.parent / "mapas"
# Ya filtrado a Valladolid a partir del shapefile nacional del INE (ese original
# pesa 106 MB, por encima del límite de GitHub de 100 MB; no se sube al repo).
FICHERO_SECCIONES = MAPAS_DIR / "SECC_CE_20260101_VALLADOLID.shp"
CODIGO_PROVINCIA_VALLADOLID = "47"
CODIGO_MUNICIPIO_CAPITAL = "186"  # Valladolid capital

COLUMNAS_NO_PARTIDO = {
    "Codcir",
    "Codmun",
    "Municipio",
    "Censo",
    "Certif. Alta",
    "Censo Total",
    "Votos Totales",
    "Votos Nulos",
    "Votos Blancos",
    "Abstención",
    "Votos Válidos",
    "Votos Candidaturas",
    "ESCAÑOS EN BLANCO",
}

# Partidos destacados en el mapa por municipio: nombre completo -> columna del .xls
PARTIDOS_DESTACADOS = {
    "Partido Popular": "PP",
    "Partido Socialista Obrero Español": "PSOE",
    "VOX": "VOX",
    "Frente Amplio": "FA",
}

# Las 12 candidaturas al Congreso (columnas iguales en las hojas Municipios y Mesas).
PARTIDOS_CONGRESO_TODOS = [
    "PSOE",
    "FO",
    "SALF",
    "PANCAL-URCI",
    "MUNDO+JUSTO",
    "VOX",
    "PACMA",
    "FE de las JONS",
    "PODEMOS",
    "PCTE",
    "PP",
    "FA",
]


def _leer_hoja_municipios_congreso() -> pd.DataFrame:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", category=pd.errors.Pandas4Warning)
        return pd.read_excel(FICHERO_CONGRESO, sheet_name="Municipios", engine="xlrd")


@st.cache_data
def cargar_votos_congreso() -> pd.DataFrame:
    """Votos totales por partido en la provincia, de más a menos votos."""
    datos = _leer_hoja_municipios_congreso()

    fila_total = datos[datos["Codcir"] == "Total"].iloc[0]
    columnas_partidos = [c for c in datos.columns if c not in COLUMNAS_NO_PARTIDO]

    votos = fila_total[columnas_partidos].astype(int).sort_values(ascending=False)
    return pd.DataFrame({"Partido": votos.index, "Votos": votos.to_numpy()})


@st.cache_data
def cargar_votos_municipio_congreso() -> pd.DataFrame:
    """Resultados del Congreso por municipio: participación y los 4 partidos
    destacados (votos y % sobre el total de votantes), más el resto de
    partidos agrupado."""
    datos = _leer_hoja_municipios_congreso()
    municipios = datos[datos["Codcir"] != "Total"].copy()
    municipios["CMUN"] = municipios["Codmun"].astype(int).astype(str).str.zfill(3)

    resultado = pd.DataFrame(
        {
            "CMUN": municipios["CMUN"],
            "Municipio": municipios["Municipio"],
            "Censo": municipios["Censo Total"],
            "VotosTotales": municipios["Votos Totales"],
            "Participacion_pct": municipios["Votos Totales"] / municipios["Censo Total"] * 100,
        }
    )

    for columna in PARTIDOS_DESTACADOS.values():
        resultado[f"{columna}_votos"] = municipios[columna]
        resultado[f"{columna}_pct"] = municipios[columna] / municipios["Votos Totales"] * 100

    columnas_destacadas = list(PARTIDOS_DESTACADOS.values())
    resultado["Resto_votos"] = municipios["Votos Candidaturas"] - municipios[columnas_destacadas].sum(axis=1)
    resultado["Resto_pct"] = resultado["Resto_votos"] / municipios["Votos Totales"] * 100

    return resultado


@st.cache_data
def cargar_votos_seccion_congreso_capital() -> pd.DataFrame:
    """Resultados del Congreso por sección censal, solo para el municipio
    capital (Valladolid), a partir de la hoja `Mesas` (agregando sus mesas
    por sección): participación y los 4 partidos destacados (votos y % sobre
    el total de votantes), más el resto de partidos agrupado."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", category=pd.errors.Pandas4Warning)
        mesas = pd.read_excel(FICHERO_CONGRESO, sheet_name="Mesas", engine="xlrd")

    mesas = mesas[mesas["Codcir"] != "Total"]
    capital = mesas[mesas["Codmun"].astype(int).astype(str) == CODIGO_MUNICIPIO_CAPITAL].copy()

    # "Mesa" viene como "<distrito>-<sección>-<letra>" (p. ej. "1-001-A").
    partes_mesa = capital["Mesa"].str.split("-", expand=True)
    distrito = partes_mesa[0].astype(int).astype(str).str.zfill(2)
    seccion = partes_mesa[1]
    capital["CUSEC"] = CODIGO_PROVINCIA_VALLADOLID + CODIGO_MUNICIPIO_CAPITAL + distrito + seccion

    agregados = capital.groupby("CUSEC", as_index=False).agg(
        {
            "Censo Total": "sum",
            "Votos Totales": "sum",
            "ESCAÑOS EN BLANCO": "sum",
            **{columna: "sum" for columna in PARTIDOS_CONGRESO_TODOS},
        }
    )

    resultado = pd.DataFrame(
        {
            "CUSEC": agregados["CUSEC"],
            "VotosTotales": agregados["Votos Totales"],
            "Participacion_pct": agregados["Votos Totales"] / agregados["Censo Total"] * 100,
        }
    )

    for columna in PARTIDOS_DESTACADOS.values():
        resultado[f"{columna}_votos"] = agregados[columna]
        resultado[f"{columna}_pct"] = agregados[columna] / agregados["Votos Totales"] * 100

    columnas_destacadas = list(PARTIDOS_DESTACADOS.values())
    total_candidaturas = agregados[PARTIDOS_CONGRESO_TODOS].sum(axis=1) + agregados["ESCAÑOS EN BLANCO"]
    resultado["Resto_votos"] = total_candidaturas - agregados[columnas_destacadas].sum(axis=1)
    resultado["Resto_pct"] = resultado["Resto_votos"] / agregados["Votos Totales"] * 100

    return resultado


def _leer_hoja_municipios_senado() -> pd.DataFrame:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", category=pd.errors.Pandas4Warning)
        return pd.read_excel(FICHERO_SENADO, sheet_name="Municipios", engine="xlrd")


@st.cache_data
def cargar_votos_senado_candidatos(top_n: int = 10) -> pd.DataFrame:
    """Votos por candidato al Senado en la provincia, de más a menos votos.

    Cada columna de candidato en el .xls ya viene como "Nombre (SIGLAS)".
    Se quedan los `top_n` con más votos tal cual, y el resto se agrupa en
    una única fila "Resto".
    """
    datos = _leer_hoja_municipios_senado()

    fila_total = datos[datos["Codcir"] == "Total"].iloc[0]
    inicio_candidatos = datos.columns.get_loc("Papeletas a candidaturas") + 1
    columnas_candidatos = datos.columns[inicio_candidatos:]

    votos = fila_total[columnas_candidatos].astype(int).sort_values(ascending=False)
    principales = votos.iloc[:top_n]
    resto = int(votos.iloc[top_n:].sum())

    resultado = pd.DataFrame({"Candidato": principales.index, "Votos": principales.to_numpy()})
    resultado.loc[len(resultado)] = ["Resto", resto]
    return resultado


@st.cache_data
def cargar_votos_municipio_senado_candidatos(top_n: int = 10) -> pd.DataFrame:
    """Votos por municipio de los `top_n` candidatos al Senado con más votos
    en la provincia, en % sobre el total de votantes del municipio."""
    datos = _leer_hoja_municipios_senado()
    municipios = datos[datos["Codcir"] != "Total"].copy()
    municipios["CMUN"] = municipios["Codmun"].astype(int).astype(str).str.zfill(3)

    fila_total = datos[datos["Codcir"] == "Total"].iloc[0]
    inicio_candidatos = datos.columns.get_loc("Papeletas a candidaturas") + 1
    columnas_candidatos = datos.columns[inicio_candidatos:]
    candidatos_top = (
        fila_total[columnas_candidatos].astype(int).sort_values(ascending=False).index[:top_n]
    )

    resultado = pd.DataFrame(
        {
            "CMUN": municipios["CMUN"],
            "Municipio": municipios["Municipio"],
            "VotosTotales": municipios["Votos Totales"],
        }
    )
    for candidato in candidatos_top:
        resultado[candidato] = municipios[candidato]
        resultado[f"{candidato}_pct"] = municipios[candidato] / municipios["Votos Totales"] * 100

    return resultado


@st.cache_data
def cargar_votos_seccion_senado_capital(top_n: int = 10) -> pd.DataFrame:
    """Votos por sección censal, solo para el municipio capital (Valladolid),
    de los `top_n` candidatos al Senado con más votos en la provincia
    (los mismos que `cargar_votos_senado_candidatos`), a partir de la hoja
    `Mesas` agregada por sección."""
    candidatos_top = cargar_votos_senado_candidatos(top_n=top_n)
    candidatos_top = candidatos_top.loc[candidatos_top["Candidato"] != "Resto", "Candidato"]

    with warnings.catch_warnings():
        warnings.simplefilter("ignore", category=pd.errors.Pandas4Warning)
        mesas = pd.read_excel(FICHERO_SENADO, sheet_name="Mesas", engine="xlrd")

    mesas = mesas[mesas["Codcir"] != "Total"]
    capital = mesas[mesas["Codmun"].astype(int).astype(str) == CODIGO_MUNICIPIO_CAPITAL].copy()

    # "Mesa" viene como "<distrito>-<sección>-<letra>" (p. ej. "1-001-A").
    partes_mesa = capital["Mesa"].str.split("-", expand=True)
    distrito = partes_mesa[0].astype(int).astype(str).str.zfill(2)
    seccion = partes_mesa[1]
    capital["CUSEC"] = CODIGO_PROVINCIA_VALLADOLID + CODIGO_MUNICIPIO_CAPITAL + distrito + seccion

    agregados = capital.groupby("CUSEC", as_index=False).agg(
        {"Votos Totales": "sum", **{candidato: "sum" for candidato in candidatos_top}}
    )

    resultado = pd.DataFrame({"CUSEC": agregados["CUSEC"], "VotosTotales": agregados["Votos Totales"]})
    for candidato in candidatos_top:
        resultado[candidato] = agregados[candidato]
        resultado[f"{candidato}_pct"] = agregados[candidato] / agregados["Votos Totales"] * 100

    return resultado


@st.cache_data
def cargar_poblacion_municipios() -> pd.DataFrame:
    """Población por municipio a 1-1-2025 (último dato publicado por el INE)."""
    datos = pd.read_excel(FICHERO_POBLACION, sheet_name="tabla-2904", header=None, skiprows=2)
    datos.columns = ["etiqueta", "Poblacion"]
    datos = datos.dropna(subset=["Poblacion"]).copy()
    datos["CMUN"] = datos["etiqueta"].str.extract(r"^47(\d{3})")
    datos["Poblacion"] = datos["Poblacion"].astype(int)
    return datos[["CMUN", "Poblacion"]]


@st.cache_data
def cargar_votos_tamano_municipio_congreso() -> pd.DataFrame:
    """Votos al Congreso por municipio y partido, con el tramo de tamaño
    poblacional de cada municipio (ver `TAMANO_MUNICIPIO_LABELS`)."""
    datos = _leer_hoja_municipios_congreso()
    municipios = datos[datos["Codcir"] != "Total"].copy()
    municipios["CMUN"] = municipios["Codmun"].astype(int).astype(str).str.zfill(3)

    columnas_partido = [c for c in municipios.columns if c not in COLUMNAS_NO_PARTIDO]
    votos_largo = municipios.melt(
        id_vars=["CMUN"], value_vars=columnas_partido, var_name="Partido", value_name="Votos"
    )

    poblacion = cargar_poblacion_municipios()
    votos_largo = votos_largo.merge(poblacion, on="CMUN", how="left")
    votos_largo["Tamano"] = pd.cut(
        votos_largo["Poblacion"], bins=TAMANO_MUNICIPIO_BINS, labels=TAMANO_MUNICIPIO_LABELS
    )

    return votos_largo


@st.cache_data
def cargar_secciones_censales_valladolid() -> gpd.GeoDataFrame:
    """Secciones censales de la provincia de Valladolid, en coordenadas WGS84."""
    secciones = gpd.read_file(FICHERO_SECCIONES)
    secciones = secciones[secciones["CPRO"] == CODIGO_PROVINCIA_VALLADOLID]
    return secciones.to_crs(epsg=4326)


@st.cache_data
def cargar_municipios_valladolid() -> gpd.GeoDataFrame:
    """Límites municipales de Valladolid, obtenidos al fusionar sus secciones censales."""
    secciones = cargar_secciones_censales_valladolid()
    municipios = secciones.dissolve(by="CMUN", as_index=False)
    return municipios[["CMUN", "NMUN", "geometry"]]


@st.cache_data
def cargar_secciones_censales_capital() -> gpd.GeoDataFrame:
    """Secciones censales del municipio capital (Valladolid), en WGS84."""
    secciones = cargar_secciones_censales_valladolid()
    secciones = secciones[secciones["CMUN"] == CODIGO_MUNICIPIO_CAPITAL]
    return secciones[["CUSEC", "geometry"]]
