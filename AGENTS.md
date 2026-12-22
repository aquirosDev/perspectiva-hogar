# Perspectiva Hogar: estado y plan

Punto de partida para cualquier persona o IA que trabaje en este repositorio. Actualizado el 21 de diciembre de 2026. **Las tareas y su estado están en [docs/PLAN_IMPLEMENTACION.xlsx](docs/PLAN_IMPLEMENTACION.xlsx).** Al terminar una, actualizá ese Excel; este archivo explica el contexto y las reglas.

## Qué construimos

Un prototipo de Trabajo Final de Máster: una página en español que muestra cuánto cuesta la Canasta Básica Alimentaria (CBA) de Costa Rica por persona, estima el mes siguiente y aplica ese cambio a un presupuesto de ejemplo. La interfaz debe entenderse sin saber estadística.

Fuera de alcance: salud, vivienda, otros países, conexiones bancarias, consejos de ahorro, base de datos y API propia.

## Reglas

1. **No borrar nada** ni reemplazar trabajo de otra persona sin preguntar. `proposals/` se conserva como está.
2. No inventar datos ni resultados. Si algo no está comprobado, decirlo.
3. No hacer commit, push ni publicar sin permiso. El repositorio es público: no subir correos, claves ni documentos de la escuela.
4. No usar datos del futuro al entrenar o evaluar.
5. No cambiar de método por el resultado de la prueba final. Se escoge en validación.
6. No modificar los archivos de `data/pronosticos/` ni los Excel de `data/original/`.
7. Mantener los nombres de la pantalla que usa el manual de la Entrega 2, o avisar para actualizarlo.
8. Código sencillo y original, solo con bibliotecas oficiales. Textos con voseo y montos como ₡55.434.

## Dónde estamos

| Versión | Ubicación | Estado |
| --- | --- | --- |
| App original del equipo | rama `main` | Datos a octubre. Indicadores, histórico, simulador y evaluación. |
| Propuesta hecha con Claude | `proposals/`, rama `proposals` | Datos a noviembre. Respuesta en una frase, grupos de alimentos y comprobaciones. Sin Ridge ni simulador. Solo referencia. |
| **App integrada** | raíz, rama `integracion` | Une lo mejor de ambas. **Es la base para seguir.** Publicada en GitHub; el pull request #1 hacia `main` espera la revisión del equipo. |

### Qué se tomó de cada una

- **De la app del equipo:** estructura, estilo, indicadores, filtro de período, simulador, tabla de evaluación, Ridge y la guía de ejecución.
- **De la propuesta:** frase principal con rango, grupos de alimentos, Excel original, datos de noviembre, comprobación de archivos y diseño del Ridge de variación.
- **Nuevo:** archivo de pronósticos, `modelo.joblib`, pruebas automáticas, y período de prueba y versión del modelo en `resultados.json`.

### Corregido en la integración

- [x] La app pronosticaba noviembre, un mes ya publicado.
- [x] Con archivos de fechas distintas mostraba cifras falsas, y si faltaba un campo se caía. Ahora avisa.
- [x] El JSON se leía sin indicar UTF-8, lo que en Windows alteraría «Último mes». Falta comprobarlo en Windows.
- [x] El simulador siempre devolvía el mismo monto, porque el método no preveía cambios.
- [x] Decimales con punto y meses en inglés.
- [x] No había Excel original, modelo guardado ni pruebas.

## Archivos

| Archivo | Función |
| --- | --- |
| `app.py` | La página. Solo lee resultados; no entrena. |
| `src/datos.py` | Carga los archivos y comprueba que sean de la misma versión. |
| `src/simulacion.py` | Fórmula del presupuesto. |
| `scripts/entrenar.py` | Lee el Excel, evalúa, escoge el método y escribe `data/` y `models/`. |
| `data/pronosticos/AAAA-MM.json` | Pronóstico de cada mes, guardado antes del dato real. |
| `notebooks/exploracion.ipynb` | Exploración de los datos. No entrena ni modifica archivos. |
| `docs/PLAN_IMPLEMENTACION.xlsx` | Todas las tareas del proyecto y su estado. |
| `tests/` | 21 pruebas de datos, modelo, presupuesto y página. |

`cba_mensual.csv` usa las columnas `mes` y `costo_crc`. Los archivos de `proposals/` usan otros nombres y no son intercambiables.

## Comandos

Desde la raíz, con Python 3.12:

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m streamlit run app.py
.venv/bin/python -m pytest
.venv/bin/python scripts/entrenar.py data/original/seEconomCBA112026-01.xlsx
```

El último comando reescribe los resultados de `data/` y `models/`, pero no los pronósticos ya archivados. En Windows, usá `.venv\Scripts\python`.

## El modelo: resultado actual

Error promedio (MAE) en colones por persona:

| Método | Validación, 24 meses | Prueba, 12 meses |
| --- | --- | --- |
| Ridge | 805,84 | 400,25 |
| **Ridge de variación (escogido, alpha 0,1)** | **691,13** | 478,83 |
| Último mes (referencia) | 747,62 | 407,60 |

- Pronóstico de diciembre de 2026: **₡55.606**. Último dato, noviembre: ₡55.434.
- Pronóstico de noviembre, de la app original: ₡55.139. Falló por ₡295.
- **Lectura honesta:** el método escogido ganó en validación y perdió en la prueba. No está demostrado que mejore a la referencia. Es un resultado válido si se explica.
- La prueba final ya se vio. Cualquier modelo nuevo debe juzgarse con meses que aún no se han publicado, no con esos 12.

## Tareas: qué está hecho y qué falta

El único lugar para seguir las tareas es [docs/PLAN_IMPLEMENTACION.xlsx](docs/PLAN_IMPLEMENTACION.xlsx). La hoja `Tareas` tiene todos los pasos para construir la app, de principio a fin, con estado, responsable, fecha límite, dependencias, criterio de cierre, archivo y notas. La hoja `Resumen` calcula el avance por fase. No copiar la lista aquí, para que no haya dos versiones.

Para leer las tareas sin terminar desde la terminal, con las dependencias de `requirements-dev.txt`:

```sh
.venv/bin/python -c "import pandas as pd; t = pd.read_excel('docs/PLAN_IMPLEMENTACION.xlsx', sheet_name='Tareas', dtype=str).dropna(subset=['ID']).fillna(''); print(t[t['Estado'] != 'Hecho'].to_csv(index=False, sep='|'))"
```

Al cambiar una tarea:

- Estados permitidos: `Hecho`, `En curso`, `Pendiente` y `Bloqueado` (espera algo externo; el motivo va en `Notas`).
- Marcar `Hecho` solo si se cumple `Listo cuando`.
- No asignar responsables ni inventar fechas: los decide el equipo.
- Si se edita con `openpyxl`, abrir y guardar después el archivo en Excel o LibreOffice para recalcular `Resumen`.

### Documento de la Entrega 2

El documento vigente es el Word compartido en línea del equipo. `docs/entregables/Perspectiva_Hogar_Entrega_2_revisada.docx` es una copia de su versión del 21 de diciembre de 2026, con correcciones posteriores. `Perspectiva_Hogar_Entrega_2.docx` es la versión anterior y se conserva. No publicar aquí el enlace: permite editar.

## Notas sobre `proposals/`

Es material de consulta. `proposals/TAREAS.md` quedó superado por `docs/PLAN_IMPLEMENTACION.xlsx`: sus tareas 2 a 5 ya están en la raíz, con los nombres de archivo de esta app. Sus comandos funcionan solo desde la carpeta `proposals/`.
