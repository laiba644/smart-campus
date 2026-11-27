from math import isfinite

from modules import validate_text_fields


feature_names = ["Role", "RequestType", "Severity", "TimeSensitivity", "CrowdLevel", "Distance", "Eligibility"]
priority_names = ["Low", "Normal", "High", "Urgent"]
role_values = {"Student": 0.0, "Staff": 0.5, "Instructor": 1.0}
request_values = {"Full_Service_Request": 0.5, "Urgent_Service_Request": 1.0}


def make_feature_vector(request):
    """Validate a request and return seven scaled inputs in the agreed order."""
    result = validate_text_fields(request, ["user_role", "request_type"])
    if result["status"] == "error":
        return result
    if request["user_role"] not in role_values:
        return {"status": "error", "message": "Unknown role."}
    if request["request_type"] not in request_values:
        return {"status": "error", "message": "Unsupported ANN request type."}
    features = [role_values[request["user_role"]], request_values[request["request_type"]]]
    for field, low, high in (
        ("severity", 1, 5), ("time_sensitivity", 1, 5),
        ("crowd_level", 1, 5), ("distance", 0, 15),
    ):
        value = request.get(field)
        if type(value) not in (int, float) or not low <= value <= high:
            return {"status": "error", "message": "Invalid " + field}
        if not isfinite(value):
            return {"status": "error", "message": "Invalid " + field}
        features.append((value - low) / (high - low))
    eligibility = request.get("eligibility", -1)
    if type(eligibility) not in (int, float) or eligibility not in (-1, 0, 1):
        return {"status": "error", "message": "Invalid eligibility feature."}
    # Production preprocessing supplies -1. Known values require a trusted prior fact.
    features.append(float(eligibility))
    return features
