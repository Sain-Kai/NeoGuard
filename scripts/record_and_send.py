from __future__ import annotations

import argparse
import requests
import sounddevice as sd
import soundfile as sf

def record_audio(output_path: str, duration: int = 3, sample_rate: int = 16000):
    print(f"Recording {duration} seconds...")
    audio = sd.rec(int(duration * sample_rate), samplerate=sample_rate, channels=1, dtype="float32")
    sd.wait()
    sf.write(output_path, audio, sample_rate)
    print("Saved:", output_path)

def send_file(api_url: str, audio_path: str):
    with open(audio_path, "rb") as f:
        r = requests.post(api_url, files={"audio": f}, timeout=120)
    print("Status:", r.status_code)
    print(r.text)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="mic_cry.wav")
    parser.add_argument("--duration", type=int, default=3)
    parser.add_argument("--api", default="http://127.0.0.1:8000/api/audio/classify/")
    args = parser.parse_args()

    record_audio(args.out, args.duration)
    send_file(args.api, args.out)
