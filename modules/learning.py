import re
from datetime import datetime

from modules.data_manager import data
from modules.database import (
    guardar_documento,
    obtener_recientes,
    guardar_user_data_campo,
    leer_user_data,
)
from modules.voice import hablar


def crear_comando(trigger, pasos):
    if not trigger or not pasos:
        hablar("Necesito un nombre para el comando y al menos un paso.")
        return False

    key = trigger.lower().replace(" ", "_")

    if key in data.custom_commands:
        hablar(f"Ya existe un comando llamado {trigger}. ¿Deseas sobrescribirlo?")
        return False

    data.custom_commands[key] = {
        "trigger": trigger,
        "pasos": pasos,
        "creado": datetime.now().isoformat(),
    }
    data.guardar_custom_commands(data.custom_commands)
    hablar(f"Comando '{trigger}' creado con {len(pasos)} pasos.")
    return True


def editar_comando(trigger, nuevos_pasos):
    if not trigger or not nuevos_pasos:
        hablar("Necesito el nombre del comando y los nuevos pasos.")
        return False

    key = trigger.lower().replace(" ", "_")

    if key not in data.custom_commands:
        hablar(f"No encontré el comando '{trigger}'.")
        return False

    data.custom_commands[key]["pasos"] = nuevos_pasos
    data.custom_commands[key]["modificado"] = datetime.now().isoformat()
    data.guardar_custom_commands(data.custom_commands)
    hablar(f"Comando '{trigger}' actualizado.")
    return True


def eliminar_comando(trigger):
    if not trigger:
        hablar("Necesito el nombre del comando.")
        return False

    key = trigger.lower().replace(" ", "_")

    if key not in data.custom_commands:
        hablar(f"No encontré el comando '{trigger}'.")
        return False

    del data.custom_commands[key]
    data.guardar_custom_commands(data.custom_commands)
    hablar(f"Comando '{trigger}' eliminado.")
    return True


def listar_comandos():
    if not data.custom_commands:
        hablar("No tienes comandos personalizados creados.")
        return []

    nombres = [info["trigger"] for info in data.custom_commands.values()]
    hablar("Tus comandos personalizados son: " + ", ".join(nombres))
    return nombres


def buscar_comando(frase):
    frase_lower = frase.lower().strip()

    for key, info in data.custom_commands.items():
        trigger = info.get("trigger", "").lower()
        if trigger in frase_lower or frase_lower in trigger:
            return info.get("pasos", [])
    return None


def guardar_preferencia_detectada(tipo, objeto, contexto=""):
    doc = {
        "tipo_preferencia": tipo,
        "objeto": objeto,
        "contexto": contexto,
    }
    guardar_documento("preferences", doc)


def analizar_preferencias():
    doc = leer_user_data()
    frecuencia = doc.get("frecuencia", {})
    if not frecuencia:
        return []

    preferencias = []
    total_acciones = sum(frecuencia.values())

    for accion, count in frecuencia.items():
        porcentaje = (count / total_acciones) * 100 if total_acciones > 0 else 0
        if porcentaje >= 15:
            preferencias.append({
                "tipo": "frecuente",
                "accion": accion,
                "veces": count,
                "porcentaje": round(porcentaje, 1),
            })

    return preferencias


def detectar_preferencia_usuario(frase):
    frase_lower = frase.lower().strip()

    patrones = [
        (r"todos los dias (abro|uso|abajo)\s+(.+)", "frecuente"),
        (r"siempre (abro|uso|abajo)\s+(.+)", "frecuente"),
        (r"me gusta (usar|abrir)\s+(.+)", "favorito"),
        (r"mi (app|aplicacion) favorita es\s+(.+)", "favorito"),
        (r"(generalmente|normalmente) (abro|uso)\s+(.+)", "frecuente"),
    ]

    for patron, tipo in patrones:
        match = re.search(patron, frase_lower)
        if match:
            objeto = match.group(2).strip()
            guardar_preferencia_detectada(tipo, objeto, frase)
            return True, tipo, objeto

    return False, None, None


def generar_recomendaciones():
    doc = leer_user_data()
    frecuencia = doc.get("frecuencia", {})
    acciones = obtener_recientes("actions", 100)

    if len(acciones) < 10:
        return []

    recomendaciones = []

    pares_frecuentes = _detectar_pares(acciones)
    for par, count in pares_frecuentes.items():
        if count >= 3:
            apps = par.split("+")
            recomendaciones.append({
                "tipo": "rutina",
                "mensaje": f"Siempre abres {' y '.join(apps)} juntos.",
                "apps": apps,
                "veces": count,
            })

    return recomendaciones


def _detectar_pares(acciones):
    recientes = []
    for acc in acciones:
        if isinstance(acc, dict) and acc.get("accion") == "abrir_app":
            obj = acc.get("objeto", "")
            if obj:
                recientes.append(obj)

    pares = {}
    for i in range(len(recientes) - 1):
        par = tuple(sorted([recientes[i], recientes[i + 1]]))
        key = "+".join(par)
        pares[key] = pares.get(key, 0) + 1

    return pares


def analizar_habitos():
    doc = leer_user_data()
    frecuencia = doc.get("frecuencia", {})
    total = sum(frecuencia.values())

    if total < 5:
        return None

    top = sorted(frecuencia.items(), key=lambda x: x[1], reverse=True)[:3]
    partes = []
    for accion, count in top:
        porcentaje = round((count / total) * 100, 1)
        partes.append(f"{accion} ({porcentaje}%)")

    return "Tus acciones más frecuentes son: " + ", ".join(partes)
