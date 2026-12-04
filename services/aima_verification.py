"""
AIMA cross-check: run the same campus problems through AIMA-Python and compare with our own modules.

Roman Urdu: Hamare Search, Logic aur CSP modules manually likhe gaye hain. Yeh file wahi problems
AIMA ke textbook algorithms (breadth_first_graph_search, uniform_cost_search, astar_search, FolKB +
fol_fc_ask / fol_bc_ask, CSP + backtracking_search + AC3) se hal karti hai aur dono jawab milati hai.
Har check ek dictionary deta hai: name, passed, checked, failures (list of text).
"""

from modules.csp import csp_scheduler as our_csp
from modules.logic import knowledge_base as kb
from modules.logic.logic_module import can_take_course, can_use_lab
from modules.search.campus_graph import campus_graph, locations, roads
from modules.search.heuristics import make_heuristics
from modules.search.search_algorithms import a_star, bfs, ucs
from services.aima_bridge import load_aima

COST_TOLERANCE = 1e-9


def make_check(name, checked, failures, details=None):
    """
    Build one standard check result.
    Roman Urdu: Har test ka natija isi shakal mein aata hai, taake CLI aur unittest dono asani se parh saken.
    """
    return {
        "name": name,
        "passed": not failures,
        "checked": checked,
        "failures": failures,
        "details": details or [],
    }


# -----------------------------------------------------------------------------
# Search: our BFS / UCS / A* vs AIMA breadth_first_graph_search / uniform_cost_search / astar_search
# -----------------------------------------------------------------------------


def build_aima_graph(aima_search):
    """
    Build AIMA's UndirectedGraph from the same campus roads and coordinates.
    Roman Urdu: Wahi 13 jagahen aur 19 roads, bas AIMA ki Graph class mein.
    """
    graph_dict = {}
    for place_a, place_b, distance in roads:
        graph_dict.setdefault(place_a, {})[place_b] = distance
    graph = aima_search.UndirectedGraph(graph_dict)
    graph.locations = dict(locations)
    return graph


def make_aima_problem(aima_search, graph, start, goal):
    """
    Create an AIMA GraphProblem whose heuristic is OUR admissible heuristic.
    Roman Urdu: AIMA ka default h() seedha coordinate distance leta hai jo is map par admissible nahi
    (Science_Block -> AI_Lab road 1 hai magar faasla 2.24 hai). Is liye dono taraf ek hi heuristic use hoti hai.
    """
    estimates = make_heuristics(campus_graph, goal)

    class CampusProblem(aima_search.GraphProblem):
        """AIMA GraphProblem with the project's scaled straight-line heuristic."""

        def h(self, node):
            """Return the remaining-cost estimate for a node or a state name."""
            state = node if isinstance(node, str) else node.state
            return estimates[state]

    return CampusProblem(start, goal, graph)


def path_cost_in_graph(graph, path):
    """
    Add the AIMA graph road weights along a path. Returns None if a step is not a real road.
    Roman Urdu: Hamara path AIMA ke graph mein bhi sahi road hona chahiye.
    """
    total = 0
    for place_a, place_b in zip(path, path[1:]):
        weight = graph.get(place_a, place_b)
        if weight is None:
            return None
        total += weight
    return total


