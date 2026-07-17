import re

from modules.ai import ai_manager
from modules.apps import abrir, cerrar
from modules.automation import crear_automatizacion, eliminar_automatizacion, editar_automatizacion, listar_automatizaciones
from modules.command_manager import command_manager
from modules.config_ui import ejecutar_interfaz_configuracion
from modules.configuration import establecer_configuracion, ver_configuracion
from modules.data_manager import data
from modules.files import borrar_archivo, copiar, crear_archivo, crear_carpeta, mover, renombrar
from modules.internet import (
    abrir_chatgpt,
    abrir_github,
    abrir_pestana,
    buscar_google,
    buscar_youtube,
    cambiar_pestana,
    cerrar_pestana,
    descargar_archivo,
)
from modules.learning import (
    crear_comando,
    editar_comando,
    eliminar_comando,
    listar_comandos,
    buscar_comando,
    detectar_preferencia_usuario,
    generar_recomendaciones,
    analizar_habitos,
)
from modules.logger import registrar_evento
from modules.memory import (
    guardar,
    leer,
    registrar_accion,
    registrar_conversacion,
)
from modules.system import (
    abrir_carpeta,
    apagar,
    bajar_volumen,
    bloquear,
    cambiar_ventana,
    cerrar_ventana,
    fecha,
    hora,
    maximizar_ventana,
    minimizar_ventana,
    pausar,
    reiniciar,
    reproducir_musica,
    silenciar,
    subir_volumen,
    suspender,
)
from modules.voice import hablar


