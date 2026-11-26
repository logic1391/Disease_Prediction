"""Field definitions for each prediction model.

This is the single source of truth for every input: the form field name the
model expects (in training order), its label, unit, allowed range, a plain
language explanation, and sample values. The template renders forms from it
and app.py validates submissions against it.
"""

# Field kinds: "number" renders <input type=number>, "select" renders <select>
# with (value, label) options. Values are always submitted as numbers.

SEX = [(0, "Female"), (1, "Male")]
NO_YES = [(0, "No"), (1, "Yes")]


def num(name, label, unit, lo, hi, step, help, short=None):
    return {
        "name": name, "label": label, "short": short or label, "unit": unit,
        "min": lo, "max": hi, "step": step, "help": help, "kind": "number",
    }


def choice(name, label, options, help, short=None):
    values = [v for v, _ in options]
    return {
        "name": name, "label": label, "short": short or label, "unit": "",
        "min": min(values), "max": max(values), "step": 1, "help": help,
        "kind": "select", "options": options,
    }


DIABETES = {
    "slug": "diabetes",
    "title": "Diabetes",
    "nav": "Diabetes",
    "endpoint": "/predict_diabetes",
    "model": "Support vector machine (linear)",
    "dataset": "Pima Indians Diabetes dataset",
    "output": "score",
    "positive": "Likely diabetic",
    "negative": "Not likely diabetic",
    "positive_side": "diabetic",
    "negative_side": "not diabetic",
    "summary": "Eight routine measurements from a check-up and a glucose tolerance test.",
    "groups": [
        {
            "title": "About the patient",
            "fields": [
                num("Age", "Age", "years", 1, 120, 1,
                    "Age in whole years. The training data only included adults aged 21 and over."),
                num("Pregnancies", "Pregnancies", "times", 0, 20, 1,
                    "How many times the patient has been pregnant. Enter 0 if never, or for male patients."),
            ],
        },
        {
            "title": "Blood tests",
            "fields": [
                num("Glucose", "Glucose", "mg/dL", 0, 500, 1,
                    "Blood sugar two hours after drinking a sugary test drink (oral glucose tolerance test). "
                    "Under 140 mg/dL is usually considered normal."),
                num("Insulin", "Insulin", "µU/mL", 0, 1000, 1,
                    "Insulin in the blood two hours after the glucose drink. Insulin is the hormone "
                    "that moves sugar out of the blood. The dataset uses 0 where it was not measured."),
            ],
        },
        {
            "title": "Body measurements",
            "fields": [
                num("BMI", "Body mass index", "kg/m²", 0, 80, "any",
                    "Weight in kilograms divided by height in metres squared. 18.5 to 24.9 is the usual "
                    "healthy range.", short="BMI"),
                num("BloodPressure", "Diastolic blood pressure", "mm Hg", 0, 200, 1,
                    "The lower number of a blood pressure reading: the pressure in the arteries "
                    "between heartbeats. Around 60 to 80 is typical.", short="Blood pressure"),
                num("SkinThickness", "Skin fold thickness", "mm", 0, 100, 1,
                    "Thickness of a pinch of skin on the back of the upper arm (triceps), measured with "
                    "calipers. It is a rough estimate of body fat.", short="Skin thickness"),
            ],
        },
        {
            "title": "Family history",
            "fields": [
                num("DPF", "Diabetes pedigree function", "score", 0, 3, "any",
                    "A score for how strongly diabetes runs in the family, weighted by how closely related "
                    "each affected relative is. Most people score between 0.1 and 1.0.",
                    short="Pedigree score"),
            ],
        },
    ],
    "samples": {
        "low": {"Pregnancies": 1, "Glucose": 89, "BloodPressure": 66, "SkinThickness": 23,
                "Insulin": 94, "BMI": 28.1, "DPF": 0.167, "Age": 21},
        "high": {"Pregnancies": 2, "Glucose": 197, "BloodPressure": 70, "SkinThickness": 45,
                 "Insulin": 543, "BMI": 30.5, "DPF": 0.158, "Age": 53},
    },
}