def check_search():
    """
    Compare our BFS, UCS and A* with AIMA on EVERY (source, destination) pair of the campus map.
    BFS: same number of edges. UCS and A*: same optimal road cost. Every path must use real roads.
    Roman Urdu: 13 x 13 = 169 jodiyan, har jodi par 3 algorithms = 507 comparisons.
    """
    aima = load_aima()
    if aima["status"] == "error":
        return make_check("Search vs AIMA", 0, [aima["message"]])
    aima_search = aima["search"]
    graph = build_aima_graph(aima_search)
    failures = []
    checked = 0
    for start in sorted(locations):
        for goal in sorted(locations):
            problem = make_aima_problem(aima_search, graph, start, goal)

            ours = bfs(campus_graph, start, goal)
            node = aima_search.breadth_first_graph_search(problem)
            checked += 1
            if node is None or ours.get("status") == "error":
                failures.append("BFS " + start + "->" + goal + ": no route")
            elif len(ours["path"]) - 1 != len(node.solution()):
                failures.append("BFS " + start + "->" + goal + ": ours " + str(len(ours["path"]) - 1)
                                + " edges, AIMA " + str(len(node.solution())) + " edges")
            elif path_cost_in_graph(graph, ours["path"]) is None:
                failures.append("BFS " + start + "->" + goal + ": path uses a missing road")

            for label, our_function, aima_function in (
                    ("UCS", ucs, lambda p: aima_search.uniform_cost_search(p)),
                    ("A*", a_star, lambda p: aima_search.astar_search(p))):
                problem = make_aima_problem(aima_search, graph, start, goal)
                ours = our_function(campus_graph, start, goal)
                node = aima_function(problem)
                checked += 1
                if node is None or ours.get("status") == "error":
                    failures.append(label + " " + start + "->" + goal + ": no route")
                    continue
                real_cost = path_cost_in_graph(graph, ours["path"])
                if real_cost is None or abs(real_cost - ours["cost"]) > COST_TOLERANCE:
                    failures.append(label + " " + start + "->" + goal + ": reported cost does not match path")
                elif abs(ours["cost"] - node.path_cost) > COST_TOLERANCE:
                    failures.append(label + " " + start + "->" + goal + ": ours " + str(ours["cost"])
                                    + ", AIMA " + str(node.path_cost))

    sample = []
    for start, goal in (("Hostel", "AI_Lab"), ("Main_Gate", "Seminar_Room"), ("Bus_Stop", "Library")):
        problem = make_aima_problem(aima_search, graph, start, goal)
        aima_node = aima_search.astar_search(problem)
        our_result = a_star(campus_graph, start, goal)
        sample.append(start + " -> " + goal + " | ours A*: " + " -> ".join(our_result["path"])
                      + " (cost " + str(our_result["cost"]) + ") | AIMA A*: "
                      + " -> ".join([start] + aima_node.solution()) + " (cost " + str(aima_node.path_cost) + ")")
    return make_check("Search (BFS / UCS / A*) vs AIMA", checked, failures, sample)


# -----------------------------------------------------------------------------
# Logic: our forward chaining vs AIMA FolKB with fol_fc_ask and fol_bc_ask
# -----------------------------------------------------------------------------


def atom_to_aima_text(atom):
    """
    Turn our tuple atom into AIMA expression text: ("Eligible", "?s", "AI") -> "Eligible(s, AI)".
    Roman Urdu: AIMA mein chhote harf se shuru hone wala lafz variable hota hai, is liye "?s" -> "s".
    """
    parts = [part[1:].lower() if part.startswith("?") else part for part in atom[1:]]
    return atom[0] + "(" + ", ".join(parts) + ")"


def rule_to_aima_text(rule):
    """
    Turn our rule (name, premises, conclusion) into an AIMA definite clause "(A & B) ==> C".
    Roman Urdu: R3 jaisi rule "(Student(s) & Completed(s, Programming_Fundamentals)) ==> Eligible(s, AI)" ban jati hai.
    """
    _, premises, conclusion = rule
    left = " & ".join(atom_to_aima_text(premise) for premise in premises)
    return "(" + left + ") ==> " + atom_to_aima_text(conclusion)


def build_aima_kb(aima_logic):
    """
    Build an AIMA FolKB with the same starting facts and rules as our knowledge base.
    Roman Urdu: Har dafa nayi KB banti hai kyunke fol_fc_ask naye facts KB mein add kar deta hai.
    """
    clauses = [aima_logic.expr(atom_to_aima_text(fact)) for fact in sorted(kb.get_starting_facts())]
    clauses += [aima_logic.expr(rule_to_aima_text(rule)) for rule in kb.get_rules()]
    return aima_logic.FolKB(clauses)


