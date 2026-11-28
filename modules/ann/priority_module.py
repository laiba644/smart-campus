from math import isfinite

from modules.ann.ann_features import make_feature_vector, priority_names


def predict_priority(request):
    """Return learned request priority and probability, or a safe error dictionary."""
    features = make_feature_vector(request)
    if isinstance(features, dict):
        return features
    try:
        from modules.ann.mlp_model import get_model

        model = get_model()
        if isinstance(model, dict):
            return model
        probabilities = model.predict_proba([features])[0]
        class_index = max(range(len(probabilities)), key=probabilities.__getitem__)
        priority = str(model.classes_[class_index])
        confidence = float(probabilities[class_index])
        if priority not in priority_names or not isfinite(confidence) or not 0 <= confidence <= 1:
            return {"status": "error", "message": "The priority model returned an invalid prediction."}
        return {"status": "ok", "priority": priority, "confidence": confidence}
    except ImportError:
        return {"status": "error", "message": "The ANN module could not be loaded."}
    except (OSError, TypeError, ValueError, OverflowError) as error:
        return {"status": "error", "message": "Priority prediction failed: " + str(error)}
