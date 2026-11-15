# Member 2: Logic / Knowledge Base and CSP Scheduler (35 marks)

## What these modules do
- **Logic / KB** is the rule-based gatekeeper. It decides if a request is allowed (role, eligibility, lab access). If it says no, the system stops and explains why.
- **CSP Scheduler** gives groups a conflict-free slot and room. It runs only after logic allows the request.

Used by: Eligibility_Check, Booking_or_Scheduling, Urgent_Service_Request, Full_Service_Request (logic); Booking_or_Scheduling and Full_Service_Request (CSP).

## Your files
| File | What to do |
|---|---|
| `modules/logic/knowledge_base.py` | Facts, rules, forward chaining |
| `modules/logic/logic_module.py` | `check_request` and `is_eligible` |
| `modules/csp/csp_scheduler.py` | Backtracking scheduler. `groups`, `slot_times`, `rooms` are already defined. |

## Part A: Logic / KB

Verify the following example facts and rules against the FOL diagram in the PDF.

Facts (examples): `Teacher(Dr_Khan, AI)`, `Student(Ali)`, `Enrolled(Ali, AI)`, `Completed(Ali, Programming_Fundamentals)`. Store a fact as a tuple: `("Student", "Ali")`.

Rules:
- R1: Teacher(x, c) => Instructor(x, c)
- R2: Enrolled(s, c) => UsesLab(s, Lab1)
- R3: Student(s) and Completed(s, Programming_Fundamentals) => Eligible(s, AI)
- R4: Instructor(x, c) => UsesLab(x, Lab1)

Forward chaining: apply the rules again and again until no new fact is found. Words that start with `?` can be treated as variables.

Contracts:
- `get_starting_facts()` returns a set of tuples.
- `get_rules()` returns a list of `(name, premises, conclusion)`.
- `forward_chaining(facts, rules)` returns `(all_facts, how_made)`. `how_made` says which rule made each new fact, so you can explain the answer.
- `check_request(request)` returns `{"allowed": bool, "reason": str, "proof": list of text steps}`.
- `is_eligible(user_name, course)` returns True or False on valid input, or an error dictionary on invalid input; preprocessing does not call it before ANN.

Suggested decisions:
- Check the user exists with the stated role first.
- Eligibility_Check: allowed if `Eligible(user, course)` or the user is the instructor of the course.
- Booking_or_Scheduling and Full_Service_Request: allowed if `UsesLab(user, Lab1)`.
- Urgent_Service_Request: any registered user is allowed.
- Always return a clear `reason` when rejecting. Never crash on empty or unknown input.

Add a few users with different cases (eligible, not eligible, not enrolled) so the demo shows both allowed and rejected.

## Part B: CSP

Variables: groups G1 to G6. Domain: every (slot, room) pair (4 slots x 3 rooms).

Example constraints in this starter (verify against the actual CSP diagram):
- Different slots (`!=`): G1-G2, G1-G4, G2-G4, G3-G5, G3-G6, G5-G6
- Examiner clash (different slots): G1-G3
- Supervisor clash (different slots): G2-G5
- Precedence: G4 must be in an earlier slot than G3
- Two groups can never have the same slot **and** the same room

Contract: `schedule_request(request)` reads `request["group"]` and returns
`{"status": "ok", "group", "time", "room"}` or `{"status": "error", "message": "..."}`.
The room must be a campus place, so Search can route to it.

Steps: write `is_consistent(group, value, assignment)`, then a recursive `backtrack(assignment)`, then solve once and keep the answer so every group gets its slot from the same schedule. Re-check the final schedule against every constraint in a test.

## To-do (in this order)
1. Facts and rules, then `forward_chaining`.
2. `check_request` and `is_eligible` with clear reasons.
3. Test with allowed and rejected users.
4. CSP constraints and backtracking.
5. Test the whole schedule and bad groups (`G9`, empty).
6. Screenshots for the report.

## Test alone
```python
from modules.logic.logic_module import check_request
print(check_request({"user_name": "Ali", "user_role": "Student", "request_type": "Eligibility_Check", "course": "AI"}))
from modules.csp.csp_scheduler import schedule_request
print(schedule_request({"group": "G3"}))
```
Then run `python app.py` and try Eligibility_Check and Booking_or_Scheduling.

## Report: what to write
Facts and rules, how forward chaining works, one allowed and one rejected example with proof, the CSP model (variables, domains, constraints), the final schedule table.
