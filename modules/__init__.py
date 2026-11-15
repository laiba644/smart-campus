def validate_text_fields(request, fields):
    """Shared guard: return an error for missing or invalid required text fields."""
    if not isinstance(request, dict):
        return {"status": "error", "message": "Request must be a dictionary."}
    for field in fields:
        value = request.get(field)
        if not isinstance(value, str) or not value.strip():
            return {"status": "error", "message": "Missing or invalid " + field}
    return {"status": "ok"}
