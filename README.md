# Disease Prediction

A Flask web app that runs three machine-learning models on routine clinical
measurements and shows what each one predicts, for educational use.

| Screen | Model | Inputs | Result shown |
| --- | --- | --- | --- |
| Diabetes | Linear SVM | 8 check-up and blood-test values | Yes / no plus the SVM decision score |
| Heart disease | Logistic regression | 13 consultation, ECG and stress-test findings | Probability of heart disease (%) |
| Parkinson's disease | Linear SVM | 22 voice-recording measurements | Yes / no plus the SVM decision score |

![Overview screen](docs/overview.jpg)

![Diabetes screen with a result](docs/diabetes-result.jpg)

## Features

- An overview page, then one screen per disease (`/diabetes`, `/heart`, `/parkinsons`).
- Inputs grouped the way a clinician would collect them, each with its unit,
  allowed range and a **?** button that explains the measurement in plain language.
  Coded fields (sex, chest pain type, ECG result…) are drop-downs instead of bare numbers.
- **Low-risk / High-risk sample** buttons fill the form with real rows from the
  training datasets, so anyone can try a model in one click.
- Results appear without a page reload, with an honest visualisation:
  - heart disease: the model's own probability on a 0–100% bar with the 50% threshold;
  - diabetes and Parkinson's: the SVM's signed **decision score** (distance from the
    decision boundary) on a scale with the boundary and margin marked. SVMs don't
    produce probabilities, so none is invented.
- Every field is validated on the server (missing, non-numeric, out of range,
  invalid option); errors are shown per field and the entered values are kept.
- Responsive from phone to desktop, keyboard accessible, light and dark themes
  (follows the system setting, with a toggle).
- Works without JavaScript: tabs and sample buttons are ordinary links, and the
  forms fall back to classic POSTs.

## Setup & run

```bash
git clone https://github.com/logic1391/Disease_Prediction.git
cd Disease_Prediction

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

python app.py
```

Then open http://127.0.0.1:5000.

> The models were saved with scikit-learn 1.0.2. They load and give identical
> predictions on newer versions (tested with 1.9.1).

Run the tests with:

```bash
python -m unittest discover tests
```

## JSON API

`POST /api/predict/<disease>` where `<disease>` is `diabetes`, `heart` or
`parkinsons`. Send a JSON object (or form data) of field name to number. The
field names are listed by `GET /api/diseases`.

```bash
curl -X POST http://127.0.0.1:5000/api/predict/diabetes \
  -H 'Content-Type: application/json' \
  -d '{"Pregnancies":2,"Glucose":197,"BloodPressure":70,"SkinThickness":45,
       "Insulin":543,"BMI":30.5,"DPF":0.158,"Age":53}'
```

```json
{"disease": "diabetes", "prediction": 1, "positive": true,
 "label": "Likely diabetic", "model": "Support vector machine (linear)",
 "probability": null, "decision_score": 0.5933}
```

`probability` is only set by the heart model; `decision_score` only by the two
SVMs. Invalid input returns `400` with `{"error": "...", "fields": {"Glucose": "..."}}`;
an unknown disease returns `404`.

The original form endpoints (`/predict_diabetes`, `/predict_heart`,
`/predict_parkinsons`) still accept the same form fields.

## Project structure

```
Disease_Prediction/
├── app.py                    # Flask routes, validation, prediction
├── diseases.py               # every field: label, unit, range, help text, samples
├── requirements.txt
├── diabetes_model.sav        # SVC (linear), 8 features
├── heart_disease_model.sav   # Logistic regression, 13 features
├── parkinsons_model.sav      # SVC (linear), 22 voice features
├── templates/index.html      # all screens (Jinja)
├── static/
│   ├── style.css
│   ├── app.js                # tabs, samples, fetch-based results
│   └── fonts/                # Hanken Grotesk (SIL Open Font License)
├── tests/test_app.py
└── docs/                     # README screenshots
```

To change a label, range or explanation, edit `diseases.py`; the form, the
validation and the API all read from it.

## Known limitations

- The models were trained on small, old research datasets (Pima Indians
  Diabetes, the Kaggle version of the UCI Cleveland heart data, and the Oxford
  Parkinson's voice dataset) and have not been validated on real patients.
- The heart model follows the Kaggle dataset's `target` coding, which is known
  to disagree with the original UCI labels for some features (for example, the
  model rates men and patients with exercise angina as *lower* risk). Treat its
  output as a demonstration of the technique, not of cardiology.

## Disclaimer

This project is for educational purposes only. It is not a medical device and
is not a substitute for professional medical advice, diagnosis or treatment.
