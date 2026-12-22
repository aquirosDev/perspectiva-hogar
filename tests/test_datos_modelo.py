import json
import shutil
from pathlib import Path

import joblib
import pandas as pd
import pytest

from scripts import entrenar
from src.datos import cargar, pronosticos_anteriores
from src.simulacion import presupuesto_estimado

ROOT = Path(__file__).resolve().parents[1]
EXCEL = ROOT / "data/original/seEconomCBA112026-01.xlsx"


@pytest.fixture(scope="module")
def costo():
    return entrenar.read_series(EXCEL)


@pytest.fixture
def datos(tmp_path):
    return Path(shutil.copytree(ROOT / "data", tmp_path / "data"))


def test_datos_publicados_son_coherentes(datos):
    serie, grupos, evaluacion, _ = cargar(datos)
    assert len(serie) == 191 and grupos.grupo.nunique() == 17 and len(evaluacion) == 12


@pytest.mark.parametrize("cambio", ["duplicado", "faltante", "atrasado"])
def test_rechaza_series_incorrectas(datos, cambio):
    ruta = datos / "cba_mensual.csv"
    lineas = ruta.read_text().splitlines()
    lineas = {"duplicado": lineas + lineas[-1:], "faltante": lineas[:50] + lineas[51:],
              "atrasado": lineas[:-3]}[cambio]
    ruta.write_text("\n".join(lineas) + "\n")
    with pytest.raises(ValueError):
        cargar(datos)


def test_presupuesto():
    assert presupuesto_estimado(200000, 50000, 50000) == 200000
    assert presupuesto_estimado(200000, 55000, 50000) == pytest.approx(220000)
    with pytest.raises(ValueError):
        presupuesto_estimado(-1, 1, 1)


@pytest.mark.parametrize("metodo", list(entrenar.COLUMNAS))
def test_no_usa_datos_del_futuro(costo, metodo):
    meses = costo.index[-12:-9]
    alterado = costo.copy()
    alterado.loc[meses[-1]:] *= 3
    original = entrenar.predict(costo, meses, metodo)
    pd.testing.assert_series_equal(original, entrenar.predict(alterado, meses, metodo))


def test_regenera_los_resultados_y_conserva_el_archivo(costo, tmp_path):
    salida, modelos = tmp_path / "data", tmp_path / "models"
    guardado = salida / "pronosticos/2026-12.json"
    guardado.parent.mkdir(parents=True)
    guardado.write_text("original")
    nuevo = entrenar.generate(costo, entrenar.read_groups(EXCEL), salida, modelos)
    publicado = json.loads((ROOT / "data/resultados.json").read_text(encoding="utf-8"))
    assert nuevo["metodo"] == publicado["metodo"]
    assert nuevo["pronostico_crc"] == pytest.approx(publicado["pronostico_crc"])
    assert guardado.read_text() == "original"
    assert joblib.load(modelos / "modelo.joblib")["version_modelo"] == nuevo["version_modelo"]


def test_pronostico_de_noviembre(datos):
    anteriores = pronosticos_anteriores(datos, cargar(datos)[0])
    fila = anteriores[anteriores.mes == "2026-11-01"].iloc[0]
    assert fila.error == pytest.approx(295.03, abs=0.01)
