from modules.search.campus_graph import campus_graph
from modules.search.search_algorithms import a_star, bfs, ucs


def find_route(source, goal, weighted, has_heuristic):
    """OWNER Member 1. Picks BFS, A* or UCS by the project policy. TODO: add input validation and real error messages."""
    if type(weighted) is not bool or type(has_heuristic) is not bool:
        return {"status": "error", "message": "Route flags must be booleans."}
    if not weighted:
        algorithm, search = "BFS", bfs
    elif has_heuristic:
        algorithm, search = "A*", a_star
    else:
        algorithm, search = "UCS", ucs
    result = search(campus_graph, source, goal)
    if isinstance(result, dict) and result.get("status") == "error":
        return result
    if result is None:
        return {"status": "error", "message": "No route found"}
    return {
        "status": "ok",
        "algorithm": algorithm,
        "path": result["path"],
        "cost": result["cost"],
        "explored": result["explored"],
    }
