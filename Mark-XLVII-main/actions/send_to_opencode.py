import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from actions.computer_control import computer_control
from actions.open_app import open_app


def send_to_opencode(parameters: dict = None, response=None, player=None, **kwargs) -> str:
    """
    Composite action: sends a message to opencode by focusing/opening
    the app, typing the message, and pressing enter.
    ONE call does the entire workflow.
    """
    params = parameters or {}
    message = (params.get("message") or "").strip()
    if not message:
        return "No message provided."

    if player:
        player.write_log(f"[OpenCode] Enviando mensaje...")

    # 1. Try to focus existing opencode window
    focus = computer_control(
        {"action": "focus_window", "title": "opencode"},
        player=player,
    )
    time.sleep(1.5)

    # 2. If focus failed, open opencode
    if "Could not find" in focus or "not found" in focus.lower() or "no window" in focus.lower():
        open_app({"app_name": "opencode"}, player=player)
        time.sleep(3)

    # 3. Type the message
    computer_control(
        {"action": "smart_type", "text": message, "clear_first": True},
        player=player,
    )
    time.sleep(0.5)

    # 4. Press enter to send
    computer_control(
        {"action": "press", "key": "enter"},
        player=player,
    )

    return f"Mensaje enviado a opencode: {message[:100]}"
