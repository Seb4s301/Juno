import sys

try:
    import pyttsx3
except Exception:
    pyttsx3 = None

from modules.data_manager import data


def _crear_engine():
    if pyttsx3 is None:
        return None
    try:
        engine = pyttsx3.init()
        settings = data.settings if isinstance(data.settings, dict) else {}
        velocidad = settings.get("velocidad", 180)
        engine.setProperty("rate", int(velocidad))
        return engine
    except Exception:
        return None


def hablar(texto):
    if not texto:
        return

    print(f"Juno: {texto}")

    engine = _crear_engine()
    if engine is None:
        return

    try:
        engine.say(texto)
        engine.runAndWait()
        engine.stop()
    except Exception:
        pass
    finally:
        try:
            engine.stop()
        except Exception:
            pass