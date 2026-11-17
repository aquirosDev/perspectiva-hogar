# Perspectiva Hogar

Proyecto de Trabajo Final de Máster para analizar la evolución del costo de la alimentación en Costa Rica y estimar el valor de la Canasta Básica Alimentaria del próximo mes.

## La aplicación

El prototipo permitirá consultar gráficos históricos, visualizar una predicción mensual y explorar su efecto sobre un presupuesto alimentario de ejemplo. También mostrará el error del modelo frente a una referencia sencilla: mantener el último valor observado.

El alcance inicial es una serie mensual nacional y un horizonte de predicción de un mes. Las estimaciones serán orientativas y no representarán el gasto real de cada familia.

## Tecnologías previstas

- **Python, pandas y openpyxl:** preparación de los datos.
- **Jupyter Notebook:** exploración y documentación del análisis.
- **scikit-learn:** entrenamiento de una regresión Ridge y evaluación con MAE y RMSE.
- **Streamlit y Plotly:** aplicación web y gráficos interactivos.
- **CSV y joblib:** almacenamiento de datos preparados y del modelo.
- **Streamlit Community Cloud:** publicación principal.
- **Hugging Face Spaces con Docker:** alternativa de publicación.

## Datos

La fuente principal propuesta es la Canasta Básica Alimentaria del INEC de Costa Rica. El IPC alimentario de Infoagro se contempla como referencia complementaria.

- [INEC — Costo mensual nacional por subgrupo de alimentos](https://admin.inec.cr/node/46208)
- [INEC — Series históricas de la Canasta Básica Alimentaria](https://admin.inec.cr/node/58073)
- [Infoagro — IPC y alimentos y bebidas no alcohólicas](https://moduloestadistico.infoagro.go.cr/reporte/IPC-division)

## Estado

Proyecto en fase de planteamiento. Este repositorio contiene la descripción inicial; la aplicación, el entrenamiento y las instrucciones de ejecución se incorporarán durante el desarrollo.