HEART = {
    "slug": "heart",
    "title": "Heart disease",
    "nav": "Heart",
    "endpoint": "/predict_heart",
    "model": "Logistic regression",
    "dataset": "UCI heart disease dataset (Kaggle version)",
    "output": "probability",
    "positive": "High risk of heart disease",
    "negative": "Low risk of heart disease",
    "positive_side": "heart disease",
    "negative_side": "no heart disease",
    "summary": "Thirteen findings from a consultation, blood test, ECG and exercise stress test.",
    "groups": [
        {
            "title": "About the patient",
            "fields": [
                num("age", "Age", "years", 1, 120, 1, "Age in whole years."),
                choice("sex", "Sex", SEX, "Biological sex, as recorded in the dataset."),
            ],
        },
        {
            "title": "Symptoms",
            "fields": [
                choice("cp", "Chest pain type",
                       [(0, "Typical angina"), (1, "Atypical angina"),
                        (2, "Non-anginal pain"), (3, "No symptoms")],
                       "The kind of chest pain the patient reports. Angina is chest pain caused by "
                       "reduced blood flow to the heart; typical angina comes on with exertion and eases "
                       "with rest."),
                choice("exang", "Chest pain during exercise", NO_YES,
                       "Whether the stress test brought on angina (exercise-induced angina).",
                       short="Exercise angina"),
            ],
        },
        {
            "title": "Vitals and blood tests",
            "fields": [
                num("trestbps", "Resting blood pressure", "mm Hg", 50, 250, 1,
                    "The upper number of a blood pressure reading taken at rest (systolic). "
                    "Under 120 is considered normal."),
                num("chol", "Cholesterol", "mg/dL", 50, 700, 1,
                    "Total cholesterol in the blood. Under 200 mg/dL is considered desirable."),
                choice("fbs", "Fasting blood sugar above 120 mg/dL", NO_YES,
                       "Whether blood sugar after not eating overnight was above 120 mg/dL, which can "
                       "point to diabetes.", short="High fasting sugar"),
            ],
        },
        {
            "title": "ECG and exercise test",
            "fields": [
                choice("restecg", "Resting ECG",
                       [(0, "Normal"), (1, "ST-T wave abnormality"),
                        (2, "Left ventricular hypertrophy")],
                       "Result of an electrocardiogram (a trace of the heart's electrical activity) taken "
                       "at rest. Hypertrophy means the heart's main pumping chamber has thickened walls."),
                num("thalach", "Maximum heart rate", "bpm", 50, 250, 1,
                    "The highest heart rate reached during the exercise stress test, in beats per minute."),
                num("oldpeak", "ST depression", "mm", 0, 10, "any",
                    "How far one section of the ECG trace (the ST segment) dropped during exercise "
                    "compared with rest. A bigger drop can mean the heart muscle is short of oxygen."),
                choice("slope", "ST segment slope",
                       [(0, "Upsloping"), (1, "Flat"), (2, "Downsloping")],
                       "The direction of the ST segment at peak exercise. The coding follows the dataset."),
            ],
        },
        {
            "title": "Imaging",
            "fields": [
                choice("ca", "Major vessels seen on fluoroscopy",
                       [(0, "0"), (1, "1"), (2, "2"), (3, "3"), (4, "4")],
                       "How many of the major heart arteries showed up clearly when dye was injected and "
                       "filmed with X-ray (fluoroscopy).", short="Vessels"),
                choice("thal", "Thallium scan result",
                       [(0, "Not recorded"), (1, "Fixed defect"), (2, "Normal"),
                        (3, "Reversible defect")],
                       "Result of a thallium stress scan, which shows blood flow into the heart muscle. A "
                       "fixed defect is an area that never gets blood (often old damage); a reversible "
                       "defect only loses blood flow under stress. The coding follows the dataset.",
                       short="Thallium scan"),
            ],
        },
    ],
    "samples": {
        "low": {"age": 67, "sex": 1, "cp": 0, "trestbps": 160, "chol": 286, "fbs": 0,
                "restecg": 0, "thalach": 108, "exang": 1, "oldpeak": 1.5, "slope": 1,
                "ca": 3, "thal": 2},
        "high": {"age": 41, "sex": 0, "cp": 1, "trestbps": 130, "chol": 204, "fbs": 0,
                 "restecg": 0, "thalach": 172, "exang": 0, "oldpeak": 1.4, "slope": 2,
                 "ca": 0, "thal": 2},
    },
}


