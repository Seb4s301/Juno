import json
from config import DATA_DIR


class DataManager:

    def __init__(self):
        self.apps = self.cargar_opcional("apps.json", {})
        self.commands = self.cargar_opcional("commands.json", {})
        self.settings = self.cargar_opcional("settings.json", {})
        self.personality = self.cargar_opcional("personality.json", {
            "nombre": "Juno",
            "saludo": "Hola, ¿en qué te ayudo?",
            "despedida": "Hasta luego.",
            "respuestas": {
                "no_entendi": "No entendí.",
                "comando_desconocido": "Comando desconocido."
            }
        })
        self.automations = self.cargar_opcional("automations.json", {})
        self.custom_commands = self.cargar_opcional("custom_commands.json", {})

    def recargar(self):
        self.apps = self.cargar_opcional("apps.json", self.apps)
        self.commands = self.cargar_opcional("commands.json", self.commands)
        self.settings = self.cargar_opcional("settings.json", self.settings)
        self.personality = self.cargar_opcional("personality.json", self.personality)
        self.automations = self.cargar_opcional("automations.json", self.automations)
        self.custom_commands = self.cargar_opcional("custom_commands.json", self.custom_commands)

    def cargar_opcional(self, archivo, valor_defecto):
        ruta = DATA_DIR / archivo
        if not ruta.exists():
            return valor_defecto

        try:
            with open(ruta, encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return valor_defecto

    def guardar_opcional(self, archivo, contenido):
        ruta = DATA_DIR / archivo
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump(contenido, f, ensure_ascii=False, indent=2)

    def guardar_settings(self, settings):
        self.settings = settings
        self.guardar_opcional("settings.json", settings)

    def guardar_personality(self, personality):
        self.personality = personality
        self.guardar_opcional("personality.json", personality)

    def guardar_automations(self, automations):
        self.automations = automations
        self.guardar_opcional("automations.json", automations)

    def guardar_custom_commands(self, custom_commands):
        self.custom_commands = custom_commands
        self.guardar_opcional("custom_commands.json", custom_commands)


data = DataManager()