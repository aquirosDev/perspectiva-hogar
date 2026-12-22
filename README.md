# Perspectiva Hogar

Prototipo de Trabajo Final de Máster para explorar el costo de la Canasta Básica Alimentaria (CBA) de Costa Rica y pronosticar el costo del mes posterior al último dato disponible. La CBA es una referencia mensual por persona. La simulación aplica su variación prevista a un presupuesto de ejemplo con consumo constante.

## Plan de la etapa inicial

1. **Datos.** Usar una sola serie nacional del INEC con fecha de corte visible. La edición de octubre de 2026 tiene 190 meses consecutivos. La serie del archivo por subgrupos coincide en los 186 meses compartidos.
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

La aplicación abre en el navegador con el histórico interactivo, el pronóstico, una simulación de presupuesto y la comparación de errores en los meses de prueba. Los resultados ya están incluidos en `data/`.

## Datos y evaluación

La serie nacional de enero de 2011 a octubre de 2026 proviene del **Cuadro 2**, columna **Costo per cápita mensual total**, del [histórico oficial de la CBA del INEC](https://admin.inec.cr/node/58073). El [histórico por subgrupos](https://admin.inec.cr/node/46208) y el [IPC alimentario de Infoagro](https://moduloestadistico.infoagro.go.cr/reporte/IPC-division) quedan como referencias complementarias.

El entrenamiento compara una regresión Ridge con una referencia que repite el último costo observado. Cada predicción a un mes usa únicamente observaciones anteriores al mes que estima. Los 12 meses previos al tramo de prueba se usan para escoger el método por MAE. Los últimos 12 meses se reservan para comparar ambos métodos mediante MAE y RMSE. Para el pronóstico posterior al corte se usa el método escogido y, si es Ridge, se ajusta con todo el histórico disponible.

Para regenerar los resultados, usá el Excel de la [edición de octubre de 2026](https://admin.inec.cr/sites/default/files/2026-11/seEconomCBA102026-01.xlsx) y ejecutá:

```sh
python -m pip install -r requirements-training.txt
python scripts/entrenar.py /ruta/al/seEconomCBA102026-01.xlsx
```

## Arquitectura y publicación

El script prepara la serie y exporta los CSV de histórico y evaluación junto con un JSON con el pronóstico y sus métricas. Streamlit y Plotly presentan esos resultados. Esta primera versión calcula el pronóstico fuera de la aplicación y lee los resultados al abrirla.

La publicación prevista es Streamlit Community Cloud, con `app.py` como archivo de entrada. Hugging Face Spaces con Docker queda como alternativa de despliegue.

## Documentación para el equipo

- [Entrega 2 en Word con el manual de usuario en el apartado 4](docs/entregables/Perspectiva_Hogar_Entrega_2.docx)
- [Propuesta del TFM](README_PROPUESTA.md)
- [Resumen del prototipo](docs/RESUMEN_PROTOTIPO.md)
- [Guía de ejecución local para personas y agentes](EJECUCION_LOCAL.md)
- [Dataset original del prototipo y procedencia](data/README.md)
- [Capturas de referencia de la interfaz](docs/capturas/)
