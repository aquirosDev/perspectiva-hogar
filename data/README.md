# Datos del prototipo inicial

| Archivo | Contenido |
| --- | --- |
| [cba_mensual.csv](cba_mensual.csv) | Contiene 191 observaciones de enero de 2011 a noviembre de 2026. La versión inicial (`4684d35`) llegaba a octubre, con los mismos valores. `mes` identifica el primer día de cada mes y `costo_crc` es el costo mensual nacional por persona en colones corrientes. |
| [grupos_mensual.csv](grupos_mensual.csv) | Costo mensual de los 17 grupos de alimentos (Cuadro 3). Su suma coincide con el total. |
| [original/](original/) | Excel del INEC sin modificar. |
| [pronosticos/](pronosticos/) | Pronóstico de cada mes, guardado antes de conocer el dato real. No se modifican. |
| [evaluacion.csv](evaluacion.csv) | Valores observados y predichos para los 12 meses de prueba. |
| [resultados.json](resultados.json) | Corte, mes objetivo, pronóstico, método seleccionado y métricas de prueba. |

La serie se extrajo de **Cuadro 2**, columna **Costo per cápita mensual total**, del [Excel histórico de la CBA de noviembre de 2026 del INEC](original/seEconomCBA112026-01.xlsx). La versión inicial usó la [edición de octubre](https://admin.inec.cr/sites/default/files/2026-11/seEconomCBA102026-01.xlsx). La [página de la serie](https://admin.inec.cr/node/58073) puede mostrar una edición posterior. La guía del [README principal](../README.md) explica cómo regenerar los archivos.
