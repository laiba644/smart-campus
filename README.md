# Smart Campus AI Decision Support and Automation System

### Find a route · Check eligibility · Schedule a service · Predict priority

An interactive campus application that brings search algorithms, logical reasoning, constraint satisfaction and neural networks into one request processing system

**AL2002 — Artificial Intelligence Lab | Semester Capstone | Fall 2026**

Built with Python and Flask, with a plain HTML, CSS and JavaScript interface

---

## Explore the project

- [Features](#features)
- [System architecture](#system-architecture)
- [Request pipelines](#request-pipelines)
- [Search and visualization](#search-and-visualization)
- [Knowledge base and reasoning](#knowledge-base-and-reasoning)
- [Constraint-based scheduling](#constraint-based-scheduling)
- [ANN priority prediction](#ann-priority-prediction)
- [Repository structure](#repository-structure)
- [Setup and launch](#setup-and-launch)
- [Try it yourself](#try-it-yourself)
- [Terminal (CMD) version](#terminal-cmd-version)
- [AIMA cross-check testing](#aima-cross-check-testing)
- [Testing and evaluation](#testing-and-evaluation)
- [Shared contracts](#shared-contracts)
- [Team contributions](#team-contributions)
- [Git workflow](#git-workflow)
- [Scope and limitations](#scope-and-limitations)

## Features

| Feature | What the application does |
|---|---|
| Campus navigation | Finds routes with BFS, UCS or A* |
| Search comparison | Compares nine algorithms on the same source and destination |
| Search visualizer | Replays recorded search events with playback controls |
| Eligibility checks | Derives permissions from campus facts and rules |
| Explainable decisions | Shows supporting facts and rules for logical conclusions |
| Scheduling | Assigns groups to valid time slots and rooms |
| Priority prediction | Predicts Low, Normal, High or Urgent priority |
| Integrated requests | Runs the required modules in order and combines their results |
| Input validation | Reports invalid requests and module errors |
| Responsive interface | Presents results through a dark interface with neon accents |

The application uses static campus data and in-memory processing without a database

## System architecture

The project follows three layers with one-way dependencies

```mermaid
flowchart TD
    P["Presentation: Flask routes and browser interface"]
    S["Services: validation, routing and orchestration"]
    M["Modules: Search, Logic, CSP and ANN"]
    P --> S
    S --> M
```

| Layer | Directory | Responsibility |
|---|---|---|
| Presentation | `presentation/` | Receives HTTP requests and displays results |
| Services | `services/` | Prepares input, selects pipelines and coordinates modules |
| Modules | `modules/` | Implements algorithms and domain decisions |

`app.py` creates the Flask application and registers its page blueprints

Modules do not import from services or presentation

### Request processing

1. The user submits the form
2. Preprocessing checks and prepares the input
3. The router selects the pipeline from the request type
4. The service executes the selected modules in order
5. Execution stops on a module error or a Logic rejection
6. The response builder combines the results for the interface

## Request pipelines

| Request type | Execution order |
|---|---|
| `Navigation_Only` | Search |
| `Eligibility_Check` | Logic |
| `Booking_or_Scheduling` | Logic → CSP |
| `Urgent_Service_Request` | ANN → Logic |
| `Full_Service_Request` | ANN → Logic → CSP → Search |

### Decision rules

- ANN predicts priority and never approves or rejects a request
- Logic decides whether the request is allowed
- CSP runs only after Logic approves
- A Logic rejection stops downstream execution
- A module error stops the pipeline and produces a failed response
- When CSP assigns a room, Search uses that room as the destination

## Search and visualization

The campus graph contains 13 locations connected by 19 bidirectional roads

### Operational route algorithms

| Algorithm | Selection policy | Objective |
|---|---|---|
| BFS | Unweighted routing | Find a route with the fewest edges |
| UCS | Weighted routing without a heuristic | Find the minimum total road cost |
| A* | Weighted routing with a heuristic | Use accumulated cost and a remaining-cost estimate |

Heuristic calculations are kept in `modules/search/heuristics.py`

### Academic comparison algorithms

The comparison page includes all nine algorithms

| Algorithm | Main idea |
|---|---|
| BFS | Explore level by level using a queue |
| DFS | Explore using a stack |
| DLS | Search within a selected depth limit |
| IDS | Repeat depth-limited searches with increasing limits |
| UCS | Select the lowest accumulated cost |
| Bidirectional BFS | Search from both endpoints until the searches meet |
| Greedy Best-First | Select using the estimated distance to the goal |
| A* | Select using accumulated cost plus the heuristic |
| RBFS | Perform recursive best-first search with backed-up cost bounds |

The additional six algorithms support demonstration, comparison and viva discussion

The main request form continues to use BFS, UCS and A*

### Understanding route cost

| Algorithms | Reported cost |
|---|---|
| BFS, DFS, DLS, IDS, Bidirectional BFS | Number of edges in the returned route |
| UCS, Greedy Best-First, A*, RBFS | Sum of road weights in the returned route |

An edge count and a weighted road cost measure different things and should not be compared as identical units

### Interactive visualizer

Open `/visualizer` to explore the recorded execution of an algorithm

Controls include:

- Source and destination selection
- Selection from all nine algorithms
- A depth limit for DLS
- Play and Pause
- Next Step
- Reset
- Playback speed adjustment

The interface highlights the current location, waiting nodes, processed nodes and final route

Search activity includes event messages, processed order and frontier information appropriate to the selected algorithm

The animation replays recorded events after the backend search has completed

## Knowledge base and reasoning

The reasoning engine is implemented manually in Python without AIMA

Facts are represented as tuples

```python
("Student", "Ali")
("Completed", "Ali", "Programming_Fundamentals")
("Enrolled", "Ali", "AI")
```

Rules use variables to derive new facts

For example:

```text
Student(s) AND Completed(s, Programming_Fundamentals)
    implies Eligible(s, AI)
```

The implementation includes:

- Predicate matching
- Variable binding
- Forward chaining
- User identity and role checks
- Course eligibility checks
- Lab access checks
- Proof generation using supporting facts and rules

Forward chaining continues until no new facts can be derived

The engine records how derived facts were produced so the application can explain its conclusions

This is a forward-chaining engine for first-order Horn rules rather than a general-purpose first-order theorem prover

## Constraint-based scheduling

The CSP module assigns groups to time slots and rooms while checking scheduling constraints

It uses manually implemented constraint-solving techniques including backtracking and constraint propagation

A successful schedule returns:

```json
{
  "status": "ok",
  "group": "G1",
  "time": "<assigned slot>",
  "room": "<assigned campus room>"
}
```

The assigned room is also a valid campus graph location so it can be used by the Search module

Schedules are calculated in memory and are not saved as persistent bookings

## ANN priority prediction

The ANN module predicts one of four priority classes

| Class |
|---|
| Low |
| Normal |
| High |
| Urgent |

### Input features

The models use seven features:

1. Role
2. Request type
3. Severity
4. Time sensitivity
5. Crowd level
6. Distance
7. Eligibility

ANN executes before Logic in the relevant pipelines

Preprocessing therefore provides an internal unknown eligibility marker of `-1` rather than treating the later Logic decision as already available

### Models

| Model | Purpose |
|---|---|
| Perceptron | Binary baseline separating High/Urgent from Low/Normal |
| MLP | Four-class priority prediction |

The MLP forward pass and backpropagation are implemented manually

The ANN does not require scikit-learn; the extra packages in the dependency file are used only by AIMA cross-checking

### Evaluation

The evaluation script reports:

- Training and test sample counts
- Class distribution
- Perceptron accuracy
- Perceptron training epochs
- MLP accuracy
- Confusion matrix with an explicit class order

The dataset contains synthetic requests labelled using a designed urgency score

Evaluation measures performance on that synthetic task and does not establish real-world emergency triage accuracy

## Repository structure

```text
smart-campus/
├── app.py
├── cli.py
├── aima/                  (AIMA-Python reference code for cross-checking)
├── requirements.txt
├── README.md
├── .gitignore
├── docs/
│   ├── LOGIC_MODULE_SPLIT.md
│   ├── MEMBER_1_SEARCH.md
│   ├── MEMBER_2_LOGIC_CSP.md
│   ├── MEMBER_3_ANN.md
│   └── REVIEW_NOTES.md
├── modules/
│   ├── __init__.py
│   ├── search/
│   │   ├── __init__.py
│   │   ├── campus_graph.py
│   │   ├── search_algorithms.py
│   │   ├── route_finder.py
│   │   ├── heuristics.py
│   │   ├── comparison_algorithms.py
│   │   ├── informed_search.py
│   │   ├── comparison_runner.py
│   │   └── search_visualizer.py
│   ├── logic/
│   │   ├── __init__.py
│   │   ├── knowledge_base.py
│   │   └── logic_module.py
│   ├── csp/
│   │   ├── __init__.py
│   │   └── csp_scheduler.py
│   └── ann/
│       ├── __init__.py
│       ├── ann_features.py
│       ├── make_dataset.py
│       ├── priority_dataset.csv
│       ├── perceptron.py
│       ├── mlp_model.py
│       ├── priority_module.py
│       └── evaluate.py
├── services/
│   ├── __init__.py
│   ├── campus_service.py
│   ├── preprocessing.py
│   ├── router.py
│   ├── final_response.py
│   ├── search_comparison_service.py
│   ├── search_visualizer_service.py
│   ├── aima_bridge.py
│   └── aima_verification.py
├── presentation/
│   ├── __init__.py
│   ├── routes.py
│   ├── visualizer_routes.py
│   ├── templates/
│   │   ├── index.html
│   │   ├── comparison.html
│   │   └── visualizer.html
│   └── static/
│       ├── app.js
│       ├── comparison.js
│       ├── visualizer.js
│       ├── style.css
│       └── visualizer.css
└── tests/
    ├── __init__.py
    ├── test_skeleton.py
    ├── test_laiba_search.py
    ├── test_maryam_logic_csp.py
    ├── test_maryam_logic_module.py
    ├── test_faseeh_ann.py
    ├── test_manual_mlp.py
    └── test_aima_crosscheck.py
```

### Important files

| File | Responsibility |
|---|---|
| `app.py` | Application creation and blueprint registration |
| `cli.py` | Terminal (CMD) version with an interactive menu |
| `services/aima_verification.py` | AIMA cross-check of Search, Logic and CSP |
| `services/campus_service.py` | Complete request orchestration |
| `services/preprocessing.py` | Input preparation and validation |
| `services/router.py` | Request type to pipeline mapping |
| `services/final_response.py` | Final response construction |
| `modules/search/route_finder.py` | Operational route algorithm selection |
| `modules/search/comparison_runner.py` | Nine-algorithm comparison |
| `modules/search/search_visualizer.py` | Search event recording |
| `modules/logic/knowledge_base.py` | Facts, rules and inference |
| `modules/logic/logic_module.py` | Identity, eligibility and permission decisions |
| `modules/csp/csp_scheduler.py` | Scheduling constraints and solver |
| `modules/ann/priority_module.py` | Priority prediction entry point |
| `modules/ann/evaluate.py` | Model evaluation |

## Setup and launch

### Requirements

- Python 3
- Git
- A browser
- Access to this repository

### Clone the repository

```bash
git clone https://github.com/laiba644/smart-campus.git
cd smart-campus
```

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

If PowerShell blocks virtual environment activation, allow it for the current terminal session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
```

### macOS and Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Run commands from the repository root

Open [Smart Campus](http://127.0.0.1:5000) in the browser

### Application pages

| Page | Address |
|---|---|
| Campus request form | http://127.0.0.1:5000/ |
| Search comparison | http://127.0.0.1:5000/comparison |
| Search visualizer | http://127.0.0.1:5000/visualizer |

## Try it yourself

### Campus navigation

| Field | Value |
|---|---|
| User name | Ali |
| Role | Student |
| Request type | Navigation_Only |
| Source | Hostel |
| Destination | AI_Lab |
| Route mode | UCS |

For the supplied campus graph, UCS returns a minimum road cost of 6

Try BFS on the same endpoints to see a route with 3 edges

### Eligibility approval

| Field | Value |
|---|---|
| User name | Ali |
| Role | Student |
| Request type | Eligibility_Check |
| Course | AI |

Ali satisfies the configured prerequisite rule

Change the name to Sara to observe a rejection based on the available knowledge base facts

### Scheduling

| Field | Value |
|---|---|
| User name | Ali |
| Role | Student |
| Request type | Booking_or_Scheduling |
| Group | G1 |

Logic checks access before CSP calculates the schedule

Change the name to Hamza to test a user who has course eligibility but no derived lab access

### Full service request

| Field | Value |
|---|---|
| User name | Ali |
| Role | Student |
| Request type | Full_Service_Request |
| Group | G1 |
| Source | Hostel |
| Route mode | A* |
| Severity | 4 |
| Time sensitivity | 4 |
| Crowd level | 3 |
| Distance | 5 |

The application predicts priority, checks permission, schedules the group and finds a route to the assigned room

The predicted priority depends on the trained model

### Search comparison and visualization

Use Hostel as the source and AI_Lab as the destination

For DLS, start with a depth limit of 3

A limit of 0 cannot reach a different destination and provides a useful cutoff demonstration

## Terminal (CMD) version

The same system also runs fully inside the terminal. It uses exactly the same services and modules as the browser interface, so both give identical results

```bash
python cli.py                 # interactive menu
python cli.py --demo          # run the sample requests
python cli.py --aima          # AIMA cross-check testing
python cli.py --json "{\"user_name\": \"Ali\", \"user_role\": \"Student\", \"request_type\": \"Eligibility_Check\", \"course\": \"AI\"}"
python cli.py --no-color      # plain output for copying into the report
```

| Menu option | Terminal equivalent of |
|---|---|
| 1. New campus request | Main request form |
| 2. Run demo requests | Try it yourself examples |
| 3. Compare all 9 search algorithms | `/comparison` page |
| 4. Search step-by-step trace | `/visualizer` page |
| 5. CSP timetable | Full schedule with constraint verification |
| 6. Knowledge base | Facts, rules, derived facts and proofs |
| 7. ANN evaluation | `python -m modules.ann.evaluate` |
| 8. AIMA cross-check testing | `tests/test_aima_crosscheck.py` |

Wrong menu numbers, out-of-range numbers and unknown names are rejected with a message instead of crashing the program

## AIMA cross-check testing

The Search, Logic and CSP modules are written by hand. To verify them, the same campus problems are also solved with the AIMA-Python textbook code kept in `aima/`, and the answers are compared

| Our module | AIMA reference | What must match |
|---|---|---|
| BFS, UCS, A* | `breadth_first_graph_search`, `uniform_cost_search`, `astar_search` on `UndirectedGraph` | Edge count (BFS) and optimal road cost (UCS, A*) for all 169 source/destination pairs |
| Forward chaining KB | `FolKB` with `fol_fc_ask` and `fol_bc_ask` | The full set of derived facts, and every course and lab permission for every user |
| CSP scheduler | `CSP` with `AC3` and `backtracking_search` (MRV + forward checking) | AC-3 consistency, our schedule has zero AIMA conflicts, and AIMA's schedule passes our `check_schedule` |

A* uses the project's admissible heuristic on both sides. AIMA's default straight-line `h` overestimates on this map (Science_Block to AI_Lab has road cost 1 but distance 2.24)

A CSP can have several valid timetables, so the check confirms that each solver's schedule is valid under the other's rules rather than requiring the same timetable

ANN is not compared with AIMA, because AIMA's `learning.py` needs the separate aima-data submodule and trains a different network; ANN is verified by its own tests and evaluation

```bash
pip install -r requirements.txt
python cli.py --aima
python -m unittest tests.test_aima_crosscheck -v
```

The `services/aima_bridge.py` file loads AIMA. If IPython is not installed, it supplies a small placeholder, because AIMA's `agents.py` imports IPython only for notebook drawing

## Testing and evaluation

### Run the complete test suite

```bash
python -m unittest discover -v
```

### Run individual test groups

```bash
python -m unittest tests.test_laiba_search -v
python -m unittest tests.test_maryam_logic_csp -v
python -m unittest tests.test_maryam_logic_module -v
python -m unittest tests.test_faseeh_ann -v
python -m unittest tests.test_manual_mlp -v
python -m unittest tests.test_skeleton -v
python -m unittest tests.test_aima_crosscheck -v
```

### Evaluate the ANN models

```bash
python -m modules.ann.evaluate
```

This prints evaluation results as JSON

No fixed accuracy or test count is claimed here because the current results should come from running the supplied commands

The file named `test_skeleton.py` remains part of the regression suite despite its original filename

## Shared contracts

### Request fields

| Field | Purpose |
|---|---|
| `user_name` | User identity |
| `user_role` | Student, Instructor or Staff |
| `request_type` | Selected pipeline |
| `course` | Course for an eligibility check |
| `group` | Group to schedule |
| `source` | Starting campus location |
| `destination` | Requested navigation destination |
| `route_mode` | BFS, UCS or A* |
| `severity` | Severity feature |
| `time_sensitivity` | Time sensitivity feature |
| `crowd_level` | Crowd level feature |
| `distance` | Distance feature |

The internal `eligibility` feature is added during preprocessing for ANN requests

The ANN distance feature is separate from the route cost computed from graph edges

### Function contracts

| Function | Output |
|---|---|
| `prepare_request(raw_request)` | `ok`, `request`, `errors` |
| `get_pipeline(request_type)` | Ordered module names |
| `predict_priority(request)` | `status`, `priority`, `confidence` |
| `check_request(request)` | `allowed`, `reason`, `proof` |
| `is_eligible(user_name, course)` | Boolean result or an error dictionary |
| `schedule_request(request)` | `status`, `group`, `time`, `room` |
| `find_route(source, goal, weighted, has_heuristic)` | `status`, `algorithm`, `path`, `cost`, `explored` |
| `build_response(request, results, errors)` | `status`, `headline`, `summary`, `results`, `stages` |
| `process_request(raw_request)` | Final response dictionary |

Final response statuses are:

- `approved`
- `rejected`
- `failed`
- `invalid`

Module entry points report errors using this structure:

```json
{
  "status": "error",
  "message": "Description of the problem"
}
```

Internal helpers have their own documented return contracts

### HTTP endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Main page |
| GET | `/api/options` | Form options and campus data |
| POST | `/api/process` | Process a campus request |
| GET | `/comparison` | Comparison page |
| POST | `/api/compare` | Compare search algorithms |
| GET | `/visualizer` | Visualizer page |
| POST | `/api/visualize` | Generate search animation data |

## Team contributions

| Member | Main contribution |
|---|---|
| Laiba Kashif | Search algorithms, route selection, comparison, visualization and Logic permission functions |
| Maryam Fatima | Knowledge base, forward chaining, user identity checks and CSP scheduling |
| Faseeh Ullah | ANN features, dataset preparation, Perceptron, manual MLP and evaluation |

### Shared Logic module

`modules/logic/logic_module.py` contains contributions from Laiba and Maryam

| Contributor | Functions |
|---|---|
| Laiba | `check_request`, `is_eligible`, `can_use_lab`, `can_take_course`, `explain_rejection`, `check_goal` |
| Maryam | `get_derived_facts`, `find_user`, `user_has_role`, `check_user` |

See [Logic module split](docs/LOGIC_MODULE_SPLIT.md) for the agreed ownership and contracts

### Member guides

- [Search and navigation](docs/MEMBER_1_SEARCH.md)
- [Logic, knowledge base and CSP](docs/MEMBER_2_LOGIC_CSP.md)
- [ANN priority prediction](docs/MEMBER_3_ANN.md)

## Git workflow

Work on a feature branch and open a pull request into `main`

Existing team branches include:

| Work | Branch |
|---|---|
| Search and visualization | `laiba-search` |
| Logic permissions | `laiba-logic-permissions` |
| Logic identity checks | `maryam-logic-module` |
| Logic and CSP | `maryam-logic-csp` |
| ANN | `faseeh-ann` |

Before starting work, check the working tree and fetch the latest changes:

```bash
git status
git fetch origin
```

Commit or safely stash unfinished changes before switching branches or merging

On your feature branch, incorporate the latest shared code:

```bash
git merge origin/main
```

After making a complete change:

1. Run the relevant tests
2. Run the full suite before pushing
3. Stage only the intended files
4. Commit with a clear message
5. Push the branch
6. Open a pull request into `main`

Coordinate changes to shared services, routes and function contracts with the team

## Scope and limitations

- Campus locations, users and rules come from configured project data
- There is no database or persistent booking storage
- A name and role check against the knowledge base is not secure user authentication
- ANN training and evaluation use synthetic data
- ANN priority is a prediction and does not override Logic authorization
- Search visualization replays recorded events rather than streaming live execution
- Academic comparison algorithms are separate from the operational route-selection policy
- The application is a university capstone demonstration rather than a production campus service