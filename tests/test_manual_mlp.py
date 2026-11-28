import copy
import math
import unittest
from unittest.mock import patch

from modules.ann.ann_features import priority_names
from modules.ann.evaluate import accuracy_score, confusion_matrix
from modules.ann.mlp_model import ManualMLP, split_dataset, train_mlp
from modules.ann.priority_module import predict_priority


class ManualNetworkTests(unittest.TestCase):
    def test_forward_pass_and_stable_softmax(self):
        """Zero weights give uniform outputs and large logits remain finite and normalized."""
        model = ManualMLP()
        for weights in model.coefs_:
            for row in weights:
                row[:] = [0.0] * len(row)
        activations = model.forward([0.0] * 7)
        self.assertEqual([len(layer) for layer in activations], [7, 4, 3, 4])
        self.assertEqual(activations[-1], [0.25] * 4)
        model.intercepts_[-1] = [1000.0, 1001.0, 999.0, -1000.0]
        probabilities = model.predict_proba([[0.0] * 7])[0]
        self.assertTrue(all(math.isfinite(value) and 0 <= value <= 1 for value in probabilities))
        self.assertAlmostEqual(sum(probabilities), 1.0)
        self.assertAlmostEqual(probabilities[1], 1 / (math.exp(-1) + 1 + math.exp(-2)))

    def test_backpropagation_matches_numerical_derivatives(self):
        """Finite differences independently verify every weight and bias gradient."""
        model = ManualMLP()
        features = [0.5, 1.0, 0.3, 0.7, 0.4, 0.2, -1.0]
        target = 2
        _, weight_gradients, bias_gradients = model.loss_and_gradients(features, target)
        epsilon = 1e-5
        for layer, weights in enumerate(model.coefs_):
            for row_index, row in enumerate(weights):
                for column, original in enumerate(row):
                    row[column] = original + epsilon
                    plus = -math.log(model.forward(features)[-1][target])
                    row[column] = original - epsilon
                    minus = -math.log(model.forward(features)[-1][target])
                    row[column] = original
                    numerical = (plus - minus) / (2 * epsilon)
                    self.assertAlmostEqual(weight_gradients[layer][row_index][column], numerical, places=6)
            for neuron, original in enumerate(model.intercepts_[layer]):
                model.intercepts_[layer][neuron] = original + epsilon
                plus = -math.log(model.forward(features)[-1][target])
                model.intercepts_[layer][neuron] = original - epsilon
                minus = -math.log(model.forward(features)[-1][target])
                model.intercepts_[layer][neuron] = original
                self.assertAlmostEqual(bias_gradients[layer][neuron], (plus - minus) / (2 * epsilon), places=6)

    def test_weight_update_reduces_loss(self):
        """A small update follows the negative gradient for weights and biases."""
        model = ManualMLP()
        features = [0.0, 1.0, 0.2, 0.3, 0.5, 0.4, -1.0]
        loss, weights, biases = model.loss_and_gradients(features, 1)
        previous_weights = copy.deepcopy(model.coefs_)
        previous_biases = copy.deepcopy(model.intercepts_)
        model.update_weights(weights, biases, 0.001)
        for layer in range(3):
            for row in range(len(weights[layer])):
                for column in range(len(weights[layer][row])):
                    self.assertAlmostEqual(model.coefs_[layer][row][column],
                                           previous_weights[layer][row][column] - 0.001 * weights[layer][row][column])
            for neuron in range(len(biases[layer])):
                self.assertAlmostEqual(model.intercepts_[layer][neuron],
                                       previous_biases[layer][neuron] - 0.001 * biases[layer][neuron])
        self.assertLess(model.loss_and_gradients(features, 1)[0], loss)

    def test_training_is_reproducible_and_learns(self):
        """Seeded manual SGD changes parameters and decreases training loss."""
        features = [[0.0, 1.0, index / 3, index / 3, 0.5, 0.2, -1.0] for index in range(4)] * 3
        labels = priority_names * 3
        first = ManualMLP(epochs=80)
        initial = copy.deepcopy(first.coefs_)
        first.fit(features, labels)
        second = ManualMLP(epochs=80).fit(features, labels)
        self.assertNotEqual(first.coefs_, initial)
        self.assertLess(first.loss_history_[-1], first.loss_history_[0] * 0.8)
        self.assertEqual(first.coefs_, second.coefs_)
        self.assertEqual(first.intercepts_, second.intercepts_)

    def test_manual_validation_rejects_bad_training_data(self):
        """Bad dimensions, types, labels and nonfinite values produce error dictionaries."""
        good = [[0.0] * 7 for _ in range(4)]
        cases = [(None, priority_names), (good, None), (good, priority_names[:3]),
                 (good, ["Low", "Normal", "High", "Unknown"]), (good, [["Low"]] * 4)]
        for value in (True, "0", None, float("nan"), float("inf"), 10**500):
            bad = copy.deepcopy(good)
            bad[0][0] = value
            cases.append((bad, priority_names))
        for features, labels in cases:
            self.assertEqual(train_mlp(features, labels)["status"], "error")

    def test_prediction_contract_uses_model_class_order(self):
        """The public adapter accepts Python lists and returns the existing JSON contract."""
        model = ManualMLP()
        model.classes_ = ["Urgent", "Normal", "Low", "High"]
        model.intercepts_[-1] = [0.0, 0.0, 0.0, 100.0]
        request = {"user_role": "Student", "request_type": "Urgent_Service_Request",
                   "severity": 3, "time_sensitivity": 3, "crowd_level": 3, "distance": 5}
        with patch("modules.ann.mlp_model.get_model", return_value=model):
            result = predict_priority(request)
        self.assertEqual(set(result), {"status", "priority", "confidence"})
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["priority"], "High")
        self.assertIsInstance(result["confidence"], float)


