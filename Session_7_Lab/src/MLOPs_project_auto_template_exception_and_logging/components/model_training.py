from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

from .data_transformation import make_transformer


def fit_model(features, labels):
    pipeline = make_pipeline(make_transformer(), LogisticRegression(max_iter=1000))
    return pipeline.fit(features, labels)
