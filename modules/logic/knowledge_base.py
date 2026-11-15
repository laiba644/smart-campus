def get_starting_facts():
    """OWNER Member 2. TODO: return the starting facts as a set of tuples, like ("Student", "Ali")."""
    return set()


def get_rules():
    """OWNER Member 2. TODO: return the rules as (name, premises, conclusion) using the FOL diagram."""
    return []


def forward_chaining(facts, rules):
    """OWNER Member 2. TODO: apply the rules until nothing new is found. Return all facts and how each new fact was made."""
    if not isinstance(facts, (set, list, tuple)) or not isinstance(rules, list):
        return {"status": "error", "message": "Invalid facts or rules."}
    try:
        return set(facts), {}
    except TypeError:
        return {"status": "error", "message": "Facts must be hashable tuples."}
