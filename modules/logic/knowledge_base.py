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
    """
    Return the rules as a list of (name, premises, conclusion).
    Roman Urdu: R1 se R4 PDF ke FOL diagram ki rules hain. R5 diagram mein nahi hai: sirf is liye
    ke form mein Databases course bhi hai. "?x", "?s", "?c" variables hain.
    """
    return [
        # R1: Teaches(x, c) => Instructor(x, c)
        ("R1", [("Teaches", "?x", "?c")], ("Instructor", "?x", "?c")),
        # R2: Enrolled(s, c) => UsesLab(s, Lab1)
        ("R2", [("Enrolled", "?s", "?c")], ("UsesLab", "?s", "Lab1")),
        # R3: Student(s) and Completed(s, Programming_Fundamentals) => Eligible(s, AI)
        ("R3", [("Student", "?s"), ("Completed", "?s", "Programming_Fundamentals")],
         ("Eligible", "?s", "AI")),
        # R4: Instructor(x, c) => UsesLab(x, Lab1)
        ("R4", [("Instructor", "?x", "?c")], ("UsesLab", "?x", "Lab1")),
        # R5 (extra, not in the diagram): same prerequisite for the Databases course
        ("R5", [("Student", "?s"), ("Completed", "?s", "Programming_Fundamentals")],
         ("Eligible", "?s", "Databases")),
    ]


def fact_to_text(fact):
    """
    Turn a fact tuple into readable text, e.g. ("Eligible", "Ali", "AI") -> "Eligible(Ali, AI)".
    Roman Urdu: Proof aur reason likhne ke liye fact ko insani zaban mein badalta hai.
    """
    if not isinstance(fact, tuple) or not fact:
        return str(fact)
    return fact[0] + "(" + ", ".join(str(part) for part in fact[1:]) + ")"


def match_atom(pattern, fact, bindings):
    """
    Match one rule pattern with one fact. Return the updated bindings dictionary, or None.
    Roman Urdu: Pattern ("Enrolled", "?s", "?c") aur fact ("Enrolled", "Ali", "AI") match hon to
    {"?s": "Ali", "?c": "AI"} milta hai. Pehle se bandha variable badal nahi sakta.
    """
    if len(pattern) != len(fact):
        return None
    new_bindings = dict(bindings)
    for pattern_part, fact_part in zip(pattern, fact):
        if pattern_part.startswith("?"):
            if new_bindings.get(pattern_part, fact_part) != fact_part:
                return None
            new_bindings[pattern_part] = fact_part
        elif pattern_part != fact_part:
            return None
    return new_bindings


def find_bindings(premises, facts, bindings):
    """
    Return every bindings dictionary that makes ALL premises true for the given facts.
    Roman Urdu: Rule ki saari shartein ek saath poori karne wale variable-values dhoondta hai
    (backtracking se). Facts sorted order mein dekhe jate hain, is liye natija hamesha ek jaisa aata hai.
    """
    if not premises:
        return [bindings]
    found = []
    for fact in sorted(facts):
        new_bindings = match_atom(premises[0], fact, bindings)
        if new_bindings is not None:
            found.extend(find_bindings(premises[1:], facts, new_bindings))
    return found


def apply_bindings(atom, bindings):
    """
    Replace the variables of an atom with their values from bindings.
    Roman Urdu: ("Eligible", "?s", "AI") aur {"?s": "Ali"} se ("Eligible", "Ali", "AI") banata hai.
    """
    return tuple(bindings.get(part, part) for part in atom)


def is_valid_rule(rule):
    """
    Check that a rule is (name, list of premise tuples, conclusion tuple) and that every variable
    of the conclusion also appears in the premises.
    Roman Urdu: Galat rule ko forward chaining se pehle pakad leta hai, taake program crash na ho.
    """
    if not isinstance(rule, (tuple, list)) or len(rule) != 3:
        return False
    name, premises, conclusion = rule
    if not isinstance(name, str) or not isinstance(premises, list) or not premises:
        return False
    atoms = premises + [conclusion]
    for atom in atoms:
        if not isinstance(atom, tuple) or not atom or not all(isinstance(part, str) for part in atom):
            return False
    premise_variables = {part for atom in premises for part in atom if part.startswith("?")}
    return all(part in premise_variables for part in conclusion if part.startswith("?"))


def forward_chaining(facts, rules):
    """OWNER Member 2. TODO: apply the rules until nothing new is found. Return all facts and how each new fact was made."""
    if not isinstance(facts, (set, list, tuple)) or not isinstance(rules, list):
        return {"status": "error", "message": "Invalid facts or rules."}
    try:
        return set(facts), {}
    except TypeError:
        return {"status": "error", "message": "Facts must be hashable tuples."}
