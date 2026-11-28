import random
from math import exp, isfinite, log, sqrt, tanh
from numbers import Real
from threading import Lock

from modules.ann.ann_features import feature_names, priority_names
from modules.ann.make_dataset import SEED, load_dataset


_model = None
_model_lock = Lock()


def validate_features(features_list):
    """Copy a nonempty matrix of seven finite numeric inputs using plain Python."""
    if isinstance(features_list, (str, bytes, dict)):
        raise ValueError("Features must be a matrix.")
    rows = list(features_list)
    if not rows:
        raise ValueError("Features cannot be empty.")
    features = []
    for row in rows:
        if isinstance(row, (str, bytes, dict)):
            raise ValueError("Each feature row must be a sequence.")
        values = list(row)
        if len(values) != len(feature_names):
            raise ValueError("MLP requires seven input features.")
        if not all(isinstance(value, Real) and not isinstance(value, bool) and isfinite(value) for value in values):
            raise ValueError("Features must contain finite numbers.")
        features.append([float(value) for value in values])
    return features


def validate_training_data(features_list, labels):
    """Validate sample/label alignment and require all four priority classes."""
    features = validate_features(features_list)
    if isinstance(labels, (str, bytes, dict)):
        raise ValueError("Labels must be a sequence.")
    targets = list(labels)
    if len(features) != len(targets):
        raise ValueError("Features and labels must have matching lengths.")
    if not all(isinstance(label, str) and label in priority_names for label in targets):
        raise ValueError("Unknown priority label.")
    if set(targets) != set(priority_names):
        raise ValueError("Training data must contain all four priority classes.")
    return features, targets


class ManualMLP:
    def __init__(self, seed=SEED, epochs=200, learning_rate=0.03):
        """Initialize a 7-4-3-4 network with Xavier weights and zero biases."""
        if type(epochs) is not int or epochs < 1:
            raise ValueError("epochs must be a positive integer.")
        if type(learning_rate) not in (int, float) or not 0 < learning_rate <= 1:
            raise ValueError("learning_rate must be between 0 and 1.")
        self.seed = seed
        self.epochs = epochs
        self.learning_rate = learning_rate
        self.classes_ = list(priority_names)
        self.layer_sizes = (7, 4, 3, 4)
        self.coefs_ = []
        self.intercepts_ = []
        self.loss_history_ = []
        generator = random.Random(seed)
        for input_count, output_count in zip(self.layer_sizes, self.layer_sizes[1:]):
            limit = sqrt(6.0 / (input_count + output_count))
            self.coefs_.append([
                [generator.uniform(-limit, limit) for _ in range(output_count)]
                for _ in range(input_count)
            ])
            self.intercepts_.append([0.0] * output_count)

    def forward(self, features):
        """Calculate weighted sums, tanh hidden activations and stable softmax outputs."""
        activations = [list(features)]
        for layer, (weights, biases) in enumerate(zip(self.coefs_, self.intercepts_)):
            previous = activations[-1]
            totals = [
                sum(value * weights[index][neuron] for index, value in enumerate(previous)) + bias
                for neuron, bias in enumerate(biases)
            ]
            if not all(isfinite(value) for value in totals):
                raise ValueError("Network produced nonfinite values.")
            if layer < 2:
                output = [tanh(value) for value in totals]
            else:
                maximum = max(totals)
                exponentials = [exp(value - maximum) for value in totals]
                denominator = sum(exponentials)
                output = [value / denominator for value in exponentials]
            activations.append(output)
        return activations

    def loss_and_gradients(self, features, target_index):
        """Backpropagate softmax cross-entropy through both tanh hidden layers."""
        activations = self.forward(features)
        probabilities = activations[-1]
        loss = -log(max(probabilities[target_index], 1e-15))
        deltas = [None, None, list(probabilities)]
        # For softmax plus cross-entropy, the output derivative is probability - target.
        deltas[2][target_index] -= 1.0
        for layer in (1, 0):
            next_weights = self.coefs_[layer + 1]
            deltas[layer] = [
                sum(weight * delta for weight, delta in zip(outgoing, deltas[layer + 1]))
                * (1.0 - activation * activation)
                for outgoing, activation in zip(next_weights, activations[layer + 1])
            ]
        weight_gradients = [
            [[value * delta for delta in layer_deltas] for value in inputs]
            for inputs, layer_deltas in zip(activations, deltas)
        ]
        return loss, weight_gradients, deltas

    def update_weights(self, weight_gradients, bias_gradients, rate):
        """Apply a gradient descent step to every weight and bias after backpropagation."""
        for weights, gradients, biases, bias_deltas in zip(
            self.coefs_, weight_gradients, self.intercepts_, bias_gradients
        ):
            for row, gradient_row in zip(weights, gradients):
                for neuron, gradient in enumerate(gradient_row):
                    row[neuron] -= rate * gradient
            for neuron, gradient in enumerate(bias_deltas):
                biases[neuron] -= rate * gradient

    def fit(self, features_list, labels):
        """Train using deterministic shuffled SGD with a gradually decreasing learning rate."""
        features, targets = validate_training_data(features_list, labels)
        target_indices = [self.classes_.index(label) for label in targets]
        order = list(range(len(features)))
        generator = random.Random(self.seed)
        self.loss_history_ = []
        for epoch in range(self.epochs):
            generator.shuffle(order)
            rate = self.learning_rate / sqrt(1.0 + epoch / 25.0)
            total_loss = 0.0
            for index in order:
                loss, weight_gradients, bias_gradients = self.loss_and_gradients(features[index], target_indices[index])
                self.update_weights(weight_gradients, bias_gradients, rate)
                total_loss += loss
            self.loss_history_.append(total_loss / len(features))
        return self

    def predict_proba(self, features_list):
        """Return four class probabilities for each validated feature row."""
        return [self.forward(features)[-1] for features in validate_features(features_list)]

    def predict(self, features_list):
        """Map each highest probability to its class name in the declared output order."""
        predictions = []
        for probabilities in self.predict_proba(features_list):
            index = max(range(len(probabilities)), key=probabilities.__getitem__)
            predictions.append(self.classes_[index])
        return predictions


