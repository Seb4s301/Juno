from modules.database import (
    guardar_user_data_campo,
    leer_user_data_campo,
    eliminar_user_data_campo,
    leer_user_data,
    guardar_user_data,
    guardar_documento,
    obtener_recientes,
    contar,
)


def guardar(clave, valor):
    if clave == "historial":
        doc = {"tipo": "historial", "contenido": valor}
        guardar_documento("user_data_historial", doc)
        return valor

    guardar_user_data_campo(clave, valor)
    return valor


def leer(clave):
    if clave == "historial":
        docs = obtener_recientes("user_data_historial", limite=100)
        return [d.get("contenido", "") for d in docs if isinstance(d, dict)]

    return leer_user_data_campo(clave)


def actualizar(clave, valor):
    return guardar(clave, valor)


def eliminar(clave):
    eliminar_user_data_campo(clave)
    return None


def registrar_conversacion(entrada, respuesta):
    doc = {
        "tipo": "conversacion",
        "entrada": entrada,
        "respuesta": respuesta,
    }
    guardar_documento("conversations", doc)


def registrar_accion(accion, objeto, resultado):
    doc = {
        "tipo": "accion",
        "accion": accion,
        "objeto": str(objeto) if objeto else "",
        "resultado": resultado,
    }
    guardar_documento("actions", doc)

    doc_user = leer_user_data()
    freq = doc_user.get("frecuencia", {})
    freq[accion] = int(freq.get(accion, 0)) + 1
    guardar_user_data_campo("frecuencia", freq)

    ctx = doc_user.get("contexto", {})
    ctx["ultima_accion"] = accion or ""
    ctx["ultimo_objeto"] = objeto or ""
    guardar_user_data_campo("contexto", ctx)


def leer_contexto():
    doc = leer_user_data()
    ctx = doc.get("contexto", {})
    return {
        "ultima_accion": ctx.get("ultima_accion", ""),
        "ultimo_objeto": ctx.get("ultimo_objeto", ""),
    }


def leer_frecuencia():
    doc = leer_user_data()
    return doc.get("frecuencia", {})


def obtener_acciones_recientes(limite=50):
    return obtener_recientes("actions", limite)


def obtener_conversaciones_recientes(limite=20):
    return obtener_recientes("conversations", limite)


def contar_acciones(filtro=None):
    return contar("actions", filtro)
