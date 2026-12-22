# Perspectiva Hogar: estado y plan

Punto de partida para cualquier persona o IA que trabaje en este repositorio. Actualizado el 21 de diciembre de 2026. Al terminar una tarea, actualizá este archivo.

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

## Qué falta, en orden

### 1. Decisiones del equipo
- [ ] Confirmar con el tutor el uso de IA y cómo declararlo.
- [ ] Confirmar con el tutor los 17 grupos de alimentos: la propuesta habla de una única serie. Si no los acepta, se quita solo esa sección de la página.
- [ ] Revisar el pull request #1, ejecutar la app y aceptar o no el método escogido. Después, fusionar.

### 2. Antes de que el INEC publique diciembre (previsiblemente en enero)
- [x] `data/pronosticos/2026-12.json` está en GitHub desde el 21 de diciembre de 2026 (commit `1b33868`), antes del dato real.

### 3. Entrega 2
El documento vigente es el Word compartido en línea del equipo. `docs/entregables/Perspectiva_Hogar_Entrega_2_revisada.docx` es una copia de su versión del 21 de diciembre de 2026. `Perspectiva_Hogar_Entrega_2.docx` es la versión anterior y se conserva. No publicar aquí el enlace: permite editar.

Corregido y aceptado en el Word:
- [x] Portada, numeración y datos a noviembre de 2026.
- [x] Tres métodos, resultados obtenidos y grupos de alimentos.
- [x] Costos tecnológicos, pruebas realizadas y uso de IA.
- [x] Descripción del código igual a la app: la página lee resultados ya calculados.
- [x] Figuras 4 a 8 con la app actual.
- [x] Formato: sin páginas en blanco ni marcas de revisión. El uso de IA es la sección 6.

Falta:
- [ ] Comprobar los seis rangos de Upwork y explicar por qué la tarifa de Python está en el máximo de su rango y la de ML cerca del mínimo.
- [ ] Restringir el enlace del documento.
- [ ] Exportar a PDF y añadirlo a `docs/entregables/`, sin borrar las versiones anteriores. Si el Word cambia antes, actualizar también su copia.
- [ ] Grabar el video, máximo 4 minutos.

### 4. Aplicación
- [x] Crear `notebooks/exploracion.ipynb`, con datos, gráficos y observaciones.
- [ ] Escribir en su sección 9 las conclusiones del equipo.
- [ ] Quitar del Word en línea la frase «También falta crear el notebook de exploración». La copia de `docs/entregables/` ya está corregida.
- [ ] Evaluar una variante con el mes del año como variable. Diciembre subió en 14 de 15 años, 1,57 % en promedio, y el pronóstico actual prevé 0,31 %. Juzgarla solo con meses aún no publicados.
- [ ] Probar en Windows y en un teléfono real.
- [ ] Pedir a alguien ajeno al equipo que diga, en 30 segundos, cuánto costará la canasta y qué tan segura es la cifra.
- [ ] Decidir un máximo para el simulador; hoy acepta cualquier monto.
- [ ] Fijar versiones exactas de las bibliotecas antes de publicar.
- [ ] Seguir la vulnerabilidad CVE-2026-137940 de Pillow, que llega con Streamlit. Sin corrección al 21 de diciembre; la app no recibe imágenes.

### 5. Publicación
- [ ] Publicar en Streamlit Community Cloud con `app.py`. Alternativa: Hugging Face Spaces con Docker.
**Listo cuando:** el enlace abre en un teléfono sin sesión iniciada.

### 6. Cada mes hasta la defensa
- [ ] Descargar el nuevo Excel de https://admin.inec.cr/node/58073 en `data/original/`, ejecutar `entrenar.py` y las pruebas. Si cambian las variables, los métodos o la evaluación, aumentar `MODEL_VERSION`. Las pruebas citan 191 meses y el Excel de noviembre: actualizar esos valores.
- [ ] Comparar el pronóstico anterior con el dato publicado.

### 7. Entregas finales
- [ ] Entrega 3, 15 de febrero de 2027: PDF con la solución y la simulación de costes, y video de máximo 4 minutos.
- [ ] Entrega final, 23 de febrero de 2027: PDF consolidado y presentación.
- [ ] Defensa, del 9 al 22 de marzo de 2027. Cada integrante debe poder explicar el código.

## Notas sobre `proposals/`

Es material de consulta. `proposals/TAREAS.md` quedó superado por este plan: sus tareas 2 a 5 ya están en la raíz, con los nombres de archivo de esta app. Sus comandos funcionan solo desde la carpeta `proposals/`.
