import webbrowser
import os
from pathlib import Path
from urllib.request import urlretrieve
from urllib.parse import quote_plus

from modules.voice import hablar


def _send_windows_shortcut(tecla):
	if os.name != "nt":
		return False

	comando = (
		"powershell -Command \""
		"$wshell = New-Object -ComObject WScript.Shell; "
		f"$wshell.SendKeys('{tecla}')"
		"\""
	)
	os.system(comando)
	return True


def buscar_google(consulta=None):
	if not consulta:
		hablar("¿Qué deseas buscar en Google?")
		return False

	url = f"https://www.google.com/search?q={quote_plus(consulta)}"
	webbrowser.open(url)
	hablar(f"Buscando {consulta} en Google.")
	return True


def buscar_youtube(consulta=None):
	if not consulta:
		hablar("¿Qué deseas buscar en YouTube?")
		return False

	url = f"https://www.youtube.com/results?search_query={quote_plus(consulta)}"
	webbrowser.open(url)
	hablar(f"Buscando {consulta} en YouTube.")
	return True


def abrir_chatgpt():
	webbrowser.open("https://chatgpt.com/")
	hablar("Abriendo ChatGPT.")
	return True


def abrir_github():
	webbrowser.open("https://github.com/")
	hablar("Abriendo GitHub.")
	return True


def abrir_pestana():
	if _send_windows_shortcut("^t"):
		hablar("Abriendo nueva pestaña.")
		return True
	hablar("No pude abrir una pestaña en este sistema.")
	return False


def cerrar_pestana():
	if _send_windows_shortcut("^w"):
		hablar("Cerrando pestaña actual.")
		return True
	hablar("No pude cerrar una pestaña en este sistema.")
	return False


def cambiar_pestana():
	if _send_windows_shortcut("^{TAB}"):
		hablar("Cambiando pestaña.")
		return True
	hablar("No pude cambiar de pestaña en este sistema.")
	return False


def descargar_archivo(url, destino=None):
	if not url:
		hablar("Necesito una URL para descargar.")
		return False

	try:
		downloads = Path.home() / "Downloads"
		dest_dir = Path(destino).expanduser() if destino else downloads
		dest_dir.mkdir(parents=True, exist_ok=True)

		nombre = url.split("/")[-1].split("?")[0] or "archivo_descargado"
		ruta = dest_dir / nombre
		urlretrieve(url, ruta)
		hablar(f"Descarga completada en {ruta}.")
		return True
	except Exception:
		hablar("No pude descargar el archivo.")
		return False
