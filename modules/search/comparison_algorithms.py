from modules.search.search_algorithms import (
    build_path,
    error_result,
    route_result,
    validate_search,
)


def dfs(graph, start, goal):
    """Find a route using depth-first graph search with a manual stack."""
    checked = validate_search(graph, start, goal)

    if checked["status"] == "error":
        return checked

    stack = [start]
    parents = {
        start: None,
    }
    explored = []

    while stack:
        current = stack.pop()
        explored.append(current)

        if current == goal:
            path = build_path(parents, goal)
            return route_result(path, len(path) - 1, explored)

        for neighbor in graph[current]:
            if neighbor not in parents:
                parents[neighbor] = current
                stack.append(neighbor)

    return error_result("No route found.")