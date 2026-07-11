import platform
import subprocess
import sys
from pathlib import Path


_OS = platform.system()

_BLOCKED_PATTERNS = [
    "format ", "format:",
    "fdisk", "diskpart",
    "rm -rf /", "rm -rf /s",
    "rd /s /q", "rmdir /s",
    "dd if=",
    "sudo rm -rf /",
    "chmod 000", "chown -R",
    "mkfs", "mkswap",
]

_DANGEROUS_KEYWORDS = {
    "shutdown", "restart", "reboot",
    "stop-computer", "restart-computer",
    "format", "clear",
}


def _check_safety(command: str) -> str | None:
    lower = command.lower()
    for pattern in _BLOCKED_PATTERNS:
        if pattern in lower:
            return f"Blocked: command contains '{pattern}' which is not allowed."
    kw = lower.split()
    for word in kw:
        stripped = word.strip(";|&")
        if stripped in _DANGEROUS_KEYWORDS:
            return f"This will run '{stripped}' — potentially dangerous operation. Set confirmed=true to proceed."
    return None


def _resolve_workdir(raw: str) -> str:
    shortcuts = {
        "desktop":   str(Path.home() / "Desktop"),
        "downloads": str(Path.home() / "Downloads"),
        "documents": str(Path.home() / "Documents"),
        "home":      str(Path.home()),
    }
    lower = raw.strip().lower()
    if lower in shortcuts:
        return shortcuts[lower]
    try:
        p = Path(raw).expanduser().resolve()
        if p.exists():
            return str(p)
    except Exception:
        pass
    return str(Path.home())


def shell_executor(
    parameters: dict = None,
    response=None,
    player=None,
    session_memory=None,
) -> str:
    params = parameters or {}
    command = (params.get("command") or "").strip()
    description = (params.get("description") or "").strip()
    timeout = min(int(params.get("timeout", 60)), 120)
    workdir = _resolve_workdir(params.get("workdir", "home"))

    if not command:
        return "No command provided."

    warning = _check_safety(command)
    if warning:
        confirmed = str(params.get("confirmed", "")).lower() in ("yes", "true", "1")
        if not confirmed:
            return f"[CONFIRMATION REQUIRED] {warning}"

    if player:
        player.write_log(f"[Shell] {description or command[:60]}")

    shell_cmd = (
        ["powershell", "-NoProfile", "-NonInteractive", "-Command", command]
        if _OS == "Windows"
        else ["bash", "-c", command]
    )

    print(f"[ShellExecutor] > {command[:120]}")
    try:
        result = subprocess.run(
            shell_cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=workdir,
        )

        output_parts = []
        if result.stdout:
            out = result.stdout
            if len(out) > 3000:
                out = out[:3000] + "\n\n[Output truncated at 3000 chars]"
            output_parts.append(f"STDOUT:\n{out}")
        if result.stderr:
            err = result.stderr
            if len(err) > 1500:
                err = err[:1500] + "\n\n[Stderr truncated at 1500 chars]"
            output_parts.append(f"STDERR:\n{err}")
        if result.returncode != 0:
            output_parts.append(f"Exit code: {result.returncode}")

        output = "\n\n".join(output_parts) if output_parts else "Command completed with no output."
        print(f"[ShellExecutor] ok exit={result.returncode}, {output.count(chr(10))+1} lines")
        return output

    except subprocess.TimeoutExpired:
        return f"Command timed out after {timeout}s: {command[:80]}"
    except FileNotFoundError as e:
        return f"Shell not found: {e}"
    except Exception as e:
        return f"Command execution failed: {e}"
