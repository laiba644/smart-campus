"""
AIMA cross-check tests: our Search, Logic and CSP modules must agree with AIMA-Python.

Run:  python -m unittest tests.test_aima_crosscheck -v
Roman Urdu: Agar AIMA ki dependencies install na hon to yeh tests skip ho jate hain, fail nahi.
"""

import unittest

from services.aima_bridge import load_aima

AIMA = load_aima()


@unittest.skipIf(AIMA["status"] == "error", AIMA.get("message", ""))
class AimaCrossCheckTests(unittest.TestCase):
    """Compare every classical AI module with its AIMA textbook version."""

    def test_search_matches_aima_on_every_pair(self):
        """BFS edge count, UCS cost and A* cost must equal AIMA for all 169 location pairs."""
        from services.aima_verification import check_search
        result = check_search()
        self.assertEqual(result["checked"], 13 * 13 * 3)
        self.assertEqual(result["failures"], [])

    def test_forward_chaining_matches_aima_fol_fc_ask(self):
        """Our derived facts and every permission answer must equal AIMA FolKB."""
        from services.aima_verification import check_logic
        result = check_logic()
        self.assertEqual(result["failures"], [])
        self.assertTrue(result["passed"])

    def test_csp_schedules_are_valid_in_both_solvers(self):
        """Our schedule has zero AIMA conflicts and AIMA's schedule passes our check_schedule."""
        from services.aima_verification import check_csp
        result = check_csp()
        self.assertEqual(result["failures"], [])

    def test_rule_translation_to_aima_syntax(self):
        """Our ?variables become lowercase AIMA variables and constants stay capitalised."""
        from services.aima_verification import rule_to_aima_text
        rule = ("R3", [("Student", "?s"), ("Completed", "?s", "Programming_Fundamentals")],
                ("Eligible", "?s", "AI"))
        self.assertEqual(rule_to_aima_text(rule),
                         "(Student(s) & Completed(s, Programming_Fundamentals)) ==> Eligible(s, AI)")

    def test_aima_detects_a_wrong_constraint(self):
        """The AIMA CSP must report a conflict for two groups in the same slot and room."""
        from services.aima_verification import campus_constraint
        self.assertFalse(campus_constraint("G1", (1, "AI_Lab"), "G6", (1, "AI_Lab")))
        self.assertFalse(campus_constraint("G4", (3, "AI_Lab"), "G3", (2, "Exam_Hall")))
        self.assertTrue(campus_constraint("G4", (1, "AI_Lab"), "G3", (2, "AI_Lab")))


if __name__ == "__main__":
    unittest.main()
