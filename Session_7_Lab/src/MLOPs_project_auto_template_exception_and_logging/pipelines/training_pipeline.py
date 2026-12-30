import joblib

from ..components.data_ingestion import load_split
from ..components.model_monitoring import baseline
from ..components.model_training import fit_model
from ..logger import logger
from ..utils import MODEL


def train():
    X_train, X_test, y_train, y_test = load_split()
    logger.info("Training on %d rows", len(X_train))
    model = fit_model(X_train, y_train)
    score = baseline(model, X_test, y_test)
    logger.info("Held-out accuracy %.3f", score)
    joblib.dump(model, MODEL)
    return X_test.head(1), score
