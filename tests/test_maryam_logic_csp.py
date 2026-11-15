"""
Tests for Member 2 code: modules/logic/knowledge_base.py and modules/csp/csp_scheduler.py.
Roman Urdu: Yeh nayi file hai (kisi ki purani test file nahi badli). Har function ke saath uske tests judte gaye hain.
Run: python -m unittest discover -v
"""
import unittest

from modules.csp import csp_scheduler as csp
from modules.logic import knowledge_base as kb
from modules.search.campus_graph import locations


class StartingFactsTests(unittest.TestCase):
    def test_returns_set_of_text_tuples(self):
        """Every starting fact is a tuple of text."""
        facts = kb.get_starting_facts()
        self.assertIsInstance(facts, set)
        for fact in facts:
            self.assertIsInstance(fact, tuple)
            self.assertTrue(all(isinstance(part, str) for part in fact))

    def test_demo_cases_exist(self):
        """The demo needs eligible, not eligible, enrolled and instructor users."""
        facts = kb.get_starting_facts()
        for fact in (("Student", "Ali"), ("Student", "Sara"), ("Enrolled", "Ali", "AI"),
                     ("Completed", "Ali", "Programming_Fundamentals"), ("Teaches", "Dr_Khan", "AI")):
            self.assertIn(fact, facts)
        self.assertNotIn(("Completed", "Sara", "Programming_Fundamentals"), facts)

    def test_each_call_gives_a_new_set(self):
        """Changing one result must not change the next result."""
        first = kb.get_starting_facts()
        first.clear()
        self.assertTrue(kb.get_starting_facts())


class RulesTests(unittest.TestCase):
    def test_rule_shape(self):
        """Every rule is (name, list of premise tuples, conclusion tuple)."""
        rules = kb.get_rules()
        self.assertIsInstance(rules, list)
        for name, premises, conclusion in rules:
            self.assertIsInstance(name, str)
            self.assertIsInstance(premises, list)
            self.assertTrue(all(isinstance(premise, tuple) for premise in premises))
            self.assertIsInstance(conclusion, tuple)

    def test_diagram_rules_are_present_and_names_unique(self):
        """R1 to R4 from the PDF diagram exist and no name is repeated."""
        names = [rule[0] for rule in kb.get_rules()]
        self.assertEqual(len(names), len(set(names)))
        for name in ("R1", "R2", "R3", "R4"):
            self.assertIn(name, names)


class FactToTextTests(unittest.TestCase):
    def test_normal_facts(self):
        """Facts are written as Predicate(arg, arg)."""
        self.assertEqual(kb.fact_to_text(("Eligible", "Ali", "AI")), "Eligible(Ali, AI)")
        self.assertEqual(kb.fact_to_text(("Student", "Ali")), "Student(Ali)")

    def test_odd_input_does_not_crash(self):
        """Wrong input is turned into text instead of raising an error."""
        self.assertEqual(kb.fact_to_text(()), "()")
        self.assertEqual(kb.fact_to_text(None), "None")


class MatchAtomTests(unittest.TestCase):
    def test_variables_get_values(self):
        """Variables are bound to the matching fact parts."""
        result = kb.match_atom(("Enrolled", "?s", "?c"), ("Enrolled", "Ali", "AI"), {})
        self.assertEqual(result, {"?s": "Ali", "?c": "AI"})

    def test_wrong_predicate_or_length_does_not_match(self):
        """A different predicate or a different length gives None."""
        self.assertIsNone(kb.match_atom(("Enrolled", "?s", "?c"), ("Teaches", "Ali", "AI"), {}))
        self.assertIsNone(kb.match_atom(("Student", "?s"), ("Student", "Ali", "AI"), {}))

    def test_bound_variable_cannot_change(self):
        """A variable that is already bound must keep its value."""
        self.assertIsNone(kb.match_atom(("Student", "?s"), ("Student", "Sara"), {"?s": "Ali"}))
        self.assertEqual(kb.match_atom(("Student", "?s"), ("Student", "Ali"), {"?s": "Ali"}), {"?s": "Ali"})

    def test_input_bindings_are_not_changed(self):
        """The bindings passed in stay untouched."""
        bindings = {}
        kb.match_atom(("Student", "?s"), ("Student", "Ali"), bindings)
        self.assertEqual(bindings, {})


