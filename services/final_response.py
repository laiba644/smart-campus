headlines = {
    "approved": "REQUEST APPROVED",
    "rejected": "REQUEST REJECTED",
    "failed": "COULD NOT COMPLETE",
    "invalid": "INVALID INPUT",
}
stage_names = {"ann": "ANN", "logic": "Logic", "csp": "CSP", "search": "Search"}


def describe_priority(result):
    """Writes one sentence about the priority result."""
    return "Priority: " + result["priority"] + " (confidence " + str(round(result["confidence"] * 100)) + "%)."


def describe_logic(result):
    """Writes one sentence about the logic result."""
    reason = result["reason"]
    return reason if reason.endswith(".") else reason + "."


def describe_schedule(result):
    """Writes one sentence about the schedule result."""
    return result["group"] + " is scheduled in " + result["room"] + " at " + result["time"] + "."


def describe_route(result):
    """Writes one sentence about the route result."""
    return "Route: " + " -> ".join(result["path"]) + " (cost " + str(result["cost"]) + ", " + result["algorithm"] + ")."


describers = {
    "ann": describe_priority,
    "logic": describe_logic,
    "csp": describe_schedule,
    "search": describe_route,
}


def has_error(results):
    """Checks whether any module returned an error."""
    return any(result.get("status") == "error" for result in results.values())


def get_status(results):
    """Decides the final status from the module results."""
    if has_error(results):
        return "failed"
    if results.get("logic", {}).get("allowed") is False:
        return "rejected"
    return "approved"


def describe_step(step, result):
    """Writes one sentence for a module result, or its error message."""
    if result.get("status") == "error":
        return stage_names[step] + " error: " + result["message"]
    return describers[step](result)


def build_response(request, results, errors):
    """Build the final status, summary, results, and executed stages."""
    if errors and not request:
        return {
            "status": "invalid",
            "headline": headlines["invalid"],
            "summary": " ".join(errors),
            "results": {},
            "stages": ["Input", "Response"],
        }
    status = "failed" if errors else get_status(results)
    sentences = [describe_step(step, result) for step, result in results.items()]
    sentences.extend(errors)
    if results.get("csp", {}).get("status") == "ok":
        sentences.append("Schedule calculated — not saved.")
    return {
        "status": status,
        "headline": headlines[status],
        "summary": " ".join(sentences),
        "results": results,
        "stages": ["Input", "Router"] + [stage_names[step] for step in results] + ["Response"],
    }
