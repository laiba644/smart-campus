from collections import Counter

from modules.ann.ann_features import priority_names
from modules.ann.mlp_model import split_dataset, train_mlp
from modules.ann.perceptron import Perceptron


def accuracy_score(actual, predicted):
    """Calculate the fraction of matching labels using plain Python."""
    if not actual or len(actual) != len(predicted):
        raise ValueError("Metrics require matching nonempty label sequences.")
    correct = sum(expected == received for expected, received in zip(actual, predicted))
    return correct / len(actual)


def confusion_matrix(actual, predicted, labels):
    """Count actual-label rows and predicted-label columns in an explicit class order."""
    if not actual or len(actual) != len(predicted):
        raise ValueError("Metrics require matching nonempty label sequences.")
    positions = {label: index for index, label in enumerate(labels)}
    if len(positions) != len(labels):
        raise ValueError("Class names must be unique.")
    matrix = [[0 for _ in labels] for _ in labels]
    for expected, received in zip(actual, predicted):
        if expected not in positions or received not in positions:
            raise ValueError("Metrics received an unknown class.")
        matrix[positions[expected]][positions[received]] += 1
    return matrix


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
        "confusion_matrix": confusion_matrix(dataset["test_labels"], predictions, labels=priority_names),
    }


if __name__ == "__main__":
    import json

    results = evaluate_models()
    print(json.dumps(results, indent=2))
    raise SystemExit(0 if results["status"] == "ok" else 1)
