"""
Creates titanic_passengers.csv for Lab 13.
Note: this is a synthetic dataset modelled on the well-known Titanic
patterns (women and first-class passengers survived more often),
generated with a fixed seed so the lab runs offline and reproducibly.
It is NOT the original Kaggle Titanic file.
"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(7)
n = 600

pclass = rng.choice([1, 2, 3], n, p=[0.24, 0.21, 0.55])
sex = rng.choice(["female", "male"], n, p=[0.35, 0.65])
age = np.round(rng.normal(30, 14, n).clip(1, 75), 0)
sibsp = rng.choice([0, 1, 2, 3], n, p=[0.68, 0.22, 0.07, 0.03])
parch = rng.choice([0, 1, 2], n, p=[0.76, 0.18, 0.06])
fare = np.where(pclass == 1, rng.normal(85, 40, n),
       np.where(pclass == 2, rng.normal(21, 8, n),
                rng.normal(9, 5, n))).clip(3, 260).round(2)
embarked = rng.choice(["S", "C", "Q"], n, p=[0.72, 0.19, 0.09])

# Survival probability follows the known Titanic pattern
score = (
    -1.2
    + np.where(sex == "female", 2.4, 0)
    + np.where(pclass == 1, 1.1, np.where(pclass == 2, 0.4, 0))
    - 0.015 * age
    + 0.004 * fare
    + rng.normal(0, 0.7, n)
)
probability = 1 / (1 + np.exp(-score))
survived = (rng.random(n) < probability).astype(int)

df = pd.DataFrame({
    "Pclass": pclass, "Sex": sex, "Age": age, "SibSp": sibsp,
    "Parch": parch, "Fare": fare, "Embarked": embarked,
    "Survived": survived,
})
df.loc[rng.choice(n, 45, replace=False), "Age"] = np.nan
df.loc[rng.choice(n, 8, replace=False), "Embarked"] = np.nan

df.to_csv("titanic_passengers.csv", index=False)
print(f"Saved titanic_passengers.csv with {len(df)} rows")
print("Survival rate:", round(df["Survived"].mean(), 3))
print(df.head())
