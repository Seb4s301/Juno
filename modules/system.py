from datetime import datetime
import os
import subprocess
from pathlib import Path

from modules.voice import hablar


def hora():
    ahora = datetime.now()
    mensaje = ahora.strftime("Son las %H:%M")
    hablar(mensaje)
    return mensaje


def fecha():
    hoy = datetime.now()
    mensaje = hoy.strftime("%d/%m/%Y")
    hablar(mensaje)
    return mensaje


def abrir_carpeta(ruta=None):
    destino = Path(ruta).expanduser() if ruta else Path.home()
    try:
        if os.name == "nt":
            os.startfile(str(destino))  # type: ignore[attr-defined]
        elif os.name == "posix":
            subprocess.Popen(["xdg-open", str(destino)])
        hablar(f"Abriendo carpeta {destino}.")
        return True
    except Exception:
        hablar("No pude abrir la carpeta.")
        return False


def apagar():
    try:
        if os.name == "nt":
            os.system("shutdown /s /t 30")
        else:
            os.system("shutdown -h +1")
        hablar("Apagado programado en 30 segundos.")
        return True
    except Exception:
        hablar("No pude programar el apagado.")
        return False


def reiniciar():
    try:
        if os.name == "nt":
            os.system("shutdown /r /t 30")
        else:
            os.system("shutdown -r +1")
        hablar("Reinicio programado en 30 segundos.")
        return True
    except Exception:
        hablar("No pude programar el reinicio.")
        return False


def suspender():
    try:
        if os.name == "nt":
            os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
        else:
            os.system("systemctl suspend")
        hablar("Suspendiendo el equipo.")
        return True
    except Exception:
        hablar("No pude suspender el equipo.")
        return False


def bloquear():
    try:
        if os.name == "nt":
            os.system("rundll32.exe user32.dll,LockWorkStation")
        else:
            os.system("loginctl lock-session")
        hablar("Bloqueando el equipo.")
        return True
    except Exception:
        hablar("No pude bloquear el equipo.")
        return False


def subir_volumen(pasos=3):
    if os.name != "nt":
        hablar("Control de volumen no disponible en este sistema.")
        return False
    try:
        for _ in range(max(1, int(pasos))):
            os.system("powershell -Command \"(New-Object -ComObject WScript.Shell).SendKeys([char]175)\"")
        hablar("Subiendo volumen.")
        return True
    except Exception:
        hablar("No pude subir el volumen.")
        return False


def bajar_volumen(pasos=3):
    if os.name != "nt":
        hablar("Control de volumen no disponible en este sistema.")
        return False
    try:
        for _ in range(max(1, int(pasos))):
            os.system("powershell -Command \"(New-Object -ComObject WScript.Shell).SendKeys([char]174)\"")
        hablar("Bajando volumen.")
        return True
    except Exception:
        hablar("No pude bajar el volumen.")
        return False


def silenciar():
    if os.name != "nt":
        hablar("Silencio no disponible en este sistema.")
        return False
    try:
        os.system("powershell -Command \"(New-Object -ComObject WScript.Shell).SendKeys([char]173)\"")
        hablar("Alternando silencio.")
        return True
    except Exception:
        hablar("No pude cambiar el estado de silencio.")
        return False


def minimizar_ventana():
    if os.name != "nt":
        hablar("Gestión de ventanas no disponible en este sistema.")
        return False
    try:
        os.system("powershell -Command \"$wshell = New-Object -ComObject wscript.shell; $wshell.SendKeys('% {SPACE}n')\"")
        hablar("Minimizando ventana activa.")
        return True
    except Exception:
        hablar("No pude minimizar la ventana.")
        return False


def maximizar_ventana():
    if os.name != "nt":
        hablar("Gestión de ventanas no disponible en este sistema.")
        return False
    try:
        os.system("powershell -Command \"$wshell = New-Object -ComObject wscript.shell; $wshell.SendKeys('% {SPACE}x')\"")
        hablar("Maximizando ventana activa.")
        return True
    except Exception:
        hablar("No pude maximizar la ventana.")
        return False


def cerrar_ventana():
    if os.name != "nt":
        hablar("Gestión de ventanas no disponible en este sistema.")
        return False
    try:
        os.system("powershell -Command \"$wshell = New-Object -ComObject wscript.shell; $wshell.SendKeys('%{F4}')\"")
        hablar("Cerrando ventana activa.")
        return True
    except Exception:
        hablar("No pude cerrar la ventana.")
        return False


def cambiar_ventana():
    if os.name != "nt":
        hablar("Gestión de ventanas no disponible en este sistema.")
        return False
    try:
        os.system("powershell -Command \"$wshell = New-Object -ComObject wscript.shell; $wshell.SendKeys('%{TAB}')\"")
        hablar("Cambiando de ventana.")
        return True
    except Exception:
        hablar("No pude cambiar de ventana.")
        return False


def reproducir_musica():
    if os.name != "nt":
        hablar("Control multimedia no disponible en este sistema.")
        return False
    try:
        os.system("powershell -Command \"(New-Object -ComObject WScript.Shell).SendKeys([char]179)\"")
        hablar("Reproduciendo multimedia.")
        return True
    except Exception:
        hablar("No pude reproducir multimedia.")
        return False


def pausar():
    if os.name != "nt":
        hablar("Control multimedia no disponible en este sistema.")
        return False
    try:
        os.system("powershell -Command \"(New-Object -ComObject WScript.Shell).SendKeys([char]178)\"")
        hablar("Pausando reproducción.")
        return True
    except Exception:
        hablar("No pude pausar la reproducción.")
        return False