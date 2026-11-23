def error_result(message):
    """Create a standard error result."""
    return {
        "status": "error",
        "message": message,
    }


def validate_search(graph, start, goal):
    """Check the graph, locations, and road costs."""
    if not isinstance(graph, dict) or not graph:
        return error_result("Graph must be a nonempty dictionary.")

    if not isinstance(start, str) or not isinstance(goal, str):
        return error_result("Locations must be text.")

    if start not in graph or goal not in graph:
        return error_result("Unknown campus location.")

    for place, neighbors in graph.items():
        if not isinstance(place, str) or not isinstance(neighbors, dict):
            return error_result("Invalid graph structure.")

        for neighbor, weight in neighbors.items():
            if neighbor not in graph:
                return error_result("Road leads to an unknown location.")

            if type(weight) not in (int, float):
                return error_result("Road cost must be a number.")

            if weight < 0 or weight != weight or weight == float("inf"):
                return error_result("Road cost must be finite and nonnegative.")

    return {
        "status": "ok",
    }


def dummy_result(graph, start, goal):
    """Return a placeholder route after validating the input."""
    checked = validate_search(graph, start, goal)

    if checked["status"] == "error":
        return checked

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