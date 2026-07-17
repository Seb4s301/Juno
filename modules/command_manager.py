import re

from modules.data_manager import data
from modules.memory import leer_contexto
from modules.nlp import nlp


class CommandManager:

    def interpretar(self, frase):
        texto_original = frase.strip()
        texto = nlp.normalizar(frase)

        accion_aprendizaje = self._verificar_aprendizaje(texto, texto_original)
        if accion_aprendizaje:
            return accion_aprendizaje

        accion = self.obtener_accion(texto)
        objeto = self.obtener_app(texto)

        if not objeto:
            objeto = self.obtener_objeto_generico(texto, accion)

        if not accion:
            contexto = leer_contexto()
            ultima_accion = contexto.get("ultima_accion", "")
            if ultima_accion and objeto:
                accion = ultima_accion

        return accion, objeto

    def _verificar_aprendizaje(self, frase_norm, frase_original):
        patrones_aprendizaje = [
            (r"^crear comando\b", "crear_comando"),
            (r"^editar comando\b", "editar_comando"),
            (r"^eliminar comando\b", "eliminar_comando"),
            (r"^listar comandos\b", "listar_comandos"),
            (r"^ver comandos\b", "listar_comandos"),
            (r"^editar automatizacion\b", "editar_automatizacion"),
            (r"^recomendaciones\b", "recomendaciones"),
            (r"^sugerencias\b", "recomendaciones"),
        ]

        for patron, accion in patrones_aprendizaje:
            if re.search(patron, frase_norm):
                if accion in ("listar_comandos", "recomendaciones"):
                    return accion, None
                if accion == "eliminar_comando":
                    return self._mapear_accion(accion), self._extraer_nombre_comando(frase_original)
                if "comando" in frase_norm:
                    return self._mapear_accion(accion), self._extraer_config_comando(frase_original)
                return self._mapear_accion(accion), self._extraer_config_automatizacion(frase_original, accion)

        return None

    def obtener_accion(self, frase):
        frase = nlp.normalizar(frase)

        for accion, info in data.commands.items():
            for sinonimo in info.get("sinonimos", []):
                sinonimo_norm = nlp.normalizar(sinonimo)
                if sinonimo_norm and sinonimo_norm in frase:
                    return self._mapear_accion(accion)

        return None

    def obtener_app(self, frase):
        frase = nlp.normalizar(frase)

        for app, info in data.apps.items():
            sinonimos = info.get("sinonimos", [])
            for sinonimo in sinonimos:
                sinonimo_norm = nlp.normalizar(sinonimo)
                if sinonimo_norm and sinonimo_norm in frase:
                    return app

        if "bloc de notas" in frase or "notepad" in frase or "editor de texto" in frase:
            return "notepad"

        return None

    def obtener_objeto_generico(self, frase, accion):
        if not frase:
            return None

        if accion in {"buscar_google", "buscar_youtube"}:
            return self._extraer_consulta(frase)

        if accion in {"abrir_chatgpt", "abrir_github", "abrir_pestana", "cerrar_pestana", "cambiar_pestana"}:
            return None

        if accion == "descargar_archivo":
            return self._extraer_descarga(frase)

        if accion in {
            "crear_archivo",
            "borrar_archivo",
            "crear_carpeta",
            "abrir_carpeta",
            "bloquear",
            "suspender",
            "apagar",
            "reiniciar",
            "silenciar",
            "subir_volumen",
            "bajar_volumen",
            "maximizar_ventana",
            "minimizar_ventana",
            "cambiar_ventana",
            "cerrar_ventana",
            "pausar",
            "reproducir_musica",
        }:
            return self._extraer_ruta(frase)

        if accion in {"copiar_archivo", "mover_archivo", "renombrar_archivo"}:
            return self._extraer_dupla(frase)

        if accion == "ejecutar_automatizacion":
            return self._extraer_automatizacion(frase)

        if accion in {"crear_automatizacion", "editar_automatizacion", "configurar", "configuracion", "abrir_configuracion"}:
            return self._extraer_config_automatizacion(frase, accion)

        if accion == "crear_comando":
            return self._extraer_config_comando(frase)

        if accion == "editar_comando":
            return self._extraer_config_comando(frase)

        if accion == "eliminar_comando":
            return self._extraer_nombre_comando(frase)

        if accion in {"listar_comandos", "recomendaciones"}:
            return None

        return None

    def _extraer_consulta(self, frase):
        base = frase
        for token in ["busca", "buscar", "google", "youtube", "en", "sobre"]:
            base = re.sub(rf"\b{token}\b", " ", base)
        base = re.sub(r"\s+", " ", base).strip()
        return base or None

    def _extraer_ruta(self, frase):
        match = re.search(r'"([^"]+)"', frase)
        if match:
            return match.group(1)

        # Heuristica: tomar lo que sigue despues de palabras clave.
        for marcador in ["en", "archivo", "carpeta", "ruta", "de", "a"]:
            patron = rf"\b{marcador}\b\s+(.+)$"
            m = re.search(patron, frase)
            if m:
                return m.group(1).strip()
        return None

    def _extraer_dupla(self, frase):
        quoted = re.findall(r'"([^"]+)"', frase)
        if len(quoted) >= 2:
            return quoted[0], quoted[1]

        # Formato natural: de X a Y
        m = re.search(r"\bde\b\s+(.+?)\s+\ba\b\s+(.+)$", frase)
        if m:
            return m.group(1).strip(), m.group(2).strip()

        return None

    def _extraer_automatizacion(self, frase):
        for nombre in data.automations.keys():
            if nlp.normalizar(nombre) in frase:
                return nombre
        return None

    def _extraer_descarga(self, frase):
        url_match = re.search(r"https?://\S+", frase)
        if not url_match:
            return None

        url = url_match.group(0)
        destino = None

        m = re.search(r"\ba\b\s+(.+)$", frase)
        if m:
            posible = m.group(1).strip()
            if "http" not in posible:
                destino = posible

        return url, destino

    def _extraer_config_automatizacion(self, frase, accion):
        if accion == "crear_automatizacion":
            m = re.search(r"crear automatizacion\s+([^:]+):\s+(.+)$", frase, re.IGNORECASE)
            if not m:
                return None
            nombre = m.group(1).strip()
            pasos = [p.strip() for p in m.group(2).split(";") if p.strip()]
            return nombre, pasos

        if accion == "editar_automatizacion":
            m = re.search(r"editar automatizacion\s+([^:]+):\s+(.+)$", frase, re.IGNORECASE)
            if not m:
                return None
            nombre = m.group(1).strip()
            pasos = [p.strip() for p in m.group(2).split(";") if p.strip()]
            return nombre, pasos

        if accion == "configurar":
            m = re.search(r"configurar\s+(voz|idioma|microfono|velocidad|saludo|despedida|humor|nombre|mongo_uri)\s+(.+)$", frase, re.IGNORECASE)
            if not m:
                return None
            return m.group(1).strip(), m.group(2).strip()

        if accion in {"configuracion", "abrir_configuracion"}:
            return None

        return None

    def _extraer_config_comando(self, frase):
        m = re.search(r"(?:crear|editar) comando\s+([^:]+):\s+(.+)$", frase, re.IGNORECASE)
        if not m:
            return None
        trigger = m.group(1).strip()
        pasos = [p.strip() for p in m.group(2).split(";") if p.strip()]
        return trigger, pasos

    def _extraer_nombre_comando(self, frase):
        m = re.search(r"eliminar comando\s+(.+)$", frase, re.IGNORECASE)
        if m:
            return m.group(1).strip()
        return None

    def _mapear_accion(self, accion):
        mapeo = {
            "abrir": "abrir_app",
            "cerrar": "cerrar_app",
            "buscar": "buscar_google",
            "buscar_google": "buscar_google",
            "buscar_youtube": "buscar_youtube",
            "abrir_chatgpt": "abrir_chatgpt",
            "abrir_github": "abrir_github",
            "abrir_pestana": "abrir_pestana",
            "cerrar_pestana": "cerrar_pestana",
            "cambiar_pestana": "cambiar_pestana",
            "descargar_archivo": "descargar_archivo",
            "hora": "hora",
            "fecha": "fecha",
            "apagar": "apagar",
            "reiniciar": "reiniciar",
            "suspender": "suspender",
            "bloquear": "bloquear",
            "abrir_carpeta": "abrir_carpeta",
            "crear_archivo": "crear_archivo",
            "borrar_archivo": "borrar_archivo",
            "copiar_archivo": "copiar_archivo",
            "mover_archivo": "mover_archivo",
            "renombrar_archivo": "renombrar_archivo",
            "crear_carpeta": "crear_carpeta",
            "subir_volumen": "subir_volumen",
            "bajar_volumen": "bajar_volumen",
            "silenciar": "silenciar",
            "reproducir_musica": "reproducir_musica",
            "pausar": "pausar",
            "minimizar_ventana": "minimizar_ventana",
            "maximizar_ventana": "maximizar_ventana",
            "cerrar_ventana": "cerrar_ventana",
            "cambiar_ventana": "cambiar_ventana",
            "ejecutar_automatizacion": "ejecutar_automatizacion",
            "crear_automatizacion": "crear_automatizacion",
            "configurar": "configurar",
            "configuracion": "configuracion",
            "abrir_configuracion": "abrir_configuracion",
            "crear_comando": "crear_comando",
            "editar_comando": "editar_comando",
            "eliminar_comando": "eliminar_comando",
            "listar_comandos": "listar_comandos",
            "editar_automatizacion": "editar_automatizacion",
            "recomendaciones": "recomendaciones",
        }
        return mapeo.get(accion, accion)


command_manager = CommandManager()