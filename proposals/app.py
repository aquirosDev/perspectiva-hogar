"""Perspectiva Hogar: página principal.

Uso:  .venv/bin/python -m streamlit run app.py
"""
import json

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.preparar import GRUPOS, MESES, SERIE
from src.referencia import RESULTADOS

TINTA, OBSERVADO, ESTIMADO = "#14322A", "#1E5B45", "#A3245F"
SUBE, BAJA, LINEA = "#C26A00", "#2F7FA8", "#D3E0D8"

st.set_page_config(page_title="Perspectiva Hogar", page_icon="🧺", layout="centered")


# ---------- Textos y datos ----------
def colones(valor: float, signo: bool = False) -> str:
    texto = f"₡{abs(valor):,.0f}".replace(",", "\u00a0")
    if signo:
        return ("+" if valor >= 0 else "−") + texto
    return texto


def nombre_mes(fecha: pd.Timestamp) -> str:
    return f"{MESES[fecha.month - 1]} de {fecha.year}"


def cargar():
    serie = pd.read_csv(SERIE, parse_dates=["fecha"])
    grupos = pd.read_csv(GRUPOS, parse_dates=["fecha"])
    r = json.loads(RESULTADOS.read_text(encoding="utf-8"))
    for campo in ("fecha_corte", "mes_objetivo", "evaluacion_desde", "evaluacion_hasta"):
        r[campo] = pd.Timestamp(r[campo])
    r["prediccion"], r["mae"] = float(r["prediccion"]), float(r["mae"])
    ultimo = serie["fecha"].iloc[-1]
    if not (r["fecha_corte"] == ultimo == grupos["fecha"].max()):
        raise ValueError("Los archivos son de fechas distintas.")
    if r["mes_objetivo"] != ultimo + pd.DateOffset(months=1):
        raise ValueError("La estimación no es del mes siguiente.")
    return serie, grupos, r


# ---------- Gráficos ----------
def estilo(figura: go.Figure, alto: int) -> go.Figure:
    figura.update_layout(
        height=alto, margin=dict(l=0, r=8, t=8, b=0), showlegend=False,
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Source Sans, sans-serif", size=14, color=TINTA),
        hoverlabel=dict(bgcolor="white", font_color=TINTA), dragmode=False)
    figura.update_xaxes(automargin=True)
    figura.update_yaxes(automargin=True)
    return figura


def grafico_historia(serie: pd.DataFrame, r: dict) -> go.Figure:
    ultimo = serie.iloc[-1]
    figura = go.Figure()
    figura.add_scatter(
        x=serie["fecha"], y=serie["costo"], mode="lines",
        line=dict(color=OBSERVADO, width=2.5),
        customdata=[f"{nombre_mes(f)}<br><b>{colones(c)}</b>"
                    for f, c in zip(serie["fecha"], serie["costo"])],
        hovertemplate="%{customdata}<extra></extra>")
    figura.add_scatter(
        x=[ultimo["fecha"], r["mes_objetivo"]], y=[ultimo["costo"], r["prediccion"]],
        mode="lines", line=dict(color=ESTIMADO, width=2.5, dash="dot"), hoverinfo="skip")
    figura.add_scatter(
        x=[r["mes_objetivo"]], y=[r["prediccion"]], mode="markers",
        marker=dict(color=ESTIMADO, size=11),
        error_y=dict(array=[r["mae"]], color=ESTIMADO, thickness=2, width=5),
        customdata=[f"{nombre_mes(r['mes_objetivo'])} (estimado)<br><b>{colones(r['prediccion'])}</b>"],
        hovertemplate="%{customdata}<extra></extra>")
    meses = len(serie)
    paso = 24 if meses > 90 else 12 if meses > 36 else 6
    marcas = [f for f in serie["fecha"] if (f.year * 12 + f.month - 1) % paso == 0]
    figura.update_xaxes(
        tickvals=marcas, showgrid=False, fixedrange=True,
        ticktext=[f"{MESES[f.month - 1][:3]} {f.year}" if paso == 6 else str(f.year) for f in marcas])
    figura.update_yaxes(tickprefix="₡", tickformat=",.0f", gridcolor=LINEA,
                        nticks=5, fixedrange=True, zeroline=False)
    figura.update_layout(separators=",\u00a0")
    return estilo(figura, 340)


