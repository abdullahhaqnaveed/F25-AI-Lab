"""
Lab 11 - Train-test split, model training and evaluation.
Predicts final_marks. A pipeline does the same pre-processing as
Lab 10 (median fill, one-hot, scaling) so Lab 12 can reuse it safely.
"""
import pickle

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

NUMERIC = ["study_hours_per_day", "attendance_percent", "previous_marks",
           "sleep_hours", "assignments_completed"]
CATEGORICAL = ["department"]
FEATURES = NUMERIC + CATEGORICAL  # order matters for Lab 12

df = pd.read_csv("student_performance.csv")
X = df[FEATURES]
y = df["final_marks"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42)
print(f"Train rows: {len(X_train)}, Test rows: {len(X_test)}")

preprocess = ColumnTransformer([
    ("num", Pipeline([("fill", SimpleImputer(strategy="median")),
                      ("scale", StandardScaler())]), NUMERIC),
    ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
])

models = {
    "Linear Regression": LinearRegression(),
    "Random Forest": RandomForestRegressor(n_estimators=200, random_state=42),
}

best_name, best_pipeline, best_r2 = None, None, -1
for name, model in models.items():
    pipeline = Pipeline([("prep", preprocess), ("model", model)])
    pipeline.fit(X_train, y_train)
    predictions = pipeline.predict(X_test)
    mae = mean_absolute_error(y_test, predictions)
    rmse = mean_squared_error(y_test, predictions) ** 0.5
    r2 = r2_score(y_test, predictions)
    print(f"\n{name}")
    print(f"  MAE  = {mae:.2f} marks")
    print(f"  RMSE = {rmse:.2f} marks")
    print(f"  R2   = {r2:.3f}")
    if r2 > best_r2:
        best_name, best_pipeline, best_r2 = name, pipeline, r2

print(f"\nBest model: {best_name} (R2 = {best_r2:.3f})")

sample = pd.DataFrame([{
    "study_hours_per_day": 6, "attendance_percent": 90,
    "previous_marks": 75, "sleep_hours": 7,
    "assignments_completed": 9, "department": "BSAI",
}])
print("Sample prediction for a regular student:",
      round(float(best_pipeline.predict(sample)[0]), 1), "marks")

with open("marks_model.pkl", "wb") as f:
    pickle.dump(best_pipeline, f)
print("Saved marks_model.pkl")
