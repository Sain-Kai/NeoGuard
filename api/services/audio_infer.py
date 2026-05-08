from __future__ import annotations

import os
import tempfile
from dataclasses import dataclass

import librosa
import numpy as np

CRY_LABELS = [
    "normal",
    "hunger",
    "pain",
    "discomfort",
    "sleepy",
    "tired",
    "burping",
    "diaper_need",
    "distress",
]

@dataclass
class AudioPrediction:
    label: str
    confidence: float
    probabilities: dict
    backend: str = "heuristic_rules"

class LogicCryClassifier:
    """
    Pure rule-based fallback cry classifier.
    Designed so the demo works without any trained checkpoint.
    """
    def predict(self, audio_path: str) -> AudioPrediction:
        try:
            y, sr = librosa.load(audio_path, sr=16000, mono=True)
        except Exception:
            return AudioPrediction("normal", 0.0, {"normal": 1.0})

        if y.size == 0:
            return AudioPrediction("normal", 0.0, {"normal": 1.0})

        y = librosa.util.normalize(y)
        duration = len(y) / sr

        rms = float(np.mean(librosa.feature.rms(y=y)))
        zcr = float(np.mean(librosa.feature.zero_crossing_rate(y)))
        centroid = float(np.mean(librosa.feature.spectral_centroid(y=y, sr=sr)))
        rolloff = float(np.mean(librosa.feature.spectral_rolloff(y=y, sr=sr)))
        bandwidth = float(np.std(y))
        onset = float(librosa.onset.onset_strength(y=y, sr=sr).mean()) if duration > 0 else 0.0
        flatness = float(np.mean(librosa.feature.spectral_flatness(y=y)))

        # Heuristic scoring tuned for a classroom/demo setting.
        scores = {
            "normal": max(0.05, 1.10 - (rms * 7.0 + onset * 0.03 + zcr * 2.0)),
            "hunger": max(0.05, 0.35 + rms * 3.2 + onset * 0.018 - flatness * 0.2),
            "pain": max(0.05, 0.30 + rms * 4.5 + centroid / 9000.0 + rolloff / 18000.0),
            "discomfort": max(0.05, 0.28 + zcr * 3.8 + flatness * 1.5),
            "sleepy": max(0.05, 0.80 - onset * 0.05 - rms * 2.0 - zcr * 0.6),
            "tired": max(0.05, 0.70 - onset * 0.03 + rms * 1.2 + duration * 0.02),
            "burping": max(0.05, 0.25 + zcr * 2.5 + (1.0 if duration < 2.2 else 0.25)),
            "diaper_need": max(0.05, 0.24 + centroid / 7000.0 + rms * 1.8),
            "distress": max(0.05, 0.20 + rms * 6.0 + centroid / 6000.0 + zcr * 2.5),
        }

        labels = list(scores.keys())
        vals = np.array([scores[k] for k in labels], dtype=np.float32)
        vals = vals / vals.sum()
        idx = int(np.argmax(vals))

        return AudioPrediction(
            label=labels[idx],
            confidence=float(vals[idx]),
            probabilities={labels[i]: float(vals[i]) for i in range(len(labels))},
        )

_audio_service = None

def get_audio_service():
    global _audio_service
    if _audio_service is None:
        _audio_service = LogicCryClassifier()
    return _audio_service

def classify_uploaded_audio(uploaded_file):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
        for chunk in uploaded_file.chunks():
            tmp.write(chunk)
        temp_path = tmp.name

    try:
        service = get_audio_service()
        pred = service.predict(temp_path)
        return {
            "label": pred.label,
            "confidence": pred.confidence,
            "probabilities": pred.probabilities,
            "backend": pred.backend,
        }
    finally:
        try:
            os.remove(temp_path)
        except Exception:
            pass
