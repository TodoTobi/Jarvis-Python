# AGENTS.md

## Project
**MARK XLVII (Jarvis-Python)** — Asistente de IA de voz en tiempo real multiplataforma. Usa la Gemini 2.5 Flash Live API (WebSocket) para audio bidireccional, 20 módulos de acción para control del sistema, y una interfaz PyQt6 con HUD animado.

Basado en el proyecto Mark-XLVII de FatihMakes. El código fuente vive en `Mark-XLVII-main/`.

## Commands
- `python setup.py` — instalar dependencias + Playwright browsers (ejecutar una sola vez)
- `python main.py` — iniciar el asistente (modo ventana completa con HUD)
- `python main.py --mini` — iniciar en modo overlay flotante (sin ventana principal)
- `python main.py --install-autostart` — agregar al inicio del sistema
- `python main.py --remove-autostart` — quitar del inicio del sistema

Dependencias: Python 3.11+, `requirements.txt` con 27 paquetes (sounddevice, google-genai, playwright, pyautogui, opencv-python, fastapi, etc.).

**Requisito:** API key de Gemini configurada en `config/api_keys.json` (campo `gemini_api_key`).

## Code style
- **Archivos:** snake_case (`file_processor.py`, `memory_manager.py`). Acciones en `actions/`, config en `config/`, core en `core/`, memoria en `memory/`, dashboard en `dashboard/`.
- **Clases:** PascalCase (`JarvisLive`, `HudCanvas`, `WhisperSTT`, `KokoroTTSEngine`).
- **Funciones/variables:** snake_case (`_execute_tool`, `load_memory`, `get_base_dir`).
- **Métodos privados:** prefijo `_` (`_build_config`, `_receive_audio`).
- **Constantes:** UPPER_SNAKE_CASE (`LIVE_MODEL`, `CHANNELS`, `TOOL_DECLARATIONS`).
- **Type hints:** usar en todas las funciones nuevas (el código existente los usa extensivamente).
- **Docstrings:** estilo Google para módulos nuevos. Acciones existentes pueden no tenerlos.
- **Módulos de acción:** cada uno exporta una función principal con firma `fn(parameters: dict, player: object, **kwargs) -> str`.
- **Errores:** envolver operaciones en try/except; el dispatch en `_execute_tool()` captura excepciones y llama a `speak_error()`.
- **Imports condicionales:** `try: import x; except ImportError: _X_AVAILABLE = False` para dependencias opcionales.
- **Sin linter/configuración de formateo** — mantener estilo consistente manualmente (4 espacios, PEP 8).

## What the agent CAN do
- Agregar nuevos módulos de acción en `actions/` (crear `actions/nueva_funcion.py` con la firma estándar y registrar en `TOOL_DECLARATIONS` en `main.py`)
- Modificar `main.py` (tool dispatch en `_execute_tool()`, tool declarations, config de audio)
- Modificar `core/prompt.txt` (system prompt de JARVIS)
- Modificar `core/llm_client.py`, `core/tts.py`, `core/stt.py`
- Modificar `ui.py` (interfaz PyQt6, HUD, colores, widgets)
- Modificar `memory/memory_manager.py` o `memory/config_manager.py`
- Modificar `dashboard/server.py` o el frontend del dashboard (`dashboard/static/`)
- Mejorar acciones existentes en `actions/`
- Agregar documentación en comentarios/docstrings
- Configurar API keys en `config/api_keys.json`

## What the agent must NOT do without permission
- Hacer push a `main` — crear rama y PR primero
- Modificar `config/api_keys.json` si contiene claves reales activas
- Modificar `config/certs/` (certificados SSL del dashboard)
- Borrar archivos de acciones existentes sin justificación
- Cambiar el modelo de Gemini Live (`LIVE_MODEL` en `main.py:51`) sin avisar
- Agregar dependencias nuevas a `requirements.txt`
- Modificar la arquitectura de concurrencia (asyncio TaskGroup, threading model) sin aprobación
- Cambiar `send2trash` a borrado permanente en `file_controller.py`
- Deshabilitar los controles de seguridad en `shell_executor.py` (bloqueo de comandos peligrosos)
- Eliminar el system prompt de `core/prompt.txt`
- Refactorizar el dispatch de herramientas (el `if/elif` en `_execute_tool()`) sin plan previo
- Modificar `readme.md` (es el README original del proyecto upstream)

## Testing instructions
El proyecto **no tiene tests actualmente**. Cualquier cambio debe verificarse manualmente:

1. `python main.py` — arranca el asistente, probar que la conexión con Gemini se establece
2. Verificar que el tool dispatch funciona: dar un comando de voz/texto que active la acción modificada
3. Revisar logs en la terminal — el asistente imprime `[JARVIS] Tool: nombre {args}` y `[JARVIS] Result: nombre → ...`
4. Si se modifica la UI (PyQt6), verificar que la ventana se renderiza sin errores y que los estados (LISTENING, THINKING, SPEAKING, MUTED) funcionan correctamente
5. Si se modifica el dashboard, ejecutar el servidor y probar el login + WebSocket

No hay suite de tests automatizados. Se recomienda agregar tests al agregar funcionalidad crítica.

## PR / commit instructions
Usar commits descriptivos en español o inglés, con prefijo de contexto:
- `feat:` — nueva acción o funcionalidad
- `fix:` — corrección de bug
- `refactor:` — cambio de estructura sin cambiar comportamiento
- `docs:` — documentación
- `chore:` — configuración, dependencias

Ejemplos: `feat: agregar acción para controlar Spotify`, `fix: error en web_search con queries vacías`.

## Security considerations
- **API key de Gemini** almacenada en texto plano en `config/api_keys.json` — no commitear si tiene valor real.
- **Dashboard** usa AES-256-CBC para comunicación con dispositivos remotos — no debilitar el cifrado.
- **`shell_executor.py`** tiene lista negra de comandos peligrosos (shutdown, restart, format) que requieren confirmación explícita — mantener esa protección.
- **Config de LLM local** en `config/api_keys.json` puede contener URLs de servidores internos — no exponer.
- El dashboard soporta HTTPS con certificados autofirmados en `config/certs/` — no commiter los reales.
- La memoria persistente en `memory/long_term.json` puede contener información personal del usuario.
