from hashlib import sha256

from app import FEATURES, app, model
from dataset import CSV, split_data
from monitor import glucose_shift


def test_release_matches_source():
    response = app.test_client().get("/version")
    assert response.status_code == 200
    assert response.json["model_uri"].startswith("models:/capstone_diabetes/")
    assert response.json["run_id"]
    assert response.json["data_sha256"] == sha256(CSV.read_bytes()).hexdigest()


def test_training_and_api_contract():
    train, test, _, _ = split_data()
    assert list(train.columns) == FEATURES == list(model.feature_names_in_)
    assert train.index.intersection(test.index).empty
    assert model.steps[0][1].n_samples_seen_ == len(train)


def test_simulated_drift():
    _, batch, _, _ = split_data()
    shifted = batch.assign(Glucose=batch["Glucose"] + 40)
    assert glucose_shift(model, batch) < 0.5
    assert glucose_shift(model, shifted) >= 0.5
