from rest_framework.decorators import api_view
from rest_framework.response import Response

from .services.audio_infer import classify_uploaded_audio
from .services.incubator_rules import evaluate_incubator
from .services.ollama_client import generate_explanation

@api_view(["GET"])
def health(request):
    return Response({
        "success": True,
        "service": "incubator_ai_backend",
        "status": "running",
    })

@api_view(["POST"])
def incubator_analyze(request):
    data = request.data
    rule_result = evaluate_incubator(data)

    combined = {
        "temperature": data.get("temperature"),
        "humidity": data.get("humidity"),
        "gas": data.get("gas"),
        "skin_temp": data.get("skin_temp"),
        "distress": data.get("distress"),
        "cry_type": data.get("cry_type", "unknown"),
        "rule_result": rule_result,
    }

    try:
        ai_text = generate_explanation(combined)
    except Exception as e:
        ai_text = f"Ollama unavailable: {str(e)}"

    return Response({
        "success": True,
        "mode": "incubator_analysis",
        "rule_result": rule_result,
        "ai_explanation": ai_text,
    })

@api_view(["POST"])
def audio_classify(request):
    if "audio" not in request.FILES:
        return Response({
            "success": False,
            "error": "Upload an audio file with form-data key 'audio'"
        }, status=400)

    result = classify_uploaded_audio(request.FILES["audio"])

    try:
        ai_text = generate_explanation({
            "audio_result": result
        })
    except Exception as e:
        ai_text = f"Ollama unavailable: {str(e)}"

    return Response({
        "success": True,
        "mode": "audio_classification",
        "audio_result": result,
        "ai_explanation": ai_text,
    })

@api_view(["POST"])
def full_assess(request):
    sensor_data = request.data.dict() if hasattr(request.data, "dict") else dict(request.data)

    rule_result = evaluate_incubator(sensor_data)

    audio_result = None
    if "audio" in request.FILES:
        audio_result = classify_uploaded_audio(request.FILES["audio"])
        sensor_data["cry_type"] = audio_result["label"]
    else:
        sensor_data["cry_type"] = sensor_data.get("cry_type", "unknown")

    combined = {
        "sensor_data": sensor_data,
        "rule_result": rule_result,
        "audio_result": audio_result,
    }

    try:
        ai_text = generate_explanation(combined)
    except Exception as e:
        ai_text = f"Ollama unavailable: {str(e)}"

    return Response({
        "success": True,
        "mode": "full_assessment",
        "rule_result": rule_result,
        "audio_result": audio_result,
        "ai_explanation": ai_text,
    })
