import speech_recognition as sr

from modules.data_manager import data
from modules.voice import hablar


recognizer = sr.Recognizer()


def escuchar():
    settings = data.settings if isinstance(data.settings, dict) else {}
    idioma = settings.get("idioma", "es-ES")
    microfono = settings.get("microfono", "default")

    device_index = None
    if isinstance(microfono, int):
        device_index = microfono
    elif isinstance(microfono, str) and microfono.isdigit():
        device_index = int(microfono)

    with sr.Microphone(device_index=device_index) as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.5)

        audio = recognizer.listen(source)

        try:
            texto = recognizer.recognize_google(audio, language=idioma)
            print(f"Tu: {texto}")
            return texto.lower()

        except sr.UnknownValueError:
            hablar("No entendí.")
            return ""

        except sr.RequestError:
            hablar("Error al conectar con Google.")
            return ""