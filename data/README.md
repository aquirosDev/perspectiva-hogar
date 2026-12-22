# Datos del prototipo inicial

| Archivo | Contenido |
| --- | --- |
| [cba_mensual.csv](cba_mensual.csv) | Dataset del commit inicial del prototipo (`4684d35`). Contiene 190 observaciones de enero de 2011 a octubre de 2026. `mes` identifica el primer día de cada mes y `costo_crc` es el costo mensual nacional por persona en colones corrientes. |
| [evaluacion.csv](evaluacion.csv) | Valores observados y predichos para los 12 meses de prueba. |
| [resultados.json](resultados.json) | Corte, mes objetivo, pronóstico, método seleccionado y métricas de prueba. |

La serie se extrajo de **Cuadro 2**, columna **Costo per cápita mensual total**, del [Excel histórico de la CBA de octubre de 2026 del INEC](https://admin.inec.cr/sites/default/files/2026-11/seEconomCBA102026-01.xlsx). La [página de la serie](https://admin.inec.cr/node/58073) puede mostrar una edición posterior. La guía del [README principal](../README.md) explica cómo regenerar los archivos.
