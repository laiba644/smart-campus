# Member 3: ANN Priority Prediction (20 marks)

## What this module does
It predicts how urgent a request is: Low, Normal, High or Urgent. **The ANN predicts priority only. It never approves or rejects a request.** Logic does that.

Used by: `Urgent_Service_Request` and `Full_Service_Request`.

## Your files (`modules/ann/`)
| File | Purpose |
|---|---|
| `ann_features.py` | Turn a request into 7 scaled numbers |
| `make_dataset.py` | Create and load the training CSV |
| `perceptron.py` | Perceptron: binary baseline (High/Urgent versus Low/Normal) |
| `mlp_model.py` | MLP: final 4-class model |
| `priority_module.py` | Serves `predict_priority(request)` to the application |
| `evaluate.py` | Evaluates both models on the held-out test set |
| `priority_dataset.csv` | Stores the generated synthetic requests |

## The 7 feature concepts (agreed order)
`Role, RequestType, Severity, TimeSensitivity, CrowdLevel, Distance, Eligibility`

The module uses these feature encodings.
- Role: Student 0, Staff 0.5, Instructor 1
- RequestType: `Full_Service_Request` 0.5, `Urgent_Service_Request` 1
- Severity, TimeSensitivity, CrowdLevel: (value - 1) / 4 (they are 1 to 5)
- Distance: value / 15 (0 to 15)
- Eligibility: -1 (unknown). Preprocessing does not run Logic before ANN. Only use 0 or 1 if a future agreed contract supplies a trusted prior fact; never trust a client permission flag.

## Models
- **Perceptron** computes a weighted sum of seven inputs plus bias and applies a step function. Training updates the weights and bias on each misclassified example.
- **MLP** uses a manually implemented 7-4-3-4 network with four priority outputs. `ManualMLP` implements the forward pass, backpropagation, weight/bias updates and prediction using Python lists and the standard library.

## Dataset
The supplied CSV contains 1,200 synthetic requests generated with seed 42. The labeling score uses scaled severity (45%), time sensitivity (40%), crowd level (10%) and distance (5%). Cutoffs of 0.32, 0.52 and 0.72 produce the four priority labels. Role and request type are retained as model inputs, and eligibility stays at -1. The Perceptron uses label 1 for High or Urgent and label 0 for Low or Normal.

Both models use the same manually stratified split of 960 training rows and 240 test rows. The splitter groups row indices by class, shuffles with seed 42 and allocates the test rows proportionally. Each row appears in exactly one partition.

## Contract
`predict_priority(request)` returns `{"status": "ok", "priority": "High", "confidence": 0.82}` or `{"status": "error", "message": "..."}`. The web application trains the MLP on the first valid ANN request and reuses it for subsequent requests in the same process. Confidence is the predicted class probability.

## Run and test

Flask is the runtime dependency in `requirements.txt`. The ANN algorithms, validation, splitting and evaluation metrics use Python's standard library. From the repository root, use the native Windows environment to install, evaluate, test and launch the app.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m modules.ann.evaluate
.\.venv\Scripts\python.exe -m unittest discover -v
.\.venv\Scripts\python.exe app.py
```

If your virtual environment is set up, start the app from Git Bash with `./.venv/Scripts/python.exe app.py`. Open [Smart Campus](http://127.0.0.1:5000), enter `Ali` as a Student, select `Urgent_Service_Request`, and keep crowd level at 3 and distance at 5.

| Severity | Time sensitivity | Expected priority |
| --- | --- | --- |
| 1 | 1 | Low |
| 2 | 3 | Normal |
| 4 | 3 | High |
| 5 | 5 | Urgent |

Press **Run Request** for each case and check the priority and confidence on the ANN card. The first request took approximately 15 seconds during local testing.

## Evaluation and training

`evaluate.py` prints both accuracies and the MLP confusion matrix. Rows show actual labels and columns show predicted labels, both in the order Low, Normal, High, Urgent. Each model correctly classified 239 of 240 synthetic test rows (99.58%). These metrics measure agreement with the synthetic labeling policy.

The MLP uses Xavier-initialized weights, two tanh hidden layers and stable softmax outputs. The output gradient for cross-entropy is `probability - target`. Hidden gradients multiply the propagated error by `1 - activation**2`. Every weight and bias is updated by subtracting the learning rate times its gradient, after all gradients have been computed.

Training uses 200 epochs of shuffled stochastic gradient descent. The learning rate starts at 0.03 and decays as `0.03 / sqrt(1 + epoch / 25)`. These are implementation choices. Evaluation computes accuracy and the confusion matrix by counting predictions directly.

The manual tests verify every weight and bias gradient with central finite differences, loss reduction, softmax normalization, deterministic training, split isolation, metric counts and the prediction contract. Run ANN tests with third-party package loading disabled using `.\.venv\Scripts\python.exe -B -S -m unittest tests.test_manual_mlp tests.test_faseeh_ann -q`.

To regenerate the CSV, run `.\.venv\Scripts\python.exe -m modules.ann.make_dataset`. Restart Flask after changing the dataset so the cached model is retrained.

## What to include in the report

Describe the models, feature scaling, synthetic dataset and split. Include both accuracies, the MLP confusion matrix and screenshots of the ANN card. Explain that the ANN assigns priority and the Logic module makes authorization decisions.
