import importlib.util
from pathlib import Path
import tools
import memory_db
import re

def _run_plugins(text: str):
    """Automatically run any .py plugin inside the plugins/ folder."""
    plugin_dir = Path("plugins")
    if not plugin_dir.exists():
        return None
    for file in plugin_dir.glob("*.py"):
        spec = importlib.util.spec_from_file_location(file.stem, file)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        if hasattr(module, "handle"):
            result = module.handle(text)
            if result is not None:
                return result
    return None

def try_fast_command(text: str):
    """Layer 1: Execute clear laptop commands in 0.0s with zero AI hallucination."""
    t = text.lower().strip()

    if "screenshot" in t or "screen shot" in t:
        return tools.take_screenshot()

    if "volume" in t or "mute" in t:
        if "up" in t or "increase" in t:
            return tools.control_volume("up")
        if "down" in t or "decrease" in t or "lower" in t:
            return tools.control_volume("down")
        if "mute" in t:
            return tools.control_volume("mute")

    if "delete" in t and "note" in t:
        return tools.delete_note_file()

    if ("read" in t or "show" in t) and "note" in t:
        return tools.read_notes()

    if "battery" in t or "cpu" in t or "ram" in t or "system status" in t:
        return tools.system_status()

    if "time" in t and ("what" in t or "current" in t or "tell" in t):
        return tools.get_time()

    if "list" in t and any(f in t for f in ("desktop", "downloads", "documents")):
        for folder in ("desktop", "downloads", "documents"):
            if folder in t:
                return tools.list_files(folder)

    if "open " in t:
        for app in tools.ALLOWED_APPS:
            if app in t:
                return tools.open_app(app)

    if t.startswith("note ") or t.startswith("save note "):
        note_body = text.split("note", 1)[1].strip()
        if note_body:
            return tools.save_note(note_body)

    if t.startswith("remember my ") and " is " in t:
        body = text[len("remember my "):].strip()
        key, value = body.split(" is ", 1)
        memory_db.save_fact(key, value)
        return f"Got it. I will remember that your {key.strip()} is {value.strip()}."

    
    if "what do you remember" in t:
        facts = memory_db.get_all_facts()
        if not facts:
            return "I don't have any saved facts about you yet."
        summary = ", ".join(f"your {k} is {v}" for k, v in facts.items())
        return f"Here is what I remember: {summary}."

    
    if re.search(r"\b(battery|cpu|ram|system status)\b", t):
        return tools.system_status()


    # Check any custom plugins in plugins/ before falling back to Layer 2 (AI Brain)
    return _run_plugins(text)