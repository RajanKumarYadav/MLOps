from functools import lru_cache

import joblib

from ..utils import MODEL


@lru_cache(maxsize=1)
def load_model():
    """Reuse the same pipeline until the process restarts."""
    return joblib.load(MODEL)


def infer(frame):
    return load_model().predict(frame)
