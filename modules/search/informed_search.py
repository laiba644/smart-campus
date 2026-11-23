from modules.search.heuristics import make_heuristics
from modules.search.search_algorithms import (
    best_index,
    build_path,
    error_result,
    route_result,
    validate_search,
)


def greedy_best_first(graph, start, goal):
    """Find a route by prioritizing the estimated remaining cost."""
    checked = validate_search(graph, start, goal)

    if checked["status"] == "error":
        return checked

    estimates = make_heuristics(graph, goal)

    frontier = [(estimates[start], start)]
    parents = {
        start: None,
    }
    costs = {
        start: 0,
    }
    explored = []

    while frontier:
        index = best_index(frontier)
        _, current = frontier.pop(index)
        explored.append(current)

        if current == goal:
            path = build_path(parents, goal)

            return route_result(
                path,
                costs[current],
                explored,
            )

        for neighbor, weight in graph[current].items():
            if neighbor not in parents:
                parents[neighbor] = current
                costs[neighbor] = costs[current] + weight

                frontier.append(
                    (estimates[neighbor], neighbor)
                )

    return error_result("No route found.")


def rbfs_visit(graph, goal, path, cost, score, limit, estimates, explored):
    """Explore the best branch recursively and return its revised score."""
    current = path[-1]
    explored.append(current)

    if current == goal:
        return route_result(path[:], cost, explored), score

    successors = []

    for neighbor, weight in graph[current].items():
        if neighbor not in path:
            new_cost = cost + weight
            new_score = max(
                score,
                new_cost + estimates[neighbor],
            )

            successors.append(
                [new_score, new_cost, neighbor]
            )

    if not successors:
        return None, float("inf")

    while True:
        index = best_index(successors)
        best = successors[index]

        if best[0] == float("inf") or best[0] > limit:
            return None, best[0]

        alternative = float("inf")

        for other in range(len(successors)):
            if other != index:
                alternative = min(
                    alternative,
                    successors[other][0],
                )

        path.append(best[2])

        found, revised_score = rbfs_visit(
            graph,
            goal,
            path,
            best[1],
            best[0],
            min(limit, alternative),
            estimates,
            explored,
        )

        path.pop()
        best[0] = revised_score

        if found is not None:
            return found, revised_score


def rbfs(graph, start, goal):
    """Find a minimum-cost route using recursive best-first search."""
    checked = validate_search(graph, start, goal)

    if checked["status"] == "error":
        return checked

    estimates = make_heuristics(graph, goal)
    explored = []

    result, _ = rbfs_visit(
        graph,
        goal,
        [start],
        0,
        estimates[start],
        float("inf"),
        estimates,
        explored,
    )

    if result is not None:
        return result

    result = error_result("No route found.")
    result["explored"] = explored

    return result