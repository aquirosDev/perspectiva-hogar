from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.datos import cargar, pronosticos_anteriores
from src.simulacion import presupuesto_estimado

DATA = Path(__file__).resolve().parent / "data"
MONTHS = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()


def month_label(date):
    return f"{MONTHS[date.month - 1]} de {date.year}"


def porcentaje(value):
    return f"{value:+.2%}".replace(".", ",").replace("-", "−")


def cambio(amount):
    return ("+" if amount >= 0 else "−") + colones(abs(amount))


def colones(amount, decimals=0):
    number = f"{amount:,.{decimals}f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return f"₡{number}"


st.set_page_config(page_title="Perspectiva Hogar", layout="wide")
st.title("Perspectiva Hogar")
st.markdown("**Costa Rica · Canasta Básica Alimentaria**")
st.caption("Costo mensual de referencia por persona, en colones corrientes. Prototipo visual.")

try:
    series, groups, evaluation, result = cargar(DATA)
except ValueError:
    st.error("Los resultados faltan o no coinciden entre sí, por eso no mostramos un pronóstico. "
             "Consultá las instrucciones del repositorio.")
    st.stop()

last = series.iloc[-1]
forecast = result["pronostico_crc"]
target_month = pd.Timestamp(result["mes_objetivo"])
change = last.costo_crc / series.costo_crc.iloc[-2] - 1
forecast_change = forecast / last.costo_crc - 1
method = result["metodo"]
errors = {name: values["mae"] for name, values in result["metricas_prueba"].items()}
error = errors[method]

st.header(
    f"En {month_label(target_month)}, la comida básica de una persona costaría cerca de "
    f":orange[{colones(forecast)}]"
)
st.markdown(
    f"En los últimos {len(evaluation)} meses, este método falló en promedio por {colones(error)}. "
    f"Pensá en un valor entre {colones(forecast - error)} y {colones(forecast + error)}, no en una cifra exacta."
)

current, monthly, predicted = st.columns(3)
current.metric("Último costo observado", colones(last.costo_crc), delta=None)
current.caption(month_label(last.mes).capitalize())
monthly.metric("Variación mensual observada", porcentaje(change))
monthly.caption("Respecto al mes anterior")
predicted.metric("Pronóstico del próximo mes", colones(forecast))
predicted.caption(f"{month_label(target_month).capitalize()} · {method}")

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
    error_y={"type": "data", "array": [0, error], "color": "#AE601D", "thickness": 1.5},
)
step = {24: 6, 60: 12}.get(len(history), 24)
ticks = [m for m in history.mes if (m.year * 12 + m.month - 1) % step == 0]
chart.update_xaxes(
    tickvals=ticks, hoverformat="%m/%Y",
    ticktext=[f"{MONTHS[m.month - 1][:3]} {m.year}" if step == 6 else str(m.year) for m in ticks],
)
chart.update_layout(
    yaxis={"tickprefix": "₡", "title": "Colones por persona", "tickformat": ",.0f"},
    legend={"orientation": "h"}, margin={"t": 16, "b": 20, "l": 10, "r": 10},
    hovermode="x unified", separators=",.",
)
st.plotly_chart(chart, config={"displaylogo": False})
st.caption("La barra vertical del pronóstico muestra su error promedio. El eje de costos no empieza en cero.")

table = groups.pivot(index="mes", columns="grupo", values="costo_crc")
moves = table.iloc[-1] - table.iloc[-2]
top = moves[moves.abs().nlargest(6).index].sort_values()
limit = top.abs().max() or 1
st.subheader(f"Qué movió el costo en {month_label(last.mes)}")
bars = go.Figure(go.Bar(
    x=top.values, y=top.index, orientation="h", text=[cambio(v) for v in top],
    marker={"color": ["#C26A00" if v > 0 else "#2F7FA8" for v in top]},
    textposition="outside", cliponaxis=False, hoverinfo="skip",
))
bars.update_xaxes(visible=False, range=[min(top.min(), 0) - limit * .3, max(top.max(), 0) + limit * .3])
bars.update_yaxes(ticksuffix="  ", automargin=True)
bars.update_layout(height=280, margin={"t": 8, "b": 8, "l": 0, "r": 8})
st.plotly_chart(bars, config={"displayModeBar": False})
st.caption(f"Los {len(top)} grupos de alimentos con mayor cambio, de {len(moves)}, en colones por persona. "
           "El pronóstico usa solo el costo total.")

simulation, comparison = st.columns([1, 1])
with simulation:
    st.subheader("Simulá tu presupuesto")
    budget = st.number_input("Presupuesto mensual de ejemplo en colones", min_value=0, value=200000, step=5000)
    st.metric("Presupuesto estimado", colones(presupuesto_estimado(budget, forecast, last.costo_crc)))
    st.caption(f"Aplica la variación prevista de la canasta ({porcentaje(forecast_change)}) con consumo constante.")
with comparison:
    st.subheader("Cómo se evaluó el pronóstico")
    st.caption(
        f"Prueba de {month_label(evaluation.mes.iloc[0])} a {month_label(evaluation.mes.iloc[-1])}. "
        "El MAE mide el error promedio en colones por persona."
    )
    best = min(errors, key=errors.get)
    if best == method:
        st.markdown(f"**{method}**, el método del pronóstico, fue el que menos falló en la prueba.")
    else:
        st.markdown(f"En la prueba falló menos **{best}** ({colones(errors[best])}) que **{method}**, "
                    f"el método del pronóstico ({colones(error)}).")
    st.caption("El método del pronóstico se escogió con un tramo de validación anterior al de esta tabla. "
               "No se cambia después de ver la prueba.")
    metrics = pd.DataFrame(result["metricas_prueba"]).T
    st.table(metrics.map(lambda value: colones(value, 2)).rename(columns={"mae": "MAE", "rmse": "RMSE"}))

with st.expander("Predicciones de los meses de prueba"):
    st.line_chart(
        evaluation.rename(columns={"observado": "Observado", "ridge": "Ridge",
                                   "ridge_variacion": "Ridge de variación", "ultimo_mes": "Último mes"}),
        x="mes", y=["Observado", "Ridge", "Ridge de variación", "Último mes"],
    )
past = pronosticos_anteriores(DATA, series)
if not past.empty:
    with st.expander("Pronósticos anteriores frente al dato publicado"):
        st.table(pd.DataFrame({
            "Mes": past.mes.map(month_label), "Método": past.metodo,
            "Pronóstico": past.pronostico.map(colones), "Publicado": past.publicado.map(colones),
            "Error": past.error.map(colones),
        }).set_index("Mes"))
st.caption("Fuente: [INEC · Series históricas de la CBA, Cuadro 2](https://admin.inec.cr/node/58073).")
