from modules.brain import Brain
from modules.data_manager import data
from modules.speech import escuchar
from modules.voice import hablar

saludo = data.personality.get("saludo", "Juno iniciado.")
despedida = data.personality.get("despedida", "Hasta luego.")

hablar(saludo)
brain = Brain()

while True:
    frase = escuchar()

    if not frase:
        continue

    if frase.lower() in ["salir", "adiós", "cerrar juno", "bye", "see you"]:
        hablar(despedida)
        break

    brain.pensar(frase)