# Lo que falta: trabajo del equipo

Hagan las tareas en orden. Cada una termina con una comprobación.
Comandos: siempre desde la carpeta `perspectiva-hogar`.

## Tarea 1. Entender la base
Abran la página y lean `src/preparar.py`, `src/referencia.py` y `app.py`.

**Listo cuando:** cada integrante puede explicar qué hace cada archivo. El tribunal puede preguntárselo a cualquiera.

## Tarea 2. El modelo Ridge (antes del 31 de diciembre)
Así la estimación de diciembre queda guardada antes de que el INEC publique el dato real, previsiblemente en enero.

1. Creen `src/variables.py`. Para cada mes, calculen el costo de 1, 2 y 11 meses atrás y los promedios de los últimos 3 y 6 meses. Dividan cada valor entre el costo de ese mes y resten 1.
2. Lo que el modelo aprende es el cambio del mes siguiente: `costo siguiente / costo actual - 1`. (El costo de 11 meses atrás es el de un año antes del mes que se predice.)
3. Creen `src/entrenar.py` con `StandardScaler` y `Ridge` de scikit-learn, unidos con `make_pipeline`.
4. Separen los meses que se predicen, en orden y sin mezclarlos:
   - Aprender: hasta noviembre de 2023.
   - Elegir: de diciembre de 2023 a noviembre de 2025. Prueben `alpha` con 0.1, 1, 10 y 100 y quédense con el menor MAE.
   - Examen final: de diciembre de 2025 a noviembre de 2026. Se usa una sola vez.
5. Para cada mes evaluado, entrenen solo con los meses anteriores. Nunca usen datos del futuro.
6. Comparen con la referencia en los mismos meses. El método que gane en "Elegir" es el que se publica; el examen final solo informa cómo le fue.
7. Guarden:
   - `models/modelo.joblib`: el modelo entrenado.
   - `data/evaluacion.csv`: mes, valor real, predicción del modelo y de la referencia.
   - `data/resultados.json`: los mismos campos que escribe `src/referencia.py`. Si gana Ridge, `metodo` debe ser `"ridge"`. Añadan `mae_modelo` y `mae_referencia` para la tarea 4.
   - Una copia de `resultados.json` con el mes en el nombre. No la modifiquen después.

**Listo cuando:** la página muestra la nueva estimación sin cambiar `app.py`.

**Tengan en cuenta:** en una prueba rápida de Claude, Ridge falló ₡693 y la referencia ₡748 en 24 meses; en 36 meses, ₡672 y ₡666. Puede que Ridge no gane. Es un resultado válido si lo explican.

## Tarea 3. Su presupuesto
En `app.py`, en el punto 4:
1. Pidan un monto con `st.number_input`, con mínimo mayor que cero y un máximo razonable.
2. Calculen `monto × (prediccion / actual)` en una función dentro de `src/simular.py`.
3. Muestren el resultado y aclaren que supone comprar lo mismo. No guarden el monto.

**Listo cuando:** si la estimación es igual al costo actual, el presupuesto no cambia.

## Tarea 4. ¿Qué tan confiable es?
En `app.py`, en el punto 5: muestren el error promedio del modelo junto al de la referencia, en colones, y una frase que diga cuál falló menos. Añadan un gráfico de valores reales y predichos con `data/evaluacion.csv`.

**Listo cuando:** alguien ajeno al equipo entiende la frase sin ayuda.

## Tarea 5. Pruebas
Creen `tests/` y comprueben: no hay meses repetidos ni faltantes, la fórmula del presupuesto, y que la página avisa si falta un archivo. Ejecuten:

    .venv/bin/python -m pytest
    .venv/bin/pip-audit -r requirements.txt

**Listo cuando:** todo pasa. Guarden una captura para la Entrega 2.

## Tarea 6. Diseño propio
Cambien colores en `.streamlit/config.toml` y al inicio de `app.py`. Mantengan un color para lo publicado y otro para lo estimado. Revisen la página en computadora y teléfono.

## Tarea 7. Cuaderno y entregas
1. Exploren los datos en `notebooks/exploracion.ipynb` con sus propias conclusiones.
2. Escriban el PDF y graben el video (máximo 4 minutos) de la Entrega 2 en la fecha que dé el tutor.
3. Actualicen el documento: los datos llegan a noviembre de 2026 y se añadieron los grupos de alimentos.
