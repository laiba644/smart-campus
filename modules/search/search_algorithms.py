from modules.search.heuristics import make_heuristics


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


def build_path(parents, goal):
    """Build the route by following parents back to the start."""
    path = []
    current = goal

    while current is not None:
        path.append(current)
        current = parents[current]

    return path[::-1]


def route_result(path, cost, explored):
    """Build the successful result shared by search algorithms."""
    return {
        "path": path,
        "cost": cost,
        "explored": explored,
    }


def bfs(graph, start, goal):
    """Find a fewest-edge route using a manual FIFO queue."""
    checked = validate_search(graph, start, goal)

    if checked["status"] == "error":
        return checked

    queue = [start]
    head = 0
    parents = {
        start: None,
    }
    explored = []

    while head < len(queue):
        current = queue[head]
        head += 1
        explored.append(current)

        if current == goal:
            path = build_path(parents, goal)
            return route_result(path, len(path) - 1, explored)

        for neighbor in graph[current]:
            if neighbor not in parents:
                parents[neighbor] = current
                queue.append(neighbor)

    return error_result("No route found.")


def best_index(entries):
    """Find the entry with the lowest priority using a loop."""
    best = 0

    for index in range(1, len(entries)):
        if entries[index][0] < entries[best][0]:
            best = index

    return best


def weighted_search(graph, start, goal, use_heuristic):
    """Find a minimum-cost route with optional heuristic estimates."""
    checked = validate_search(graph, start, goal)

    if checked["status"] == "error":
        return checked

    estimates = {
        place: 0 for place in graph
    }

    if use_heuristic:
        estimates = make_heuristics(graph, goal)

    frontier = [(estimates[start], 0, start)]
    costs = {
        start: 0,
    }
    parents = {
        start: None,
    }
    explored = []

    while frontier:
        index = best_index(frontier)
        _, cost, current = frontier.pop(index)

        if cost != costs[current]:
            continue

        explored.append(current)

        if current == goal:
            path = build_path(parents, goal)
            return route_result(path, cost, explored)

        for neighbor, weight in graph[current].items():
            new_cost = cost + weight

            if new_cost < costs.get(neighbor, float("inf")):
                costs[neighbor] = new_cost
                parents[neighbor] = current

                priority = new_cost + estimates[neighbor]
                frontier.append((priority, new_cost, neighbor))

    return error_result("No route found.")


def ucs(graph, start, goal):
    """Find a minimum-cost route using actual road costs."""
    return weighted_search(graph, start, goal, False)


def a_star(graph, start, goal):
    """Find a minimum-cost route using actual cost and a safe estimate."""
    return weighted_search(graph, start, goal, True)