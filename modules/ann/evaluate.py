from collections import Counter

from sklearn.metrics import accuracy_score, confusion_matrix

from modules.ann.ann_features import priority_names
from modules.ann.mlp_model import split_dataset, train_mlp
from modules.ann.perceptron import Perceptron


def evaluate_models():
    """Evaluate both models on held-out synthetic data and return report-ready metrics."""
    dataset = split_dataset()
    if dataset["status"] == "error":
        return dataset
    perceptron = Perceptron(7)
    train_flags = [int(label in ("High", "Urgent")) for label in dataset["train_labels"]]
    test_flags = [int(label in ("High", "Urgent")) for label in dataset["test_labels"]]
    trained = perceptron.train(dataset["train_features"], train_flags)
    if trained["status"] == "error":
        return trained
    model = train_mlp(dataset["train_features"], dataset["train_labels"])
    if isinstance(model, dict):
        return model
    binary_predictions = [perceptron.predict(features) for features in dataset["test_features"]]
    predictions = model.predict(dataset["test_features"])
    return {
        "status": "ok", "source": "Synthetic requests labeled by a designed urgency score",
        "train_count": len(train_flags), "test_count": len(test_flags),
        "class_counts": dict(Counter(dataset["train_labels"] + dataset["test_labels"])),
        "perceptron_accuracy": accuracy_score(test_flags, binary_predictions),
        "perceptron_epochs": perceptron.epochs_run,
        "mlp_accuracy": accuracy_score(dataset["test_labels"], predictions),
        "class_order": priority_names,
        "confusion_matrix": confusion_matrix(dataset["test_labels"], predictions, labels=priority_names).tolist(),
    }


if __name__ == "__main__":
    import json

    results = evaluate_models()
    print(json.dumps(results, indent=2))
    raise SystemExit(0 if results["status"] == "ok" else 1)