class FindBindingsTests(unittest.TestCase):
    def test_two_premises_must_both_hold(self):
        """Student(s) and Completed(s, PF) is true only for students who completed PF."""
        premises = [("Student", "?s"), ("Completed", "?s", "Programming_Fundamentals")]
        found = kb.find_bindings(premises, kb.get_starting_facts(), {})
        people = sorted(bindings["?s"] for bindings in found)
        self.assertEqual(people, ["Ali", "Hamza"])

    def test_no_match_gives_empty_list(self):
        """If nothing matches the answer is an empty list."""
        self.assertEqual(kb.find_bindings([("Teaches", "Sara", "?c")], kb.get_starting_facts(), {}), [])

    def test_empty_premises_return_the_bindings(self):
        """No premises means the rule is already satisfied."""
        self.assertEqual(kb.find_bindings([], set(), {"?x": "Ali"}), [{"?x": "Ali"}])

    def test_order_is_always_the_same(self):
        """Results are in sorted order so explanations never change between runs."""
        facts = kb.get_starting_facts()
        first = kb.find_bindings([("Student", "?s")], facts, {})
        self.assertEqual([b["?s"] for b in first], sorted(b["?s"] for b in first))


class ApplyBindingsTests(unittest.TestCase):
    def test_variables_are_replaced(self):
        """Variables become values; constants stay the same."""
        atom = ("Eligible", "?s", "AI")
        self.assertEqual(kb.apply_bindings(atom, {"?s": "Ali"}), ("Eligible", "Ali", "AI"))

    def test_unbound_variable_stays(self):
        """A variable without a value is left as it is."""
        self.assertEqual(kb.apply_bindings(("Student", "?s"), {}), ("Student", "?s"))


class IsValidRuleTests(unittest.TestCase):
    def test_all_project_rules_are_valid(self):
        """The rules returned by get_rules pass the check."""
        for rule in kb.get_rules():
            self.assertTrue(kb.is_valid_rule(rule), rule[0])

    def test_bad_rules_are_rejected(self):
        """Wrong shapes and unsafe conclusions are rejected."""
        bad_rules = [
            None, "R1", ("R1", [], ("A", "x")), ("R1", [("A", "?x")]), (1, [("A", "?x")], ("B", "?x")),
            ("R1", [("A", "?x")], ("B", "?y")),          # ?y is not in the premises
            ("R1", [("A", 5)], ("B", "x")), ("R1", ["A"], ("B", "x")),
        ]
        for rule in bad_rules:
            self.assertFalse(kb.is_valid_rule(rule), rule)


