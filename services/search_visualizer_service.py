from modules.search.campus_graph import campus_graph, locations, roads
from modules.search.search_visualizer import visualize_bfs


def process_visualization(raw_request):
    """Validate the visualization request and return BFS animation data."""
    if not isinstance(raw_request, dict):
        return {
            "status": "error",
            "message": "Request must be a JSON object.",
        }

    algorithm = raw_request.get("algorithm", "BFS")

    if algorithm != "BFS":
        return {
            "status": "error",
            "message": "Only BFS visualization is available right now.",
        }

    source = raw_request.get("source")
    destination = raw_request.get("destination")

    result = visualize_bfs(
        campus_graph,
        source,
        destination,
    )

    if "steps" not in result:
        return result

    return {
        **result,
        "source": source,
        "destination": destination,
        "map": {
            "locations": locations,
            "roads": roads,
        },
    }