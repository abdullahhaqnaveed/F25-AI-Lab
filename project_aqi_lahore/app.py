"""Flask web app: enter readings, get predicted AQI and health advice."""
import math
import joblib
import pandas as pd
from flask import Flask, render_template, request
from common import (MODEL_DIR, FEATURES, LIMITS, ADVICE, calculate_aqi, category_of)

app = Flask(__name__)
regressor = joblib.load(MODEL_DIR / "aqi_regressor.joblib")
classifier = joblib.load(MODEL_DIR / "aqi_classifier.joblib")

LABELS = {
    "pm25": "PM2.5 (ug/m3)", "pm10": "PM10 (ug/m3)", "no2": "NO2 (ppb)",
    "so2": "SO2 (ppb)", "co": "CO (ppm)", "o3": "O3 (ppb)",
    "temperature": "Temperature (C)", "humidity": "Humidity (%)",
    "wind_speed": "Wind speed (m/s)", "rainfall": "Rainfall (mm)",
    "month": "Month (1-12)",
}


def read_inputs(form):
    """Validate the form. Returns (values, errors)."""
    values, errors = {}, []
    for name in FEATURES:
        low, high = LIMITS[name]
        try:
            number = float(form.get(name, ""))
        except ValueError:
            errors.append(f"{LABELS[name]}: enter a number.")
            continue
        if not math.isfinite(number) or not low <= number <= high:
            errors.append(f"{LABELS[name]}: must be between {low} and {high}.")
        elif name == "month" and not number.is_integer():
            errors.append("Month must be a whole number.")
        else:
            values[name] = number
    return values, errors


@app.route("/", methods=["GET", "POST"])
def home():
    result, errors = None, []
    if request.method == "POST":
        values, errors = read_inputs(request.form)
        if not errors:
            row = pd.DataFrame([values], columns=FEATURES)
            aqi = round(float(regressor.predict(row)[0]))
            category = classifier.predict(row)[0]
            formula_aqi, main = calculate_aqi(values)
            result = {"aqi": aqi, "category": category,
                      "main": main.upper().replace("PM25", "PM2.5"),
                      "formula_aqi": formula_aqi,
                      "formula_category": category_of(formula_aqi),
                      "advice": ADVICE[category]}
    return render_template("index.html", labels=LABELS, limits=LIMITS,
                           form=request.form, result=result, errors=errors)


if __name__ == "__main__":
    app.run()
