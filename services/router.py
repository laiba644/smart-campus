pipelines = {
    "Navigation_Only": ["search"],
    "Eligibility_Check": ["logic"],
    "Booking_or_Scheduling": ["logic", "csp"],
    "Urgent_Service_Request": ["ann", "logic"],
    "Full_Service_Request": ["ann", "logic", "csp", "search"],
}


def get_pipeline(request_type):
    """Returns the ordered list of modules that must run for a request type."""
    if not isinstance(request_type, str):
        return []
    return list(pipelines.get(request_type, []))
