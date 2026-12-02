import wave
import winsound
from piper import PiperVoice

VOICE_FILE = "en_US-lessac-medium.onnx"
voice = PiperVoice.load(VOICE_FILE)

def speak(text: str):
    """Convert text to an offline WAV file and play it on Windows speakers."""
    with wave.open("reply.wav", "wb") as wav_file:
        voice.synthesize_wav(text, wav_file)
    winsound.PlaySound("reply.wav", winsound.SND_FILENAME)

if __name__ == "__main__":
    speak("Hello Abhishek. Jarvis offline voice system is now operational.")