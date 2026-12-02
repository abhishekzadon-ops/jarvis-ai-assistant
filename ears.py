import io
import os
import wave
import numpy as np
import sounddevice as sd
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

SAMPLE_RATE = 16000
CHANNELS = 1
CHUNK_SAMPLES = 1600     # 100 ms per chunk
SPEECH_THRESHOLD = 600   # Ignores light fan/room noise
SILENCE_CHUNKS = 6       # Stops 0.6s after you finish speaking

_api_key = os.getenv("GROQ_API_KEY")
_groq_client = Groq(api_key=_api_key, timeout=6.0) if _api_key else None
_local_model = None      # Lazy-loaded only when offline

def _record_until_silence(max_seconds: int = 8) -> np.ndarray | None:
    """Record speech and stop automatically 0.8s after you pause."""
    print("Listening... (speak now, stops automatically when you pause)")
    frames = []
    started = False
    silent_count = 0
    max_chunks = max_seconds * 10
    wait_chunks = 50  # Wait up to 5s for you to start speaking

    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=CHANNELS,
        dtype="int16",
        blocksize=CHUNK_SAMPLES,
    ) as stream:
        for i in range(max_chunks):
            chunk, _ = stream.read(CHUNK_SAMPLES)
            vol = int(np.abs(chunk).mean())

            if vol >= SPEECH_THRESHOLD:
                started = True
                silent_count = 0
                frames.append(chunk.copy())
            elif started:
                frames.append(chunk.copy())
                silent_count += 1
                if silent_count >= SILENCE_CHUNKS:
                    break
            elif i >= wait_chunks:
                break

    if not frames:
        return None
    return np.concatenate(frames, axis=0)

def _to_wav_bytes(audio_int16: np.ndarray) -> bytes:
    """Pack recorded audio into an in-memory WAV buffer (zero disk I/O)."""
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(CHANNELS)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(audio_int16.tobytes())
    return buf.getvalue()

def listen(seconds: int = 8) -> str:
    """Record smartly until silence, transcribe via Groq Turbo online or Whisper offline."""
    global _local_model
    audio = _record_until_silence(max_seconds=max(seconds, 8))
    if audio is None:
        return ""

    if _groq_client:
        try:
            wav_bytes = _to_wav_bytes(audio)
            res = _groq_client.audio.transcriptions.create(
                file=("audio.wav", wav_bytes),
                model="whisper-large-v3-turbo",
                language="en",
                prompt="Jarvis, screenshot, volume, calculator, notes, desktop, Abhishek",
                temperature=0.0,
            )
            return res.text.strip()
        except Exception as e:
            print(f"  [STT offline fallback -> {e}]")

    # Automatic offline fallback when Wi-Fi is off
    if _local_model is None:
        from faster_whisper import WhisperModel
        _local_model = WhisperModel("base", device="cpu", compute_type="int8")

    audio_float32 = audio.flatten().astype(np.float32) / 32768.0
    segments, _ = _local_model.transcribe(
        audio_float32,
        language="en",
        vad_filter=True,
        condition_on_previous_text=False,
    )
    return " ".join(s.text.strip() for s in segments).strip()

if __name__ == "__main__":
    print(f"Jarvis heard: {listen()}")