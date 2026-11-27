import random
from math import isfinite
from numbers import Real


class Perceptron:
    def __init__(self, input_count, learning_rate=0.1, epochs=1000, seed=42):
        """Initialize a binary perceptron with zero weights and reproducible training."""
        if type(input_count) is not int or input_count < 1:
            raise ValueError("input_count must be a positive integer.")
        if type(epochs) is not int or epochs < 1:
            raise ValueError("epochs must be a positive integer.")
        if type(learning_rate) not in (int, float) or not 0 < learning_rate <= 1:
            raise ValueError("learning_rate must be between 0 and 1.")
        self.input_count = input_count
        self.learning_rate = learning_rate
        self.epochs = epochs
        self.seed = seed
        self.weights = [0.0] * input_count
        self.bias = 0.0
        self.epochs_run = 0

    def _valid_features(self, features):
        """Check feature dimensions and reject nonnumeric or nonfinite values."""
        try:
            return len(features) == self.input_count and all(
                isinstance(value, Real) and not isinstance(value, bool) and isfinite(value)
                for value in features
            )
        except (TypeError, OverflowError):
            return False

    def _activate(self, features):
        """Apply a step activation to the weighted sum plus bias."""
        total = sum(weight * value for weight, value in zip(self.weights, features)) + self.bias
        return int(total >= 0)

    def predict(self, features):
        """Predict High/Urgent as 1 and Low/Normal as 0 for a valid input vector."""
        if not self._valid_features(features):
            return {"status": "error", "message": "Invalid perceptron feature vector."}
        return self._activate(features)

    def train(self, features_list, labels):
        """Learn weights manually, updating weights and bias on each wrong prediction."""
        try:
            samples, targets = list(features_list), list(labels)
        except TypeError:
            return {"status": "error", "message": "Training data must be sequences."}
        if not samples or len(samples) != len(targets):
            return {"status": "error", "message": "Training samples and labels must have matching nonzero lengths."}
        if not all(self._valid_features(features) for features in samples):
            return {"status": "error", "message": "Invalid perceptron training features."}
        if not all(isinstance(label, Real) and not isinstance(label, bool) and label in (0, 1) for label in targets):
            return {"status": "error", "message": "Perceptron labels must be 0 or 1."}
        generator = random.Random(self.seed)
        order = list(range(len(samples)))
        # Work on a fresh model, publishing its state only after successful training.
        candidate = Perceptron(self.input_count, self.learning_rate, self.epochs, self.seed)
        for epoch in range(self.epochs):
            generator.shuffle(order)
            mistakes = 0
            for index in order:
                features = samples[index]
                error = targets[index] - candidate._activate(features)
                if error:
                    adjustment = self.learning_rate * error
                    candidate.weights = [weight + adjustment * value for weight, value in zip(candidate.weights, features)]
                    candidate.bias += adjustment
                    mistakes += 1
            candidate.epochs_run = epoch + 1
            if mistakes == 0:
                break
        self.weights = candidate.weights
        self.bias = candidate.bias
        self.epochs_run = candidate.epochs_run
        return {"status": "ok", "epochs": self.epochs_run}