class ForwardChainingTests(unittest.TestCase):
    def setUp(self):
        """Run the real rules on the real starting facts once."""
        self.start = kb.get_starting_facts()
        self.all_facts, self.how_made = kb.forward_chaining(self.start, kb.get_rules())

    def test_students_get_eligible_and_lab_access(self):
        """Ali is eligible for AI (R3) and uses the lab (R2). Sara gets neither."""
        self.assertIn(("Eligible", "Ali", "AI"), self.all_facts)
        self.assertIn(("UsesLab", "Ali", "Lab1"), self.all_facts)
        self.assertNotIn(("Eligible", "Sara", "AI"), self.all_facts)
        self.assertNotIn(("UsesLab", "Sara", "Lab1"), self.all_facts)

    def test_chain_of_two_rules(self):
        """Teaches -> Instructor (R1) -> UsesLab (R4) needs two steps."""
        self.assertIn(("Instructor", "Dr_Khan", "AI"), self.all_facts)
        self.assertIn(("UsesLab", "Dr_Khan", "Lab1"), self.all_facts)
        self.assertEqual(self.how_made[("Instructor", "Dr_Khan", "AI")][0], "R1")
        self.assertEqual(self.how_made[("UsesLab", "Dr_Khan", "Lab1")][0], "R4")

    def test_mixed_cases(self):
        """Hamza is eligible but cannot use the lab; Bilal uses the lab but is not eligible."""
        self.assertIn(("Eligible", "Hamza", "AI"), self.all_facts)
        self.assertNotIn(("UsesLab", "Hamza", "Lab1"), self.all_facts)
        self.assertIn(("UsesLab", "Bilal", "Lab1"), self.all_facts)
        self.assertNotIn(("Eligible", "Bilal", "Databases"), self.all_facts)

    def test_how_made_only_lists_new_facts(self):
        """Starting facts have no entry; every new fact has a rule and premises that are facts."""
        for fact in self.start:
            self.assertNotIn(fact, self.how_made)
        for fact, (rule_name, premises) in self.how_made.items():
            self.assertIn(fact, self.all_facts)
            self.assertTrue(all(premise in self.all_facts for premise in premises))

    def test_input_is_not_changed_and_result_is_stable(self):
        """The starting set stays the same and a second run finds nothing new."""
        self.assertEqual(self.start, kb.get_starting_facts())
        again, new_steps = kb.forward_chaining(self.all_facts, kb.get_rules())
        self.assertEqual(again, self.all_facts)
        self.assertEqual(new_steps, {})

    def test_bad_input_gives_error_dictionary(self):
        """Wrong input never crashes."""
        rules = kb.get_rules()
        bad_calls = [(None, rules), ([("Student", "Ali")], None), ("text", rules),
                     ([["Student", "Ali"]], rules), ([("Student", 5)], rules), ([()], rules),
                     ([("Student", "?x")], rules), ([("Student", "Ali")], [("R1", [], ("A", "x"))])]
        for facts, bad_rules in bad_calls:
            result = kb.forward_chaining(facts, bad_rules)
            self.assertEqual(result["status"], "error", (facts, bad_rules))

    def test_empty_facts_are_fine(self):
        """No facts means nothing can be derived."""
        self.assertEqual(kb.forward_chaining(set(), kb.get_rules()), (set(), {}))


class ExplainFactTests(unittest.TestCase):
    def setUp(self):
        """Run forward chaining once for all explanation tests."""
        self.all_facts, self.how_made = kb.forward_chaining(kb.get_starting_facts(), kb.get_rules())

    def test_two_step_proof(self):
        """UsesLab(Dr_Khan, Lab1) is explained by R4, then R1, then the starting fact."""
        lines = kb.explain_fact(("UsesLab", "Dr_Khan", "Lab1"), self.how_made)
        self.assertEqual(len(lines), 3)
        self.assertIn("R4", lines[0])
        self.assertIn("R1", lines[1])
        self.assertTrue(lines[1].startswith("  "))
        self.assertIn("starting fact", lines[2])

    def test_starting_fact(self):
        """A starting fact is explained as given."""
        lines = kb.explain_fact(("Student", "Ali"), self.how_made)
        self.assertEqual(lines, ["Student(Ali) is a starting fact"])

    def test_every_line_is_text_and_bad_input_is_safe(self):
        """The service needs a list of text lines; bad input does not crash."""
        for fact in self.how_made:
            lines = kb.explain_fact(fact, self.how_made)
            self.assertTrue(lines and all(isinstance(line, str) for line in lines))
        self.assertEqual(kb.explain_fact(None, self.how_made), ["No explanation available."])
        self.assertEqual(kb.explain_fact(("A",), None), ["No explanation available."])


