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


def depth_visit(graph, current, goal, remaining, path, explored):
    """Explore one depth-limited branch and report a route or cutoff."""
    explored.append(current)

    if current == goal:
        return path[:], False

    if remaining == 0:
        for neighbor in graph[current]:
            if neighbor not in path:
                return None, True

        return None, False

    cutoff = False

    for neighbor in graph[current]:
        if neighbor not in path:
            path.append(neighbor)

            found, stopped = depth_visit(
                graph,
                neighbor,
                goal,
                remaining - 1,
                path,
                explored,
            )

            path.pop()

            if found is not None:
                return found, False

            if stopped:
                cutoff = True

    return None, cutoff


def dls(graph, start, goal, limit):
    """Find a route within a maximum number of edges."""
    checked = validate_search(graph, start, goal)

    if checked["status"] == "error":
        return checked

    if type(limit) is not int or limit < 0:
        return error_result("Depth limit must be a nonnegative integer.")

    explored = []

    path, cutoff = depth_visit(
        graph,
        start,
        goal,
        limit,
        [start],
        explored,
    )

    if path is not None:
        return route_result(path, len(path) - 1, explored)

    if cutoff:
        result = error_result("Depth limit reached.")
    else:
        result = error_result("No route found.")

    result["cutoff"] = cutoff
    result["explored"] = explored

    return result


def ids(graph, start, goal):
    """Find a fewest-edge route using increasing depth limits."""
    checked = validate_search(graph, start, goal)

    if checked["status"] == "error":
        return checked

    explored = []

    for limit in range(len(graph)):
        result = dls(graph, start, goal, limit)
        explored.extend(result.get("explored", []))

        if result.get("status") != "error":
            return route_result(
                result["path"],
                result["cost"],
                explored,
            )

        if not result.get("cutoff", False):
            break

    result = error_result("No route found.")
    result["explored"] = explored

    return result