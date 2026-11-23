# Member 3: ANN Priority Prediction (20 marks)

## What this module does
It predicts how urgent a request is: Low, Normal, High or Urgent. **The ANN predicts priority only. It never approves or rejects a request.** Logic does that.

Used by: `Urgent_Service_Request` and `Full_Service_Request`.

## Your files (`modules/ann/`)
| File | What to do |
|---|---|
| `ann_features.py` | Turn a request into 7 scaled numbers |
| `make_dataset.py` | Create and load the training CSV |
| `perceptron.py` | Perceptron: binary baseline (urgent or not) |
| `mlp_model.py` | MLP: final 4-class model |
| `priority_module.py` | `predict_priority(request)` used by the system |

## The 7 feature concepts (agreed order)
`Role, RequestType, Severity, TimeSensitivity, CrowdLevel, Distance, Eligibility`

Use these provisional encodings; keep the unknown Eligibility marker separate:
- Role: Student 0, Staff 0.5, Instructor 1
- RequestType: Full_Service 0.5, Urgent_Service 1
- Severity, TimeSensitivity, CrowdLevel: (value - 1) / 4 (they are 1 to 5)
- Distance: value / 15 (0 to 15)
- Eligibility: -1 (unknown). Preprocessing does not run Logic before ANN. Only use 0 or 1 if a future agreed contract supplies a trusted prior fact; never trust a client permission flag.

## Models
- **Perceptron**: 7 inputs plus bias, step activation, output 0 or 1. Write it by hand: weighted sum, then fix the weights on every wrong prediction.
- **MLP**: Suggested configuration (verify diagram requirements): 7 inputs, hidden layer 1 with 4 neurons, hidden layer 2 with 3 neurons, 4 outputs (Low, Normal, High, Urgent). You can use `sklearn.neural_network.MLPClassifier(hidden_layer_sizes=(4, 3))`.

## Dataset
No dataset is given, so you create one. As an example design, make about 1000 random requests and give each a priority from a simple score (for example severity and time sensitivity matter most), plus a little noise. Save it as a CSV. Write in the report that the dataset is synthetic. Use a fixed random seed. Split 80% train and 20% test.

For the perceptron, use a binary label: 1 if the priority is High or Urgent, else 0.

## Contract
`predict_priority(request)` returns `{"status": "ok", "priority": "High", "confidence": 0.82}` or `{"status": "error", "message": "..."}`. Train the models once and keep them, so the web page is not slow on every request.

## To-do (in this order)
1. `make_feature_vector` with validation (wrong role or out-of-range values raise an error that you turn into an error dictionary).
2. Dataset: generate, save, load, check the class counts are not too uneven.
3. Perceptron: train, print test accuracy.
4. MLP: train, print test accuracy and a confusion matrix.
5. `predict_priority`: build the vector, predict, return the result.
6. Test bad input. Screenshots for the report.

## Test alone
```python
from modules.ann.priority_module import predict_priority
request = {"user_role": "Student", "request_type": "Urgent_Service_Request", "severity": 5,
           "time_sensitivity": 5, "crowd_level": 4, "distance": 2, "eligibility": -1}
print(predict_priority(request))
```
Then run `python app.py` and try `Urgent_Service_Request`. The priority card shows your result.

Flask and scikit-learn are included in `requirements.txt`. From the repository root, use the native Windows environment to install, evaluate, test and launch the app.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m modules.ann.evaluate
.\.venv\Scripts\python.exe -m unittest discover -v
.\.venv\Scripts\python.exe app.py
```

`evaluate.py` prints both accuracies and a confusion matrix whose rows are actual labels and columns are predicted labels. The class order is Low, Normal, High, Urgent.

The supplied `priority_dataset.csv` contains 1,200 synthetic requests generated with seed 42. Its score uses scaled severity (45%), time sensitivity (40%), crowd level (10%) and distance (5%). Cutoffs 0.32, 0.52 and 0.72 produce the four labels. Role and request type are retained as inputs, and eligibility stays unknown at -1. These scoring choices are project assumptions. The generator uses deterministic labels.

Both models use the same stratified 960-row training and 240-row test split. The MLP uses the diagram's 7-4-3-4 architecture, tanh hidden activations and the L-BFGS optimizer. The returned confidence is the predicted class probability. The web process trains the MLP on its first valid ANN request and reuses it under a lock for later requests.

To regenerate the CSV, run `.\.venv\Scripts\python.exe -m modules.ann.make_dataset`. Restart Flask after changing the dataset so the cached model is retrained.

## Report: what to write
Why a Perceptron baseline and an MLP, the 7 features and scaling, the dataset, both accuracies, the confusion matrix, and the rule that ANN gives priority only.

## Implemented helper behavior
Feature, dataset and training helpers return error dictionaries for invalid data. The public `predict_priority` function uses the trained MLP. Synthetic-data metrics measure agreement with the designed labeling policy. Real campus performance requires evaluation using real requests.
