def evaluate_incubator(data):
    temp = float(data.get("temperature", 0) or 0)
    humidity = float(data.get("humidity", 0) or 0)
    gas = float(data.get("gas", 0) or 0)
    skin_temp = float(data.get("skin_temp", 0) or 0)
    distress = str(data.get("distress", False)).lower() in ("true", "1", "yes", "on")
    cry_type = str(data.get("cry_type", "unknown") or "unknown").lower()

    reasons = []

    if temp > 38.0:
        reasons.append("High incubator temperature")
    if humidity > 70.0:
        reasons.append("High humidity")
    if gas > 2500:
        reasons.append("Poor air quality")
    if skin_temp > 37.5:
        reasons.append("High skin temperature")
    if distress:
        reasons.append("Distress detected")

    cry_map = {
        "pain": "Pain-like cry pattern",
        "hunger": "Hunger cry pattern",
        "discomfort": "Discomfort cry pattern",
        "sleepy": "Sleepy cry pattern",
        "tired": "Tired cry pattern",
        "burping": "Burping-related vocalization",
        "diaper_need": "Diaper need pattern",
        "distress": "Distress cry pattern",
    }
    if cry_type in cry_map:
        reasons.append(cry_map[cry_type])

    if temp > 38.0 or humidity > 70.0 or gas > 3000 or skin_temp > 37.5 or distress:
        risk = "CRITICAL" if gas > 3000 or distress else "HIGH"
    else:
        risk = "SAFE"

    return {
        "risk": risk,
        "reasons": reasons or ["All parameters normal"],
        "thresholds": {
            "temp_high_c": 38.0,
            "humidity_high_pct": 70.0,
            "gas_high_raw": 2500,
            "skin_high_c": 37.5,
        }
    }
