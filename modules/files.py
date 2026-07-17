import shutil
from pathlib import Path

from modules.voice import hablar


def crear_archivo(ruta):
    try:
        path = Path(ruta).expanduser()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch(exist_ok=True)
        hablar(f"Archivo creado en {path}.")
        return True
    except Exception:
        hablar("No pude crear el archivo.")
        return False


def borrar_archivo(ruta):
    try:
        path = Path(ruta).expanduser()
        if path.exists() and path.is_file():
            path.unlink()
            hablar("Archivo eliminado.")
            return True

        hablar("No encontré ese archivo.")
        return False
    except Exception:
        hablar("No pude eliminar el archivo.")
        return False


def copiar(origen, destino):
    try:
        src = Path(origen).expanduser()
        dst = Path(destino).expanduser()
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        hablar("Archivo copiado.")
        return True
    except Exception:
        hablar("No pude copiar el archivo.")
        return False


def mover(origen, destino):
    try:
        src = Path(origen).expanduser()
        dst = Path(destino).expanduser()
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), str(dst))
        hablar("Archivo movido.")
        return True
    except Exception:
        hablar("No pude mover el archivo.")
        return False


def renombrar(origen, nuevo_nombre):
    try:
        src = Path(origen).expanduser()
        dst = src.with_name(nuevo_nombre)
        src.rename(dst)
        hablar("Archivo renombrado.")
        return True
    except Exception:
        hablar("No pude renombrar el archivo.")
        return False


def crear_carpeta(ruta):
    try:
        path = Path(ruta).expanduser()
        path.mkdir(parents=True, exist_ok=True)
        hablar("Carpeta creada.")
        return True
    except Exception:
        hablar("No pude crear la carpeta.")
        return False
