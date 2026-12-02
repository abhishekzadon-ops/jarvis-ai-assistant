import os
import ollama
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

LOCAL_MODEL = "qwen2.5:1.5b"
CLOUD_MODEL = "openai/gpt-oss-120b"

_api_key = os.getenv("GROQ_API_KEY")
if not _api_key:
    print("  [Warning: GROQ_API_KEY not found in .env — running Offline Only]")
_groq_client = Groq(api_key=_api_key, timeout=8.0) if _api_key else None

def think(messages: list) -> tuple[str, str]:
    """Try free Cloud Brain when online; auto-fallback to Offline Ollama when offline."""
    if _groq_client:
        try:
            completion = _groq_client.chat.completions.create(
                model=CLOUD_MODEL,
                messages=messages,
                max_tokens=180,
            )
            return completion.choices[0].message.content.strip(), "Cloud (Groq 120B)"
        except Exception as e:
            print(f"  [Cloud fallback -> {e}]")

    try:
        response = ollama.chat(model=LOCAL_MODEL, messages=messages)
        return response.message.content.strip(), "Offline (Ollama 1.5B)"
    except Exception:
        return "Both cloud and offline brains are unavailable. Please start Ollama.", "Error"