class ManualSplitAndMetricTests(unittest.TestCase):
    def test_split_is_disjoint_stratified_and_reproducible(self):
        """Every source row appears once, labels stay aligned and both sets contain all classes."""
        labels = ["Low"] * 237 + ["Normal"] * 369 + ["High"] * 342 + ["Urgent"] * 252
        features = [[float(index)] + [0.0] * 6 for index in range(len(labels))]
        dataset = {"status": "ok", "features": features, "labels": labels}
        original = copy.deepcopy(dataset)
        with patch("modules.ann.mlp_model.load_dataset", return_value=dataset):
            first = split_dataset()
            second = split_dataset()
        self.assertEqual(first, second)
        self.assertEqual(dataset, original)
        self.assertEqual(len(first["train_features"]), 960)
        self.assertEqual(len(first["test_features"]), 240)
        train_ids = {int(row[0]) for row in first["train_features"]}
        test_ids = {int(row[0]) for row in first["test_features"]}
        self.assertFalse(train_ids & test_ids)
        self.assertEqual(train_ids | test_ids, set(range(1200)))
        for partition in ("train", "test"):
            self.assertEqual(set(first[partition + "_labels"]), set(priority_names))
            for row, label in zip(first[partition + "_features"], first[partition + "_labels"]):
                self.assertEqual(labels[int(row[0])], label)

    def test_split_rejects_insufficient_classes_and_propagates_load_error(self):
        """Splitting returns a clear error when any class cannot appear in both partitions."""
        dataset = {"status": "ok", "features": [[0.0] * 7] * 4, "labels": priority_names}
        with patch("modules.ann.mlp_model.load_dataset", return_value=dataset):
            self.assertEqual(split_dataset()["status"], "error")
        error = {"status": "error", "message": "Missing CSV"}
        with patch("modules.ann.mlp_model.load_dataset", return_value=error):
            self.assertEqual(split_dataset(), error)

    def test_metrics_match_hand_counted_examples(self):
        """Metric calculations use actual rows and predicted columns in the specified order."""
        actual = ["Low", "Normal", "High", "Urgent"]
        predicted = ["Low", "High", "High", "Normal"]
        self.assertEqual(accuracy_score(actual, predicted), 0.5)
        self.assertEqual(confusion_matrix(actual, predicted, priority_names),
                         [[1, 0, 0, 0], [0, 0, 1, 0], [0, 0, 1, 0], [0, 1, 0, 0]])
        self.assertEqual(accuracy_score([0, 1, 1], [0, 0, 1]), 2 / 3)
        with self.assertRaises(ValueError):
            accuracy_score([], [])
        with self.assertRaises(ValueError):
            confusion_matrix(["Low"], ["unknown"], priority_names)


if __name__ == "__main__":
    unittest.main()
