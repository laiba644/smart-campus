from modules.search.heuristics import make_heuristics
from modules.search.search_algorithms import best_index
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
def finish_visualization(algorithm, path, cost, explored, steps):
    """Build a successful visualization result."""
    return {
        "status": "ok",
        "algorithm": algorithm,
        "path": path,
        "cost": cost,
        "explored": explored,
        "steps": steps,
    }
def fail_visualization(algorithm, explored, steps, message):
    """Preserve the recorded events when a search fails."""
    record_step(
        steps, "failed", None, [], explored, [], message,
    )
    return {
        "status": "error",
        "algorithm": algorithm,
        "message": message,
        "explored": explored,
        "steps": steps,
    }
def visualize_weighted(graph, start, goal, algorithm):
    """Record UCS, A-star, or Greedy priority-list operations."""
    checked = validate_search(graph, start, goal)
    if checked["status"] == "error":
        return checked
    estimates = {place: 0 for place in graph}
    if algorithm != "UCS":
        estimates = make_heuristics(graph, goal)
    frontier = [(estimates[start], 0, start)]
    costs = {start: 0}
    parents = {start: None}
    explored = []
    steps = []
    record_step(
        steps, "start", None, [start], explored, [],
        algorithm + " priority list ready hai",
    )
    while frontier:
        index = best_index(frontier)
        priority, cost, current = frontier.pop(index)
        if cost != costs[current]:
            record_step(
                steps, "skip", None,
                [entry[2] for entry in frontier], explored, [],
                current + " ki purani mehngi entry skip hui",
            )
            continue
        explored.append(current)
        path = build_path(parents, current)
        message = (
            current + " select hui | g=" + str(round(cost, 3))
            + " | h=" + str(round(estimates[current], 3))
            + " | priority=" + str(round(priority, 3))
        )
        record_step(
            steps, "visit", current,
            [entry[2] for entry in frontier], explored, path, message,
        )
        if current == goal:
            record_step(
                steps, "goal", current,
                [entry[2] for entry in frontier], explored, path,
                "Destination mil gayi | road cost=" + str(cost),
            )
            return finish_visualization(
                algorithm, path, cost, explored, steps,
            )
        for neighbor, weight in graph[current].items():
            new_cost = cost + weight
            if algorithm == "Greedy Best-First":
                improve = neighbor not in parents
            else:
                improve = new_cost < costs.get(neighbor, float("inf"))
            if improve:
                costs[neighbor] = new_cost
                parents[neighbor] = current
                next_priority = estimates[neighbor]
                if algorithm != "Greedy Best-First":
                    next_priority += new_cost
                frontier.append((next_priority, new_cost, neighbor))
                record_step(
                    steps, "discover", current,
                    [entry[2] for entry in frontier], explored, path,
                    neighbor + " add hui | priority="
                    + str(round(next_priority, 3)),
                )
    return fail_visualization(
        algorithm, explored, steps, "No route found.",
    )
def visualize_ucs(graph, start, goal):
    """Record Uniform Cost Search using actual road costs."""
    return visualize_weighted(graph, start, goal, "UCS")
def visualize_a_star(graph, start, goal):
    """Record A-star using actual cost and a safe heuristic."""
    return visualize_weighted(graph, start, goal, "A*")
def visualize_greedy(graph, start, goal):
    """Record Greedy search using only heuristic priority."""
    return visualize_weighted(graph, start, goal, "Greedy Best-First")
def visit_depth(graph, current, goal, remaining, path, explored, steps):
    """Record a depth-limited branch and its backtracking events."""
    explored.append(current)
    pending = [name for name in graph[current] if name not in path]
    record_step(
        steps, "visit", current, pending, explored, path,
        current + " visit hui | remaining depth=" + str(remaining),
    )
    if current == goal:
        return path[:], False
    if remaining == 0:
        cutoff = bool(pending)
        record_step(
            steps, "cutoff" if cutoff else "dead_end",
            current, [], explored, path,
            "Depth limit reached" if cutoff else "Is branch mein aagay koi node nahi",
        )
        return None, cutoff
    cutoff = False
    for index, neighbor in enumerate(pending):
        path.append(neighbor)
        found, stopped = visit_depth(
            graph, neighbor, goal, remaining - 1,
            path, explored, steps,
        )
        path.pop()
        if found is not None:
            return found, False
        cutoff = cutoff or stopped
        record_step(
            steps, "backtrack", current,
            pending[index + 1:], explored, path,
            neighbor + " se wapas " + current + " par aaye",
        )
    return None, cutoff
def visualize_dls(graph, start, goal, limit=3):
    """Record depth-limited search with cutoff events."""
    checked = validate_search(graph, start, goal)
    if checked["status"] == "error":
        return checked
    if type(limit) is not int or limit < 0:
        return error_result("Depth limit must be a nonnegative integer.")
    explored = []
    steps = []
    record_step(
        steps, "start", None, [start], explored, [],
        "DLS depth limit=" + str(limit),
    )
    path, cutoff = visit_depth(
        graph, start, goal, limit, [start], explored, steps,
    )
    if path is not None:
        record_step(
            steps, "goal", goal, [], explored, path,
            "Destination depth limit ke andar mil gayi",
        )
        return finish_visualization(
            "DLS", path, len(path) - 1, explored, steps,
        )
    message = "Depth limit reached." if cutoff else "No route found."
    result = fail_visualization("DLS", explored, steps, message)
    result["cutoff"] = cutoff
    return result
