from modules.search.campus_graph import campus_graph, locations, roads
from modules.search.depth_visualizer import visualize_dfs
from modules.search.search_visualizer import visualize_bfs
VISUALIZERS = {
    "BFS": visualize_bfs,
    "DFS": visualize_dfs,
}
def process_visualization(raw_request):
    """Validate the request and return BFS or DFS visualization steps."""
    if not isinstance(raw_request, dict):
        return {
            "status": "error",
            "message": "Request must be a JSON object.",
        }
    algorithm = raw_request.get("algorithm", "BFS")
    if not isinstance(algorithm, str) or algorithm not in VISUALIZERS:
        return {
            "status": "error",
            "message": "Choose BFS or DFS for visualization.",
        }
    source = raw_request.get("source")
    destination = raw_request.get("destination")
    result = VISUALIZERS[algorithm](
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