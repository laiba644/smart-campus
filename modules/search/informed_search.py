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