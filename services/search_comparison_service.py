from modules.search.comparison_runner import compare_routes


def process_comparison(raw_request):
    """Validate the comparison request and run the search comparison."""
    if not isinstance(raw_request, dict):
        return {
            "status": "error",
            "message": "Request must be a JSON object.",
        }

    source = raw_request.get("source")
    destination = raw_request.get("destination")
    depth_limit = raw_request.get("depth_limit", 3)

    return compare_routes(
        source,
        destination,
        depth_limit,
    )