def aima_expr_to_tuple(expression):
    """
    Turn an AIMA Expr like Eligible(Ali, AI) back into our tuple ("Eligible", "Ali", "AI").
    """
    return (str(expression.op),) + tuple(str(arg) for arg in expression.args)


def aima_forward_chaining_facts(aima_logic):
    """
    Run AIMA fol_fc_ask until nothing new is derived and return every fact as our tuples.
    Roman Urdu: fol_fc_ask naye facts KB.clauses mein daal deta hai; aakhir mein saare atomic clauses utha lete hain.
    """
    aima_kb = build_aima_kb(aima_logic)
    for _ in aima_logic.fol_fc_ask(aima_kb, aima_logic.expr("NeverTrue(x)")):
        pass
    facts = set()
    for clause in aima_kb.clauses:
        if clause.op != "==>":
            facts.add(aima_expr_to_tuple(clause))
    return facts


def aima_proves(aima_logic, aima_kb, atom):
    """
    Ask AIMA's backward chaining (fol_bc_ask) whether a ground atom can be proved.
    """
    query = aima_logic.expr(atom_to_aima_text(atom))
    for _ in aima_logic.fol_bc_ask(aima_kb, query):
        return True
    return False


def check_logic():
    """
    Compare our knowledge base with AIMA in two ways:
    1. Forward chaining: our derived fact set must equal AIMA fol_fc_ask's derived fact set.
    2. Backward chaining: for every user, course and lab question, our permission answer must
       equal what AIMA fol_bc_ask can prove.
    Roman Urdu: Dono taraf bilkul ek jaise facts aur ek jaise faisle aane chahiye.
    """
    aima = load_aima()
    if aima["status"] == "error":
        return make_check("Logic / KB vs AIMA", 0, [aima["message"]])
    aima_logic = aima["logic"]
    failures = []
    checked = 0

    our_facts, _ = kb.forward_chaining(kb.get_starting_facts(), kb.get_rules())
    aima_facts = aima_forward_chaining_facts(aima_logic)
    checked += 1
    for fact in sorted(our_facts - aima_facts):
        failures.append("Only ours derived " + kb.fact_to_text(fact))
    for fact in sorted(aima_facts - our_facts):
        failures.append("Only AIMA derived " + kb.fact_to_text(fact))

    aima_kb = build_aima_kb(aima_logic)
    users = sorted({fact[1] for fact in kb.get_starting_facts()})
    courses = ["AI", "Databases"]
    details = []
    for user in users:
        for course in courses:
            checked += 1
            ours = can_take_course(user, course, our_facts)
            theirs = (aima_proves(aima_logic, aima_kb, ("Eligible", user, course))
                      or aima_proves(aima_logic, aima_kb, ("Instructor", user, course)))
            if ours != theirs:
                failures.append("Course " + course + " for " + user + ": ours " + str(ours) + ", AIMA " + str(theirs))
        checked += 1
        ours_lab = can_use_lab(user, our_facts)
        theirs_lab = aima_proves(aima_logic, aima_kb, ("UsesLab", user, "Lab1"))
        if ours_lab != theirs_lab:
            failures.append("Lab1 for " + user + ": ours " + str(ours_lab) + ", AIMA " + str(theirs_lab))
        details.append(user + ": Lab1=" + ("yes" if theirs_lab else "no") + ", AI="
                       + ("yes" if can_take_course(user, "AI", our_facts) else "no") + ", Databases="
                       + ("yes" if can_take_course(user, "Databases", our_facts) else "no"))
    details.insert(0, "Derived facts: ours " + str(len(our_facts)) + ", AIMA " + str(len(aima_facts)))
    return make_check("Logic / KB (forward + backward chaining) vs AIMA", checked, failures, details)


# -----------------------------------------------------------------------------
# CSP: our AC-3 + MRV + forward-checking scheduler vs AIMA CSP + backtracking_search
# -----------------------------------------------------------------------------


