PIPELINES = {
    "Navigation_Only": ["search"],
    "Eligibility_Check": ["logic"],
    "Booking_or_Scheduling": ["logic", "csp"],
    "Urgent_Service_Request": ["ann", "logic"],
    "Full_Service_Request": ["ann", "logic", "csp", "search"],
}


def get_pipeline(request_type):
    """Return the module sequence for a supported request type."""
    if not isinstance(request_type, str):
        return []

    return PIPELINES.get(request_type, []).copy()
