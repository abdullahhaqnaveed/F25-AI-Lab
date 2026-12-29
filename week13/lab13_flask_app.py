"""
Lab 13 Flask interface - enter passenger details, get survival prediction.
Run:  python lab13_flask_app.py   then open http://127.0.0.1:5000
"""
import pickle

import pandas as pd
from flask import Flask, render_template_string, request

app = Flask(__name__)

with open("titanic_model.pkl", "rb") as f:
    model = pickle.load(f)

PAGE = """
<!doctype html>
<title>Titanic Survival Predictor</title>
<h2>Would this passenger survive?</h2>
<form method="post">
  Ticket class:
  <select name="Pclass"><option>1</option><option>2</option>
  <option selected>3</option></select><br><br>
  Sex:
  <select name="Sex"><option>female</option><option>male</option></select><br><br>
  Age: <input name="Age" required><br><br>
  Siblings/spouse aboard: <input name="SibSp" value="0" required><br><br>
  Parents/children aboard: <input name="Parch" value="0" required><br><br>
  Fare paid: <input name="Fare" required><br><br>
  Port of embarkation:
  <select name="Embarked"><option>S</option><option>C</option>
  <option>Q</option></select><br><br>
  <button type="submit">Predict</button>
</form>
{% if result %}<h3>{{ result }}</h3>{% endif %}
{% if error %}<h3 style="color:red">{{ error }}</h3>{% endif %}
"""


@app.route("/", methods=["GET", "POST"])
def home():
    result, error = None, None
    if request.method == "POST":
        try:
            row = {
                "Pclass": int(request.form["Pclass"]),
                "Age": float(request.form["Age"]),
                "SibSp": int(request.form["SibSp"]),
                "Parch": int(request.form["Parch"]),
                "Fare": float(request.form["Fare"]),
                "Sex": request.form["Sex"],
                "Embarked": request.form["Embarked"],
            }
            if not (0 <= row["Age"] <= 100):
                raise ValueError("Age must be between 0 and 100.")
            prediction = int(model.predict(pd.DataFrame([row]))[0])
            result = ("Prediction: this passenger would SURVIVE."
                      if prediction == 1 else
                      "Prediction: this passenger would NOT survive.")
        except (ValueError, KeyError) as e:
            error = f"Invalid input: {e}"
    return render_template_string(PAGE, result=result, error=error)


if __name__ == "__main__":
    app.run(debug=True)
