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
           "time_sensitivity": 5, "crowd_level": 4, "distance": 2, "eligibility": 1}
print(predict_priority(request))
```
Then run `python app.py` and try `Urgent_Service_Request`. The priority card shows your result.

The skeleton needs Flask only. Ask the integration owner to enable scikit-learn when the real MLP is implemented.

## Report: what to write
Why a Perceptron baseline and an MLP, the 7 features and scaling, the dataset, both accuracies, the confusion matrix, and the rule that ANN gives priority only.

## Skeleton helper behavior
Unimplemented training/feature helpers return an error dictionary instead of raising NotImplementedError. The public predict_priority function still returns its valid dummy result. Replace these helper placeholders in your own files. Synthetic-data metrics only measure performance on your synthetic labeling rules, not real campus accuracy.
