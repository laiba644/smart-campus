"""
Tests for Maryam's half of logic_module.py (who is the user?) and the Staff additions in knowledge_base.py.
Roman Urdu: Yeh alag test file hai, taake Laiba ki test file aur purani tests mein koi tabdeeli na ho.
Run: python -m unittest discover -v
"""
import unittest

from modules.logic import knowledge_base as kb
from modules.logic import logic_module as lm


class StaffFactTests(unittest.TestCase):
    def test_noor_is_a_staff_member(self):
        """The demo needs a staff user besides students and instructors."""
        self.assertIn(("Staff", "Noor"), kb.get_starting_facts())


class StaffRuleTests(unittest.TestCase):
    def test_r6_gives_staff_lab_access(self):
        """Staff(Noor) makes UsesLab(Noor, Lab1) through rule R6, and R6 is in the rule list once."""
        names = [rule[0] for rule in kb.get_rules()]
        self.assertEqual(names.count("R6"), 1)
        facts, how_made = kb.forward_chaining(kb.get_starting_facts(), kb.get_rules())
        self.assertIn(("UsesLab", "Noor", "Lab1"), facts)
        self.assertEqual(how_made[("UsesLab", "Noor", "Lab1")][0], "R6")


if __name__ == "__main__":
    unittest.main()
