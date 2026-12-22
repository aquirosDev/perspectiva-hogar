"""Convierte el Excel del INEC en dos tablas limpias.

Uso:  .venv/bin/python -m src.preparar
"""
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
ORIGINALES = RAIZ / "data" / "original"
SERIE = RAIZ / "data" / "cba_mensual.csv"
GRUPOS = RAIZ / "data" / "grupos_mensual.csv"

MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
         "agosto", "setiembre", "octubre", "noviembre", "diciembre"]
ABREVIADOS = {mes[:3]: numero for numero, mes in enumerate(MESES, start=1)}
TOTAL = "Canasta Básica Alimentaria"


def leer_serie(excel: Path) -> pd.DataFrame:
    """Cuadro 2: una fila por mes con el costo nacional por persona."""
    hoja = pd.read_excel(excel, sheet_name="Cuadro 2", header=None)
    mes = hoja[1].astype(str).str.strip().str.lower()
    hoja, mes = hoja[mes.isin(MESES)], mes[mes.isin(MESES)]
    fechas = [pd.Timestamp(int(a), MESES.index(m) + 1, 1) for a, m in zip(hoja[0], mes)]
    return pd.DataFrame({"fecha": fechas, "costo": hoja[2].astype(float).to_numpy()})


def leer_grupos(excel: Path) -> pd.DataFrame:
    """Cuadro 3: una columna por mes y una fila por grupo de alimentos."""
    hoja = pd.read_excel(excel, sheet_name="Cuadro 3", header=None)
    inicio = hoja.index[hoja[0] == "CBA y subgrupo de alimentos"][0]
    columnas = {}
    for columna, texto in hoja.loc[inicio].iloc[1:].dropna().items():
        mes, anio = str(texto).strip().lower().split("-")
        columnas[columna] = pd.Timestamp(2000 + int(anio), ABREVIADOS[mes], 1)
    filas = hoja.loc[inicio + 1:]
    filas = filas[filas[1].notna() & (filas[0] != TOTAL)]
    tabla = filas.set_index(0)[list(columnas)].rename(columns=columnas).astype(float)
    return (tabla.copy().rename_axis("grupo").reset_index()
            .melt(id_vars="grupo", var_name="fecha", value_name="costo")
            [["fecha", "grupo", "costo"]])


def comprobar(serie: pd.DataFrame, grupos: pd.DataFrame) -> None:
    """Detiene el proceso si los datos no son confiables."""
    if serie.empty:
        raise ValueError("No se encontró ningún mes en el Cuadro 2.")
    if serie["fecha"].duplicated().any():
        raise ValueError("Hay meses repetidos en el Cuadro 2.")
    esperados = pd.date_range(serie["fecha"].min(), serie["fecha"].max(), freq="MS")
    faltan = esperados.difference(pd.DatetimeIndex(serie["fecha"]))
    if len(faltan):
        raise ValueError("Faltan meses: " + ", ".join(f"{f:%Y-%m}" for f in faltan))
    if not serie["fecha"].is_monotonic_increasing:
        raise ValueError("Los meses no están en orden.")
    if serie["costo"].isna().any() or (serie["costo"] <= 0).any():
        raise ValueError("Hay costos vacíos o no positivos.")
    if grupos["costo"].isna().any():
        raise ValueError("Hay grupos de alimentos sin costo.")
    total = serie.set_index("fecha")["costo"]
    suma = grupos.groupby("fecha")["costo"].sum()
    if not suma.index.equals(total.index) or ((suma - total).abs() > 0.01).any():
        raise ValueError("La suma de los grupos no coincide con el total.")


def preparar() -> tuple[pd.DataFrame, pd.DataFrame]:
    archivos = list(ORIGINALES.glob("*.xlsx"))
    if not archivos:
        raise FileNotFoundError(f"Guarde el Excel del INEC en {ORIGINALES}")
    # Si hay varias publicaciones, se usa la que llega al mes más reciente.
    excel = max(archivos, key=lambda a: leer_serie(a)["fecha"].max())
    serie, grupos = leer_serie(excel), leer_grupos(excel)
    comprobar(serie, grupos)
    serie.to_csv(SERIE, index=False, date_format="%Y-%m-%d")
    grupos.to_csv(GRUPOS, index=False, date_format="%Y-%m-%d")
    print(f"Archivo: {excel.name}")
    print(f"{len(serie)} meses, de {serie['fecha'].min():%Y-%m} a {serie['fecha'].max():%Y-%m}")
    print(f"{grupos['grupo'].nunique()} grupos; su suma coincide con el total")
    return serie, grupos


if __name__ == "__main__":
    preparar()
