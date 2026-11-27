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


class GetDerivedFactsTests(unittest.TestCase):
    def test_derived_facts_and_fresh_copy(self):
        """Instructors come from rule R1, and changing one result does not change the next."""
        facts, how_made = lm.get_derived_facts()
        self.assertIn(("Instructor", "Dr_Khan", "AI"), facts)
        self.assertEqual(how_made[("Instructor", "Dr_Khan", "AI")][0], "R1")
        facts.add(("Student", "Fake"))
        again, _ = lm.get_derived_facts()
        self.assertNotIn(("Student", "Fake"), again)


class FindUserTests(unittest.TestCase):
    def test_spelling_is_forgiving(self):
        """Capital letters and spaces do not matter, and instructors are found too."""
        facts, _ = lm.get_derived_facts()
        self.assertEqual(lm.find_user("ali", facts), "Ali")
        self.assertEqual(lm.find_user("dr khan", facts), "Dr_Khan")
        self.assertEqual(lm.find_user("  NOOR ", facts), "Noor")

    def test_unknown_or_bad_input_gives_none(self):
        """Nothing crashes and nothing is invented."""
        facts, _ = lm.get_derived_facts()
        for name in ("Ayesha", "", "   ", None, 5, ["Ali"]):
            self.assertIsNone(lm.find_user(name, facts), name)
        self.assertIsNone(lm.find_user("Ali", None))
        self.assertIsNone(lm.find_user("Ali", []))


class UserHasRoleTests(unittest.TestCase):
    def test_roles_come_from_the_facts(self):
        """Students, derived instructors and staff are recognised; wrong or unknown roles are False."""
        facts, _ = lm.get_derived_facts()
        self.assertTrue(lm.user_has_role("Ali", "Student", facts))
        self.assertTrue(lm.user_has_role("Dr_Khan", "Instructor", facts))
        self.assertTrue(lm.user_has_role("Noor", "Staff", facts))
        self.assertFalse(lm.user_has_role("Ali", "Instructor", facts))
        self.assertFalse(lm.user_has_role("Dr_Khan", "Student", facts))
        self.assertFalse(lm.user_has_role("Ali", "Dean", facts))
        self.assertFalse(lm.user_has_role("Ali", "Student", None))


class CheckUserTests(unittest.TestCase):
    def test_registered_user_with_the_right_role_passes(self):
        """The KB spelling of the name is returned and there is no rejection."""
        facts, _ = lm.get_derived_facts()
        self.assertEqual(lm.check_user("Ali", "Student", facts), ("Ali", None))
        self.assertEqual(lm.check_user("dr khan", "Instructor", facts), ("Dr_Khan", None))

    def test_unknown_user_and_wrong_role_are_rejected_with_a_reason(self):
        """Both rejections have allowed, reason and proof, and say why."""
        facts, _ = lm.get_derived_facts()
        name, unknown = lm.check_user("Ayesha", "Student", facts)
        self.assertIsNone(name)
        self.assertIs(unknown["allowed"], False)
        self.assertIn("not in the campus records", unknown["reason"])
        name, wrong = lm.check_user("Ali", "Instructor", facts)
        self.assertIsNone(name)
        self.assertEqual(set(wrong), {"allowed", "reason", "proof"})
        self.assertIn("registered as Student, not as Instructor", wrong["reason"])
        self.assertIn("Student(Ali) is in the knowledge base", wrong["proof"])


if __name__ == "__main__":
    unittest.main()