class Brain:

    def __init__(self):
        self.personality = data.personality
        self.acciones = {
            "abrir_app": self.accion_abrir,
            "cerrar_app": self.accion_cerrar,
            "buscar_google": self.accion_buscar_google,
            "buscar_youtube": self.accion_buscar_youtube,
            "abrir_chatgpt": self.accion_abrir_chatgpt,
            "abrir_github": self.accion_abrir_github,
            "abrir_pestana": self.accion_abrir_pestana,
            "cerrar_pestana": self.accion_cerrar_pestana,
            "cambiar_pestana": self.accion_cambiar_pestana,
            "descargar_archivo": self.accion_descargar_archivo,
            "hora": self.accion_hora,
            "fecha": self.accion_fecha,
            "apagar": self.accion_apagar,
            "reiniciar": self.accion_reiniciar,
            "suspender": self.accion_suspender,
            "bloquear": self.accion_bloquear,
            "abrir_carpeta": self.accion_abrir_carpeta,
            "crear_archivo": self.accion_crear_archivo,
            "borrar_archivo": self.accion_borrar_archivo,
            "copiar_archivo": self.accion_copiar_archivo,
            "mover_archivo": self.accion_mover_archivo,
            "renombrar_archivo": self.accion_renombrar_archivo,
            "crear_carpeta": self.accion_crear_carpeta,
            "subir_volumen": self.accion_subir_volumen,
            "bajar_volumen": self.accion_bajar_volumen,
            "silenciar": self.accion_silenciar,
            "reproducir_musica": self.accion_reproducir,
            "pausar": self.accion_pausar,
            "minimizar_ventana": self.accion_minimizar,
            "maximizar_ventana": self.accion_maximizar,
            "cerrar_ventana": self.accion_cerrar_ventana,
            "cambiar_ventana": self.accion_cambiar_ventana,
            "ejecutar_automatizacion": self.accion_ejecutar_automatizacion,
            "crear_automatizacion": self.accion_crear_automatizacion,
            "configurar": self.accion_configurar,
            "configuracion": self.accion_ver_configuracion,
            "abrir_configuracion": self.accion_abrir_configuracion,
            "crear_comando": self.accion_crear_comando,
            "editar_comando": self.accion_editar_comando,
            "eliminar_comando": self.accion_eliminar_comando,
            "listar_comandos": self.accion_listar_comandos,
            "editar_automatizacion": self.accion_editar_automatizacion,
            "recomendaciones": self.accion_recomendaciones,
        }

    def pensar(self, frase):
        texto = frase.strip()

        if not texto:
            self._responder(self._r("no_entendi", "No entendí."), texto)
            return

        if self._manejar_aprendizaje(texto):
            return

        if self._manejar_memoria(texto):
            return

        custom_pasos = buscar_comando(texto)
        if custom_pasos:
            for paso in custom_pasos:
                accion, obj = command_manager.interpretar(paso)
                if accion in self.acciones:
                    self._ejecutar_accion(accion, paso, obj)
            hablar(f"Comando personalizado ejecutado.")
            return

        accion, objeto = command_manager.interpretar(texto)

        if accion in self.acciones:
            self._ejecutar_accion(accion, texto, objeto)
        else:
            if ai_manager.es_comando(texto):
                respuesta = ai_manager.preguntar(texto)
                if respuesta:
                    self._responder_texto(respuesta)
                else:
                    respuesta = self._r("comando_desconocido", "No pude procesar eso.")
                    self._responder_texto(respuesta)
            else:
                respuesta = ai_manager.preguntar(texto)
                if respuesta:
                    self._responder_texto(respuesta)
                else:
                    respuesta = self._r("comando_desconocido", "Comando desconocido.")
                    self._responder_texto(respuesta)
            registrar_evento("ia", texto, respuesta)

    def accion_abrir(self, frase, objeto=None):
        app = objeto or command_manager.obtener_app(frase)

        if app:
            abrir(app)
            return True
        else:
            hablar("Aplicación no encontrada.")
            return False

    def accion_cerrar(self, frase, objeto=None):
        app = objeto or command_manager.obtener_app(frase)

        if app:
            cerrar(app)
            return True
        else:
            hablar("No encontré esa aplicación para cerrar.")
            return False

    def accion_buscar_google(self, frase, objeto=None):
        return buscar_google(objeto)

    def accion_buscar_youtube(self, frase, objeto=None):
        return buscar_youtube(objeto)

    def accion_abrir_chatgpt(self, frase, objeto=None):
        return abrir_chatgpt()

    def accion_abrir_github(self, frase, objeto=None):
        return abrir_github()

    def accion_abrir_pestana(self, frase, objeto=None):
        return abrir_pestana()

    def accion_cerrar_pestana(self, frase, objeto=None):
        return cerrar_pestana()

    def accion_cambiar_pestana(self, frase, objeto=None):
        return cambiar_pestana()

    def accion_descargar_archivo(self, frase, objeto=None):
        if not objeto or not isinstance(objeto, tuple) or len(objeto) != 2:
            hablar("Necesito URL y ruta opcional para descargar.")
            return False
        return descargar_archivo(objeto[0], objeto[1])

    def accion_hora(self, frase, objeto=None):
        hora()
        return True

    def accion_fecha(self, frase, objeto=None):
        fecha()
        return True

    def accion_apagar(self, frase, objeto=None):
        return apagar()

    def accion_reiniciar(self, frase, objeto=None):
        return reiniciar()

    def accion_suspender(self, frase, objeto=None):
        return suspender()

    def accion_bloquear(self, frase, objeto=None):
        return bloquear()

    def accion_abrir_carpeta(self, frase, objeto=None):
        return abrir_carpeta(objeto)

    def accion_crear_archivo(self, frase, objeto=None):
        return crear_archivo(objeto) if objeto else False

    def accion_borrar_archivo(self, frase, objeto=None):
        return borrar_archivo(objeto) if objeto else False

    def accion_copiar_archivo(self, frase, objeto=None):
        if not objeto or not isinstance(objeto, tuple) or len(objeto) != 2:
            hablar("Necesito origen y destino para copiar.")
            return False
        return copiar(objeto[0], objeto[1])

    def accion_mover_archivo(self, frase, objeto=None):
        if not objeto or not isinstance(objeto, tuple) or len(objeto) != 2:
            hablar("Necesito origen y destino para mover.")
            return False
        return mover(objeto[0], objeto[1])

    def accion_renombrar_archivo(self, frase, objeto=None):
        if not objeto or not isinstance(objeto, tuple) or len(objeto) != 2:
            hablar("Necesito archivo y nuevo nombre.")
            return False
        return renombrar(objeto[0], objeto[1])

    def accion_crear_carpeta(self, frase, objeto=None):
        return crear_carpeta(objeto) if objeto else False

    def accion_subir_volumen(self, frase, objeto=None):
        return subir_volumen(objeto or self._extraer_numero(frase) or 3)

    def accion_bajar_volumen(self, frase, objeto=None):
        return bajar_volumen(objeto or self._extraer_numero(frase) or 3)

    def accion_silenciar(self, frase, objeto=None):
        return silenciar()

    def accion_reproducir(self, frase, objeto=None):
        return reproducir_musica()

    def accion_pausar(self, frase, objeto=None):
        return pausar()

    def accion_minimizar(self, frase, objeto=None):
        return minimizar_ventana()

    def accion_maximizar(self, frase, objeto=None):
        return maximizar_ventana()

    def accion_cerrar_ventana(self, frase, objeto=None):
        return cerrar_ventana()

    def accion_cambiar_ventana(self, frase, objeto=None):
        return cambiar_ventana()

    def accion_ejecutar_automatizacion(self, frase, objeto=None):
        nombre = objeto
        if "listar" in frase.lower():
            listar_automatizaciones()
            return True

        if not nombre or nombre not in data.automations:
            hablar("No encontré esa automatización.")
            return False

        pasos = data.automations.get(nombre, [])
        for paso in pasos:
            accion, obj = command_manager.interpretar(paso)
            if accion in self.acciones:
                self._ejecutar_accion(accion, paso, obj)
        self._responder(f"Automatización {nombre} ejecutada.")
        return True

    def accion_crear_automatizacion(self, frase, objeto=None):
        if not objeto or not isinstance(objeto, tuple) or len(objeto) != 2:
            hablar("Usa: crear automatizacion nombre: paso1; paso2")
            return False

        nombre, pasos = objeto
        return crear_automatizacion(nombre, pasos)

    def accion_configurar(self, frase, objeto=None):
        if not objeto or not isinstance(objeto, tuple) or len(objeto) != 2:
            hablar("Usa: configurar clave valor")
            return False

        clave, valor = objeto
        return establecer_configuracion(clave, valor)

    def accion_ver_configuracion(self, frase, objeto=None):
        ver_configuracion()
        return True

    def accion_abrir_configuracion(self, frase, objeto=None):
        return ejecutar_interfaz_configuracion()

    def accion_crear_comando(self, frase, objeto=None):
        if not objeto or not isinstance(objeto, tuple) or len(objeto) != 2:
            hablar("Usa: crear comando nombre del comando: paso1; paso2")
            return False
        trigger, pasos = objeto
        return crear_comando(trigger, pasos)

    def accion_editar_comando(self, frase, objeto=None):
        if not objeto or not isinstance(objeto, tuple) or len(objeto) != 2:
            hablar("Usa: editar comando nombre del comando: nuevos pasos")
            return False
        trigger, pasos = objeto
        return editar_comando(trigger, pasos)

    def accion_eliminar_comando(self, frase, objeto=None):
        if not objeto:
            hablar("¿Qué comando deseas eliminar?")
            return False
        return eliminar_comando(objeto)

    def accion_listar_comandos(self, frase, objeto=None):
        listar_comandos()
        return True

    def accion_editar_automatizacion(self, frase, objeto=None):
        if not objeto or not isinstance(objeto, tuple) or len(objeto) != 2:
            hablar("Usa: editar automatizacion nombre: nuevos pasos")
            return False
        nombre, pasos = objeto
        return editar_automatizacion(nombre, pasos)

    def accion_recomendaciones(self, frase, objeto=None):
        recomendaciones = generar_recomendaciones()
        if not recomendaciones:
            self._responder("No tengo recomendaciones por ahora. Sigue usando Juno para que aprenda tus hábitos.", frase)
            return True
        for rec in recomendaciones[:3]:
            self._responder_texto(rec["mensaje"])
        return True

    def _manejar_aprendizaje(self, frase):
        texto = frase.lower().strip()

        detectado, tipo, objeto = detectar_preferencia_usuario(texto)
        if detectado:
            self._responder(f"Entendido. Guardé que {objeto} es una de tus preferencias.", frase)
            return True

        return False

    def _manejar_memoria(self, frase):
        texto = frase.lower().strip()

        if texto.startswith("recuerda") or texto.startswith("recorda"):
            self._guardar_dato(frase)
            return True

        if "me llamo" in texto or "mi nombre es" in texto or "mi ciudad es" in texto:
            self._guardar_dato(frase)
            return True

        if re.search(r"c[oó]mo\s+me\s+llamo", texto):
            nombre = leer("nombre")
            if nombre:
                self._responder(f"Tu nombre es {nombre}.", frase)
            else:
                self._responder("Todavía no tengo guardado tu nombre.", frase)
            return True

        return False

    def _guardar_dato(self, frase):
        texto = frase.strip()
        if "mi nombre es" in texto.lower():
            nombre = texto.split("es", 1)[1].strip().rstrip(".")
            guardar("nombre", nombre)
            self._responder(f"Entendido. Guardé tu nombre como {nombre}.", frase)
        elif "mi ciudad es" in texto.lower():
            ciudad = texto.split("es", 1)[1].strip().rstrip(".")
            guardar("ciudad", ciudad)
            self._responder(f"Entendido. Guardé tu ciudad como {ciudad}.", frase)
        else:
            guardar("historial", texto)
            self._responder("Entendido.", frase)

    def _ejecutar_accion(self, accion, frase, objeto):
        resultado = False
        try:
            resultado = bool(self.acciones[accion](frase, objeto))
        except Exception:
            error_texto = self._r("error", "Ocurrió un problema al ejecutar la acción.")
            self._responder(error_texto, frase)
            resultado = False

        registrar_accion(accion, objeto, "ok" if resultado else "error")
        registrar_evento(accion, frase, "ok" if resultado else "error")

    def _r(self, clave, default):
        respuestas = self.personality.get("respuestas", {})
        return respuestas.get(clave, default)

    def _responder(self, texto, entrada=None):
        hablar(texto)
        if entrada is not None:
            registrar_conversacion(entrada, texto)

    def _responder_texto(self, texto):
        hablar(texto)

    def _extraer_numero(self, texto):
        nums = re.findall(r"\d+", texto)
        return int(nums[0]) if nums else None

