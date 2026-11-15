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


if __name__ == "__main__":
    unittest.main()