class ConstraintDataTests(unittest.TestCase):
    def test_constraints_use_known_groups_and_kinds(self):
        """Every constraint names two different known groups and a known kind."""
        for group_a, group_b, kind in csp.constraints:
            self.assertIn(group_a, csp.groups)
            self.assertIn(group_b, csp.groups)
            self.assertNotEqual(group_a, group_b)
            self.assertIn(kind, ("different", "examiner", "supervisor", "precedence"))

    def test_diagram_has_nine_constraints_and_one_precedence(self):
        """Six != edges, one examiner clash, one supervisor clash and G4 before G3."""
        kinds = [kind for _, _, kind in csp.constraints]
        self.assertEqual(len(kinds), 9)
        self.assertEqual(kinds.count("different"), 6)
        self.assertEqual([c for c in csp.constraints if c[2] == "precedence"], [("G4", "G3", "precedence")])


class GetDomainTests(unittest.TestCase):
    def test_twelve_unique_slot_room_pairs(self):
        """4 slots x 3 rooms, all different."""
        domain = csp.get_domain()
        self.assertEqual(len(domain), 12)
        self.assertEqual(len(set(domain)), 12)
        for slot, room in domain:
            self.assertIn(slot, csp.slot_times)
            self.assertIn(room, csp.rooms)

    def test_rooms_are_campus_places(self):
        """Search uses the room as destination, so it must exist on the campus map."""
        for _, room in csp.get_domain():
            self.assertIn(room, locations)

    def test_each_call_gives_a_new_list(self):
        """Changing one result must not change the next."""
        first = csp.get_domain()
        first.clear()
        self.assertEqual(len(csp.get_domain()), 12)


class IsConsistentTests(unittest.TestCase):
    def test_empty_assignment_accepts_any_value(self):
        """With nothing assigned there is no conflict."""
        for value in csp.get_domain():
            self.assertTrue(csp.is_consistent("G1", value, {}))

    def test_different_slot_constraint(self):
        """G1 and G2 must have different slots."""
        assignment = {"G1": (1, "AI_Lab")}
        self.assertFalse(csp.is_consistent("G2", (1, "Exam_Hall"), assignment))
        self.assertTrue(csp.is_consistent("G2", (2, "AI_Lab"), assignment))

    def test_examiner_and_supervisor_clash(self):
        """G1-G3 (examiner) and G2-G5 (supervisor) need different slots."""
        self.assertFalse(csp.is_consistent("G3", (2, "Exam_Hall"), {"G1": (2, "AI_Lab")}))
        self.assertFalse(csp.is_consistent("G5", (3, "Exam_Hall"), {"G2": (3, "AI_Lab")}))
        self.assertTrue(csp.is_consistent("G5", (4, "AI_Lab"), {"G2": (3, "AI_Lab")}))

    def test_precedence_both_directions(self):
        """G4 must be earlier than G3, whichever of the two is placed first."""
        self.assertFalse(csp.is_consistent("G4", (3, "AI_Lab"), {"G3": (2, "Exam_Hall")}))
        self.assertTrue(csp.is_consistent("G4", (1, "AI_Lab"), {"G3": (2, "Exam_Hall")}))
        self.assertFalse(csp.is_consistent("G3", (2, "Exam_Hall"), {"G4": (3, "AI_Lab")}))
        self.assertTrue(csp.is_consistent("G3", (4, "Exam_Hall"), {"G4": (3, "AI_Lab")}))
        self.assertFalse(csp.is_consistent("G3", (3, "Exam_Hall"), {"G4": (3, "AI_Lab")}))

    def test_same_slot_and_room_is_never_allowed(self):
        """Even groups without a constraint cannot share the same slot and room."""
        assignment = {"G1": (1, "AI_Lab")}
        self.assertFalse(csp.is_consistent("G5", (1, "AI_Lab"), assignment))
        self.assertTrue(csp.is_consistent("G5", (1, "Seminar_Room"), assignment))

    def test_bad_input_returns_false(self):
        """Wrong input never crashes."""
        self.assertFalse(csp.is_consistent("G9", (1, "AI_Lab"), {}))
        self.assertFalse(csp.is_consistent("G1", (9, "AI_Lab"), {}))
        self.assertFalse(csp.is_consistent("G1", None, {}))
        self.assertFalse(csp.is_consistent("G1", (1, "AI_Lab"), None))


