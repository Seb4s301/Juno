import json
from datetime import datetime
from pathlib import Path

from config import DATABASE_DIR, DATA_DIR

_MONGO_DISPONIBLE = False
_client = None
_db = None

COLLECTIONS = {
    "user_data": "user_data",
    "actions": "actions",
    "conversations": "conversations",
    "custom_commands": "custom_commands",
    "preferences": "preferences",
    "user_data_historial": "user_data_historial",
}

DEFAULT_USER_DATA = {
    "_id": "principal",
    "nombre": "",
    "ciudad": "",
    "preferencias": {},
    "frecuencia": {},
    "contexto": {
        "ultima_accion": "",
        "ultimo_objeto": "",
    },
}


def _iniciar_mongo():
    global _client, _db, _MONGO_DISPONIBLE
    if _MONGO_DISPONIBLE:
        return
    try:
        from pymongo import MongoClient

        uri = "mongodb://localhost:27017/"
        settings_path = DATA_DIR / "settings.json"
        if settings_path.exists():
            try:
                with open(settings_path, encoding="utf-8") as f:
                    settings = json.load(f)
                uri = settings.get("mongo_uri", uri)
            except Exception:
                pass

        client = MongoClient(uri, serverSelectionTimeoutMS=3000)
        client.admin.command("ping")
        _client = client
        _db = _client["juno"]
        _MONGO_DISPONIBLE = True
        print("[Database] MongoDB conectado.")
    except Exception:
        _MONGO_DISPONIBLE = False
        _client = None
        _db = None
        print("[Database] MongoDB no disponible. Usando JSON como fallback.")


def disponible():
    _iniciar_mongo()
    return _MONGO_DISPONIBLE


def _fallback_path(coleccion):
    DATABASE_DIR.mkdir(exist_ok=True)
    return DATABASE_DIR / f"{coleccion}.json"


def _cargar_fallback(coleccion):
    path = _fallback_path(coleccion)
    if coleccion == "user_data":
        if not path.exists():
            with open(path, "w", encoding="utf-8") as f:
                json.dump(DEFAULT_USER_DATA, f, ensure_ascii=False, indent=2)
            return dict(DEFAULT_USER_DATA)
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    else:
        if not path.exists():
            with open(path, "w", encoding="utf-8") as f:
                json.dump([], f, ensure_ascii=False, indent=2)
            return []
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)


def _guardar_fallback(coleccion, datos):
    path = _fallback_path(coleccion)
    DATABASE_DIR.mkdir(exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)


def _guardar_user_data(doc):
    if _MONGO_DISPONIBLE:
        doc["_id"] = "principal"
        doc["actualizado"] = datetime.now().isoformat()
        _db["user_data"].update_one(
            {"_id": "principal"},
            {"$set": doc},
            upsert=True,
        )
    else:
        _guardar_fallback("user_data", doc)


def _leer_user_data():
    if _MONGO_DISPONIBLE:
        doc = _db["user_data"].find_one({"_id": "principal"}, {"_id": 0})
        return doc or dict(DEFAULT_USER_DATA)
    else:
        return _cargar_fallback("user_data")


# --- API publica ---

def guardar_user_data(campos):
    doc = _leer_user_data()
    doc.update(campos)
    _guardar_user_data(doc)
    return doc


def leer_user_data():
    return _leer_user_data()


def guardar_user_data_campo(campo, valor):
    if _MONGO_DISPONIBLE:
        _db["user_data"].update_one(
            {"_id": "principal"},
            {"$set": {campo: valor, "actualizado": datetime.now().isoformat()}},
            upsert=True,
        )
    else:
        doc = _leer_user_data()
        doc[campo] = valor
        doc["actualizado"] = datetime.now().isoformat()
        _guardar_fallback("user_data", doc)


def leer_user_data_campo(campo):
    doc = _leer_user_data()
    return doc.get(campo)


def eliminar_user_data_campo(campo):
    if _MONGO_DISPONIBLE:
        _db["user_data"].update_one(
            {"_id": "principal"},
            {"$unset": {campo: ""}},
        )
    else:
        doc = _leer_user_data()
        if campo in doc:
            del doc[campo]
            _guardar_fallback("user_data", doc)


def guardar_documento(coleccion, documento):
    coll_name = COLLECTIONS.get(coleccion, coleccion)
    documento["timestamp"] = datetime.now().isoformat()

    if _MONGO_DISPONIBLE:
        _db[coll_name].insert_one(dict(documento))
    else:
        datos = _cargar_fallback(coleccion)
        if isinstance(datos, list):
            datos.append(documento)
        else:
            datos[documento.get("clave", str(len(datos)))] = documento
        _guardar_fallback(coleccion, datos)


def obtener_recientes(coleccion, limite=10):
    coll_name = COLLECTIONS.get(coleccion, coleccion)

    if _MONGO_DISPONIBLE:
        return list(_db[coll_name].find({}, {"_id": 0}).sort("timestamp", -1).limit(limite))
    else:
        datos = _cargar_fallback(coleccion)
        if isinstance(datos, list):
            return datos[-limite:]
        items = list(datos.values())
        return items[-limite:]


def contar(coleccion, filtro=None):
    coll_name = COLLECTIONS.get(coleccion, coleccion)

    if _MONGO_DISPONIBLE:
        return _db[coll_name].count_documents(filtro or {})
    else:
        datos = _cargar_fallback(coleccion)
        if isinstance(datos, list):
            return len(datos)
        return len(datos)


# Inicializar conexion al importar el modulo
disponible()
