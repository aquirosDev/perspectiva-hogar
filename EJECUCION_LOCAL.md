# Ejecutar Perspectiva Hogar en local

Esta guía sirve para una persona o un agente con acceso a una terminal. Usá Python 3.12 y Git. Si ya tenés el repositorio, abrí una terminal en su raíz y omití la clonación.

```sh
git clone --branch codex/prototipo-visual https://github.com/aquirosDev/perspectiva-hogar.git
cd perspectiva-hogar
```

## macOS y Linux

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501 --server.headless true
```

## Windows PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501 --server.headless true
```

## Comprobar la ejecución

1. Mantené abierta la terminal y entrá a [http://127.0.0.1:8501](http://127.0.0.1:8501).
2. Confirmá que aparece **Perspectiva Hogar**, con los indicadores, el gráfico y el simulador.
3. Un agente puede verificar que `http://127.0.0.1:8501/_stcore/health` devuelve HTTP 200 y el texto `ok`. La comprobación de la pantalla se hace en el navegador.

Si el puerto está ocupado, cambiá `8501` por `8502` en el comando y en la URL. Para detener el servidor, presioná **Ctrl+C** en su terminal. Los CSV y el JSON de `data/` ya vienen preparados para la demo. Las instrucciones para regenerarlos están en el [README](README.md).
