from modules.data_manager import data
from modules.voice import hablar


def crear_automatizacion(nombre, pasos):
    if not nombre or not pasos:
        hablar("Necesito un nombre y al menos un paso.")
        return False

    automations = dict(data.automations)
    automations[nombre] = pasos
    data.guardar_automations(automations)
    hablar(f"Automatización {nombre} guardada con {len(pasos)} pasos.")
    return True


def eliminar_automatizacion(nombre):
    automations = dict(data.automations)
    if nombre not in automations:
        hablar("No encontré esa automatización.")
        return False

    del automations[nombre]
    data.guardar_automations(automations)
    hablar(f"Automatización {nombre} eliminada.")
    return True


def editar_automatizacion(nombre, nuevos_pasos):
    if not nombre or not nuevos_pasos:
        hablar("Necesito un nombre y los nuevos pasos.")
        return False

    automations = dict(data.automations)
    if nombre not in automations:
        hablar("No encontré esa automatización.")
        return False

    automations[nombre] = nuevos_pasos
    data.guardar_automations(automations)
    hablar(f"Automatización {nombre} actualizada con {len(nuevos_pasos)} pasos.")
    return True


def listar_automatizaciones():
    nombres = sorted(data.automations.keys())
    if not nombres:
        hablar("No tienes automatizaciones creadas.")
        return []

    hablar("Tus automatizaciones son: " + ", ".join(nombres))
    return nombres
