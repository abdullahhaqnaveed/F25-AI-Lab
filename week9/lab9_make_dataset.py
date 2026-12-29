"""
Creates student_performance.csv used in Labs 9-12.
The data is synthetic (generated with a fixed seed) so the labs can be
reproduced anywhere without downloading anything. Final marks depend
mainly on study hours, attendance and previous marks, plus some noise,
which is how real student data roughly behaves.
"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
n = 400

study_hours = np.round(rng.normal(4.5, 1.8, n).clip(0.5, 10), 1)
attendance = np.round(rng.normal(78, 14, n).clip(35, 100), 0)
previous_marks = np.round(rng.normal(65, 13, n).clip(25, 98), 0)
sleep_hours = np.round(rng.normal(7, 1.2, n).clip(4, 10), 1)
assignments = rng.integers(2, 11, n)
department = rng.choice(["BSAI", "BSCS", "BSSE", "BSDS"], n)

final_marks = (
    18
    + 3.2 * study_hours
    + 0.22 * attendance
    + 0.35 * previous_marks
    + 1.1 * assignments
    + rng.normal(0, 5, n)
).clip(5, 100).round(0)

df = pd.DataFrame({
    "study_hours_per_day": study_hours,
    "attendance_percent": attendance,
    "previous_marks": previous_marks,
    "sleep_hours": sleep_hours,
    "assignments_completed": assignments,
    "department": department,
    "final_marks": final_marks,
})

# A few missing values, like real collected data (handled in Lab 10)
df.loc[rng.choice(n, 14, replace=False), "sleep_hours"] = np.nan
df.loc[rng.choice(n, 10, replace=False), "previous_marks"] = np.nan

df.to_csv("student_performance.csv", index=False)
print(f"Saved student_performance.csv with {len(df)} rows")
print(df.head())
