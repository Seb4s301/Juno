import os
import subprocess
from pathlib import Path

from modules.data_manager import data
from modules.voice import hablar


def _proceso_activo(nombre_proceso):
    if os.name != "nt":
        return False

    try:
        resultado = subprocess.run(
            ["tasklist", "/fi", f"imagename eq {nombre_proceso}"],
            capture_output=True,
            text=True,
            check=False,
        )
        return nombre_proceso.lower() in resultado.stdout.lower()
    except Exception:
        return False


def _obtener_proceso(nombre, ruta):
    info = data.apps.get(nombre, {})
    proceso = info.get("proceso")
    if proceso:
        return proceso

    if ruta and ruta not in {"...", "notepad", "calc"}:
        return Path(ruta).name

    especiales = {
        "notepad": "notepad.exe",
        "calculadora": "CalculatorApp.exe",
    }
    return especiales.get(nombre, "")


def abrir(nombre):
    nombre = nombre.lower().strip()

    if nombre not in data.apps:
        if nombre in {"notepad", "bloc de notas", "editor de texto"}:
            ruta = "notepad"
        else:
            hablar("Aplicación no registrada.")
            return
    else:
        ruta = data.apps[nombre].get("ruta", "")

    if not ruta or ruta == "...":
        if nombre in {"notepad", "bloc de notas", "editor de texto"}:
            ruta = "notepad"
        else:
            hablar(f"No tengo una ruta configurada para {nombre}.")
            return

    if not ruta or ruta == "...":
        hablar(f"No tengo una ruta configurada para {nombre}.")
        return

    try:
        proceso = _obtener_proceso(nombre, ruta)
        if proceso and _proceso_activo(proceso):
            hablar(f"{nombre} ya está abierto.")
            return

        if os.name == "nt":
            subprocess.Popen([ruta], shell=False)
        else:
            subprocess.Popen(ruta, shell=True)
        hablar(f"Abriendo {nombre}.")
    except Exception:
        hablar(f"No pude abrir {nombre}.")


def cerrar(nombre):
    nombre = nombre.lower().strip()
    info = data.apps.get(nombre, {})
    ruta = info.get("ruta", "") if isinstance(info, dict) else ""
    proceso = _obtener_proceso(nombre, ruta)

    if not proceso:
        hablar("No tengo esa aplicación registrada para cerrar.")
        return

    if os.name == "nt":
        os.system(f"taskkill /f /im {proceso} >nul 2>&1")
    else:
        os.system(f"pkill -f {proceso}")

    hablar(f"Cerrando {nombre}.")