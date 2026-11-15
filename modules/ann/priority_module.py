from math import isfinite
from modules import validate_text_fields


def predict_priority(request):
    """OWNER Member 3: replace dummy priority with an MLP; ANN never grants permission."""
    result = validate_text_fields(request, ["user_role", "request_type"])
    if result["status"] == "error":
        return result
    if request["user_role"] not in ("Student", "Instructor", "Staff"):
        return {"status": "error", "message": "Unknown role."}
    if request["request_type"] not in ("Urgent_Service_Request", "Full_Service_Request"):
        return {"status": "error", "message": "Unsupported ANN request type."}
    for field in ("severity", "time_sensitivity", "crowd_level", "distance"):
        value = request.get(field)
        low, high = (0, 15) if field == "distance" else (1, 5)
        if type(value) not in (int, float) or not low <= value <= high:
            return {"status": "error", "message": "Invalid " + field}
        if not isfinite(value):
            return {"status": "error", "message": "Invalid " + field}
    eligibility = request.get("eligibility", -1)
    if type(eligibility) not in (int, float) or eligibility not in (-1, 0, 1):
        return {"status": "error", "message": "Invalid eligibility feature."}
    return {"status": "ok", "priority": "Normal", "confidence": 0.5}
