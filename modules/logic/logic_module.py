from modules import validate_text_fields
from modules.logic import knowledge_base as kb

# =============================================================================
# This file is written by two people. Edit only your own functions, so the two
# branches can be merged without conflicts. Contracts: docs/LOGIC_MODULE_SPLIT.md
#   Laiba  : check_request, is_eligible, can_use_lab, can_take_course,
#            explain_rejection, check_goal
#   Maryam : get_derived_facts, find_user, user_has_role, check_user
# =============================================================================


# -----------------------------------------------------------------------------
# LAIBA: the two public functions (contracts unchanged)
# -----------------------------------------------------------------------------


def check_request(request):
    """Validate a request and check user identity and goal permissions."""
    result = validate_text_fields(
        request,
        ["user_name", "user_role", "request_type"],
    )
    if result["status"] == "error":
        return result
    if request["user_role"] not in ROLE_NAMES:
        return {
            "status": "error",
            "message": "Unknown role.",
        }
    supported = (
        "Eligibility_Check",
        "Booking_or_Scheduling",
        "Urgent_Service_Request",
        "Full_Service_Request",
    )
    if request["request_type"] not in supported:
        return {
            "status": "error",
            "message": "Unsupported logic request type.",
        }
    if request["request_type"] == "Eligibility_Check":
        result = validate_text_fields(request, ["course"])
        if result["status"] == "error":
            return result
    derived = get_derived_facts()
    if isinstance(derived, dict):
        return derived
    facts, how_made = derived
    user_name, rejection = check_user(
        request["user_name"],
        request["user_role"],
        facts,
    )
    if rejection is not None:
        return rejection
    return check_goal(request, user_name, facts, how_made)


def is_eligible(user_name, course):
    """Check course permission using fresh facts and the canonical user name."""
    result = validate_text_fields(
        {
            "user_name": user_name,
            "course": course,
        },
        ["user_name", "course"],
    )

    if result["status"] == "error":
        return result
    facts, _ = get_derived_facts()
    name = find_user(user_name, facts)
    if name is None:
        return False
    return can_take_course(name, course, facts)

# -----------------------------------------------------------------------------
# MARYAM: who is the user?  (the user exists and has the stated role)
# -----------------------------------------------------------------------------


def get_derived_facts():
    """
    Run forward chaining on the starting facts and rules. Returns (all_facts, how_made).
    Roman Urdu: Har request ke liye taaza facts banata hai, taake koi purani request ka asar na rahe.
    """
    return kb.forward_chaining(kb.get_starting_facts(), kb.get_rules())


ROLE_NAMES = ("Student", "Instructor", "Staff")


def find_user(user_name, facts):
    """
    Return the user's name exactly as written in the knowledge base, or None if there is no such user.
    Capital/small letters are ignored and a space counts as "_" ("dr khan" finds "Dr_Khan").
    Pass the facts from get_derived_facts, so instructors (derived by rule R1) are found too.
    Roman Urdu: Form mein "dr khan" likha ho to bhi KB wala naam "Dr_Khan" milta hai.
    """
    if not isinstance(user_name, str) or not user_name.strip() or not isinstance(facts, (set, list, tuple)):
        return None
    wanted = user_name.strip().replace(" ", "_").lower()
    found = {fact[1] for fact in facts
             if isinstance(fact, tuple) and len(fact) >= 2 and fact[0] in ROLE_NAMES and fact[1].lower() == wanted}
    return min(found) if found else None


def user_has_role(user_name, user_role, facts):
    """
    Return True if the facts say that this user has this role (Student, Instructor or Staff).
    Use the name returned by find_user. An instructor is a user with a derived ("Instructor", name, course) fact.
    Roman Urdu: Role ka saboot facts mein dhoondta hai; Instructor ka saboot rule R1 se bana fact hai.
    """
    if user_role not in ROLE_NAMES or not isinstance(facts, (set, list, tuple)):
        return False
    return any(isinstance(fact, tuple) and len(fact) >= 2 and fact[0] == user_role and fact[1] == user_name
               for fact in facts)


