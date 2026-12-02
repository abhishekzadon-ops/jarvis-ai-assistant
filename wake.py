import winsound
import numpy as np
import sounddevice as sd
from openwakeword.model import Model

SAMPLE_RATE = 16000
CHUNK_SIZE = 1280
THRESHOLD = 0.25  # Lowered from 0.50 for easier detection

oww_model = Model(
    wakeword_models=["hey_jarvis"],
    inference_framework="onnx",
)

def wait_for_wake_word(debug: bool = False):
    """Block until 'Hey Jarvis' is heard, then beep and return."""
    oww_model.reset()
    print("\n[Listening quietly for 'Hey Jarvis'...]")

    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="int16",
        blocksize=CHUNK_SIZE,
    ) as stream:
        while True:
            audio_chunk, _ = stream.read(CHUNK_SIZE)
            samples = audio_chunk.flatten()
            prediction = oww_model.predict(samples)
            score = max(prediction.values())

            if debug:
                vol = int(np.abs(samples).mean())
                if vol > 50 or score > 0.05:
                    print(f"  vol={vol:4d} | score={score:.2f}")

            if score >= THRESHOLD:
                print(f"  [Wake word detected! confidence={score:.2f}]")
                winsound.Beep(880, 150)
                oww_model.reset()
                return

if __name__ == "__main__":
    wait_for_wake_word(debug=True)
    print("Woke up successfully!")