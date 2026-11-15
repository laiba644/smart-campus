from modules import validate_text_fields


def check_request(request):
    """OWNER Member 2. TODO: check role and rules with the knowledge base. Return allowed, reason and proof."""
    result = validate_text_fields(request, ["user_name", "user_role", "request_type"])
    if result["status"] == "error":
        return result
    if request["user_role"] not in ("Student", "Instructor", "Staff"):
        return {"status": "error", "message": "Unknown role."}
    if request["request_type"] not in ("Eligibility_Check", "Booking_or_Scheduling", "Urgent_Service_Request", "Full_Service_Request"):
        return {"status": "error", "message": "Unsupported logic request type."}
    if request["request_type"] == "Eligibility_Check":
        result = validate_text_fields(request, ["course"])
        if result["status"] == "error":
            return result
    return {"allowed": True, "reason": "Dummy logic: request allowed", "proof": []}


def is_eligible(user_name, course):
    """OWNER Member 2. TODO: return True if Eligible(user_name, course) can be proved from the knowledge base."""
    result = validate_text_fields({"user_name": user_name, "course": course}, ["user_name", "course"])
    if result["status"] == "error":
        return result
    return True
