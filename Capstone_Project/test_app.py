from app import app


def test_health():
    response = app.test_client().get("/health")
    assert response.status_code == 200
    assert response.json == {"status": "ok"}


def test_prediction():
    row = {
        "Pregnancies": 1,
        "Glucose": 89,
        "BloodPressure": 66,
        "SkinThickness": 23,
        "Insulin": 94,
        "BMI": 28.1,
        "DiabetesPedigreeFunction": 0.167,
        "Age": 50,
    }
    response = app.test_client().post("/diabetesPrediction", json={"data": [row]})
    assert response.status_code == 200
    assert response.json == {"predictions": ["Negative"]}


def test_missing_fields():
    response = app.test_client().post("/diabetesPrediction", json={"data": [{}]})
    assert response.status_code == 400
    assert "Glucose" in response.json["error"]
