from modules.search.campus_graph import locations


def straight_distance(first, second):
    """Calculate straight-line distance between two coordinates."""
    dx = first[0] - second[0]
    dy = first[1] - second[1]

    return (dx * dx + dy * dy) ** 0.5


def make_heuristics(graph, goal):
    """Build safe remaining-cost estimates for a validated graph."""
    estimates = {
        place: 0 for place in graph
    }

    for place in graph:
        if place not in locations:
            return estimates

    scale = 1.0

    for place, neighbors in graph.items():
        for neighbor, weight in neighbors.items():
            length = straight_distance(
                locations[place],
                locations[neighbor],
            )

            if length > 0:
                ratio = weight / length

                if ratio < scale:
                    scale = ratio

    for place in graph:
        estimates[place] = scale * straight_distance(
            locations[place],
            locations[goal],
        )

    return estimates