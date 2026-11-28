from modules.search.search_algorithms import (
    build_path,
    error_result,
    route_result,
    validate_search,
)
def record_step(steps, event, current, frontier, explored, path, message):
    """Save an independent snapshot of one search event."""
    steps.append({
        "event": event,
        "current": current,
        "frontier": frontier[:],
        "explored": explored[:],
        "path": path[:],
        "message": message,
    })
def visualize_bfs(graph, start, goal):
    """Run BFS and record queue changes for visualization."""
    checked = validate_search(graph, start, goal)
    if checked["status"] == "error":
        return checked
    queue = [start]
    head = 0
    parents = {
        start: None,
    }
    explored = []
    steps = []
    record_step(
        steps, "start", None, queue, explored, [],
        "Start location queue mein add ho gayi",
    )
    while head < len(queue):
        current = queue[head]
        head += 1
        explored.append(current)
        path = build_path(parents, current)
        record_step(
            steps, "visit", current, queue[head:], explored, path,
            current + " queue ke front se select hui",
        )
        if current == goal:
            record_step(
                steps, "goal", current, queue[head:], explored, path,
                "Destination mil gayi aur final route ready hai",
            )
            result = route_result(path, len(path) - 1, explored)
            result["status"] = "ok"
            result["algorithm"] = "BFS"
            result["steps"] = steps
            return result
        for neighbor in graph[current]:
            if neighbor not in parents:
                parents[neighbor] = current
                queue.append(neighbor)
                record_step(
                    steps, "discover", current, queue[head:], explored, path,
                    neighbor + " queue ke end mein add hui",
                )
    record_step(
        steps, "failed", None, [], explored, [],
        "Queue empty ho gayi lekin destination nahi mili",
    )
    result = error_result("No route found.")
    result["algorithm"] = "BFS"
    result["explored"] = explored
    result["steps"] = steps
    return result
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