def grafico_grupos(cambios: pd.Series) -> go.Figure:
    figura = go.Figure(go.Bar(
        x=cambios.values, y=cambios.index, orientation="h",
        marker=dict(color=[SUBE if v > 0 else BAJA for v in cambios], cornerradius=4),
        text=[colones(v, signo=True) for v in cambios], textposition="outside",
        cliponaxis=False, hoverinfo="skip"))
    limite = cambios.abs().max()
    figura.update_xaxes(visible=False, fixedrange=True,
                        range=[min(cambios.min(), 0) - limite * .3, max(cambios.max(), 0) + limite * .3])
    figura.update_yaxes(autorange="reversed", fixedrange=True, ticksuffix="  ")
    return estilo(figura, 44 * len(cambios) + 16)


# ---------- Página ----------
try:
    serie, grupos, r = cargar()
except (OSError, ValueError, KeyError, TypeError, IndexError):
    st.title("Perspectiva Hogar")
    st.warning("Los datos no están listos o no coinciden entre sí, así que no "
               "mostramos una estimación. Ejecute de nuevo la preparación de datos.")
    st.stop()

actual, anterior = serie["costo"].iloc[-1], serie["costo"].iloc[-2]
corte, objetivo = r["fecha_corte"], r["mes_objetivo"]

# 1. La respuesta
PROVISIONAL = "Por ahora suponemos que el próximo mes costará lo mismo que este."
st.html(f"""
<style>
.ph-marca {{font-weight:600; color:{OBSERVADO}; margin:0 0 2.2rem}}
.ph-frase {{font-size:clamp(1.7rem, 5.5vw, 2.7rem); line-height:1.18; font-weight:600;
            letter-spacing:-.02em; color:{TINTA}; margin:0; text-wrap:balance}}
.ph-frase b {{color:{ESTIMADO}; white-space:nowrap}}
.ph-rango {{font-size:1.1rem; line-height:1.5; margin:1.1rem 0 0; max-width:36rem}}
</style>
<p class="ph-marca">Perspectiva Hogar</p>
<h1 class="ph-frase">En {nombre_mes(objetivo)}, la comida básica de una persona costaría
cerca de <b>{colones(r['prediccion'])}</b></h1>
<p class="ph-rango">En promedio, la estimación falla por {colones(r['mae'])}. Piense en un valor entre
{colones(r['prediccion'] - r['mae'])} y {colones(r['prediccion'] + r['mae'])}, no en una cifra exacta.
{PROVISIONAL if r["metodo"] == "referencia" else ""}</p>
""")

izquierda, derecha = st.columns(2)
izquierda.metric(f"Último costo, {nombre_mes(corte)}", colones(actual), border=True)
porcentaje = f"{abs(actual / anterior - 1) * 100:.1f}".replace(".", ",")
derecha.metric(f"Cambio frente al mes anterior ({porcentaje} %)",
               colones(actual - anterior, signo=True), border=True)

# 2. La historia
st.subheader("Cómo ha cambiado el costo")
PERIODOS = {"Desde 2011": len(serie), "5 años": 60, "2 años": 24}
periodo = st.segmented_control("Período", list(PERIODOS), default="Desde 2011",
                               label_visibility="collapsed") or "Desde 2011"
st.plotly_chart(grafico_historia(serie.tail(PERIODOS[periodo]), r), theme=None,
                config={"displayModeBar": False})
st.caption("Línea continua: costo publicado. Punto: estimación, con su error habitual. "
           "El eje no empieza en cero.")

# 3. Qué movió el costo
tabla = grupos.pivot(index="fecha", columns="grupo", values="costo")
cambios = (tabla.iloc[-1] - tabla.iloc[-2]).sort_values(ascending=False)
mayores = cambios[cambios.abs().nlargest(6).index].sort_values(ascending=False)
st.subheader(f"Qué movió el costo en {MESES[corte.month - 1]}")
st.plotly_chart(grafico_grupos(mayores), theme=None, config={"displayModeBar": False})
st.caption(f"Los 6 grupos de alimentos con mayor cambio, de {cambios.size}, "
           "en colones por persona.")

# 4. TAREA DEL EQUIPO: su presupuesto (ver TAREAS.md, tarea 3)

# 5. TAREA DEL EQUIPO: ¿Qué tan confiable es? (ver TAREAS.md, tarea 4)

st.divider()
st.caption(f"Fuente: INEC, Canasta Básica Alimentaria 2011, datos a {nombre_mes(corte)}. "
           "Costo mensual por persona en colones corrientes. La estimación es orientativa.")
