"""
Lab 12 - Flask app that predicts final marks using the Lab 11 model.
Run:  python lab12_flask_app.py   then open http://127.0.0.1:5000
"""
import pickle

import pandas as pd
from flask import Flask, render_template_string, request

app = Flask(__name__)

with open("marks_model.pkl", "rb") as f:
    model = pickle.load(f)

PAGE = """
<!doctype html>
<title>Final Marks Predictor</title>
<h2>Predict Final Marks</h2>
<form method="post">
  Study hours per day: <input name="study_hours_per_day" required><br><br>
  Attendance percent: <input name="attendance_percent" required><br><br>
  Previous marks: <input name="previous_marks" required><br><br>
  Sleep hours: <input name="sleep_hours" required><br><br>
  Assignments completed (0-10): <input name="assignments_completed" required><br><br>
  Department:
  <select name="department">
    <option>BSAI</option><option>BSCS</option>
    <option>BSSE</option><option>BSDS</option>
  </select><br><br>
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
            # Same feature names and order as Lab 11 training
            row = {
                "study_hours_per_day": float(request.form["study_hours_per_day"]),
                "attendance_percent": float(request.form["attendance_percent"]),
                "previous_marks": float(request.form["previous_marks"]),
                "sleep_hours": float(request.form["sleep_hours"]),
                "assignments_completed": int(request.form["assignments_completed"]),
                "department": request.form["department"],
            }
            if not (0 <= row["attendance_percent"] <= 100):
                raise ValueError("Attendance must be between 0 and 100.")
            if not (0 <= row["assignments_completed"] <= 10):
                raise ValueError("Assignments completed must be between 0 and 10.")
            prediction = float(model.predict(pd.DataFrame([row]))[0])
            prediction = max(0, min(100, prediction))
            result = f"Predicted final marks: {prediction:.1f}"
        except (ValueError, KeyError) as e:
            error = f"Invalid input: {e}"
    return render_template_string(PAGE, result=result, error=error)


if __name__ == "__main__":
    app.run(debug=True)
