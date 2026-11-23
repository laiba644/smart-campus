from modules.search.campus_graph import campus_graph
from modules.search.search_algorithms import (
    a_star,
    bfs,
    error_result,
    ucs,
)


def find_route(source, goal, weighted, has_heuristic):
    """Select BFS, UCS, or A-star and return the route result."""
    if type(weighted) is not bool or type(has_heuristic) is not bool:
        return error_result("Route flags must be booleans.")

    if not weighted:
        algorithm = "BFS"
        search = bfs
    elif has_heuristic:
        algorithm = "A*"
        search = a_star
    else:
        algorithm = "UCS"
        search = ucs

    result = search(campus_graph, source, goal)

    if result.get("status") == "error":
        return result

    return {
        "status": "ok",
        "algorithm": algorithm,
        "path": result["path"],
        "cost": result["cost"],
        "explored": result["explored"],
    }