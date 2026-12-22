# Resumen del prototipo para el equipo

Perspectiva Hogar muestra cómo cambió el costo mensual de la Canasta Básica Alimentaria (CBA) de Costa Rica. El costo se expresa en colones corrientes por persona. El simulador aplica la variación prevista a un presupuesto ilustrativo con consumo constante.

| Parte | Qué hace | Dónde está |
| --- | --- | --- |
| Indicadores | Muestran el último costo observado, la variación mensual y la proyección del próximo mes. | [app.py](../app.py) |
| Histórico | Filtra los últimos 24 meses, 60 meses o toda la serie. La línea punteada identifica el pronóstico. | [app.py](../app.py) |
| Grupos de alimentos | Muestra los 6 grupos que más cambiaron el último mes. El pronóstico no los usa. | [app.py](../app.py) |
| Simulador | Multiplica el presupuesto ingresado por la razón entre el costo pronosticado y el último costo observado. | [app.py](../app.py) |
| Evaluación | Muestra MAE y RMSE de Ridge, Ridge de variación y la referencia que repite el último mes. El gráfico desplegable permite compararlos con los valores observados. | [evaluacion.csv](../data/evaluacion.csv) |
| Preparación y pronóstico | Lee el Excel del INEC, verifica la continuidad mensual, compara los tres métodos en orden cronológico y exporta los resultados. El método para la demo se elige en validación; las métricas de prueba se calculan en otro tramo. | [entrenar.py](../scripts/entrenar.py) |
| Comprobaciones | Si falta un archivo o no son de la misma versión, la página avisa y no muestra un pronóstico. | [datos.py](../src/datos.py) |
| Resultados precalculados | La app lee la serie y las métricas en CSV y el pronóstico en JSON. | [data](../data) |

La primera versión usó el corte de **octubre de 2026** y el método **Último mes**. Las capturas y el manual de la Entrega 2 corresponden a esa versión. La actual usa el corte de **noviembre de 2026**, proyecta **diciembre de 2026** y el método seleccionado es **Ridge de variación**.

- [Guía de ejecución local](../EJECUCION_LOCAL.md)
