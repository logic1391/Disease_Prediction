import math
import pickle
import warnings
from pathlib import Path

import pandas as pd
from flask import Flask, render_template, request

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent


def load_model(filename):
    """Load a pickled scikit-learn model that lives next to this file."""
    with open(BASE_DIR / filename, "rb") as f:
        # The models were pickled with scikit-learn 1.0.2. Newer versions load
        # them fine (predictions verified identical) but emit an
        # InconsistentVersionWarning on every start, so silence just that.
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", message=".*Trying to unpickle estimator.*")
            return pickle.load(f)


# Load models
diabetes_model = load_model('diabetes_model.sav')
heart_model = load_model('heart_disease_model.sav')
parkinsons_model = load_model('parkinsons_model.sav')


# Form field names, in the exact order each model was trained on
DIABETES_FIELDS = ['Pregnancies', 'Glucose', 'BloodPressure', 'SkinThickness',
                   'Insulin', 'BMI', 'DPF', 'Age']
HEART_FIELDS = ['age', 'sex', 'cp', 'trestbps', 'chol', 'fbs', 'restecg',
                'thalach', 'exang', 'oldpeak', 'slope', 'ca', 'thal']
PARKINSONS_FIELDS = [f'f{i}' for i in range(1, 23)]


def read_features(fields, model):
    """Read numeric form fields into a one-row DataFrame for the model.

    Raises ValueError with a user-friendly message if a field is missing
    or not a finite number.
    """
    values = []
    for name in fields:
        raw = request.form.get(name, '').strip()
        if raw == '':
            raise ValueError("Please fill in every field before predicting.")
        try:
            value = float(raw)
        except ValueError:
            raise ValueError(f"'{raw}' is not a valid number.") from None
        if not math.isfinite(value):
            raise ValueError(f"'{raw}' is not a valid number.")
        values.append(value)

    # Use the model's own column names so scikit-learn doesn't warn
    return pd.DataFrame([values], columns=model.feature_names_in_)


def render_error(section, message):
    return render_template(
        "index.html",
        active_section=section,
        error=message,
        form=request.form,
    ), 400


# ================= HOME =================

@app.route('/')
def home():
    return render_template("index.html", form={})


# ================= DIABETES =================

@app.route('/predict_diabetes', methods=['POST'])
def predict_diabetes():

    try:
        data = read_features(DIABETES_FIELDS, diabetes_model)
    except ValueError as e:
        return render_error("diabetes", str(e))

    prediction = diabetes_model.predict(data)

    if prediction[0] == 1:
        result = "The person is diabetic"
    else:
        result = "The person is not diabetic"

    return render_template(
        "index.html",
        diabetes_result=result,
        active_section="diabetes",
        form=request.form,
    )


# ================= HEART =================

@app.route('/predict_heart', methods=['POST'])
def predict_heart():

    try:
        data = read_features(HEART_FIELDS, heart_model)
    except ValueError as e:
        return render_error("heart", str(e))

    prediction = heart_model.predict(data)

    # Risk percentage = model's probability of the "heart disease" class
    risk = round(float(heart_model.predict_proba(data)[0][1]) * 100)

    if prediction[0] == 1:
        result = "High Risk of Heart Disease"
    else:
        result = "Low Risk of Heart Disease"

    return render_template(
        "index.html",
        heart_result=result,
        heart_risk=risk,
        active_section="heart",
        form=request.form,
    )


# ================= PARKINSON =================

@app.route('/predict_parkinsons', methods=['POST'])
def predict_parkinsons():

    try:
        data = read_features(PARKINSONS_FIELDS, parkinsons_model)
    except ValueError as e:
        return render_error("parkinsons", str(e))

    prediction = parkinsons_model.predict(data)

    if prediction[0] == 1:
        result = "Parkinson's Disease Detected"
    else:
        result = "No Parkinson's Disease"

    return render_template(
        "index.html",
        parkinsons_result=result,
        active_section="parkinsons",
        form=request.form,
    )


# ================= RUN SERVER =================

if __name__ == "__main__":
    app.run(debug=True)
