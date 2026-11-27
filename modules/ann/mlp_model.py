import warnings
from threading import Lock

from sklearn.exceptions import ConvergenceWarning
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.utils.validation import check_X_y

from modules.ann.ann_features import feature_names, priority_names
from modules.ann.make_dataset import SEED, load_dataset


_model = None
_model_lock = Lock()


def train_mlp(features_list, labels):
    """Train the manual's 7-4-3-4 network on validated four-class training data."""
    try:
        features, targets = check_X_y(features_list, labels, dtype=float)
        if features.shape[1] != len(feature_names):
            raise ValueError("MLP requires seven input features.")
        if set(targets) != set(priority_names):
            raise ValueError("Training data must contain all four priority classes.")
        model = MLPClassifier(
            hidden_layer_sizes=(4, 3), activation="tanh", solver="lbfgs",
            alpha=0.1, max_iter=10000, max_fun=100000, random_state=SEED,
        )
        with warnings.catch_warnings():
            warnings.simplefilter("error", ConvergenceWarning)
            model.fit(features, targets)
        return model
    except (TypeError, ValueError, OverflowError, ConvergenceWarning) as error:
        return {"status": "error", "message": "Cannot train MLP: " + str(error)}


def split_dataset():
    """Load the synthetic dataset and reserve a reproducible stratified 20% test set."""
    dataset = load_dataset()
    if dataset["status"] == "error":
        return dataset
    try:
        train_features, test_features, train_labels, test_labels = train_test_split(
            dataset["features"], dataset["labels"], test_size=0.2,
            random_state=SEED, stratify=dataset["labels"],
        )
        return {"status": "ok", "train_features": train_features, "test_features": test_features,
                "train_labels": train_labels, "test_labels": test_labels}
    except ValueError as error:
        return {"status": "error", "message": "Cannot split dataset: " + str(error)}


def get_model():
    """Train once per process under a lock and reuse the fitted model for requests."""
    global _model
    with _model_lock:
        if _model is None:
            dataset = split_dataset()
            if dataset["status"] == "error":
                return dataset
            candidate = train_mlp(dataset["train_features"], dataset["train_labels"])
            if isinstance(candidate, dict):
                return candidate
            _model = candidate
        return _model
