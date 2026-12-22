# Resumen del prototipo para el equipo

Perspectiva Hogar muestra cómo cambió el costo mensual de la Canasta Básica Alimentaria (CBA) de Costa Rica. El costo se expresa en colones corrientes por persona. El simulador aplica la variación prevista a un presupuesto ilustrativo con consumo constante.

| Parte | Qué hace | Dónde está |
| --- | --- | --- |
| Indicadores | Muestran el último costo observado, la variación mensual y la proyección del próximo mes. | [app.py](../app.py) |
| Histórico | Filtra los últimos 24 meses, 60 meses o toda la serie. La línea punteada identifica el pronóstico. | [app.py](../app.py) |
| Simulador | Multiplica el presupuesto ingresado por la razón entre el costo pronosticado y el último costo observado. | [app.py](../app.py) |
| Evaluación | Muestra MAE y RMSE de Ridge y de la referencia que repite el último mes. El gráfico desplegable permite compararlos con los valores observados. | [evaluacion.csv](../data/evaluacion.csv) |
| Preparación y pronóstico | Lee el Excel del INEC, verifica la continuidad mensual, compara ambos métodos en orden cronológico y exporta los resultados. El método para la demo se elige en validación; las métricas de prueba se calculan en otro tramo. | [entrenar.py](../scripts/entrenar.py) |
| Resultados precalculados | La app lee la serie y las métricas en CSV y el pronóstico en JSON. | [data](../data) |

La primera versión usa el corte de **octubre de 2026** y muestra una proyección para **noviembre de 2026**. El método seleccionado es **Último mes**, por lo que la simulación de esta edición conserva el monto ingresado.

- [Guía de ejecución local](../EJECUCION_LOCAL.md)
