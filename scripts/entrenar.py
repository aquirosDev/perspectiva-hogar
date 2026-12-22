"""Prepara la CBA del INEC y genera los resultados que consume la aplicación."""

import argparse
import json
import math
import sys
from pathlib import Path

import joblib
import pandas as pd
from openpyxl import load_workbook
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, root_mean_squared_error
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.datos import COLUMNAS, comprobar_grupos  # noqa: E402

# Aumentar al cambiar las variables, los métodos o la evaluación.
MODEL_VERSION = "2.0"
VALIDATION_MONTHS, TEST_MONTHS = 24, 12
ALPHAS = (0.1, 1.0, 10.0, 100.0)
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


def change_features(cost):
    """Cambios relativos al último costo conocido antes del mes que se predice."""
    last = cost.shift(1)
    return pd.DataFrame({
        "hace_dos_meses": cost.shift(2) / last - 1,
        "hace_tres_meses": cost.shift(3) / last - 1,
        "hace_un_ano": cost.shift(12) / last - 1,
        "media_tres_meses": last.rolling(3).mean() / last - 1,
        "media_seis_meses": last.rolling(6).mean() / last - 1,
    })


def fit(x, y, alpha=1.0):
    return make_pipeline(StandardScaler(), Ridge(alpha=alpha)).fit(x, y)


def predict(cost, months, method, alpha=1.0):
    """Predice cada mes entrenando solo con los meses anteriores."""
    last = cost.shift(1)
    if method == "Último mes":
        return last.loc[months]
    change = method == "Ridge de variación"
    x = (change_features if change else features)(cost).dropna()
    y = cost / last - 1 if change else cost
    values = []
    for month in months:
        train = x.index[x.index < month]
        value = fit(x.loc[train], y.loc[train], alpha).predict(x.loc[[month]])[0]
        values.append(last[month] * (1 + value) if change else value)
    return pd.Series(values, index=months)


def read_groups(path):
    """Cuadro 3: costo mensual de cada grupo de alimentos."""
    sheet = pd.read_excel(path, sheet_name="Cuadro 3", header=None)
    start = sheet.index[sheet[0] == "CBA y subgrupo de alimentos"][0]
    short = {name[:3]: number for name, number in MONTH_NUMBERS.items()}
    columns = {}
    for column, text in sheet.loc[start].iloc[1:].dropna().items():
        month, year = str(text).strip().lower().split("-")
        columns[column] = pd.Timestamp(2000 + int(year), short[month], 1)
    rows = sheet.loc[start + 1:]
    rows = rows[rows[1].notna() & (rows[0] != "Canasta Básica Alimentaria")]
    table = rows.set_index(0)[list(columns)].rename(columns=columns).astype(float).copy()
    return (table.rename_axis("grupo").reset_index()
            .melt(id_vars="grupo", var_name="mes", value_name="costo_crc")
            [["mes", "grupo", "costo_crc"]])


def generate(cost, groups, output, models):
    comprobar_grupos(groups, cost.rename_axis("mes").reset_index())
    test_months = cost.index[-TEST_MONTHS:]
    validation_months = cost.index[-TEST_MONTHS - VALIDATION_MONTHS:-TEST_MONTHS]

    def validation_mae(method, alpha=1.0):
        return mean_absolute_error(
            cost.loc[validation_months], predict(cost, validation_months, method, alpha)
        )

    # La penalización y el método se escogen en validación. La prueba solo informa.
    by_alpha = {alpha: validation_mae("Ridge de variación", alpha) for alpha in ALPHAS}
    alphas = {method: 1.0 for method in COLUMNAS}
    alphas["Ridge de variación"] = min(by_alpha, key=by_alpha.get)
    validation = {method: validation_mae(method, alphas[method]) for method in COLUMNAS}
    selected = min(validation, key=validation.get)

    test = pd.DataFrame({"observado": cost.loc[test_months]})
    metrics = {}
    for method, column in COLUMNAS.items():
        test[column] = predict(cost, test_months, method, alphas[method])
        metrics[method] = {
            "mae": mean_absolute_error(test.observado, test[column]),
            "rmse": root_mean_squared_error(test.observado, test[column]),
        }

    next_month = cost.index[-1] + pd.offsets.MonthBegin()
    extended = cost.reindex(cost.index.append(pd.DatetimeIndex([next_month])))
    forecast = predict(extended, pd.DatetimeIndex([next_month]), selected, alphas[selected]).iloc[0]
    results = {
        "fecha_corte": cost.index[-1].date().isoformat(),
        "mes_objetivo": next_month.date().isoformat(),
        "pronostico_crc": float(forecast),
        "metodo": selected,
        "alpha": None if selected == "Último mes" else alphas[selected],
        "validacion_desde": validation_months[0].date().isoformat(),
        "validacion_hasta": validation_months[-1].date().isoformat(),
        "mae_validacion": validation,
        "prueba_desde": test_months[0].date().isoformat(),
        "prueba_hasta": test_months[-1].date().isoformat(),
        "metricas_prueba": metrics,
        "version_modelo": MODEL_VERSION,
    }
    archive = output / "pronosticos"
    for folder in (archive, models):
        folder.mkdir(parents=True, exist_ok=True)
    cost.to_csv(output / "cba_mensual.csv", encoding="utf-8")
    groups.to_csv(output / "grupos_mensual.csv", index=False, date_format="%Y-%m-%d", encoding="utf-8")
    test.to_csv(output / "evaluacion.csv", encoding="utf-8")
    text = json.dumps(results, ensure_ascii=False, indent=2) + "\n"
    (output / "resultados.json").write_text(text, encoding="utf-8")
    # Un pronóstico archivado no se modifica: después se compara con el dato publicado.
    saved = archive / f"{next_month:%Y-%m}.json"
    if not saved.exists():
        saved.write_text(text, encoding="utf-8")

    change = selected == "Ridge de variación"
    model = None
    if selected != "Último mes":
        x = (change_features if change else features)(cost).dropna()
        y = (cost / cost.shift(1) - 1 if change else cost).loc[x.index]
        model = fit(x, y, alphas[selected])
    joblib.dump({"version_modelo": MODEL_VERSION, "metodo": selected, "fecha_corte": results["fecha_corte"], "modelo": model},
                models / "modelo.joblib")
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("excel", type=Path, help="Archivo histórico de CBA con los cuadros 2 y 3.")
    args = parser.parse_args()
    result = generate(read_series(args.excel), read_groups(args.excel), ROOT / "data", ROOT / "models")
    print(json.dumps(result, ensure_ascii=False, indent=2))
