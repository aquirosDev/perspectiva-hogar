# Propuesta de Perspectiva Hogar

## Problema y objetivo

Las series oficiales de precios permiten seguir la evolución del costo de la alimentación, pero su consulta requiere interpretar cuadros estadísticos. Perspectiva Hogar propone una interfaz para explorar cuánto cambia la Canasta Básica Alimentaria (CBA) de Costa Rica y estimar su costo para el mes siguiente.

## Alcance

La primera versión utiliza una serie nacional mensual del INEC, expresada en colones corrientes por persona. El simulador aplica la variación prevista a un presupuesto de ejemplo con consumo constante. La demo presenta el histórico, el pronóstico y la comparación de errores.

## Planteamiento tecnológico

Python prepara los datos del INEC. Dos variantes de regresión Ridge se comparan con una referencia que repite el último valor observado, mediante MAE y RMSE sobre meses de prueba. Streamlit y Plotly presentan los resultados precalculados. Streamlit Community Cloud es la opción prevista para publicar la app y Hugging Face Spaces con Docker es la alternativa.

## Entregables

El repositorio reúne el prototipo, el dataset de la primera versión y la documentación para ejecutarlo. La memoria del TFM incluye el planteamiento tecnológico, la arquitectura y el manual de usuario.

- [Guía de ejecución local](EJECUCION_LOCAL.md)
- [Resumen de los módulos y la interfaz](docs/RESUMEN_PROTOTIPO.md)
- [Dataset y procedencia](data/README.md)
