from modules.search.campus_graph import campus_graph, locations, roads
from modules.search.search_visualizer import (
    visualize_bfs,
    visualize_dfs,
    visualize_dls,
    visualize_ids,
    visualize_ucs,
    visualize_bidirectional,
    visualize_greedy,
    visualize_a_star,
    visualize_rbfs,
)
VISUALIZERS = {
    "BFS": visualize_bfs,
    "DFS": visualize_dfs,
    "DLS": visualize_dls,
    "IDS": visualize_ids,
    "UCS": visualize_ucs,
    "Bidirectional BFS": visualize_bidirectional,
    "Greedy Best-First": visualize_greedy,
    "A*": visualize_a_star,
    "RBFS": visualize_rbfs,
}
WEIGHTED_ALGORITHMS = {
    "UCS", "Greedy Best-First", "A*", "RBFS",
}
def process_visualization(raw_request):
    """Validate the request and return the selected algorithm's trace."""
    if not isinstance(raw_request, dict):
        return {
            "status": "error",
            "message": "Request must be a JSON object.",
        }
    algorithm = raw_request.get("algorithm", "BFS")
    if not isinstance(algorithm, str) or algorithm not in VISUALIZERS:
        return {
            "status": "error",
            "message": "Choose a supported search algorithm.",
        }
    source = raw_request.get("source")
    destination = raw_request.get("destination")
    if algorithm == "DLS":
        limit = raw_request.get("depth_limit", 3)
        result = visualize_dls(campus_graph, source, destination, limit)
    else:
        result = VISUALIZERS[algorithm](campus_graph, source, destination)
    if "steps" not in result:
        return result
    return {
        **result,
        "source": source,
        "destination": destination,
        "cost_unit": "road cost" if algorithm in WEIGHTED_ALGORITHMS else "edges",
        "map": {
            "locations": locations,
            "roads": roads,
        },
    }