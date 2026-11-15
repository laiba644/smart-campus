from modules import validate_text_fields

groups = ["G1", "G2", "G3", "G4", "G5", "G6"]
slot_times = {1: "09:00 AM", 2: "10:00 AM", 3: "11:00 AM", 4: "12:00 PM"}
rooms = ["AI_Lab", "Seminar_Room", "Exam_Hall"]


# Constraints between groups, checked in pairs: (group_a, group_b, kind).
#   "different"  : the two groups need different slots        (the != edges of the CSP diagram)
#   "examiner"   : examiner clash, different slots            (G1 - G3)
#   "supervisor" : supervisor clash, different slots          (G2 - G5)
#   "precedence" : group_a needs an EARLIER slot than group_b (G4 before G3)
# Extra rule for every pair of groups: never the same slot AND the same room.
# Roman Urdu: Yeh data hai, function nahi. is_consistent aur check_schedule isi list ko use karte hain.
constraints = [
    ("G1", "G2", "different"), ("G1", "G4", "different"), ("G2", "G4", "different"),
    ("G3", "G5", "different"), ("G3", "G6", "different"), ("G5", "G6", "different"),
    ("G1", "G3", "examiner"),
    ("G2", "G5", "supervisor"),
    ("G4", "G3", "precedence"),
]


def schedule_request(request):
    """
    Give the requested group its conflict-free slot and room from the one shared timetable.
    Returns {"status": "ok", "group", "time", "room"} or {"status": "error", "message": ...}.
    Roman Urdu: Group ka naam leta hai, saaf timetable se us ka time aur room batata hai. Room campus ki jagah hai.
    """
    result = validate_text_fields(request, ["group"])
    if result["status"] == "error":
        return result
    if request["group"] not in groups:
        return {"status": "error", "message": "Unknown group."}
    schedule = get_schedule()
    if schedule is None:
        return {"status": "error", "message": "No conflict-free schedule exists."}
    slot, room = schedule[request["group"]]
    return {"status": "ok", "group": request["group"], "time": slot_times[slot], "room": room}


def get_domain():
    """
    Return every (slot, room) value a group can take: 4 slots x 3 rooms = 12 values.
    Roman Urdu: Har group ko inhi 12 jodiyon mein se ek milti hai. Har call par nayi list banti hai.
    """
    return [(slot, room) for slot in sorted(slot_times) for room in rooms]


def is_consistent(group, value, assignment):
    """
    Check if giving `value` = (slot, room) to `group` breaks a rule with the groups already in `assignment`.
    Returns True or False. Wrong input returns False.
    Roman Urdu: Do shartein dekhta hai: (1) constraints list (different/examiner/supervisor/precedence),
    (2) koi do groups ka slot AUR room dono ek jaisa na ho.
    """
    if group not in groups or not isinstance(assignment, dict) or value not in get_domain():
        return False
    slot = value[0]
    for other, other_value in assignment.items():
        if other == group:
            continue
        if other_value == value:
            return False
        other_slot = other_value[0]
        for group_a, group_b, kind in constraints:
            if (group_a, group_b) == (group, other):
                first_slot, second_slot = slot, other_slot
            elif (group_a, group_b) == (other, group):
                first_slot, second_slot = other_slot, slot
            else:
                continue
            if kind == "precedence":
                if not first_slot < second_slot:
                    return False
            elif first_slot == second_slot:
                return False
    return True


def check_schedule(schedule):
    """
    Check a COMPLETE schedule {group: (slot, room)} against every rule. Return a list of problems
    (an empty list means the schedule is correct).
    Roman Urdu: Final schedule ko dobara jaanchne ke liye; tests aur solve_schedule dono isay use karte hain.
    """
    if not isinstance(schedule, dict):
        return ["Schedule must be a dictionary."]
    domain = get_domain()
    problems = []
    for group in groups:
        if group not in schedule:
            problems.append(group + " has no slot.")
        elif schedule[group] not in domain:
            problems.append(group + " has an invalid slot or room.")
    if problems:
        return problems
    for group_a, group_b, kind in constraints:
        slot_a, slot_b = schedule[group_a][0], schedule[group_b][0]
        if kind == "precedence":
            if not slot_a < slot_b:
                problems.append(group_a + " must be in an earlier slot than " + group_b + ".")
        elif slot_a == slot_b:
            problems.append(group_a + " and " + group_b + " cannot share a slot (" + kind + ").")
    for index, group_a in enumerate(groups):
        for group_b in groups[index + 1:]:
            if schedule[group_a] == schedule[group_b]:
                problems.append(group_a + " and " + group_b + " have the same slot and room.")
    return problems


