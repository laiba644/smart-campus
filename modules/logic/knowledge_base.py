"""
Logic / Knowledge Base (Member 2).

Roman Urdu: Is file mein facts, rules aur forward chaining hai.
Fact ek tuple hota hai, jaise ("Student", "Ali"). Rule (name, premises, conclusion) hota hai.
Rule mein "?x" jaisa lafz variable hota hai jo kisi bhi naam se match ho sakta hai.
"""


def get_starting_facts():
    """
    Return the starting facts of the campus knowledge base as a set of tuples.
    Roman Urdu: Campus ke users aur unki history (completed, enrolled, teaches) ke facts.
    Har call par naya set milta hai, taake koi bahar se badal kar KB kharab na kare.
    """
    return {
        # Students
        ("Student", "Ali"), ("Student", "Sara"), ("Student", "Hamza"), ("Student", "Bilal"),
        # Course history: Ali aur Hamza ne Programming_Fundamentals complete ki hai
        ("Completed", "Ali", "Programming_Fundamentals"),
        ("Completed", "Hamza", "Programming_Fundamentals"),
        # Enrolment: Ali AI mein, Bilal Databases mein enrolled hai
        ("Enrolled", "Ali", "AI"),
        ("Enrolled", "Bilal", "Databases"),
        # Instructors (rule R1 Teaches ko Instructor bana deta hai)
        ("Teaches", "Dr_Khan", "AI"),
        ("Teaches", "Dr_Zain", "Databases"),
    }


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
