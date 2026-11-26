import math
import pickle
import warnings
from pathlib import Path

import pandas as pd
from flask import Flask, jsonify, render_template, request

from diseases import DISEASES, fields_in_order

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

MODELS = {
    "diabetes": diabetes_model,
    "heart": heart_model,
    "parkinsons": parkinsons_model,
}

# Form field names, in the exact order each model was trained on
DIABETES_FIELDS = DISEASES["diabetes"]["order"]
HEART_FIELDS = DISEASES["heart"]["order"]
PARKINSONS_FIELDS = DISEASES["parkinsons"]["order"]


class InvalidInput(ValueError):
    """Raised when submitted values can't be fed to a model.

    `message` is a summary for the whole form, `fields` maps each bad field
    name to its own message.
    """

    def __init__(self, message, fields):
        super().__init__(message)
        self.fields = fields


def fmt(value):
    """Format a range bound without a trailing '.0'."""
    return f"{value:g}"


def read_features(slug, source):
    """Validate submitted values and build a one-row DataFrame for the model.

    `source` is any mapping of field name -> value (form data or JSON).
    Raises InvalidInput describing every missing, non-numeric or
    out-of-range field.
    """
    model = MODELS[slug]
    values, errors = [], {}
    missing = 0

    for spec in fields_in_order(DISEASES[slug]):
        name, label = spec["name"], spec["short"]
        raw = source.get(name, '')
        raw = '' if raw is None else str(raw).strip()

        if raw == '':
            missing += 1
            errors[name] = f"Enter a value for {label}."
            continue
        try:
            value = float(raw)
        except ValueError:
            errors[name] = f"{label}: '{raw}' is not a number."
            continue
        if not math.isfinite(value):
            errors[name] = f"{label}: '{raw}' is not a number."
            continue
        if not spec["min"] <= value <= spec["max"]:
            unit = f" {spec['unit']}" if spec["unit"] and spec["kind"] == "number" else ""
            errors[name] = (f"{label} must be between {fmt(spec['min'])} "
                            f"and {fmt(spec['max'])}{unit}.")
            continue
        if spec["kind"] == "select" and value not in [v for v, _ in spec["options"]]:
            errors[name] = f"Choose one of the listed options for {label}."
            continue
        values.append(value)

    if errors:
        if missing == len(errors):
            summary = "Please fill in every field before predicting."
        elif len(errors) == 1:
            summary = next(iter(errors.values()))
        else:
            summary = f"{len(errors)} fields need attention before predicting."
        raise InvalidInput(summary, errors)

    # Use the model's own column names so scikit-learn doesn't warn
    return pd.DataFrame([values], columns=model.feature_names_in_)


def predict(slug, source):
    """Run one disease model and describe the result.

    Returns a JSON-friendly dict. `probability` is only set for models that
    estimate one (the heart model); the linear SVMs report their signed
    decision score instead, which is a distance from the decision boundary,
    not a probability.
    """
    disease = DISEASES[slug]
    model = MODELS[slug]
    data = read_features(slug, source)

    positive = bool(model.predict(data)[0] == 1)
    result = {
        "disease": slug,
        "prediction": int(positive),
        "positive": positive,
        "label": disease["positive"] if positive else disease["negative"],
        "model": disease["model"],
        "probability": None,
        "decision_score": None,
    }
    if disease["output"] == "probability":
        result["probability"] = round(float(model.predict_proba(data)[0][1]), 4)
    else:
        result["decision_score"] = round(float(model.decision_function(data)[0]), 4)
    return result


@app.template_filter("plain")
def plain_number(value):
    """Write a number without scientific notation (1e-05 -> 0.00001)."""
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        text = repr(value)
        if "e" in text:
            text = f"{value:.10f}".rstrip("0").rstrip(".")
        return text[:-2] if text.endswith(".0") else text
    return value


def render_page(section=None, **context):
    return render_template(
        "index.html",
        diseases=DISEASES,
        active_section=section,
        form=context.pop("form", {}),
        **context,
    )


def form_prediction(slug):
    """Handle a classic (no-JavaScript) form POST for one disease."""
    try:
        result = predict(slug, request.form)
    except InvalidInput as e:
        return render_page(slug, error=str(e), field_errors=e.fields,
                           form=request.form), 400
    return render_page(slug, result=result, form=request.form)


# ================= PAGES =================

@app.route('/')
def home():
    return render_page()


@app.route('/<any(diabetes, heart, parkinsons):slug>')
def disease_page(slug):
    # ?sample=low|high pre-fills the form with a row from the training data
    sample = DISEASES[slug]["samples"].get(request.args.get("sample", ""), {})
    return render_page(slug, form={k: plain_number(v) for k, v in sample.items()})


# ================= FORM POSTS =================

@app.route('/predict_diabetes', methods=['POST'])
def predict_diabetes():
    return form_prediction("diabetes")


@app.route('/predict_heart', methods=['POST'])
def predict_heart():
    return form_prediction("heart")


@app.route('/predict_parkinsons', methods=['POST'])
def predict_parkinsons():
    return form_prediction("parkinsons")


# ================= JSON API =================

@app.route('/api/predict/<slug>', methods=['POST'])
def api_predict(slug):
    """Predict from a JSON object (or form data) of field name -> number.

    200: {"disease", "prediction", "positive", "label", "model",
          "probability", "decision_score"}
    400: {"error": summary, "fields": {name: message}}
    404: unknown disease
    """
    if slug not in DISEASES:
        return jsonify(error=f"Unknown disease '{slug}'.",
                       diseases=list(DISEASES)), 404

    if request.is_json:
        source = request.get_json(silent=True)
        if not isinstance(source, dict):
            return jsonify(error="Send a JSON object of field names to numbers.",
                           fields={}), 400
    else:
        source = request.form

    try:
        return jsonify(predict(slug, source))
    except InvalidInput as e:
        return jsonify(error=str(e), fields=e.fields), 400


@app.route('/api/diseases')
def api_diseases():
    """Describe the fields each model expects, in training order."""
    return jsonify({
        slug: {
            "title": d["title"],
            "output": d["output"],
            "fields": [
                {k: f[k] for k in ("name", "label", "unit", "min", "max")}
                for f in fields_in_order(d)
            ],
        }
        for slug, d in DISEASES.items()
    })


@app.errorhandler(404)
def not_found(e):
    if request.path.startswith('/api/'):
        return jsonify(error="Not found."), 404
    return render_page(not_found=True), 404


# ================= RUN SERVER =================

if __name__ == "__main__":
    app.run(debug=True)
