import json
import re
from pathlib import Path

from config import DATA_DIR
from modules.memory import leer, guardar


class AIProvider:
    """Clase base para proveedores de IA."""

    def __init__(self, config):
        self.config = config

    def preguntar(self, mensaje, contexto=None):
        raise NotImplementedError


class OpenAIProvider(AIProvider):
    """Proveedor OpenAI (GPT)."""

    def __init__(self, config):
        super().__init__(config)
        try:
            import openai
            self.client = openai.OpenAI(api_key=config.get("api_key", ""))
        except ImportError:
            raise ImportError("Instala openai: pip install openai")

    def preguntar(self, mensaje, contexto=None):
        messages = self._construir_mensajes(mensaje, contexto)
        try:
            response = self.client.chat.completions.create(
                model=self.config.get("modelo", "gpt-3.5-turbo"),
                messages=messages,
                temperature=self.config.get("temperatura", 0.7),
                max_tokens=self.config.get("max_tokens", 150)
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error al conectar con OpenAI: {str(e)}"

    def _construir_mensajes(self, mensaje, contexto):
        messages = []
        if contexto:
            for msg in contexto:
                messages.append({"role": msg["rol"], "content": msg["contenido"]})
        messages.append({"role": "user", "content": mensaje})
        return messages


class AnthropicProvider(AIProvider):
    """Proveedor Anthropic (Claude)."""

    def __init__(self, config):
        super().__init__(config)
        try:
            import anthropic
            self.client = anthropic.Anthropic(api_key=config.get("api_key", ""))
        except ImportError:
            raise ImportError("Instala anthropic: pip install anthropic")

    def preguntar(self, mensaje, contexto=None):
        try:
            response = self.client.messages.create(
                model=self.config.get("modelo", "claude-3-sonnet-20240229"),
                max_tokens=self.config.get("max_tokens", 150),
                messages=[{"role": "user", "content": mensaje}]
            )
            return response.content[0].text
        except Exception as e:
            return f"Error al conectar con Anthropic: {str(e)}"


class OllamaProvider(AIProvider):
    """Proveedor Ollama (local)."""

    def __init__(self, config):
        super().__init__(config)
        try:
            import ollama
            self.client = ollama
        except ImportError:
            raise ImportError("Instala ollama: pip install ollama")

    def preguntar(self, mensaje, contexto=None):
        try:
            response = self.client.chat(
                model=self.config.get("modelo", "llama2"),
                messages=[{"role": "user", "content": mensaje}]
            )
            return response["message"]["content"]
        except Exception as e:
            return f"Error al conectar con Ollama: {str(e)}"


class Tools:
    """Herramientas disponibles para la IA."""
    
    def __init__(self):
        self.herramientas = {
            "obtener_hora": self._obtener_hora,
            "obtener_fecha": self._obtener_fecha,
            "obtener_espacio_disco": self._obtener_espacio_disco,
            "guardar_preferencia": self._guardar_preferencia,
            "obtener_preferencia": self._obtener_preferencia,
        }
    
    def ejecutar(self, herramienta, parametros=None):
        if herramienta in self.herramientas:
            try:
                if parametros:
                    return self.herramientas[herramienta](parametros)
                return self.herramientas[herramienta]()
            except Exception as e:
                return f"Error al ejecutar {herramienta}: {str(e)}"
        return f"Herramienta no disponible: {herramienta}"
    
    def _obtener_hora(self):
        from datetime import datetime
        return datetime.now().strftime("%H:%M")

    def _obtener_fecha(self):
        from datetime import datetime
        return datetime.now().strftime("%d/%m/%Y")
    
    def _obtener_espacio_disco(self):
        import shutil
        total, used, free = shutil.disk_usage("/")
        return f"Espacio total: {total // (1024**3)}GB, Usado: {used // (1024**3)}GB, Libre: {free // (1024**3)}GB"
    
    def _guardar_preferencia(self, parametros):
        if isinstance(parametros, dict) and "clave" in parametros and "valor" in parametros:
            guardar(parametros["clave"], parametros["valor"])
            return f"Guardado: {parametros['clave']} = {parametros['valor']}"
        return "Parámetros inválidos para guardar_preferencia"
    
    def _obtener_preferencia(self, parametros):
        if isinstance(parametros, str):
            valor = leer(parametros)
            if valor:
                return f"{parametros}: {valor}"
            return f"No tengo guardado {parametros}"
        return "Parámetros inválidos para obtener_preferencia"


class AIManager:
    """Gestor principal de IA para Juno."""

    PROVEEDORES = {
        "openai": OpenAIProvider,
        "anthropic": AnthropicProvider,
        "ollama": OllamaProvider
    }

    def __init__(self):
        self.config = self._cargar_config()
        self.proveedor = self._inicializar_proveedor()
        self.historial = []
        self.contexto_conversacional = []
        self.temas_conversacion = []
        self.ultimo_tema = ""
        self.tools = Tools()

    def _cargar_config(self):
        config_path = DATA_DIR / "settings.json"
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                settings = json.load(f)
            return settings.get("ai", {})
        except Exception:
            return {}

    def _inicializar_proveedor(self):
        proveedor_nombre = self.config.get("proveedor", "openai")
        proveedor_clase = self.PROVEEDORES.get(proveedor_nombre)
        if not proveedor_clase:
            print(f"Advertencia: Proveedor no soportado: {proveedor_nombre}. Usando modo fallback.")
            return None
        try:
            return proveedor_clase(self.config)
        except ImportError:
            print(f"Advertencia: No se pudo instalar {proveedor_nombre}. Usando modo fallback.")
            return None

    def preguntar(self, mensaje):
        if not self.config.get("habilitada", True):
            return None

        if not self.proveedor:
            return "No hay proveedor de IA configurado. Por favor configura un proveedor en settings.json"

        contexto = self._obtener_contexto()
        respuesta = self.proveedor.preguntar(mensaje, contexto)
        
        if self._detectar_herramienta(respuesta):
            respuesta = self._procesar_herramienta(respuesta)
        
        self._guardar_en_historial(mensaje, respuesta)
        self._actualizar_tema(mensaje, respuesta)
        return respuesta

    def _detectar_herramienta(self, respuesta):
        return bool(re.search(r'\[tool:(\w+)\]', respuesta))

    def _procesar_herramienta(self, respuesta):
        match = re.search(r'\[tool:(\w+)\]\s*(\{.*?\}|".*?")?', respuesta)
        if not match:
            return respuesta

        nombre = match.group(1)
        params_str = match.group(2)
        parametros = None
        if params_str:
            try:
                parametros = json.loads(params_str)
            except json.JSONDecodeError:
                parametros = params_str.strip('"')

        resultado = self.tools.ejecutar(nombre, parametros)
        if resultado:
            return str(resultado)
        return respuesta

    def responder(self, mensaje):
        return self.preguntar(mensaje)

    def crear_contexto(self, informacion):
        self.contexto_conversacional.append(informacion)
        if len(self.contexto_conversacional) > 10:
            self.contexto_conversacional.pop(0)

    def _obtener_contexto(self):
        contexto_sistema = {
            "rol": "system",
            "contenido": (
                "Eres Juno, un asistente virtual amable y servicial. Respondes en español de forma concisa. "
                "Si el usuario hace referencia a algo mencionado antes en la conversación, recuerda el contexto.\n\n"
                "Cuando necesites ejecutar una acción, responde ÚNICAMENTE con el formato:\n"
                "[tool:nombre_de_la_herramienta]\n\n"
                "Herramientas disponibles:\n"
                "- [tool:obtener_hora] - Obtiene la hora actual\n"
                "- [tool:obtener_fecha] - Obtiene la fecha actual\n"
                "- [tool:obtener_espacio_disco] - Muestra el espacio en disco\n"
                '- [tool:guardar_preferencia] {"clave": "...", "valor": "..."} - Guarda una preferencia del usuario\n'
                '- [tool:obtener_preferencia] "clave" - Obtiene una preferencia guardada\n'
            )
        }
        mensajes = [contexto_sistema]
        
        memoria_info = self._obtener_memoria()
        if memoria_info:
            mensaje_memoria = {
                "rol": "system",
                "contenido": f"Información del usuario: {memoria_info}"
            }
            mensajes.append(mensaje_memoria)
        
        if self.ultimo_tema:
            mensaje_tema = {
                "rol": "system",
                "contenido": f"Último tema de conversación: {self.ultimo_tema}"
            }
            mensajes.append(mensaje_tema)
        
        for msg in self.historial[-5:]:
            mensajes.append(msg)
        return mensajes

    def _obtener_memoria(self):
        try:
            nombre = leer("nombre")
            ciudad = leer("ciudad")
            partes = []
            if nombre:
                partes.append(f"Nombre: {nombre}")
            if ciudad:
                partes.append(f"Ciudad: {ciudad}")

            from modules.learning import analizar_habitos, analizar_preferencias
            habitos = analizar_habitos()
            if habitos:
                partes.append(habitos)
            preferencias = analizar_preferencias()
            if preferencias:
                prefs = "; ".join([f"{p['accion']} ({p['veces']} veces)" for p in preferencias])
                partes.append(f"Preferencias detectadas: {prefs}")

            return ", ".join(partes) if partes else None
        except Exception:
            return None

    def _guardar_en_historial(self, pregunta, respuesta):
        self.historial.append({"rol": "user", "contenido": pregunta})
        self.historial.append({"rol": "assistant", "contenido": respuesta})
        if len(self.historial) > 20:
            self.historial = self.historial[-20:]

    def _actualizar_tema(self, pregunta, respuesta):
        pregunta_lower = pregunta.lower()
        temas_comunes = ["python", "java", "javascript", "programación", "tecnología", 
                        "inteligencia artificial", "ciencia", "historia", "música", "películas"]
        
        for tema in temas_comunes:
            if tema in pregunta_lower:
                self.ultimo_tema = tema
                if tema not in self.temas_conversacion:
                    self.temas_conversacion.append(tema)
                break

    def es_comando(self, texto):
        comandos_keywords = [
            "abre", "abrir", "cierra", "cerrar", "busca", "buscar",
            "hora", "fecha", "apaga", "apagar", "reinicia", "reiniciar",
            "bloquea", "bloquear", "crea", "crear", "borra", "borrar",
            "copia", "copiar", "mueve", "mover", "renombrar", "configura"
        ]
        texto_lower = texto.lower()
        return any(keyword in texto_lower for keyword in comandos_keywords)


ai_manager = AIManager()