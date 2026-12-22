from pathlib import Path
import json

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

DATA = Path(__file__).resolve().parent / "data"
MONTHS = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()


def month_label(date):
    return f"{MONTHS[date.month - 1]} de {date.year}"


def colones(amount, decimals=0):
    number = f"{amount:,.{decimals}f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return f"₡{number}"


st.set_page_config(page_title="Perspectiva Hogar", layout="wide")
st.title("Perspectiva Hogar")
st.markdown("**Costa Rica · Canasta Básica Alimentaria**")
st.caption("Costo mensual de referencia por persona, en colones corrientes. Prototipo visual.")

try:
    series = pd.read_csv(DATA / "cba_mensual.csv", parse_dates=["mes"])
    evaluation = pd.read_csv(DATA / "evaluacion.csv", parse_dates=["mes"])
    result = json.loads((DATA / "resultados.json").read_text())
except (OSError, ValueError):
    st.error("No se pudieron cargar los resultados. Consultá las instrucciones del repositorio.")
    st.stop()

last = series.iloc[-1]
forecast = result["pronostico_crc"]
target_month = pd.Timestamp(result["mes_objetivo"])
change = last.costo_crc / series.costo_crc.iloc[-2] - 1
forecast_change = forecast / last.costo_crc - 1

current, monthly, predicted = st.columns(3)
current.metric("Último costo observado", colones(last.costo_crc), delta=None)
current.caption(month_label(last.mes).capitalize())
monthly.metric("Variación mensual observada", f"{change:+.2%}")
monthly.caption("Respecto al mes anterior")
predicted.metric("Pronóstico del próximo mes", colones(forecast))
predicted.caption(f"{month_label(target_month).capitalize()} · {result['metodo']}")

st.subheader("Evolución del costo")
period = st.selectbox("Período", ["Últimos 24 meses", "Últimos 60 meses", "Todo el histórico"])
history = series.tail({"Últimos 24 meses": 24, "Últimos 60 meses": 60}.get(period, len(series)))
chart = go.Figure()
chart.add_scatter(
    x=history.mes, y=history.costo_crc, name="Observado", line={"color": "#087F68", "width": 3}
)
chart.add_scatter(
    x=[last.mes, target_month], y=[last.costo_crc, forecast], mode="lines+markers", name="Pronóstico",
    line={"color": "#AE601D", "width": 3, "dash": "dash"},
)
chart.update_layout(
    yaxis={"tickprefix": "₡", "title": "Colones por persona"},
    legend={"orientation": "h"}, margin={"t": 16, "b": 20, "l": 10, "r": 10},
    hovermode="x unified",
)
st.plotly_chart(chart, config={"displaylogo": False})

simulation, comparison = st.columns([1, 1])
with simulation:
    st.subheader("Simulá tu presupuesto")
    budget = st.number_input("Presupuesto mensual de ejemplo en colones", min_value=0, value=200000, step=5000)
    st.metric("Presupuesto estimado", colones(budget * forecast / last.costo_crc))
    st.caption(f"Aplica la variación prevista de la canasta ({forecast_change:+.2%}) con consumo constante.")
with comparison:
    st.subheader("Cómo se evaluó el pronóstico")
    st.caption(
        f"Prueba de {month_label(evaluation.mes.iloc[0])} a {month_label(evaluation.mes.iloc[-1])}. "
        "El MAE mide el error promedio en colones por persona."
    )
    st.caption("El método del pronóstico se escogió con un tramo de validación anterior al de esta tabla.")
    metrics = pd.DataFrame(result["metricas_prueba"]).T
    st.table(metrics.map(lambda value: colones(value, 2)).rename(columns={"mae": "MAE", "rmse": "RMSE"}))

with st.expander("Predicciones de los meses de prueba"):
    st.line_chart(
        evaluation.rename(columns={"observado": "Observado", "ridge": "Ridge", "ultimo_mes": "Último mes"}),
        x="mes", y=["Observado", "Ridge", "Último mes"],
    )
st.caption("Fuente: [INEC · Series históricas de la CBA, Cuadro 2](https://admin.inec.cr/node/58073).")
