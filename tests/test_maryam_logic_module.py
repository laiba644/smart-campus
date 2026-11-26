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


if __name__ == "__main__":
    unittest.main()
