from flask import Flask, render_template, request
import pickle

app = Flask(__name__)

# Load models
diabetes_model = pickle.load(open('diabetes_model.sav','rb'))
heart_model = pickle.load(open('heart_disease_model.sav','rb'))
parkinsons_model = pickle.load(open('parkinsons_model.sav','rb'))


# ================= HOME =================

@app.route('/')
def home():
    return render_template("index.html")


# ================= DIABETES =================

@app.route('/predict_diabetes', methods=['POST'])
def predict_diabetes():

    data = [
        float(request.form['Pregnancies']),
        float(request.form['Glucose']),
        float(request.form['BloodPressure']),
        float(request.form['SkinThickness']),
        float(request.form['Insulin']),
        float(request.form['BMI']),
        float(request.form['DPF']),
        float(request.form['Age'])
    ]

    prediction = diabetes_model.predict([data])

    if prediction[0] == 1:
        result = "The person is diabetic"
    else:
        result = "The person is not diabetic"

    return render_template(
        "index.html",
        diabetes_result=result,
        active_section="diabetes"
    )


# ================= HEART =================

@app.route('/predict_heart', methods=['POST'])
def predict_heart():

    data = [
        float(request.form['age']),
        float(request.form['sex']),
        float(request.form['cp']),
        float(request.form['trestbps']),
        float(request.form['chol']),
        float(request.form['fbs']),
        float(request.form['restecg']),
        float(request.form['thalach']),
        float(request.form['exang']),
        float(request.form['oldpeak']),
        float(request.form['slope']),
        float(request.form['ca']),
        float(request.form['thal'])
    ]

    prediction = heart_model.predict([data])

    # Risk percentage (simple demo logic)
    if prediction[0] == 1:
        result = "High Risk of Heart Disease"
        risk = 72
    else:
        result = "Low Risk of Heart Disease"
        risk = 18

    return render_template(
        "index.html",
        heart_result=result,
        heart_risk=risk,
        active_section="heart"
    )


# ================= PARKINSON =================

@app.route('/predict_parkinsons', methods=['POST'])
def predict_parkinsons():

    data = [
        float(request.form['f1']),
        float(request.form['f2']),
        float(request.form['f3']),
        float(request.form['f4']),
        float(request.form['f5']),
        float(request.form['f6']),
        float(request.form['f7']),
        float(request.form['f8']),
        float(request.form['f9']),
        float(request.form['f10']),
        float(request.form['f11']),
        float(request.form['f12']),
        float(request.form['f13']),
        float(request.form['f14']),
        float(request.form['f15']),
        float(request.form['f16']),
        float(request.form['f17']),
        float(request.form['f18']),
        float(request.form['f19']),
        float(request.form['f20']),
        float(request.form['f21']),
        float(request.form['f22'])
    ]

    prediction = parkinsons_model.predict([data])

    if prediction[0] == 1:
        result = "Parkinson's Disease Detected"
    else:
        result = "No Parkinson's Disease"

    return render_template(
        "index.html",
        parkinsons_result=result,
        active_section="parkinsons"
    )


# ================= RUN SERVER =================

if __name__ == "__main__":
    app.run(debug=True)