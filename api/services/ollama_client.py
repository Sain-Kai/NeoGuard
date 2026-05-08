import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "qwen2.5:3b"

def generate_explanation(payload: dict) -> str:
    prompt = f"""
You are a neonatal incubator safety assistant.

Return a concise response with:
- risk summary
- likely cause
- immediate action
- one-line doctor-friendly explanation

Data:
{payload}
"""
    r = requests.post(
        OLLAMA_URL,
        json={
            "model": OLLAMA_MODEL,
            "prompt": prompt,
            "stream": False,
            "keep_alive": "10m",
        },
        timeout=60,
    )
    r.raise_for_status()
    return r.json().get("response", "").strip()
