"""
Lab 10 - EDA and pre-processing on student_performance.csv.
Shows missing values, outliers, encoding and scaling, before vs after.
The cleaned data is saved as student_performance_clean.csv for Lab 11.
"""
import pandas as pd
from sklearn.preprocessing import StandardScaler

df = pd.read_csv("student_performance.csv")
print("Original shape:", df.shape)
print("\nMissing values before cleaning:")
print(df.isna().sum())

# Fill missing numeric values with the median (median is not pulled
# by extreme values the way the mean is).
for col in ["sleep_hours", "previous_marks"]:
    median_value = df[col].median()
    df[col] = df[col].fillna(median_value)
    print(f"Filled missing {col} with median {median_value}")

# Outlier check with the IQR rule on final_marks
q1, q3 = df["final_marks"].quantile([0.25, 0.75])
iqr = q3 - q1
lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
outliers = df[(df["final_marks"] < lower) | (df["final_marks"] > upper)]
print(f"\nfinal_marks IQR range: {lower:.1f} to {upper:.1f}")
print(f"Outlier rows by IQR rule: {len(outliers)} (kept - marks are naturally spread)")

print("\nDepartment distribution:")
print(df["department"].value_counts())

# One-hot encode department, scale numeric features
numeric_cols = ["study_hours_per_day", "attendance_percent", "previous_marks",
                "sleep_hours", "assignments_completed"]
print("\nNumeric columns before scaling (mean / std):")
print(df[numeric_cols].agg(["mean", "std"]).round(2))

encoded = pd.get_dummies(df, columns=["department"], drop_first=True, dtype=int)
scaler = StandardScaler()
encoded[numeric_cols] = scaler.fit_transform(encoded[numeric_cols])

print("\nAfter encoding + scaling, first 5 rows:")
print(encoded.head().round(3))
print("\nMissing values after cleaning:", int(encoded.isna().sum().sum()))
print("Final shape:", encoded.shape)

encoded.to_csv("student_performance_clean.csv", index=False)
print("\nSaved student_performance_clean.csv")
