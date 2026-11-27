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
        # Staff: Noor campus staff hai, uska lab access rule R6 se aata hai
        ("Staff", "Noor"),
    }


def get_rules():
    """
    Return the rules as a list of (name, premises, conclusion).
    Roman Urdu: R1 se R4 PDF ke FOL diagram ki rules hain. R5 aur R6 diagram mein nahi hain: R5 is liye
    ke form mein Databases course bhi hai, R6 is liye ke campus staff ko bhi lab access chahiye.
    "?x", "?s", "?c" variables hain.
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
        # R6 (extra, not in the diagram): Staff(x) => UsesLab(x, Lab1)
        ("R6", [("Staff", "?x")], ("UsesLab", "?x", "Lab1")),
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
    """
    Apply the rules again and again until no new fact appears.
    Returns (all_facts, how_made). how_made[fact] = (rule_name, premise_facts) for every NEW fact,
    so the answer can be explained. Bad input returns {"status": "error", "message": ...}.
    Roman Urdu: Jab tak naya fact milta rahe rules lagata rehta hai. Starting facts ko badalta nahi.
    """
    if not isinstance(facts, (set, list, tuple)) or not isinstance(rules, list):
        return {"status": "error", "message": "Invalid facts or rules."}
    try:
        all_facts = set(facts)
    except TypeError:
        return {"status": "error", "message": "Facts must be hashable tuples."}
    for fact in all_facts:
        if not isinstance(fact, tuple) or not fact or not all(
                isinstance(part, str) and not part.startswith("?") for part in fact):
            return {"status": "error", "message": "Every fact must be a non-empty tuple of text."}
    if not all(is_valid_rule(rule) for rule in rules):
        return {"status": "error", "message": "Every rule must be (name, premises, conclusion)."}
    how_made = {}
    found_new = True
    while found_new:
        found_new = False
        for name, premises, conclusion in rules:
            for bindings in find_bindings(premises, all_facts, {}):
                new_fact = apply_bindings(conclusion, bindings)
                if new_fact not in all_facts:
                    all_facts.add(new_fact)
                    how_made[new_fact] = (name, [apply_bindings(premise, bindings) for premise in premises])
                    found_new = True
    return all_facts, how_made


def explain_fact(fact, how_made, depth=0):
    """
    Explain a fact as a list of text lines (a small proof tree).
    Roman Urdu: Har line ek qadam batati hai: kaun si rule ne fact banaya, ya woh starting fact hai.
    Andar ki lines (indent ke saath) us rule ke premises ki wajah batati hain.
    """
    if not isinstance(how_made, dict) or not isinstance(fact, tuple) or depth > 20:
        return ["No explanation available."]
    padding = "  " * depth
    if fact not in how_made:
        return [padding + fact_to_text(fact) + " is a starting fact"]
    rule_name, premises = how_made[fact]
    lines = [padding + fact_to_text(fact) + " because " + rule_name + " fired"]
    for premise in premises:
        lines.extend(explain_fact(premise, how_made, depth + 1))
    return lines
