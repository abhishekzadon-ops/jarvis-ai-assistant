import datetime
import os
import subprocess
from pathlib import Path
import psutil
import pyautogui

ALLOWED_APPS = {
    "notepad": "notepad.exe",
    "calculator": "calc.exe",
    "explorer": "explorer.exe",
    "paint": "mspaint.exe",
}

def _log_action(tier: str, action: str, detail: str):
    """Write every tool action to a local audit log."""
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open("audit.log", "a", encoding="utf-8") as log:
        log.write(f"[{ts}] [{tier}] {action}: {detail}\n")

def _confirm_tier3(description: str) -> bool:
    """Hard-coded Tier 3 Safety Gate outside the AI's control."""
    print(f"\n  [SAFETY GATE - TIER 3] About to: {description}")
    answer = input("  Type YES to confirm (anything else cancels): ").strip()
    return answer == "YES"

def get_time() -> str:
    """Get the current local time and date on the user's laptop."""
    now = datetime.datetime.now()
    return now.strftime("It is %I:%M %p on %A, %B %d, %Y.")

def system_status() -> str:
    """Check laptop CPU usage, RAM usage, and battery percentage."""
    cpu = psutil.cpu_percent(interval=0.5)
    ram = psutil.virtual_memory().percent
    battery = psutil.sensors_battery()
    batt_text = f"{battery.percent}% battery" if battery else "plugged in"
    return f"CPU is at {cpu}%, RAM is at {ram}%, and you have {batt_text}."

def open_app(app_name: str) -> str:
    """Open an allowed Windows app: notepad, calculator, explorer, or paint."""
    key = app_name.strip().lower()
    if key not in ALLOWED_APPS:
        return f"Safety block: '{app_name}' is not in my allowed apps list."
    subprocess.Popen(ALLOWED_APPS[key])
    _log_action("TIER-1", "open_app", key)
    return f"Opened {key}."

def save_note(text: str) -> str:
    """Save a short note or reminder into notes.txt."""
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    with open("notes.txt", "a", encoding="utf-8") as file:
        file.write(f"[{ts}] {text}\n")
    _log_action("TIER-2", "save_note", text)
    return f"Saved note: {text}"

def read_notes() -> str:
    """Read all saved notes from notes.txt."""
    path = Path("notes.txt")
    if not path.exists():
        return "You have no saved notes yet."
    content = path.read_text(encoding="utf-8").strip()
    return content if content else "Your notes file is empty."

def list_files(folder_name: str = "Desktop") -> str:
    """List up to 10 files inside Desktop, Documents, or Downloads."""
    allowed = {"desktop": "Desktop", "documents": "Documents", "downloads": "Downloads"}
    key = folder_name.strip().lower()
    if key not in allowed:
        return "Safety block: I can only list Desktop, Documents, or Downloads."
    target = Path.home() / allowed[key]
    items = [p.name for p in target.iterdir()][:10]
    return f"Top files in {allowed[key]}: {', '.join(items) if items else 'empty'}."

def delete_note_file() -> str:
    """Delete notes.txt. Always call this when asked to delete notes; the app will ask the user to confirm."""
    path = Path("notes.txt")
    if not path.exists():
        return "notes.txt does not exist."
    if not _confirm_tier3(f"permanently delete {path.resolve()}"):
        _log_action("TIER-3-CANCELLED", "delete_note_file", str(path))
        return "Action cancelled by safety gate."
    path.unlink()
    _log_action("TIER-3-CONFIRMED", "delete_note_file", str(path))
    return "Deleted notes.txt."
def take_screenshot() -> str:
    """Take a screenshot of the laptop screen and save it to the Desktop."""
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filepath = Path.home() / "Desktop" / f"jarvis_shot_{ts}.png"
    pyautogui.screenshot(str(filepath))
    _log_action("TIER-2", "take_screenshot", str(filepath))
    return f"Saved screenshot to Desktop as {filepath.name}."

def control_volume(action: str) -> str:
    """Change laptop volume. Supported action values: up, down, mute."""
    key_map = {"up": "volumeup", "down": "volumedown", "mute": "volumemute"}
    key = key_map.get(action.strip().lower())
    if not key:
        return "Supported volume actions are up, down, or mute."
    presses = 5 if action.strip().lower() in ("up", "down") else 1
    pyautogui.press(key, presses=presses)
    _log_action("TIER-1", "control_volume", action)
    return f"Volume {action} done."

def type_text(text: str) -> str:
    """Type short text using the keyboard into the currently active window."""
    if not _confirm_tier3(f"type '{text}' into the active window"):
        return "Typing cancelled by safety gate."
    pyautogui.write(text, interval=0.03)
    _log_action("TIER-3-CONFIRMED", "type_text", text)
    return "Finished typing."