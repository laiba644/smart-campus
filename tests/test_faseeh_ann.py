import csv
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

from modules.ann import mlp_model
from modules.ann.ann_features import make_feature_vector, priority_names
from modules.ann.make_dataset import load_dataset, make_dataset
from modules.ann.perceptron import Perceptron
from modules.ann.priority_module import predict_priority


REQUEST = {
    "user_role": "Student", "request_type": "Urgent_Service_Request",
    "severity": 5, "time_sensitivity": 5, "crowd_level": 4, "distance": 2,
}


class FeatureTests(unittest.TestCase):
    def test_order_scaling_and_unknown_eligibility(self):
        """Keep the agreed seven-feature ordering and unknown eligibility sentinel."""
        request = {**REQUEST, "user_role": "Staff", "request_type": "Full_Service_Request", "distance": 15}
        self.assertEqual(make_feature_vector(request), [0.5, 0.5, 1.0, 1.0, 0.75, 1.0, -1.0])

    def test_bad_inputs_return_errors(self):
        """Reject invalid values at the public entry point before loading the model."""
        invalid = [None, [], {}, {**REQUEST, "user_role": []}, {**REQUEST, "request_type": 1}]
        for field in ("severity", "time_sensitivity", "crowd_level", "distance"):
            invalid.extend({**REQUEST, field: value} for value in (True, None, "5", float("nan"), float("inf"), -1, 10**500))
        invalid.extend({**REQUEST, "eligibility": value} for value in (True, 2, None, "1", float("nan")))
        for request in invalid:
            with self.subTest(request=request):
                self.assertEqual(predict_priority(request)["status"], "error")


class DatasetTests(unittest.TestCase):
    def test_reproducible_csv_round_trip(self):
        """The same seed produces identical data with four classes and consistent binary labels."""
        with tempfile.TemporaryDirectory() as directory:
            first, second = Path(directory) / "first.csv", Path(directory) / "second.csv"
            generated = make_dataset(first)
            self.assertEqual(generated["status"], "ok")
            self.assertEqual(make_dataset(second)["status"], "ok")
            self.assertEqual(first.read_bytes(), second.read_bytes())
            self.assertEqual(set(generated["counts"]), set(priority_names))
            self.assertTrue(all(count >= 100 for count in generated["counts"].values()))
            dataset = load_dataset(first)
            self.assertEqual(len(dataset["labels"]), 1200)
            self.assertEqual(dataset["urgent_flags"], [int(label in ("High", "Urgent")) for label in dataset["labels"]])
            self.assertTrue(all(features[6] == -1 for features in dataset["features"]))

    def test_missing_and_corrupt_datasets(self):
        """Missing files and invalid CSV rows produce error dictionaries."""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "data.csv"
            self.assertEqual(load_dataset(path)["status"], "error")
            make_dataset(path, sample_count=20)
            with path.open(newline="", encoding="utf-8") as stream:
                rows = list(csv.reader(stream))
            original_severity = rows[1][2]
            rows[1][2] = "nan"
            with path.open("w", newline="", encoding="utf-8") as stream:
                csv.writer(stream).writerows(rows)
            self.assertEqual(load_dataset(path)["status"], "error")
            rows[1][2] = original_severity
            rows[1].append("unexpected")
            with path.open("w", newline="", encoding="utf-8") as stream:
                csv.writer(stream).writerows(rows)
            self.assertEqual(load_dataset(path)["status"], "error")
            self.assertEqual(make_dataset(path, sample_count=True)["status"], "error")


class ModelTests(unittest.TestCase):
    def test_perceptron_learns_and_gate(self):
        """The handwritten update rule learns a simple linearly separable problem."""
        model = Perceptron(2)
        samples = [[0, 0], [0, 1], [1, 0], [1, 1]]
        labels = [0, 0, 0, 1]
        self.assertEqual(model.train(samples, labels)["status"], "ok")
        self.assertEqual([model.predict(row) for row in samples], labels)
        previous = (model.weights[:], model.bias)
        self.assertEqual(model.train(samples, [0, 1])["status"], "error")
        self.assertEqual((model.weights, model.bias), previous)
        self.assertEqual(model.predict([float("nan"), 0])["status"], "error")

    def test_invalid_mlp_training(self):
        """An invalid matrix or missing priority classes cannot become a fitted model."""
        for features, labels in (([], []), ([[0] * 6] * 4, priority_names), ([[0] * 7], ["Low"])):
            self.assertEqual(mlp_model.train_mlp(features, labels)["status"], "error")

    def test_real_model_architecture_and_priority_extremes(self):
        """Real inference uses the specified network and distinguishes low from urgent requests."""
        model = mlp_model.get_model()
        self.assertEqual([(len(weights), len(weights[0])) for weights in model.coefs_], [(7, 4), (4, 3), (3, 4)])
        for value, expected in ((1, "Low"), (5, "Urgent")):
            result = predict_priority({**REQUEST, "severity": value, "time_sensitivity": value})
            self.assertEqual(result["priority"], expected)
            self.assertEqual(set(result), {"status", "priority", "confidence"})
            self.assertGreaterEqual(result["confidence"], 0)
            self.assertLessEqual(result["confidence"], 1)

    def test_concurrent_first_requests_train_once(self):
        """Concurrent first calls share one model and publish it only after training succeeds."""
        candidate = object()
        dataset = {"status": "ok", "train_features": [[0] * 7], "train_labels": ["Low"]}
        with patch.object(mlp_model, "_model", None), \
             patch.object(mlp_model, "split_dataset", return_value=dataset), \
             patch.object(mlp_model, "train_mlp", return_value=candidate) as train:
            with ThreadPoolExecutor(max_workers=4) as executor:
                models = list(executor.map(lambda _: mlp_model.get_model(), range(8)))
            self.assertTrue(all(model is candidate for model in models))
            train.assert_called_once()

    def test_failed_training_can_be_retried(self):
        """A failed training attempt is returned safely and leaves the cache available for retry."""
        dataset = {"status": "ok", "train_features": [[0] * 7], "train_labels": ["Low"]}
        candidate = object()
        error = {"status": "error", "message": "Training failed."}
        with patch.object(mlp_model, "_model", None), \
             patch.object(mlp_model, "split_dataset", return_value=dataset), \
             patch.object(mlp_model, "train_mlp", side_effect=[error, candidate]):
            self.assertEqual(predict_priority(REQUEST), error)
            self.assertIs(mlp_model.get_model(), candidate)


if __name__ == "__main__":
    unittest.main()
