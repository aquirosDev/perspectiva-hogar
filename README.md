# Perspectiva Hogar

Prototipo de Trabajo Final de Máster para explorar el costo de la Canasta Básica Alimentaria (CBA) de Costa Rica y pronosticar el costo del mes posterior al último dato disponible. La CBA es una referencia mensual por persona. La simulación aplica su variación prevista a un presupuesto de ejemplo con consumo constante.

## Plan de la etapa inicial

1. **Datos.** Usar una sola serie nacional del INEC con fecha de corte visible. La edición de noviembre de 2026 tiene 191 meses consecutivos. La suma de los 17 grupos de alimentos coincide con el total en todos los meses.
2. **Pantalla.** Presentar el costo observado y su variación, un gráfico histórico con filtro y una proyección a un mes. Diferenciar visualmente observaciones y pronóstico, con colones por persona como unidad.
3. **Interacción.** Probar el filtro y el simulador de presupuesto. La comparación de métodos documenta de dónde sale la cifra de la demo.
4. **Revisión.** El equipo ejecuta la app desde el README, revisa la lectura de la pantalla y decide qué ajustar antes de publicar la demo. El despliegue y las actualizaciones de datos se trabajan después de la revisión visual.

## Ejecutar el prototipo

Con Python 3.12, desde la raíz del repositorio:

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

La aplicación abre en el navegador con el histórico interactivo, el pronóstico, los grupos de alimentos que más cambiaron, una simulación de presupuesto y la comparación de errores en los meses de prueba. Los resultados ya están incluidos en `data/`.

## Datos y evaluación

La serie nacional de enero de 2011 a noviembre de 2026 proviene del **Cuadro 2**, columna **Costo per cápita mensual total**, del [histórico oficial de la CBA del INEC](https://admin.inec.cr/node/58073). El [histórico por subgrupos](https://admin.inec.cr/node/46208) y el [IPC alimentario de Infoagro](https://moduloestadistico.infoagro.go.cr/reporte/IPC-division) quedan como referencias complementarias.

El entrenamiento compara tres métodos: **Ridge** (predice el costo), **Ridge de variación** (predice el cambio porcentual) y **Último mes**, la referencia que repite el último costo observado. Para cada mes evaluado, el modelo se entrena solo con meses anteriores. Los 24 meses previos al tramo de prueba se usan para escoger el método y la penalización por MAE. Los últimos 12 meses se reservan para comparar los métodos mediante MAE y RMSE, sin cambiar la elección. Si el método escogido es Ridge, el pronóstico se ajusta con todo el histórico disponible.

| MAE en colones por persona | Validación (dic. 2023 a nov. 2025) | Prueba (dic. 2025 a nov. 2026) |
| --- | --- | --- |
| Ridge | 805,84 | 400,25 |
| **Ridge de variación (escogido)** | **691,13** | 478,83 |
| Último mes | 747,62 | 407,60 |

El método escogido ganó en validación, pero en la prueba falló más que la referencia. Estos datos no demuestran que el modelo mejore de forma estable a «Último mes», y la página lo muestra.

Para regenerar los resultados, usá el Excel incluido de la edición de noviembre de 2026, o descargá uno más reciente de la [página del INEC](https://admin.inec.cr/node/58073) en `data/original/` sin borrar los anteriores, y ejecutá:

```sh
python -m pip install -r requirements-training.txt
python scripts/entrenar.py data/original/seEconomCBA112026-01.xlsx
```

Cada pronóstico se guarda en `data/pronosticos/` con su mes y no se sobrescribe. El de noviembre de 2026 fue ₡55.139 y el INEC publicó ₡55.434: falló por ₡295.

## Pruebas

```sh
python -m pip install -r requirements-dev.txt
python -m pytest
```

## Arquitectura y publicación

El script prepara la serie y los grupos, y exporta los CSV, un JSON con el pronóstico y sus métricas, y el modelo en `models/modelo.joblib`. `src/datos.py` comprueba que los archivos sean de la misma versión y `src/simulacion.py` calcula el presupuesto. Streamlit y Plotly presentan esos resultados. Esta primera versión calcula el pronóstico fuera de la aplicación y lee los resultados al abrirla.

La publicación prevista es Streamlit Community Cloud, con `app.py` como archivo de entrada. Hugging Face Spaces con Docker queda como alternativa de despliegue.

## Documentación para el equipo

- [Plan de implementación: todas las tareas y su estado, en Excel](docs/PLAN_IMPLEMENTACION.xlsx)
- [Contexto y reglas del proyecto, para personas e IA](AGENTS.md)
- [Entrega 2 revisada, en Word, con el manual de usuario en el apartado 5](docs/entregables/Perspectiva_Hogar_Entrega_2_revisada.docx)
- [Versión anterior de la Entrega 2](docs/entregables/Perspectiva_Hogar_Entrega_2.docx)
- [Cuaderno de exploración de los datos](notebooks/exploracion.ipynb)
- [Propuesta del TFM](README_PROPUESTA.md)
- [Resumen del prototipo](docs/RESUMEN_PROTOTIPO.md)
- [Guía de ejecución local para personas y agentes](EJECUCION_LOCAL.md)
- [Dataset original del prototipo y procedencia](data/README.md)
- [Capturas de referencia de la interfaz](docs/capturas/)

## Uso de inteligencia artificial

La carpeta `proposals/` y la integración de sus ideas en esta aplicación (datos de noviembre, Ridge de variación, grupos de alimentos, comprobaciones y pruebas) se hicieron con Claude. El equipo debe revisarlas y declararlo como indique el tutor.
