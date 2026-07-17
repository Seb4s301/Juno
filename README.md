# Juno — Asistente Virtual por Voz

Juno es un asistente virtual de código abierto controlado por voz. Escucha comandos en español, ejecuta acciones en tu PC (abrir apps, controlar volumen, buscar en internet, etc.) y responde usando inteligencia artificial local con Ollama.

## Características

- **Control por voz**: Escucha comandos mediante micrófono y responde hablando
- **IA local**: Integración con Ollama (phi3, llama3, etc.), OpenAI y Anthropic
- **Comandos de sistema**: Abrir/cerrar apps, controlar volumen, ventanas, apagar/reiniciar
- **Archivos y carpetas**: Crear, borrar, copiar, mover, renombrar archivos
- **Internet**: Buscar en Google/YouTube, abrir ChatGPT/GitHub, gestionar pestañas
- **Aprendizaje**: Detecta preferencias del usuario y genera recomendaciones
- **Comandos personalizados**: Crea macros con varios pasos
- **Automatizaciones**: Combina múltiples acciones en una sola orden
- **Memoria**: Recuerda tu nombre, ciudad e historial de conversación
- **Base de datos**: Persistencia en JSON (fallback) o MongoDB

## Requisitos

- Python 3.11+
- Windows (algunas funciones usan APIs específicas de Windows)
- Micrófono funcional

### Dependencias Python

```
SpeechRecognition>=3.10.0
PyAudio>=0.2.13
pyttsx3>=2.90
ollama>=0.1.0
pymongo>=4.6.0       # Opcional (solo si usas MongoDB)
openai>=1.0.0        # Opcional (solo si usas OpenAI)
anthropic>=0.18.0    # Opcional (solo si usas Anthropic)
```

## Instalación

```bash
# Clonar repositorio
git clone https://github.com/tu-usuario/juno.git
cd juno

# Crear entorno virtual
py -3.12 -m venv venv
.\venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt

# Configurar datos iniciales (opcional)
copy data\apps.example.json data\apps.json
copy data\settings.example.json data\settings.json
```

### Configurar Ollama (recomendado)

1. Descarga e instala [Ollama](https://ollama.com/)
2. Descarga un modelo: `ollama pull phi3`
3. Verifica que `data/settings.json` tenga el proveedor Ollama (configuración por defecto)

### Configurar micrófono

Por defecto usa el micrófono predeterminado del sistema. Si tienes varios, configura el índice en `data/settings.json`:

```json
{
    "microfono": 1
}
```

## Uso

```bash
.\venv\Scripts\python main.py
```

Juno escuchará tu voz y procesará los comandos. Para salir di "salir", "adiós" o "cerrar Juno".

### Comandos disponibles

| Categoría | Ejemplos |
|-----------|----------|
| **Aplicaciones** | "Abre Chrome", "Cierra Spotify" |
| **Búsqueda** | "Busca en Google recetas de pasta", "Busca en YouTube música relajante" |
| **Archivos** | "Crea archivo 'notas.txt'", "Copia 'a.txt' a 'b.txt'" |
| **Sistema** | "Dime la hora", "Apaga el equipo", "Sube el volumen" |
| **Ventanas** | "Minimiza ventana", "Cierra ventana", "Cambia de ventana" |
| **Internet** | "Abre ChatGPT", "Abre nueva pestaña", "Cierra pestaña" |
| **Personalización** | "Configurar idioma inglés", "Configurar velocidad 200" |
| **Comandos** | "Crear comando saludo: abre chrome;di hola" |
| **Automatizaciones** | "Crear automatizacion trabajo: abre chrome;abre word" |
| **Memoria** | "Mi nombre es Juan", "¿Cómo me llamo?" |
| **IA** | Pregúntale lo que sea, usará Ollama para responder |

### Prompts de IA

Juno incluye herramientas que la IA puede usar automáticamente:

- `[tool:obtener_hora]` — Hora actual
- `[tool:obtener_fecha]` — Fecha actual
- `[tool:obtener_espacio_disco]` — Espacio en disco
- `[tool:guardar_preferencia] {"clave": "...", "valor": "..."}` — Guardar información
- `[tool:obtener_preferencia] "clave"` — Recuperar información guardada

## Estructura del proyecto

```
juno/
├── main.py                 # Punto de entrada
├── config.py               # Configuración de rutas
├── requirements.txt        # Dependencias
├── modules/
│   ├── ai.py               # Gestor de IA (Ollama/OpenAI/Anthropic)
│   ├── brain.py            # Cerebro: lógica principal de comandos
│   ├── command_manager.py  # Intérprete de comandos (NLP + regex)
│   ├── data_manager.py     # Gestor de datos (archivos JSON)
│   ├── database.py         # Capa de persistencia (JSON/MongoDB)
│   ├── memory.py           # Memoria del usuario (preferencias, contexto)
│   ├── speech.py           # Reconocimiento de voz
│   ├── voice.py            # Síntesis de voz (pyttsx3)
│   ├── system.py           # Acciones del sistema operativo
│   ├── apps.py             # Gestión de aplicaciones
│   ├── files.py            # Operaciones con archivos
│   ├── internet.py         # Operaciones web
│   ├── learning.py         # Sistema de aprendizaje y recomendaciones
│   ├── nlp.py              # Normalización de texto
│   ├── logger.py           # Registro de eventos
│   ├── automation.py       # Automatizaciones
│   ├── configuration.py    # Configuración del asistente
│   ├── config_ui.py        # Interfaz de configuración UI
│   └── __init__.py         # Package marker
├── data/                   # Datos de configuración (apps, comandos, settings)
├── database/               # Datos de ejecución (historial, acciones)
└── logs/                   # Registros de eventos
```

## Configuración

### Archivos de configuración

| Archivo | Propósito |
|---------|-----------|
| `data/settings.json` | Configuración general: idioma, micrófono, proveedor IA |
| `data/apps.json` | Aplicaciones conocidas: rutas y sinónimos |
| `data/commands.json` | Comandos del sistema: sinónimos de acciones |
| `data/personality.json` | Personalidad del asistente: nombre, saludo, respuestas |

### Proveedores de IA

Configura el proveedor en `data/settings.json`:

```json
{
    "ai": {
        "proveedor": "ollama",
        "modelo": "phi3",
        "temperatura": 0.7,
        "max_tokens": 150,
        "habilitada": true
    }
}
```

Alternativas: `"proveedor": "openai"` (requiere `api_key`) o `"proveedor": "anthropic"`.

## Licencia

MIT
