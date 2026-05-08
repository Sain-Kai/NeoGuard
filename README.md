# Fog-Based Neonatal Incubator AI Backend

A Django REST backend for a fog-enabled neonatal incubator monitoring system. The project combines sensor-rule evaluation, audio-based cry classification, and Ollama-powered explanations to demonstrate a complete edge-to-cloud healthcare workflow.

## Highlights

- Real-time incubator health assessment using temperature, humidity, gas, skin temperature, and distress input
- Logic-based baby cry classification from uploaded audio
- Combined full assessment API for sensor + audio analysis
- Ollama integration for readable AI explanations
- Postman collection for API testing
- Wokwi ESP32 simulation for fog-node behavior
- Laptop microphone capture script for quick audio testing

## Tech Stack

- **Backend:** Django 5, Django REST Framework
- **AI / Audio:** librosa, numpy, scipy
- **Client / Testing:** requests, Postman
- **Hardware Simulation:** ESP32, DHT22, DS18B20, gas sensor, buzzer, servo, LED
- **Local LLM:** Ollama

## Project Structure

```bash
.
├── api/
│   ├── views.py
│   ├── urls.py
│   ├── serializers.py
│   └── services/
├── incubator_ai/
├── scripts/
│   └── record_and_send.py
├── postman/
├── wokwi/
├── manage.py
└── requirements.txt
```

## Core Features

### 1) Incubator Rule Assessment
Evaluates sensor values and classifies the system state as:
- `SAFE`
- `HIGH`
- `CRITICAL`

### 2) Cry Audio Classification
Analyzes uploaded WAV audio and assigns one of these labels:
- `normal`
- `hunger`
- `pain`
- `discomfort`
- `sleepy`
- `tired`
- `burping`
- `diaper_need`
- `distress`

### 3) Combined Assessment
Merges sensor data and audio results into a single response for a more complete incubator decision layer.

## API Endpoints

Base path: `/api/`

### `GET /api/health/`
Checks whether the backend is running.

### `POST /api/incubator/analyze/`
Evaluates incubator readings and returns a rule-based risk decision plus an optional Ollama explanation.

**Example JSON body:**
```json
{
  "temperature": 37.2,
  "humidity": 45,
  "gas": 900,
  "skin_temp": 36.8,
  "distress": false,
  "cry_type": "normal"
}
```

### `POST /api/audio/classify/`
Classifies a baby-cry audio sample.

**Form-data:**
- `audio`: WAV file

### `POST /api/full/assess/`
Runs sensor analysis and audio classification together.

**Form-data:**
- sensor values as text fields
- optional `audio` file

## Example Responses

### Incubator Assessment
```json
{
  "success": true,
  "mode": "incubator_analysis",
  "rule_result": {
    "risk": "SAFE",
    "reasons": ["All parameters normal"],
    "thresholds": {
      "temp_high_c": 38.0,
      "humidity_high_pct": 70.0,
      "gas_high_raw": 2500,
      "skin_high_c": 37.5
    }
  },
  "ai_explanation": "..."
}
```

### Audio Classification
```json
{
  "success": true,
  "mode": "audio_classification",
  "audio_result": {
    "label": "hunger",
    "confidence": 0.82,
    "probabilities": {
      "hunger": 0.82
    },
    "backend": "heuristic_rules"
  },
  "ai_explanation": "..."
}
```

## Setup

### 1. Create and activate a virtual environment
```bash
python -m venv venv
# Windows
venv\\Scripts\\activate
# Linux/macOS
source venv/bin/activate
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run database migrations
```bash
python manage.py migrate
```

### 4. Start the Django server
```bash
python manage.py runserver
```

## Ollama Setup

The backend can generate readable explanations using a local Ollama server.

```bash
ollama serve
ollama pull qwen2.5:3b
```

Default endpoint used by the app:

```bash
http://localhost:11434/api/generate
```

## Audio Test Script

Use the microphone helper script to record a short sample and send it to the API.

```bash
python scripts/record_and_send.py --duration 3 --api http://127.0.0.1:8000/api/audio/classify/
```

## Wokwi Simulation

The `wokwi/` folder contains an ESP32-based fog node simulation with:
- DHT22 temperature and humidity sensor
- DS18B20 skin temperature sensor
- Gas sensor
- Distress button
- Buzzer
- Alarm LED
- Fan LED
- Servo actuator

Open the Wokwi files to simulate sensor behavior and actuator responses.

## Sample Test Cases

### Safe case
```json
{
  "temperature": 36.8,
  "humidity": 48,
  "gas": 900,
  "skin_temp": 36.9,
  "distress": false
}
```

### Distress case
```json
{
  "temperature": 36.0,
  "humidity": 45,
  "gas": 800,
  "skin_temp": 36.5,
  "distress": true
}
```

## Notes

- Audio classification in this version is heuristic-based and designed for demo/classroom use.
- The project is structured so a trained model can be added later without changing the API contract.
- Sensor thresholds are intentionally simple and easy to tune.

## Future Improvements

- Replace heuristic audio logic with a trained cry classification model
- Add persistent logging and analytics dashboard
- Introduce authentication and role-based access
- Add MQTT / WebSocket streaming for live sensor updates
- Improve risk scoring with adaptive thresholds

## License

Add your preferred license before publishing the repository.