def check_user(user_name, user_role, facts):
    """
    Check that the user exists and has the stated role.
    Returns (canonical_name, None) when all is fine, or (None, rejection) where rejection is
    {"allowed": False, "reason": ..., "proof": [...]} and can be returned by check_request as it is.
    Roman Urdu: Pehle dekhta hai user maujood hai, phir role sahi hai ya nahi. Galat ho to wajah ke saath reject.
    """
    name = find_user(user_name, facts)
    if name is None:
        return None, {"allowed": False, "reason": str(user_name) + " is not in the campus records.",
                      "proof": ["No Student, Instructor or Staff fact exists for " + str(user_name) + "."]}
    if not user_has_role(name, user_role, facts):
        roles = [role for role in ROLE_NAMES if user_has_role(name, role, facts)]
        proof = sorted(kb.fact_to_text(fact) + " is in the knowledge base" for fact in facts
                       if isinstance(fact, tuple) and len(fact) >= 2 and fact[0] in roles and fact[1] == name)
        return None, {"allowed": False,
                      "reason": name + " is registered as " + " and ".join(roles) + ", not as " + str(user_role) + ".",
                      "proof": proof}
    return name, None



# LAIBA: what may the user do?  (lab access, course eligibility, reasons)



def can_use_lab(user_name, facts):
    """Return whether the facts prove access to Lab1."""
    if not isinstance(user_name, str) or not user_name.strip():
        return False
    if not isinstance(facts, (set, list, tuple)):
        return False

    return ("UsesLab", user_name, "Lab1") in facts
def can_take_course(user_name, course, facts):
    """Return whether the user is eligible for or teaches the course."""
    if not isinstance(user_name, str) or not user_name.strip():
        return False
    if not isinstance(course, str) or not course.strip():
        return False
    if not isinstance(facts, (set, list, tuple)):
        return False
    eligible = ("Eligible", user_name, course) in facts
    instructor = ("Instructor", user_name, course) in facts
    return eligible or instructor

def explain_rejection(user_name, user_role, request_type, course):
    """Return a clear rejection explanation without assuming missing facts."""
    if not isinstance(user_name, str) or not user_name.strip():
        return "A valid user name is required."
    if not isinstance(user_role, str) or user_role not in ROLE_NAMES:
        return "The selected user role is not supported."
    supported = (
        "Eligibility_Check",
        "Booking_or_Scheduling",
        "Urgent_Service_Request",
        "Full_Service_Request",
    )
    if not isinstance(request_type, str) or request_type not in supported:
        return "The selected request type is not supported."
    name = user_name.strip()
    if request_type == "Eligibility_Check":
        if not isinstance(course, str) or not course.strip():
            return "A valid course name is required."
        return (
            "Course permission for " + name + " in " + course.strip()
            + " could not be proved from eligibility or instructor facts."
        )
    return (
        "Lab1 access for " + name
        + " could not be proved from the knowledge base."
    )

def check_goal(request, user_name, facts, how_made):
    """Decide the requested permission and return its supporting proof."""
    if not isinstance(request, dict):
        return {
            "allowed": False,
            "reason": "Request must be a dictionary.",
            "proof": [],
        }
    if not isinstance(user_name, str) or not user_name.strip():
        return {
            "allowed": False,
            "reason": "A valid user name is required.",
            "proof": [],
        }
    if not isinstance(facts, (set, list, tuple)) or not isinstance(how_made, dict):
        return {
            "allowed": False,
            "reason": "Invalid knowledge base data.",
            "proof": [],
        }
    request_type = request.get("request_type")
    user_role = request.get("user_role")
    course = request.get("course")
    supported = (
        "Eligibility_Check",
        "Booking_or_Scheduling",
        "Urgent_Service_Request",
        "Full_Service_Request",
    )
    if not isinstance(request_type, str) or request_type not in supported:
        return {
            "allowed": False,
            "reason": "The selected request type is not supported.",
            "proof": [],
        }
    if request_type == "Eligibility_Check":
        allowed = can_take_course(user_name, course, facts)
        fact = None
        if allowed:
            fact = ("Eligible", user_name, course)
            if fact not in facts:
                fact = ("Instructor", user_name, course)
        reason = "Course permission granted."
    else:
        allowed = can_use_lab(user_name, facts)
        fact = ("UsesLab", user_name, "Lab1")
        reason = "Lab access granted."
    if not allowed:
        return {
            "allowed": False,
            "reason": explain_rejection(
                user_name, user_role, request_type, course
            ),
            "proof": ["The required permission could not be proved from the available facts."],
        }
    return {
        "allowed": True,
        "reason": reason,
        "proof": kb.explain_fact(fact, how_made),
    }