def train_mlp(features_list, labels):
    """Train the manual network and preserve error dictionaries for invalid training data."""
    try:
        return ManualMLP().fit(features_list, labels)
    except (TypeError, ValueError, OverflowError) as error:
        return {"status": "error", "message": "Cannot train MLP: " + str(error)}


def split_dataset():
    """Manually create a seeded, stratified 80/20 split with disjoint row indices."""
    dataset = load_dataset()
    if dataset["status"] == "error":
        return dataset
    try:
        features, labels = validate_training_data(dataset["features"], dataset["labels"])
        groups = {label: [] for label in priority_names}
        for index, label in enumerate(labels):
            groups[label].append(index)
        test_total = len(labels) // 5
        if test_total < 4 or any(len(indices) < 2 for indices in groups.values()):
            raise ValueError("Each class needs train/test samples and at least 20 total rows are required.")
        counts = {label: max(1, len(indices) // 5) for label, indices in groups.items()}
        # Largest remainder allocation preserves the total while retaining every class.
        while sum(counts.values()) != test_total:
            difference = test_total - sum(counts.values())
            if difference > 0:
                label = max(groups, key=lambda name: len(groups[name]) - 5 * counts[name])
                counts[label] += 1
            else:
                label = max((name for name in groups if counts[name] > 1),
                            key=lambda name: 5 * counts[name] - len(groups[name]))
                counts[label] -= 1
        generator = random.Random(SEED)
        train_indices, test_indices = [], []
        for label, indices in groups.items():
            generator.shuffle(indices)
            test_indices.extend(indices[:counts[label]])
            train_indices.extend(indices[counts[label]:])
        generator.shuffle(train_indices)
        generator.shuffle(test_indices)
        return {
            "status": "ok",
            "train_features": [features[index] for index in train_indices],
            "test_features": [features[index] for index in test_indices],
            "train_labels": [labels[index] for index in train_indices],
            "test_labels": [labels[index] for index in test_indices],
        }
    except (TypeError, ValueError, OverflowError) as error:
        return {"status": "error", "message": "Cannot split dataset: " + str(error)}


def get_model():
    """Train once under a lock and publish only a successfully fitted model."""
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
