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


if __name__ == "__main__":
    unittest.main()
