from modules.search.search_algorithms import (
    build_path,
    error_result,
    route_result,
    validate_search,
)
from modules.search.search_visualizer import record_step
def visualize_dfs(graph, start, goal):
    """Run DFS and record stack changes for visualization."""
    checked = validate_search(graph, start, goal)
    if checked["status"] == "error":
        return checked
    stack = [start]
    parents = {
        start: None,
    }
    explored = []
    steps = []
    record_step(
        steps, "start", None, stack, explored, [],
        "Start location stack mein add ho gayi",
    )
    while stack:
        current = stack.pop()
        explored.append(current)
        path = build_path(parents, current)
        record_step(
            steps, "visit", current, stack, explored, path,
            current + " stack ke top se select hui",
        )
        if current == goal:
            record_step(
                steps, "goal", current, stack, explored, path,
                "Destination mil gayi aur final route ready hai",
            )
            result = route_result(path, len(path) - 1, explored)
            result["status"] = "ok"
            result["algorithm"] = "DFS"
            result["steps"] = steps
            return result
        for neighbor in graph[current]:
            if neighbor not in parents:
                parents[neighbor] = current
                stack.append(neighbor)
                record_step(
                    steps, "discover", current, stack, explored, path,
                    neighbor + " stack ke top par add hui",
                )
    record_step(
        steps, "failed", None, [], explored, [],
        "Stack empty ho gaya lekin destination nahi mili",
    )
    result = error_result("No route found.")
    result["algorithm"] = "DFS"
    result["explored"] = explored
    result["steps"] = steps
    return result