from sklearn.metrics import accuracy_score


def baseline(model, features, labels):
    """Save a reference score for later comparison with newly labeled data."""
    return accuracy_score(labels, model.predict(features))
