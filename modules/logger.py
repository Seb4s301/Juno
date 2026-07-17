import json
from datetime import datetime

from config import LOG_DIR


LOG_PATH = LOG_DIR / "juno.log.jsonl"


def registrar_evento(accion, entrada, resultado):
    LOG_DIR.mkdir(exist_ok=True)

    evento = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "accion": accion,
        "entrada": entrada,
        "resultado": resultado,
    }

    with open(LOG_PATH, "a", encoding="utf-8") as archivo:
        archivo.write(json.dumps(evento, ensure_ascii=False) + "\n")

    return evento
