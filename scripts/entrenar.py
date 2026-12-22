"""Prepara la CBA del INEC y genera los resultados que consume la aplicación."""

import argparse
import json
import math
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, root_mean_squared_error
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
MONTHS = dict(enumerate(
    "enero febrero marzo abril mayo junio julio agosto setiembre octubre noviembre diciembre".split(), 1
))
MONTH_NUMBERS = {name: number for number, name in MONTHS.items()}
MONTH_NUMBERS["septiembre"] = 9


def read_series(path):
    workbook = load_workbook(path, read_only=True, data_only=True)
    records = []
    try:
        sheet = workbook["Cuadro 2"]
        sheet.reset_dimensions()
        rows = sheet.iter_rows(min_row=3, max_col=3, values_only=True)
        headers = tuple(str(cell).strip() for cell in next(rows))
        if headers != ("Año", "Mes", "Costo per cápita mensual total"):
            raise ValueError("El encabezado del Cuadro 2 no coincide con el formato esperado.")
        for year, month, cost in rows:
            if not isinstance(year, int):
                continue
            if not isinstance(cost, (int, float)) or not math.isfinite(cost) or cost <= 0:
                raise ValueError(f"Costo inválido en {month} {year}.")
            date = pd.Timestamp(year, MONTH_NUMBERS[str(month).strip().lower()], 1)
            records.append((date, cost))
    finally:
        workbook.close()
    series = pd.DataFrame(records, columns=["mes", "costo_crc"]).set_index("mes").sort_index()
    if len(series) < 48 or not series.index.equals(
        pd.date_range(series.index.min(), series.index.max(), freq="MS")
    ):
        raise ValueError("Se requieren al menos 48 meses consecutivos, sin duplicados.")
    return series["costo_crc"]


def features(cost):
    return pd.DataFrame({
        "mes_anterior": cost.shift(1),
        "hace_un_ano": cost.shift(12),
        "media_tres_meses": cost.shift(1).rolling(3).mean(),
    })


def fit(x, y):
    return make_pipeline(StandardScaler(), Ridge(alpha=1.0)).fit(x, y)


def generate(cost, output):
    x = features(cost).dropna()
    y = cost.loc[x.index]
    validation_x, test_x = x.iloc[-24:-12], x.iloc[-12:]
    validation_y, test_y = y.loc[validation_x.index], y.loc[test_x.index]

    model = fit(x.iloc[:-24], y.iloc[:-24])
    selected = "Ridge" if mean_absolute_error(
        validation_y, model.predict(validation_x)
    ) < mean_absolute_error(validation_y, validation_x["mes_anterior"]) else "Último mes"

    model = fit(x.iloc[:-12], y.iloc[:-12])
    test = pd.DataFrame({
        "observado": test_y,
        "ridge": model.predict(test_x),
        "ultimo_mes": test_x["mes_anterior"],
    })
    metrics = {
        name: {
            "mae": mean_absolute_error(test_y, test[column]),
            "rmse": root_mean_squared_error(test_y, test[column]),
        }
        for name, column in (("Ridge", "ridge"), ("Último mes", "ultimo_mes"))
    }

    next_month = cost.index[-1] + pd.offsets.MonthBegin()
    extended = cost.reindex(cost.index.append(pd.DatetimeIndex([next_month])))
    forecast = (
        fit(x, y).predict(features(extended).loc[[next_month]])[0]
        if selected == "Ridge" else float(cost.iloc[-1])
    )
    results = {
        "fecha_corte": cost.index[-1].date().isoformat(),
        "mes_objetivo": next_month.date().isoformat(),
        "pronostico_crc": float(forecast),
        "metodo": selected,
        "metricas_prueba": metrics,
    }
    output.mkdir(parents=True, exist_ok=True)
    cost.to_csv(output / "cba_mensual.csv")
    test.to_csv(output / "evaluacion.csv")
    (output / "resultados.json").write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("excel", type=Path, help="Archivo histórico de CBA con el Cuadro 2.")
    args = parser.parse_args()
    generate(read_series(args.excel), ROOT / "data")
