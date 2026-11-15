from modules.csp.csp_scheduler import groups
from math import isfinite
from modules.search.campus_graph import locations

roles = ["Student", "Instructor", "Staff"]
request_types = [
    "Navigation_Only",
    "Eligibility_Check",
    "Booking_or_Scheduling",
    "Urgent_Service_Request",
    "Full_Service_Request",
]
route_modes = ["A*", "BFS", "UCS"]
courses = ["AI", "Databases"]
place_names = list(locations)
ann_request_types = ["Urgent_Service_Request", "Full_Service_Request"]

fields_by_type = {
    "Navigation_Only": ["source", "destination", "route_mode"],
    "Eligibility_Check": ["course"],
    "Booking_or_Scheduling": ["group"],
    "Urgent_Service_Request": ["severity", "time_sensitivity", "crowd_level", "distance"],
    "Full_Service_Request": [
        "group", "source", "route_mode", "severity", "time_sensitivity", "crowd_level", "distance",
    ],
}


def clean_text(value):
    """Returns trimmed text and rejects non-text values as empty input."""
    return value.strip() if isinstance(value, str) else ""


def clean_choice(label, value, options):
    """Checks that a value is one of the allowed options."""
    value = clean_text(value)
    if value not in options:
        raise ValueError(label + " must be one of: " + ", ".join(options))
    return value


def clean_place(label, value):
    """Matches a typed place name with a campus place."""
    text = clean_text(value).replace(" ", "_").lower()
    for place in place_names:
        if place.lower() == text:
            return place
    raise ValueError("Unknown " + label + ": " + clean_text(value))


def clean_number(label, value, low, high):
    """Checks that a value is a number inside a range."""
    if isinstance(value, bool):
        raise ValueError(label + " must be a number, not a boolean")
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        raise ValueError(label + " must be a number from " + str(low) + " to " + str(high))
    if not isfinite(number) or number < low or number > high:
        raise ValueError(label + " must be from " + str(low) + " to " + str(high))
    return number


number_ranges = {
    "severity": (1, 5), "time_sensitivity": (1, 5),
    "crowd_level": (1, 5), "distance": (0, 15),
}
choice_options = {"route_mode": route_modes, "course": courses, "group": groups}


def clean_field(field, value):
    """Cleans one field using its location, choice, or numeric rules."""
    if field in ("source", "destination"):
        return clean_place(field, value)
    if field in number_ranges:
        low, high = number_ranges[field]
        return clean_number(field, value, low, high)
    if field == "group":
        value = clean_text(value).upper()
    return clean_choice(field, value, choice_options[field])


def check_basic_fields(request):
    """Checks the three fields every request needs and returns a list of errors."""
    errors = []
    if request["user_name"] == "":
        errors.append("User name is required")
    if request["user_role"] not in roles:
        errors.append("Role must be one of: " + ", ".join(roles))
    if request["request_type"] not in request_types:
        errors.append("Request type must be one of: " + ", ".join(request_types))
    return errors


def clean_type_fields(raw_request, request):
    """Cleans the extra fields needed by this request type and returns a list of errors."""
    errors = []
    for field in fields_by_type[request["request_type"]]:
        try:
            request[field] = clean_field(field, raw_request.get(field))
        except ValueError as error:
            errors.append(str(error))
    return errors


def prepare_request(raw_request):
    """Checks and cleans a raw request and returns ok, the clean request and a list of errors."""
    if not isinstance(raw_request, dict):
        return {"ok": False, "request": {}, "errors": ["Request must be a JSON object"]}
    request = {
        "user_name": clean_text(raw_request.get("user_name")),
        "user_role": clean_text(raw_request.get("user_role")).capitalize(),
        "request_type": clean_text(raw_request.get("request_type")),
    }
    errors = check_basic_fields(request)
    if not errors:
        errors = clean_type_fields(raw_request, request)
    if not errors and request["request_type"] in ann_request_types:
        request["eligibility"] = -1
    for field in ("course", "group", "source", "destination", "route_mode"):
        request.setdefault(field, "")
    for field in number_ranges:
        request.setdefault(field, 0)
    return {"ok": not errors, "request": request, "errors": errors}
