from modules.search.campus_graph import campus_graph
from modules.search.comparison_algorithms import (
    bidirectional_bfs,
    dfs,
    dls,
    ids,
)
from modules.search.informed_search import greedy_best_first, rbfs
from modules.search.search_algorithms import (
    a_star,
    bfs,
    error_result,
    ucs,
    validate_search,
)


ALGORITHMS = {
    "BFS": bfs,
    "DFS": dfs,
    "DLS": dls,
    "IDS": ids,
    "UCS": ucs,
    "Bidirectional BFS": bidirectional_bfs,
    "Greedy Best-First": greedy_best_first,
    "A*": a_star,
    "RBFS": rbfs,
}

WEIGHTED_ALGORITHMS = {
    "UCS",
    "Greedy Best-First",
    "A*",
    "RBFS",
}


def format_result(name, result):
    """Format one algorithm result for the comparison table."""
    cost_unit = "edges"

    if name in WEIGHTED_ALGORITHMS:
        cost_unit = "road cost"

    row = {
        "algorithm": name,
        "status": "ok",
        "path": [],
        "cost": None,
        "cost_unit": cost_unit,
        "steps": None,
        "nodes_processed": len(result.get("explored", [])),
        "message": "",
    }

    if result.get("status") == "error":
        row["status"] = "error"
        row["message"] = result["message"]
        return row

    row["path"] = result["path"]
    row["cost"] = result["cost"]
    row["steps"] = len(result["path"]) - 1

    return row


def compare_routes(source, destination, depth_limit=3):
    """Run all nine search algorithms on the same campus locations."""
    checked = validate_search(
        campus_graph,
        source,
        destination,
    )

    if checked["status"] == "error":
        return checked

    if type(depth_limit) is not int or depth_limit < 0:
        return error_result("Depth limit must be a nonnegative integer.")

    results = []

    for name, algorithm in ALGORITHMS.items():
        if name == "DLS":
            result = algorithm(
                campus_graph,
                source,
                destination,
                depth_limit,
            )
        else:
            result = algorithm(
                campus_graph,
                source,
                destination,
            )

        results.append(format_result(name, result))

    return {
        "status": "ok",
        "source": source,
        "destination": destination,
        "depth_limit": depth_limit,
        "results": results,
    }