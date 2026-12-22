import json
import shutil
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]


def abrir(carpeta):
    return AppTest.from_file(str(carpeta / "app.py"), default_timeout=30).run()


@pytest.fixture
def copia(tmp_path):
    shutil.copy(ROOT / "app.py", tmp_path)
    shutil.copytree(ROOT / "data", tmp_path / "data")
    return tmp_path


def test_pagina_y_simulador():
    app = abrir(ROOT)
    assert not app.exception and not app.error and len(app.metric) == 4
    for periodo in app.selectbox[0].options:
        assert not app.selectbox[0].set_value(periodo).run().exception
    app.number_input[0].set_value(0).run()
    assert app.metric[3].value == "₡0"


@pytest.mark.parametrize("archivo", ["cba_mensual.csv", "grupos_mensual.csv", "evaluacion.csv", "resultados.json"])
def test_avisa_si_falta_un_archivo(copia, archivo):
    (copia / "data" / archivo).unlink()
    app = abrir(copia)
    assert len(app.error) == 1 and not app.metric and not app.exception


@pytest.mark.parametrize("campo", ["pronostico_crc", "metodo", "metricas_prueba", "mes_objetivo", "version_modelo", "prueba_desde"])
def test_avisa_si_falta_un_campo(copia, campo):
    ruta = copia / "data/resultados.json"
    resultado = json.loads(ruta.read_text(encoding="utf-8"))
    del resultado[campo]
    ruta.write_text(json.dumps(resultado), encoding="utf-8")
    app = abrir(copia)
    assert len(app.error) == 1 and not app.metric and not app.exception
