# 🧠 AI Disease Prediction System

An AI-powered healthcare web application that predicts the likelihood of multiple diseases using Machine Learning models.

## 🚀 Features

- 🩺 Diabetes Prediction
- ❤️ Heart Disease Prediction (with Risk Meter)
- 🧠 Parkinson’s Disease Prediction
- 📊 Interactive Medical Dashboard UI
- 💡 Info Tooltips for each input field
- 💚 ECG-style animated homepage
- 🎯 Real-time prediction results

---

## 🛠️ Tech Stack

- **Frontend:** HTML, CSS
- **Backend:** Flask (Python)
- **Machine Learning:** scikit-learn
- **Visualization:** Custom CSS + SVG animations

---

## 📂 Project Structure

```
Disease_Prediction/
│
├── app.py                    # Flask app and prediction routes
├── requirements.txt
├── diabetes_model.sav        # SVC (linear), 8 features
├── heart_disease_model.sav   # Logistic Regression, 13 features
├── parkinsons_model.sav      # SVC (linear), 22 voice features
│
├── templates/
│   └── index.html
│
└── static/
    └── style.css
```

---

## ⚙️ Setup & Run

```bash
git clone https://github.com/logic1391/Disease_Prediction.git
cd Disease_Prediction

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

python app.py
```

Then open http://127.0.0.1:5000 in your browser.

> The models were saved with scikit-learn 1.0.2. They load and give identical
> predictions on newer scikit-learn versions (tested with 1.9.1), so any
> recent version works.

---

## 📈 How It Works

- Each form posts its values to `/predict_diabetes`, `/predict_heart` or
  `/predict_parkinsons`, which feeds them to the matching model in the order it
  was trained on.
- The heart disease **risk meter** shows the logistic regression model's
  predicted probability of heart disease.
- Missing or non-numeric inputs are rejected with an error message, and the
  values you entered are kept in the form.

---

## ⚠️ Disclaimer

This project is for educational purposes only and is not a substitute for
professional medical advice or diagnosis.