def voice(i, label, unit, lo, hi, step, help, short=None):
    return num(f"f{i}", label, unit, lo, hi, step, help, short=short)


PARKINSONS = {
    "slug": "parkinsons",
    "title": "Parkinson’s disease",
    "nav": "Parkinson’s",
    "endpoint": "/predict_parkinsons",
    "model": "Support vector machine (linear)",
    "dataset": "Oxford Parkinson’s Disease Detection dataset",
    "output": "score",
    "positive": "Parkinson’s indicators detected",
    "negative": "No Parkinson’s indicators detected",
    "positive_side": "Parkinson’s",
    "negative_side": "healthy",
    "summary": "Twenty-two measurements from software analysis of a sustained vowel recording.",
    "intro": "These values come from voice analysis software (such as Praat) run on a recording of "
             "the patient holding an “ahh” sound. They are not something you can measure by "
             "ear, so the samples are the easiest way to try this model.",
    "groups": [
        {
            "title": "Pitch",
            "fields": [
                voice(1, "Average pitch (MDVP:Fo)", "Hz", 50, 300, "any",
                      "The average fundamental frequency of the voice: how high or low it sounds.",
                      short="Average pitch"),
                voice(2, "Highest pitch (MDVP:Fhi)", "Hz", 50, 700, "any",
                      "The highest fundamental frequency reached during the recording.",
                      short="Highest pitch"),
                voice(3, "Lowest pitch (MDVP:Flo)", "Hz", 50, 300, "any",
                      "The lowest fundamental frequency reached during the recording.",
                      short="Lowest pitch"),
            ],
        },
        {
            "title": "Jitter: pitch wobble",
            "fields": [
                voice(4, "Jitter (%)", "%", 0, 5, "any",
                      "How much the pitch varies from one vocal cycle to the next, as a percentage. "
                      "Steady voices have very low jitter."),
                voice(5, "Jitter (absolute)", "s", 0, 0.01, "any",
                      "The same cycle-to-cycle pitch variation, in seconds rather than as a percentage."),
                voice(6, "Relative average perturbation (RAP)", "", 0, 1, "any",
                      "Pitch variation averaged over each group of three neighbouring cycles.",
                      short="RAP"),
                voice(7, "Pitch perturbation quotient (PPQ)", "", 0, 1, "any",
                      "Pitch variation averaged over each group of five neighbouring cycles.",
                      short="PPQ"),
                voice(8, "Jitter DDP", "", 0, 1, "any",
                      "The average difference between consecutive cycle-to-cycle differences in pitch. "
                      "It is three times RAP."),
            ],
        },
        {
            "title": "Shimmer: loudness wobble",
            "fields": [
                voice(9, "Shimmer", "", 0, 1, "any",
                      "How much the loudness varies from one vocal cycle to the next."),
                voice(10, "Shimmer (dB)", "dB", 0, 5, "any",
                      "The same cycle-to-cycle loudness variation, in decibels."),
                voice(11, "Shimmer APQ3", "", 0, 1, "any",
                      "Loudness variation averaged over each group of three neighbouring cycles."),
                voice(12, "Shimmer APQ5", "", 0, 1, "any",
                      "Loudness variation averaged over each group of five neighbouring cycles."),
                voice(13, "Amplitude perturbation quotient (APQ)", "", 0, 1, "any",
                      "Loudness variation averaged over each group of eleven neighbouring cycles.",
                      short="APQ"),
                voice(14, "Shimmer DDA", "", 0, 1, "any",
                      "The average difference between consecutive cycle-to-cycle differences in "
                      "loudness. It is three times APQ3."),
            ],
        },
        {
            "title": "Noise in the voice",
            "fields": [
                voice(15, "Noise-to-harmonics ratio (NHR)", "", 0, 1, "any",
                      "How much breathy or hoarse noise there is compared with the clear, tonal part of "
                      "the voice. Higher means noisier.", short="NHR"),
                voice(16, "Harmonics-to-noise ratio (HNR)", "dB", 0, 50, "any",
                      "The opposite view: how much clear tone there is compared with noise. Higher means "
                      "a cleaner voice.", short="HNR"),
            ],
        },
        {
            "title": "Signal complexity",
            "fields": [
                voice(17, "Recurrence period density entropy (RPDE)", "", 0, 1, "any",
                      "How irregular the timing of the vocal cycles is. 0 is perfectly periodic, 1 is "
                      "completely irregular.", short="RPDE"),
                voice(18, "Detrended fluctuation analysis (DFA)", "", 0, 1, "any",
                      "How much turbulent, noise-like airflow there is in the voice, measured across "
                      "different time scales.", short="DFA"),
                voice(19, "Spread 1", "", -10, 5, "any",
                      "A nonlinear measure of how widely the pitch varies. Values are usually negative; "
                      "closer to zero means more variation."),
                voice(20, "Spread 2", "", 0, 1, "any",
                      "A second nonlinear measure of pitch variation."),
                voice(21, "Correlation dimension (D2)", "", 0, 5, "any",
                      "How complex the voice signal is. Higher values mean a more complex, less "
                      "predictable signal.", short="D2"),
                voice(22, "Pitch period entropy (PPE)", "", 0, 1, "any",
                      "How unpredictable the pitch is, after allowing for normal small variations. "
                      "Higher values mean less control over pitch.", short="PPE"),
            ],
        },
    ],
    "samples": {
        "low": dict(zip([f"f{i}" for i in range(1, 23)], [
            197.076, 206.896, 192.055, 0.00289, 0.00001, 0.00166, 0.00168, 0.00498, 0.01098,
            0.097, 0.00563, 0.0068, 0.00802, 0.01689, 0.00339, 26.775, 0.422229, 0.741367,
            -7.3483, 0.177551, 1.743867, 0.085569])),
        "high": dict(zip([f"f{i}" for i in range(1, 23)], [
            119.992, 157.302, 74.997, 0.00784, 0.00007, 0.0037, 0.00554, 0.01109, 0.04374,
            0.426, 0.02182, 0.0313, 0.02971, 0.06545, 0.02211, 21.033, 0.414783, 0.815285,
            -4.813031, 0.266482, 2.301442, 0.284654])),
    },
}


DISEASES = {d["slug"]: d for d in (DIABETES, HEART, PARKINSONS)}


def fields_in_order(disease):
    """All field specs of a disease, in the order the model was trained on."""
    by_name = {f["name"]: f for g in disease["groups"] for f in g["fields"]}
    return [by_name[name] for name in disease["order"]]


# Model training order (must match how each model was fitted).
DIABETES["order"] = ['Pregnancies', 'Glucose', 'BloodPressure', 'SkinThickness',
                     'Insulin', 'BMI', 'DPF', 'Age']
HEART["order"] = ['age', 'sex', 'cp', 'trestbps', 'chol', 'fbs', 'restecg',
                  'thalach', 'exang', 'oldpeak', 'slope', 'ca', 'thal']
PARKINSONS["order"] = [f'f{i}' for i in range(1, 23)]
