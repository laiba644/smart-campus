# Skeleton review

The uploaded project is a suitable starting structure, not a completed capstone.
Its original seven tests passed, but additional checks reproduced:

- A KeyError when Logic returned an error dictionary.
- A KeyError when CSP received an empty request.
- Acceptance of NaN as a valid severity.
- Unused ANN helpers raising NotImplementedError.
- scikit-learn installed before it was needed.

The reviewed version fixes these cases, preserves the original GUI/map and member
folders, and adds regression tests. It also validates module result shapes, catches
module exceptions at the integration boundary, adds an explicit Logic-before-CSP
check, preserves JSON result order, and handles frontend network failures.

Preprocessing no longer invokes a dummy eligibility decision before ANN. The internal
Eligibility feature is -1 (unknown). Permission remains the Logic module's decision.
The UI and summary label dummy results clearly. The graph and diagram-specific rules
remain example data until verified against the actual linked manual diagrams.

Run from the repository root:

```bash
python -m pip install -r requirements.txt
python -m unittest discover -v
python app.py
```

No real search, forward chaining, backtracking or ANN training has been implemented.
Member helpers returning pending-implementation errors are intentional placeholders.