GOOD_SCHEDULE = {
    "G4": (1, "AI_Lab"), "G1": (2, "AI_Lab"), "G2": (3, "AI_Lab"),
    "G3": (3, "Exam_Hall"), "G5": (1, "Exam_Hall"), "G6": (2, "Exam_Hall"),
}


class CheckScheduleTests(unittest.TestCase):
    def test_correct_schedule_has_no_problems(self):
        """A hand-made correct schedule passes."""
        self.assertEqual(csp.check_schedule(GOOD_SCHEDULE), [])

    def test_each_kind_of_mistake_is_found(self):
        """Every broken rule gives at least one problem."""
        broken = [
            {**GOOD_SCHEDULE, "G2": (2, "Seminar_Room")},    # G1 and G2 same slot
            {**GOOD_SCHEDULE, "G3": (2, "Exam_Hall")},       # G1 and G3 same slot (examiner)
            {**GOOD_SCHEDULE, "G5": (3, "Seminar_Room")},    # G2 and G5 same slot (supervisor)
            {**GOOD_SCHEDULE, "G4": (4, "AI_Lab")},          # G4 not before G3
            {**GOOD_SCHEDULE, "G6": (2, "AI_Lab")},          # G1 and G6 same slot and room
        ]
        for schedule in broken:
            self.assertTrue(csp.check_schedule(schedule), schedule)

    def test_missing_or_invalid_values(self):
        """Missing groups, bad values and wrong types are reported, never raised."""
        missing = dict(GOOD_SCHEDULE)
        del missing["G6"]
        self.assertTrue(csp.check_schedule(missing))
        self.assertTrue(csp.check_schedule({**GOOD_SCHEDULE, "G1": (9, "AI_Lab")}))
        self.assertTrue(csp.check_schedule(None))


class ForwardCheckTests(unittest.TestCase):
    def setUp(self):
        """Every group starts with the full domain."""
        self.domains = {group: csp.get_domain() for group in csp.groups}

    def test_conflicting_values_are_removed(self):
        """After G1 = slot 1 in AI_Lab, G2 and G3 lose every slot-1 value, G5 only loses (1, AI_Lab)."""
        new = csp.forward_check("G1", (1, "AI_Lab"), self.domains, {})
        self.assertEqual(new["G1"], [(1, "AI_Lab")])
        self.assertTrue(all(slot != 1 for slot, _ in new["G2"]))
        self.assertTrue(all(slot != 1 for slot, _ in new["G3"]))
        self.assertNotIn((1, "AI_Lab"), new["G5"])
        self.assertIn((1, "Seminar_Room"), new["G5"])

    def test_input_domains_are_not_changed(self):
        """The original dictionary and lists stay as they were."""
        csp.forward_check("G1", (1, "AI_Lab"), self.domains, {})
        self.assertTrue(all(len(values) == 12 for values in self.domains.values()))

    def test_returns_none_when_a_domain_becomes_empty(self):
        """If G2 can only take slot 1, giving G1 slot 1 is a dead end."""
        self.domains["G2"] = [(1, "Exam_Hall")]
        self.assertIsNone(csp.forward_check("G1", (1, "AI_Lab"), self.domains, {}))

    def test_assigned_groups_are_not_touched(self):
        """Groups that already have a value keep their domain."""
        new = csp.forward_check("G1", (1, "AI_Lab"), self.domains, {"G6": (4, "AI_Lab")})
        self.assertEqual(len(new["G6"]), 12)


