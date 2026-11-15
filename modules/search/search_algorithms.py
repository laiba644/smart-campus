def dummy_result(graph, start, goal):
    """Returns a fake route so the whole app runs. Delete this when the real algorithms are done."""
    if not isinstance(graph, dict) or not isinstance(start, str) or not isinstance(goal, str):
        return {"status": "error", "message": "Invalid graph or endpoints."}
    if start not in graph or goal not in graph:
        return {"status": "error", "message": "Unknown campus location."}
    path = [start] if start == goal else [start, goal]
    return {"path": path, "cost": 0, "explored": [start]}


def bfs(graph, start, goal):
    """OWNER Member 1. TODO: Breadth First Search, fewest roads. Return {"path", "cost", "explored"} or None."""
    return dummy_result(graph, start, goal)


def ucs(graph, start, goal):
    """OWNER Member 1. TODO: Uniform Cost Search, lowest total distance. Return {"path", "cost", "explored"} or None."""
    return dummy_result(graph, start, goal)


def a_star(graph, start, goal):
    """OWNER Member 1. TODO: A* Search with a straight line heuristic. Return {"path", "cost", "explored"} or None."""
    return dummy_result(graph, start, goal)
