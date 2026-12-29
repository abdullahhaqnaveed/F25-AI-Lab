"""
Lab 9 - Dataset selection and loading.
Dataset: student_performance.csv (synthetic, see lab9_make_dataset.py).
Goal for Labs 9-12: predict final_marks from student habits.
"""
import pandas as pd

df = pd.read_csv("student_performance.csv")

print("First 5 rows:")
print(df.head())
print("\nShape (rows, columns):", df.shape)
print("\nColumns and data types:")
print(df.dtypes)
print("\nMissing values per column:")
print(df.isna().sum())
print("\nSummary statistics:")
print(df.describe().round(2))

target = "final_marks"
features = [c for c in df.columns if c != target]
print(f"\nTarget column: {target}")
print(f"Feature columns: {features}")
print("\nDepartment counts:")
print(df["department"].value_counts())
print("\nCorrelation with final_marks (numeric columns):")
print(df.corr(numeric_only=True)["final_marks"].sort_values(ascending=False).round(3))