class ReviseTests(unittest.TestCase):
    def test_removes_values_without_support(self):
        """G2 cannot use slot 1 if G1 can only use slot 1."""
        domains = {"G1": [(1, "AI_Lab")], "G2": [(1, "Exam_Hall"), (2, "AI_Lab")]}
        self.assertTrue(csp.revise(domains, "G2", "G1"))
        self.assertEqual(domains["G2"], [(2, "AI_Lab")])

    def test_returns_false_when_nothing_is_removed(self):
        """Full domains keep every value."""
        domains = {"G1": csp.get_domain(), "G2": csp.get_domain()}
        self.assertFalse(csp.revise(domains, "G2", "G1"))
        self.assertEqual(len(domains["G2"]), 12)


class Ac3Tests(unittest.TestCase):
    def test_full_domains_stay_usable(self):
        """On the real problem AC-3 keeps every group solvable."""
        result = csp.ac3({group: csp.get_domain() for group in csp.groups})
        self.assertEqual(set(result), set(csp.groups))
        self.assertTrue(all(result[group] for group in csp.groups))

    def test_prunes_values_that_have_no_support(self):
        """G1 fixed to slot 1 removes slot 1 from G2 and from G3."""
        domains = {group: csp.get_domain() for group in csp.groups}
        domains["G1"] = [(1, "AI_Lab")]
        result = csp.ac3(domains)
        self.assertTrue(all(slot != 1 for slot, _ in result["G2"]))
        self.assertTrue(all(slot != 1 for slot, _ in result["G3"]))

    def test_returns_none_when_no_solution_exists(self):
        """Two constrained groups that can only share one slot make AC-3 fail."""
        domains = {group: csp.get_domain() for group in csp.groups}
        domains["G1"], domains["G2"] = [(1, "AI_Lab")], [(1, "Exam_Hall")]
        self.assertIsNone(csp.ac3(domains))

    def test_input_is_not_changed(self):
        """The domains passed in stay the same."""
        domains = {group: csp.get_domain() for group in csp.groups}
        domains["G1"] = [(1, "AI_Lab")]
        csp.ac3(domains)
        self.assertEqual(len(domains["G2"]), 12)


class PickGroupTests(unittest.TestCase):
    def setUp(self):
        """Every group starts with the full domain."""
        self.domains = {group: csp.get_domain() for group in csp.groups}

    def test_fewest_values_first(self):
        """The group with the smallest domain is chosen."""
        self.domains["G5"] = self.domains["G5"][:2]
        self.assertEqual(csp.pick_group({}, self.domains), "G5")

    def test_tie_goes_to_the_most_constrained_group(self):
        """G3 has four constraints, more than any other group."""
        self.assertEqual(csp.pick_group({}, self.domains), "G3")

    def test_assigned_groups_are_skipped(self):
        """A group that already has a value is never chosen again."""
        self.assertNotEqual(csp.pick_group({"G3": (2, "AI_Lab")}, self.domains), "G3")

    def test_none_when_everything_is_assigned(self):
        """No group is left to choose."""
        assigned = {group: (1, "AI_Lab") for group in csp.groups}
        self.assertIsNone(csp.pick_group(assigned, self.domains))


class BacktrackTests(unittest.TestCase):
    def test_finds_a_complete_correct_schedule(self):
        """The result has all six groups and breaks no rule."""
        result = csp.backtrack({})
        self.assertEqual(set(result), set(csp.groups))
        self.assertEqual(csp.check_schedule(result), [])

    def test_respects_given_domains(self):
        """Values outside the given domains are never used."""
        domains = {group: csp.get_domain() for group in csp.groups}
        domains["G1"] = [(4, "Seminar_Room")]
        self.assertEqual(csp.backtrack({}, domains)["G1"], (4, "Seminar_Room"))

    def test_returns_none_when_no_solution_exists(self):
        """G1 and G2 cannot both be in slot 1."""
        domains = {group: csp.get_domain() for group in csp.groups}
        domains["G1"], domains["G2"] = [(1, "AI_Lab")], [(1, "Exam_Hall")]
        self.assertIsNone(csp.backtrack({}, domains))

    def test_counts_search_effort_and_handles_bad_input(self):
        """search_stats counts nodes; a non-dictionary assignment returns None."""
        csp.search_stats["nodes"] = 0
        csp.backtrack({})
        self.assertGreater(csp.search_stats["nodes"], 0)
        self.assertIsNone(csp.backtrack(None))

    def test_partial_assignment_is_completed_without_changing_it(self):
        """A starting assignment is kept in the result."""
        start = {"G4": (1, "AI_Lab")}
        result = csp.backtrack(dict(start))
        self.assertEqual(result["G4"], (1, "AI_Lab"))
        self.assertEqual(csp.check_schedule(result), [])


