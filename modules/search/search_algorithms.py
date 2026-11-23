def error_result(message):
    """Create a standard error result."""
    return {
        "status": "error",
        "message": message,
    }


def dummy_result(graph, start, goal):
    """Return a placeholder route for valid endpoints."""
    if (
        not isinstance(graph, dict)
        or not isinstance(start, str)
        or not isinstance(goal, str)
    ):
        return error_result("Invalid graph or endpoints.")

    if start not in graph or goal not in graph:
        return error_result("Unknown campus location.")

    path = [start] if start == goal else [start, goal]

    return {
        "path": path,
        "cost": 0,
        "explored": [start],
    }


# TODO
def bfs(graph, start, goal):
    """Return a placeholder until BFS is implemented."""
    return dummy_result(graph, start, goal)


# TODO
def ucs(graph, start, goal):
    """Return a placeholder until UCS is implemented."""
    return dummy_result(graph, start, goal)


# TODO
def a_star(graph, start, goal):
    """Return a placeholder until A-star is implemented."""
    return dummy_result(graph, start, goal)