def forward_check(group, value, domains, assignment):
    """
    Give `value` to `group` and remove, from every group that has no value yet, the values that now conflict.
    Returns the new domains, or None if some group has no value left. The input domains are not changed.
    Roman Urdu: Forward checking: galti ko bohat jaldi pakad leta hai, taake backtracking bekaar raste par na jaye.
    """
    new_domains = {name: list(values) for name, values in domains.items()}
    new_domains[group] = [value]
    for other in groups:
        if other == group or other in assignment:
            continue
        new_domains[other] = [v for v in new_domains[other] if is_consistent(other, v, {group: value})]
        if not new_domains[other]:
            return None
    return new_domains


def revise(domains, group_x, group_y):
    """
    AC-3 step: remove from group_x every value that has no matching value in group_y.
    Changes `domains` in place and returns True if something was removed.
    Roman Urdu: Agar x ki koi value aisi ho jis ke saath y ki koi bhi value theek na baithe, to woh value hata do.
    """
    kept = [value_x for value_x in domains[group_x]
            if any(is_consistent(group_x, value_x, {group_y: value_y}) for value_y in domains[group_y])]
    removed = len(kept) < len(domains[group_x])
    domains[group_x] = kept
    return removed


def ac3(domains):
    """
    AC-3: make every pair of constrained groups arc consistent before searching.
    Returns new domains, or None if some domain becomes empty (no solution). The input is not changed.
    Roman Urdu: Search shuru karne se pehle hi domains se nakara values nikal deta hai.
    """
    new_domains = {name: list(values) for name, values in domains.items()}
    neighbors = {group: [] for group in groups}
    for group_a, group_b, _ in constraints:
        neighbors[group_a].append(group_b)
        neighbors[group_b].append(group_a)
    queue = [(group_x, group_y) for group_x in groups for group_y in neighbors[group_x]]
    while queue:
        group_x, group_y = queue.pop(0)
        if revise(new_domains, group_x, group_y):
            if not new_domains[group_x]:
                return None
            for neighbor in neighbors[group_x]:
                if neighbor != group_y and (neighbor, group_x) not in queue:
                    queue.append((neighbor, group_x))
    return new_domains


def pick_group(assignment, domains):
    """
    MRV: choose the unassigned group with the fewest values left. On a tie, choose the group with the most
    constraints, then the first one in the groups list. Returns None when every group is assigned.
    Roman Urdu: Sab se mushkil group pehle, kyunke us ke paas sab se kam options hain.
    """
    unassigned = [group for group in groups if group not in assignment]
    if not unassigned:
        return None

    def constraint_count(group):
        return sum(1 for group_a, group_b, _ in constraints if group in (group_a, group_b))

    return min(unassigned, key=lambda group: (len(domains[group]), -constraint_count(group), groups.index(group)))


search_stats = {"nodes": 0, "backtracks": 0}   # filled by backtrack; useful for the report


def backtrack(assignment, domains=None):
    """
    Recursive backtracking search with MRV (pick_group) and forward checking (forward_check).
    Returns a complete {group: (slot, room)} dictionary, or None if there is no solution.
    Roman Urdu: Ek group ko value do, check karo, phir agla group. Agar phans jao to wapas aa kar doosri value try karo.
    """
    if not isinstance(assignment, dict):
        return None
    if domains is None:
        domains = {group: get_domain() for group in groups}
    if len(assignment) == len(groups):
        return dict(assignment)
    group = pick_group(assignment, domains)
    for value in domains[group]:
        search_stats["nodes"] += 1
        if is_consistent(group, value, assignment):
            new_domains = forward_check(group, value, domains, assignment)
            if new_domains is not None:
                assignment[group] = value
                result = backtrack(assignment, new_domains)
                if result is not None:
                    return result
                del assignment[group]
        search_stats["backtracks"] += 1
    return None


def solve_schedule():
    """
    Solve the whole timetable once: AC-3 first, then backtracking, then a final check.
    Returns {group: (slot, room)} or None if no conflict-free schedule exists.
    Roman Urdu: Pura timetable ek hi dafa banata hai, aur aakhir mein check_schedule se dobara parakhta hai.
    """
    search_stats["nodes"] = 0
    search_stats["backtracks"] = 0
    domains = ac3({group: get_domain() for group in groups})
    if domains is None:
        return None
    schedule = backtrack({}, domains)
    if schedule is None or check_schedule(schedule):
        return None
    return schedule


_schedule_cache = {"schedule": None}


def get_schedule():
    """
    Return the timetable for all groups. It is solved only once and kept, so every group is answered
    from the same schedule. A copy is returned, so nobody can damage the saved one.
    Roman Urdu: Pehli dafa solve karta hai, phir yaad rakhta hai. Is se har group ko ek hi schedule se slot milta hai.
    """
    if _schedule_cache["schedule"] is None:
        _schedule_cache["schedule"] = solve_schedule()
    saved = _schedule_cache["schedule"]
    return dict(saved) if saved is not None else None
