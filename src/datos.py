"""Carga los resultados y comprueba que pertenezcan a la misma versión."""

import json
import math
from pathlib import Path

import pandas as pd

COLUMNAS = {"Ridge": "ridge", "Ridge de variación": "ridge_variacion", "Último mes": "ultimo_mes"}


def exigir(condicion, mensaje):
    if not condicion:
        raise ValueError(mensaje)


def comprobar_serie(serie):
    exigir(len(serie) >= 2, "La serie no tiene suficientes meses.")
    esperados = pd.date_range(serie.mes.min(), serie.mes.max(), freq="MS")
    exigir(pd.Index(serie.mes).equals(esperados), "Hay meses repetidos, faltantes o desordenados.")
    exigir((serie.costo_crc > 0).all(), "Hay costos vacíos o no positivos.")


def comprobar_grupos(grupos, serie):
    exigir(grupos.costo_crc.notna().all(), "Hay grupos de alimentos sin costo.")
    exigir(not grupos.duplicated(["mes", "grupo"]).any(), "Hay grupos repetidos.")
    suma, total = grupos.groupby("mes").costo_crc.sum(), serie.set_index("mes").costo_crc
    exigir(suma.index.equals(total.index), "Los grupos y el total cubren meses distintos.")
    exigir(((suma - total).abs() <= 0.01).all(), "La suma de los grupos no coincide con el total.")


def cargar(carpeta):
    """Devuelve serie, grupos, evaluación y resultados, o lanza ValueError."""
    carpeta = Path(carpeta)
    try:
        serie, grupos, evaluacion = (
            pd.read_csv(carpeta / nombre, parse_dates=["mes"], encoding="utf-8")
            for nombre in ("cba_mensual.csv", "grupos_mensual.csv", "evaluacion.csv")
        )
        resultado = json.loads((carpeta / "resultados.json").read_text(encoding="utf-8"))
        comprobar_serie(serie)
        comprobar_grupos(grupos, serie)
        corte = serie.mes.iloc[-1]
        exigir(pd.Timestamp(resultado["fecha_corte"]) == corte, "La serie y el pronóstico no coinciden.")
        exigir(pd.Timestamp(resultado["mes_objetivo"]) == corte + pd.offsets.MonthBegin(),
               "El pronóstico no es del mes siguiente.")
        exigir(evaluacion.mes.iloc[0] == pd.Timestamp(resultado["prueba_desde"])
               and evaluacion.mes.iloc[-1] == pd.Timestamp(resultado["prueba_hasta"]) == corte,
               "La evaluación es de otra versión.")
        exigir(bool(resultado["version_modelo"]), "Falta la versión del modelo.")
        exigir(resultado["metodo"] in COLUMNAS, "Método desconocido.")
        valores = [resultado["pronostico_crc"]]
        for metodo, columna in COLUMNAS.items():
            exigir(evaluacion[columna].notna().all(), "Faltan predicciones.")
            valores += [resultado["metricas_prueba"][metodo][m] for m in ("mae", "rmse")]
        exigir(all(math.isfinite(v) and v >= 0 for v in valores) and valores[0] > 0,
               "Hay resultados inválidos.")
    except (OSError, KeyError, TypeError, IndexError, AttributeError) as error:
        raise ValueError(f"Resultados incompletos: {error}") from error
    return serie, grupos, evaluacion, resultado


def pronosticos_anteriores(carpeta, serie):
    """Compara los pronósticos archivados con los costos ya publicados."""
    costos, filas = serie.set_index("mes").costo_crc, []
    for archivo in sorted((Path(carpeta) / "pronosticos").glob("*.json")):
        try:
            anterior = json.loads(archivo.read_text(encoding="utf-8"))
            mes, valor = pd.Timestamp(anterior["mes_objetivo"]), float(anterior["pronostico_crc"])
            metodo = anterior["metodo"]
        except (OSError, ValueError, KeyError, TypeError):
            continue
        if mes in costos.index:
            filas.append({"mes": mes, "metodo": metodo, "pronostico": valor,
                          "publicado": costos[mes], "error": abs(costos[mes] - valor)})
    return pd.DataFrame(filas)
