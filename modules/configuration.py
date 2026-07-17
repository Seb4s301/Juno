from modules.data_manager import data
from modules.voice import hablar


SETTING_KEYS = {
    "voz": "voz",
    "idioma": "idioma",
    "microfono": "microfono",
    "velocidad": "velocidad",
    "mongo_uri": "mongo_uri",
}


PERSONALITY_KEYS = {
    "saludo": "saludo",
    "despedida": "despedida",
    "humor": "humor",
    "nombre": "nombre",
}


def establecer_configuracion(clave, valor):
    if clave in SETTING_KEYS:
        settings = dict(data.settings)
        settings[SETTING_KEYS[clave]] = valor

        if clave == "velocidad":
            try:
                settings[SETTING_KEYS[clave]] = int(valor)
            except Exception:
                pass

        data.guardar_settings(settings)
        hablar(f"Configuración {clave} actualizada.")
        return True

    if clave in PERSONALITY_KEYS:
        personality = dict(data.personality)
        personality[PERSONALITY_KEYS[clave]] = valor
        data.guardar_personality(personality)
        hablar(f"Personalidad {clave} actualizada.")
        return True

    hablar("No reconozco esa opción de configuración.")
    return False


def ver_configuracion():
    config = {
        "settings": dict(data.settings),
        "personality": dict(data.personality),
    }
    hablar("Configuración actual lista.")
    return config
