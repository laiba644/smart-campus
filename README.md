# Smart Campus AI Decision Support and Automation System

AL2002 Artificial Intelligence Lab, Semester Capstone (Fall 2026).

A user sends a structured request. The system checks it, the router picks a pipeline, the AI modules run, and one final answer is shown in a web page.

This repo is a **working skeleton**. Everything runs from day one with dummy results. Each member replaces the dummy code in their own files with the real logic.

## Run it

```
python -m venv .venv
.venv\Scripts\activate          (Windows)   or   source .venv/bin/activate   (Mac/Linux)
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000

Run the tests: `python -m unittest discover`

## Architecture (layers)

```
presentation/   Flask routes + HTML, CSS, JS          (the GUI)
      |
services/       preprocessing, router, final response, campus_service   (the flow)
      |
modules/        search, logic, csp, ann               (the AI logic)
```

Imports go **one way only**: presentation -> services -> modules. A module never imports from services or presentation.

## Request types and pipelines

| Request type | Pipeline |
|---|---|
| Navigation_Only | search |
| Eligibility_Check | logic |
| Booking_or_Scheduling | logic, csp |
| Urgent_Service_Request | ann, logic |
| Full_Service_Request | ann, logic, csp, search |

Rules: the ANN predicts priority only and never approves or rejects. CSP runs only after logic allows the request. If logic rejects, the pipeline stops.

## Who owns what

| Member | Module | Files | Guide |
|---|---|---|---|
| 1 | Search and Navigation | `modules/search/` | `docs/MEMBER_1_SEARCH.md` |
| 2 | Logic / KB and CSP | `modules/logic/`, `modules/csp/` | `docs/MEMBER_2_LOGIC_CSP.md` |
| 3 | ANN Priority | `modules/ann/` | `docs/MEMBER_3_ANN.md` |
| Integration owner | Preprocessing, Router, Final Response, GUI, shared guards and tests | `services/`, `presentation/`, `modules/__init__.py`, `tests/` | coordinate changes through the leader |

## Git workflow

1. Clone the repo.
2. Make your own branch: `member1-search`, `member2-logic-csp` or `member3-ann`.
3. Edit **only your own files**. This avoids merge conflicts.
4. Commit often, push your branch, open a pull request into `main`.
5. Before you start work each day: `git pull origin main`.
6. If you must change the contract below, tell the other two first.

## Shared contract 

Request keys: `user_name`, `user_role`, `request_type`, `course`, `group`, `source`, `destination`, `route_mode` (A*, BFS, UCS), `severity`, `time_sensitivity`, `crowd_level`, `distance`, `eligibility` (internal -1/unknown marker added by preprocessing for ANN requests).

| Function | Returns |
|---|---|
| `prepare_request(raw_request)` | `{"ok", "request", "errors"}` |
| `get_pipeline(request_type)` | list like `["ann", "logic"]` |
| `predict_priority(request)` | `{"status": "ok", "priority": "Low/Normal/High/Urgent", "confidence": 0.0-1.0}` |
| `check_request(request)` | `{"allowed": bool, "reason": str, "proof": list}` |
| `is_eligible(user_name, course)` | `True` or `False` on valid input; error dictionary on invalid input |
| `schedule_request(request)` | `{"status": "ok", "group", "time", "room"}` |
| `find_route(source, goal, weighted, has_heuristic)` | `{"status": "ok", "algorithm", "path", "cost", "explored"}` |
| `build_response(request, results, errors)` | `{"status", "headline", "summary", "results", "stages"}` |

Every module function must return `{"status": "error", "message": "..."}` on bad input and never crash. The CSP `room` must be a campus place (for example `AI_Lab`), because the Search module uses it as the destination.



## Project map

```
app.py                          starts the web app
presentation/routes.py          GET /, GET /api/options, POST /api/process
presentation/templates/         index.html
presentation/static/            style.css, app.js
services/campus_service.py      runs the whole flow
services/preprocessing.py       checks and cleans the request
services/router.py              request type -> pipeline
services/final_response.py      joins all results into one answer
modules/search/                 campus_graph.py, search_algorithms.py, route_finder.py
modules/logic/                  knowledge_base.py, logic_module.py
modules/csp/                    csp_scheduler.py
modules/ann/                    ann_features.py, make_dataset.py, perceptron.py, mlp_model.py, priority_module.py
tests/test_skeleton.py          pipeline and web tests
```