class SolveScheduleTests(unittest.TestCase):
    def test_schedule_is_complete_and_correct(self):
        """Six groups, every rule satisfied."""
        schedule = csp.solve_schedule()
        self.assertEqual(set(schedule), set(csp.groups))
        self.assertEqual(csp.check_schedule(schedule), [])

    def test_same_answer_every_time(self):
        """The schedule does not change between runs."""
        self.assertEqual(csp.solve_schedule(), csp.solve_schedule())

    def test_search_stats_are_reset_and_filled(self):
        """Each solve starts counting from zero and does some work."""
        csp.search_stats["nodes"] = 999
        csp.solve_schedule()
        self.assertGreater(csp.search_stats["nodes"], 0)
        self.assertLess(csp.search_stats["nodes"], 999)


class GetScheduleTests(unittest.TestCase):
    def test_same_as_a_fresh_solve(self):
        """The saved schedule is the one solve_schedule gives."""
        self.assertEqual(csp.get_schedule(), csp.solve_schedule())

    def test_solves_only_once(self):
        """After the first call the search is not run again."""
        csp.get_schedule()
        csp.search_stats["nodes"] = 0
        csp.get_schedule()
        self.assertEqual(csp.search_stats["nodes"], 0)

    def test_returned_copy_cannot_damage_the_saved_schedule(self):
        """Changing one result does not change the next."""
        first = csp.get_schedule()
        first.clear()
        self.assertEqual(len(csp.get_schedule()), 6)


class ScheduleRequestTests(unittest.TestCase):
    def test_contract_keys_and_values(self):
        """Every group gets status ok, its own name, a real time and a campus room."""
        for group in csp.groups:
            result = csp.schedule_request({"group": group})
            self.assertEqual(set(result), {"status", "group", "time", "room"})
            self.assertEqual(result["status"], "ok")
            self.assertEqual(result["group"], group)
            self.assertIn(result["time"], csp.slot_times.values())
            self.assertIn(result["room"], locations)

    def test_all_answers_together_are_conflict_free(self):
        """Put the six answers together: no rule is broken."""
        slot_of_time = {text: slot for slot, text in csp.slot_times.items()}
        schedule = {}
        for group in csp.groups:
            result = csp.schedule_request({"group": group})
            schedule[group] = (slot_of_time[result["time"]], result["room"])
        self.assertEqual(csp.check_schedule(schedule), [])

    def test_same_group_gets_the_same_answer(self):
        """Asking twice gives the same slot."""
        self.assertEqual(csp.schedule_request({"group": "G3"}), csp.schedule_request({"group": "G3"}))

    def test_bad_requests_give_error_dictionaries(self):
        """Empty, wrong-type and unknown groups never crash."""
        for bad in (None, {}, [], "G1", {"group": ""}, {"group": "   "}, {"group": "G9"},
                    {"group": 3}, {"group": None}, {"group": "g1"}):
            self.assertEqual(csp.schedule_request(bad)["status"], "error", bad)

    def test_precedence_in_the_answers(self):
        """G4 is always scheduled earlier than G3."""
        slot_of_time = {text: slot for slot, text in csp.slot_times.items()}
        g4 = slot_of_time[csp.schedule_request({"group": "G4"})["time"]]
        g3 = slot_of_time[csp.schedule_request({"group": "G3"})["time"]]
        self.assertLess(g4, g3)


if __name__ == "__main__":
    unittest.main()