def visualize_ids(graph, start, goal):
    """Record depth-limited searches with increasing limits."""
    checked = validate_search(graph, start, goal)
    if checked["status"] == "error":
        return checked
    explored = []
    steps = []
    for limit in range(len(graph)):
        record_step(
            steps, "iteration", None, [start], explored, [],
            "IDS ki nayi iteration | depth limit=" + str(limit),
        )
        path, cutoff = visit_depth(
            graph, start, goal, limit, [start], explored, steps,
        )
        if path is not None:
            record_step(
                steps, "goal", goal, [], explored, path,
                "Destination mil gayi | successful depth=" + str(limit),
            )
            return finish_visualization(
                "IDS", path, len(path) - 1, explored, steps,
            )
        if not cutoff:
            break
    return fail_visualization(
        "IDS", explored, steps, "No route found.",
    )
def expand_visual_layer(graph, frontier, parents, other, explored, steps, side):
    """Record one forward or backward BFS layer."""
    following = []
    for index, current in enumerate(frontier):
        explored.append(current)
        path = build_path(parents, current)
        record_step(
            steps, "visit", current,
            frontier[index + 1:] + following, explored, path,
            side + " search: " + current + " process hui",
        )
        for neighbor in graph[current]:
            if neighbor not in parents:
                parents[neighbor] = current
                following.append(neighbor)
                record_step(
                    steps, "discover", current,
                    frontier[index + 1:] + following, explored, path,
                    side + " search: " + neighbor + " discover hui",
                )
                if neighbor in other:
                    return neighbor, following
    return None, following
def visualize_bidirectional(graph, start, goal):
    """Record BFS from both endpoints until the searches meet."""
    checked = validate_search(graph, start, goal)
    if checked["status"] == "error":
        return checked
    steps = []
    explored = []
    record_step(
        steps, "start", None, [start, goal], explored, [],
        "Forward search start se aur backward search goal se chalegi",
    )
    if start == goal:
        explored.append(start)
        record_step(
            steps, "goal", start, [], explored, [start],
            "Source aur destination same hain",
        )
        return finish_visualization(
            "Bidirectional BFS", [start], 0, explored, steps,
        )
    reverse_graph = {place: {} for place in graph}
    for place, neighbors in graph.items():
        for neighbor in neighbors:
            reverse_graph[neighbor][place] = 1
    forward = [start]
    backward = [goal]
    from_start = {start: None}
    from_goal = {goal: None}
    while forward and backward:
        meeting, forward = expand_visual_layer(
            graph, forward, from_start, from_goal,
            explored, steps, "Forward",
        )
        if meeting is None:
            meeting, backward = expand_visual_layer(
                reverse_graph, backward, from_goal, from_start,
                explored, steps, "Backward",
            )
        if meeting is not None:
            path = build_path(from_start, meeting)
            current = from_goal[meeting]
            while current is not None:
                path.append(current)
                current = from_goal[current]
            record_step(
                steps, "goal", meeting, [], explored, path,
                "Dono searches " + meeting + " par mil gayin",
            )
            return finish_visualization(
                "Bidirectional BFS", path, len(path) - 1, explored, steps,
            )
    return fail_visualization(
        "Bidirectional BFS", explored, steps, "No route found.",
    )
def visit_rbfs(graph, goal, path, cost, score, limit, estimates, explored, steps):
    """Record recursive best-first search and revised branch scores."""
    current = path[-1]
    explored.append(current)
    record_step(
        steps, "visit", current, [], explored, path,
        current + " visit hui | f=" + str(round(score, 3))
        + " | limit=" + str(round(limit, 3)),
    )
    if current == goal:
        return (path[:], cost), score
    successors = []
    for neighbor, weight in graph[current].items():
        if neighbor not in path:
            new_cost = cost + weight
            next_score = max(score, new_cost + estimates[neighbor])
            successors.append([next_score, new_cost, neighbor])
            record_step(
                steps, "discover", current,
                [entry[2] for entry in successors], explored, path,
                neighbor + " successor hai | f=" + str(round(next_score, 3)),
            )
    if not successors:
        return None, float("inf")
    while True:
        index = best_index(successors)
        best = successors[index]
        if best[0] == float("inf") or best[0] > limit:
            record_step(
                steps, "cutoff", current,
                [entry[2] for entry in successors], explored, path,
                "Branch exhausted hai ya uski f-value limit se bahar hai",
            )
            return None, best[0]
        alternative = float("inf")
        for other in range(len(successors)):
            if other != index:
                alternative = min(alternative, successors[other][0])
        path.append(best[2])
        found, revised = visit_rbfs(
            graph, goal, path, best[1], best[0],
            min(limit, alternative), estimates, explored, steps,
        )
        path.pop()
        best[0] = revised
        if found is not None:
            return found, revised
        record_step(
            steps, "backtrack", current,
            [entry[2] for entry in successors], explored, path,
            "Branch se wapas aaye | updated f=" + str(round(revised, 3)),
        )
def visualize_rbfs(graph, start, goal):
    """Record recursive best-first search with limits and backtracking."""
    checked = validate_search(graph, start, goal)
    if checked["status"] == "error":
        return checked
    estimates = make_heuristics(graph, goal)
    explored = []
    steps = []
    record_step(
        steps, "start", None, [start], explored, [],
        "RBFS actual cost aur heuristic ke saath start hua",
    )
    found, _ = visit_rbfs(
        graph, goal, [start], 0, estimates[start],
        float("inf"), estimates, explored, steps,
    )
    if found is not None:
        path, cost = found
        record_step(
            steps, "goal", goal, [], explored, path,
            "Destination mil gayi | road cost=" + str(cost),
        )
        return finish_visualization(
            "RBFS", path, cost, explored, steps,
        )
    return fail_visualization(
        "RBFS", explored, steps, "No route found.",
    )