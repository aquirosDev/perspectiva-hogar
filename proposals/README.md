# Perspectiva Hogar

Página que muestra cuánto costaría el próximo mes la Canasta Básica Alimentaria
de Costa Rica, por persona. Datos públicos del INEC.

## Instalar (una sola vez)
Abra una terminal en esta carpeta y escriba, línea por línea:

    uv venv --python 3.12
    uv pip install -r requirements.txt -r requirements-dev.txt

En la computadora donde se creó el proyecto esto ya está hecho.

## Abrir la página

    .venv/bin/python -m streamlit run app.py

En Windows, use `.venv\Scripts\python` en lugar de `.venv/bin/python`.
Para cerrarla, presione Ctrl+C en la terminal.

## Actualizar los datos cada mes
1. Descargue el Excel de https://admin.inec.cr/node/58073 en `data/original/`. No borre los anteriores.
2. Ejecute `.venv/bin/python -m src.preparar`
3. Ejecute `.venv/bin/python -m src.referencia` (cuando exista el modelo del equipo, ejecute ese en su lugar).

## Qué hay en cada archivo
- `src/preparar.py`: limpia y comprueba el Excel del INEC.
- `src/referencia.py`: predicción simple, "el próximo mes cuesta lo mismo".
- `app.py`: la página.
- `.streamlit/config.toml`: colores y letra.
- `data/`: tablas limpias y resultados.
- `TAREAS.md`: lo que falta y cómo hacerlo.

## Uso de inteligencia artificial
La base inicial (los archivos anteriores y este README) se hizo con ayuda de Claude.
El equipo debe declararlo como indique el tutor y anotar aquí lo que cambie o añada.
