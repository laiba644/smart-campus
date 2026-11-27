# Logic module: who writes what

`modules/logic/logic_module.py` is written by two people. Each person edits only
their own functions, so the two branches merge without conflicts.

## Split

| Owner | Functions | Job |
|---|---|---|
| Maryam | `get_derived_facts`, `find_user`, `user_has_role`, `check_user` | Who is the user? (the user exists and has the stated role) |
| Laiba | `check_request`, `is_eligible`, `can_use_lab`, `can_take_course`, `explain_rejection`, `check_goal` | What may the user do? (lab access, course eligibility, reasons) |

Maryam also owns `modules/logic/knowledge_base.py` (facts, rules, forward chaining).

## Contracts (these never change without telling the other person)

| Function | Input | Output |
|---|---|---|
| `get_derived_facts()` | nothing | `(all_facts, how_made)` from forward chaining |
| `find_user(user_name, facts)` | name as typed, facts | the name exactly as in the KB, or `None` |
| `user_has_role(user_name, user_role, facts)` | KB name, role, facts | `True` or `False` |
| `check_user(user_name, user_role, facts)` | name as typed, role, facts | `(name, None)` or `(None, rejection)` |
| `can_use_lab(user_name, facts)` | KB name, facts | `True` or `False` |
| `can_take_course(user_name, course, facts)` | KB name, course, facts | `True` or `False` |
| `explain_rejection(user_name, user_role, request_type, course)` | request parts | one English sentence |
| `check_goal(request, user_name, facts, how_made)` | request, KB name, facts, how_made | `{"allowed", "reason", "proof"}` |
| `check_request(request)` | request dictionary | `{"allowed", "reason", "proof"}` or an error dictionary |
| `is_eligible(user_name, course)` | name, course | `True` or `False`, or an error dictionary |

`rejection` from `check_user` is `{"allowed": False, "reason": str, "proof": list of text}`
and `check_request` returns it as it is.

## Flow of check_request

1. Check the input (unchanged from the skeleton).
2. `get_derived_facts()` runs forward chaining on fresh facts.
3. `check_user(...)` rejects an unknown user or a wrong role.
4. `check_goal(...)` decides by request type.

## Demo users

| User | Role | Facts | Lab access | Eligible |
|---|---|---|---|---|
| Ali | Student | Completed Programming_Fundamentals, Enrolled in AI | yes (R2) | AI, Databases (R3, R5) |
| Sara | Student | nothing completed | no | no |
| Hamza | Student | Completed Programming_Fundamentals, not enrolled | no | AI, Databases |
| Bilal | Student | Enrolled in Databases | yes (R2) | no |
| Dr_Khan | Instructor | Teaches AI | yes (R1 then R4) | AI only |
| Dr_Zain | Instructor | Teaches Databases | yes (R1 then R4) | Databases only |
| Noor | Staff | Staff fact | yes (R6) | no course rule |

Rules: R1 Teaches => Instructor, R2 Enrolled => UsesLab, R3 and R5 prerequisite => Eligible,
R4 Instructor => UsesLab, R6 Staff => UsesLab (R5 and R6 are extra rules, not in the PDF diagram).

## Expected results of check_request

| Request | Allowed |
|---|---|
| Ali, Student, Eligibility_Check, AI | yes |
| Sara, Student, Eligibility_Check, AI | no |
| Hamza, Student, Booking_or_Scheduling | no |
| Bilal, Student, Booking_or_Scheduling | yes |
| Dr_Khan, Instructor, Full_Service_Request | yes |
| Noor, Staff, Booking_or_Scheduling | yes |
| Ayesha, Student, Urgent_Service_Request | no (not in the campus records) |
| Ali, Instructor, Booking_or_Scheduling | no (registered as Student) |
| "dr khan", Instructor, Eligibility_Check, AI | yes (spelling is forgiving) |

## Rules for both of us

- No library imports in the logic code.
- Every function returns a value for bad input and never crashes.
- Run `python -m unittest discover` before every push.
