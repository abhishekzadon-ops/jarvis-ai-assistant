# Jarvis v1.2 — Zero-Cost Offline & Online Personal AI Assistant

A modular, local-first voice and automation assistant for Windows 11 and mobile, built in Python for $0 on an 8 GB RAM CPU-only laptop (AMD Ryzen 5 7520U).

## Key Features
- **Hands-Free Wake Word (`wake.py`):** Always-listening local `"Hey Jarvis"` detection via [openWakeWord](https://github.com/dscripka/openWakeWord) (ONNX).
- **Hybrid Smart Ears (`ears.py`):** Auto-stop silence detection with [Groq `whisper-large-v3-turbo`](https://console.groq.com/docs/model/whisper-large-v3-turbo) online and automatic offline fallback to [faster-whisper](https://github.com/SYSTRAN/faster-whisper).
- **Hybrid Brain (`brain.py`):** Routes reasoning to Groq `openai/gpt-oss-120b` online and falls back seamlessly to local [Ollama](https://ollama.com/) (`qwen2.5:1.5b`) when offline.
- **2-Layer OS Control & Safety Gate (`router.py`, `tools.py`):** 0.1s deterministic Windows commands (apps, screenshots, volume, CPU/RAM/battery, files) protected by a hard-coded Tier-3 `YES` confirmation prompt and `audit.log`.
- **Offline Neural Voice (`voice.py`):** Local speech synthesis via [Piper TTS](https://pypi.org/project/piper-tts/).
- **Permanent Memory (`memory_db.py`):** Parameterized SQLite database persisting user facts and conversation logs across restarts.
- **Remote Mobile Hub (`server.py`):** PIN-protected [FastAPI](https://fastapi.tiangolo.com/) mobile web UI accessible over LAN Wi-Fi and globally via [Tailscale](https://tailscale.com/).
- **Extensible Plugin System (`plugins/`):** Drop-in `.py` plugins auto-loaded at runtime—including live webpage summarization ([Crawl4AI](https://docs.crawl4ai.com/)) and local autonomous browser control ([Browser Use](https://docs.browser-use.com/open-source/browsers)).

## Quick Start (Windows 11)
1. Install Python 3.11+ and [Ollama](https://ollama.com/), then pull the offline model:
   ```bash
   ollama pull qwen2.5:1.5b