def campus_constraint(group_a, value_a, group_b, value_b):
    """
    AIMA-style binary constraint f(A, a, B, b) built from our constraint list.
    Roman Urdu: Do groups ka slot+room same nahi ho sakta, aur constraints list ki shartein bhi lagti hain.
    """
    if value_a == value_b:
        return False
    for first, second, kind in our_csp.constraints:
        if (first, second) == (group_a, group_b):
            slot_first, slot_second = value_a[0], value_b[0]
        elif (first, second) == (group_b, group_a):
            slot_first, slot_second = value_b[0], value_a[0]
        else:
            continue
        if kind == "precedence":
            if not slot_first < slot_second:
                return False
        elif slot_first == slot_second:
            return False
    return True


def build_aima_csp(aima_csp):
    """
    Build an AIMA CSP with the same groups, (slot, room) domains and constraints.
    Every pair of groups are neighbours, because no two groups may share the same slot AND room.
    """
    variables = list(our_csp.groups)
    domains = {group: our_csp.get_domain() for group in variables}
    neighbors = {group: [other for other in variables if other != group] for group in variables}
    return aima_csp.CSP(variables, domains, neighbors, campus_constraint)


def check_csp():
    """
    Compare the schedulers:
    1. AIMA AC3 and our ac3 must agree that the problem is consistent.
    2. AIMA backtracking_search (MRV + forward checking) must find a schedule.
    3. Our schedule must have zero conflicts in AIMA's CSP, and AIMA's schedule must pass our check_schedule.
    Roman Urdu: CSP ke kai sahi jawab ho sakte hain, is liye exact same schedule nahi, balke
    "dono ek doosre ke rules par bhi sahi hain" check kiya jata hai.
    """
    aima = load_aima()
    if aima["status"] == "error":
        return make_check("CSP vs AIMA", 0, [aima["message"]])
    aima_csp = aima["csp"]
    failures = []
    checked = 0

    problem = build_aima_csp(aima_csp)
    consistent, _ = aima_csp.AC3(problem)
    ours_ac3 = our_csp.ac3({group: our_csp.get_domain() for group in our_csp.groups})
    checked += 1
    if consistent != (ours_ac3 is not None):
        failures.append("AC-3 disagrees: AIMA " + str(consistent) + ", ours " + str(ours_ac3 is not None))

    problem = build_aima_csp(aima_csp)
    aima_schedule = aima_csp.backtracking_search(
        problem, select_unassigned_variable=aima_csp.mrv, inference=aima_csp.forward_checking)
    our_schedule = our_csp.get_schedule()
    checked += 1
    if aima_schedule is None or our_schedule is None:
        failures.append("A schedule was not found (AIMA " + str(aima_schedule is not None)
                        + ", ours " + str(our_schedule is not None) + ")")
        return make_check("CSP Scheduler vs AIMA", checked, failures)

    checked += 1
    for group in our_csp.groups:
        conflicts = problem.nconflicts(group, our_schedule[group], our_schedule)
        if conflicts:
            failures.append("Our " + group + " breaks " + str(conflicts) + " AIMA constraint(s)")
    checked += 1
    for problem_text in our_csp.check_schedule(dict(aima_schedule)):
        failures.append("AIMA schedule fails our rules: " + problem_text)

    details = []
    for group in our_csp.groups:
        slot, room = our_schedule[group]
        aima_slot, aima_room = aima_schedule[group]
        details.append(group + " | ours: " + our_csp.slot_times[slot] + " " + room
                       + " | AIMA: " + our_csp.slot_times[aima_slot] + " " + aima_room)
    return make_check("CSP Scheduler (AC-3 + backtracking) vs AIMA", checked, failures, details)


def run_all_checks():
    """
    Run every AIMA cross-check and return {"passed": bool, "checks": [...]}.
    Roman Urdu: CLI ka "AIMA testing" option aur unittest dono yahi function chalate hain.
    """
    checks = [check_search(), check_logic(), check_csp()]
    return {"passed": all(check["passed"] for check in checks), "checks": checks}
