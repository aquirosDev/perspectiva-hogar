"""Predicción de referencia: el próximo mes cuesta lo mismo que este.

Escribe data/resultados.json, el archivo que lee la página. El modelo del
equipo deberá escribir ese mismo archivo, con los mismos campos.

Uso:  .venv/bin/python -m src.referencia
"""
import json

import pandas as pd

from src.preparar import RAIZ, SERIE

RESULTADOS = RAIZ / "data" / "resultados.json"
MESES_EVALUADOS = 12


def calcular(serie: pd.DataFrame) -> dict:
    costo = serie.set_index("fecha")["costo"]
    error = (costo - costo.shift(1)).tail(MESES_EVALUADOS)
    corte = costo.index[-1]
    return {
        "metodo": "referencia",
        "fecha_corte": f"{corte:%Y-%m-%d}",
        "mes_objetivo": f"{corte + pd.DateOffset(months=1):%Y-%m-%d}",
        "prediccion": float(costo.iloc[-1]),
        "mae": float(error.abs().mean()),
        "rmse": float((error ** 2).mean() ** 0.5),
        "evaluacion_desde": f"{error.index[0]:%Y-%m-%d}",
        "evaluacion_hasta": f"{error.index[-1]:%Y-%m-%d}",
    }


if __name__ == "__main__":
    resultado = calcular(pd.read_csv(SERIE, parse_dates=["fecha"]))
    RESULTADOS.write_text(json.dumps(resultado, indent=2), encoding="utf-8")
    print(json.dumps(resultado, indent=2))
