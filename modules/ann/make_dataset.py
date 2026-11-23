import csv
import os
import random
import tempfile
from pathlib import Path

from modules.ann.ann_features import make_feature_vector, priority_names, request_values, role_values


DATASET_PATH = Path(__file__).with_name("priority_dataset.csv")
SEED = 42
columns = ["user_role", "request_type", "severity", "time_sensitivity", "crowd_level", "distance", "eligibility", "priority"]


def make_dataset(path=DATASET_PATH, sample_count=1200, seed=SEED):
    """Atomically save reproducible synthetic requests labeled by an explicit score."""
    if type(sample_count) is not int or sample_count < 20:
        return {"status": "error", "message": "At least 20 samples are required."}
    temporary_path = None
    try:
        generator = random.Random(seed)
        path = Path(path)
        counts = dict.fromkeys(priority_names, 0)
        with tempfile.NamedTemporaryFile(mode="w", newline="", encoding="utf-8", dir=path.parent, delete=False) as stream:
            temporary_path = stream.name
            writer = csv.DictWriter(stream, fieldnames=columns)
            writer.writeheader()
            for _ in range(sample_count):
                request = {
                    "user_role": generator.choice(list(role_values)),
                    "request_type": generator.choice(list(request_values)),
                    "severity": generator.randint(1, 5),
                    "time_sensitivity": generator.randint(1, 5),
                    "crowd_level": generator.randint(1, 5),
                    "distance": round(generator.uniform(0, 15), 2),
                    "eligibility": -1,
                }
                features = make_feature_vector(request)
                # Synthetic policy: severity/time dominate; crowd and distance add urgency.
                score = 0.45 * features[2] + 0.40 * features[3] + 0.10 * features[4] + 0.05 * features[5]
                label = priority_names[sum(score >= threshold for threshold in (0.32, 0.52, 0.72))]
                request["priority"] = label
                counts[label] += 1
                writer.writerow(request)
        os.replace(temporary_path, path)
        return {"status": "ok", "path": str(path), "counts": counts}
    except (OSError, TypeError, ValueError) as error:
        return {"status": "error", "message": "Cannot generate dataset: " + str(error)}
    finally:
        if temporary_path is not None and os.path.exists(temporary_path):
            os.unlink(temporary_path)


def load_dataset(path=DATASET_PATH):
    """Load validated CSV rows and return scaled features, class labels and binary flags."""
    features_list, labels = [], []
    try:
        with Path(path).open(newline="", encoding="utf-8") as stream:
            reader = csv.DictReader(stream)
            if reader.fieldnames != columns:
                raise ValueError("Unexpected CSV columns.")
            for row_number, row in enumerate(reader, start=2):
                if None in row or any(value is None for value in row.values()):
                    raise ValueError("Unexpected column count on row " + str(row_number))
                for field in columns[2:7]:
                    row[field] = float(row[field])
                features = make_feature_vector(row)
                if isinstance(features, dict) or row["priority"] not in priority_names:
                    raise ValueError("Invalid dataset row " + str(row_number))
                features_list.append(features)
                labels.append(row["priority"])
        if not labels:
            raise ValueError("Dataset is empty.")
        return {"status": "ok", "features": features_list, "labels": labels,
                "urgent_flags": [int(label in ("High", "Urgent")) for label in labels]}
    except (OSError, TypeError, ValueError, KeyError, csv.Error) as error:
        return {"status": "error", "message": "Cannot load dataset: " + str(error)}


if __name__ == "__main__":
    result = make_dataset()
    print(result)
    raise SystemExit(0 if result["status"] == "ok" else 1)
