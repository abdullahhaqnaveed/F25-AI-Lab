"""
Lab 13 - Titanic survival prediction.
EDA, pre-processing, four models on the same test split,
accuracy comparison, best pipeline saved for the Flask app.
Data: titanic_passengers.csv (synthetic, see make_titanic_data.py).
"""
import pickle

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.svm import SVC

NUMERIC = ["Pclass", "Age", "SibSp", "Parch", "Fare"]
CATEGORICAL = ["Sex", "Embarked"]
FEATURES = NUMERIC + CATEGORICAL

df = pd.read_csv("titanic_passengers.csv")
print("Shape:", df.shape)
print("\nMissing values:")
print(df.isna().sum())
print("\nSurvival rate by sex:")
print(df.groupby("Sex")["Survived"].mean().round(3))
print("\nSurvival rate by class:")
print(df.groupby("Pclass")["Survived"].mean().round(3))

X, y = df[FEATURES], df["Survived"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)
print(f"\nTrain rows: {len(X_train)}, Test rows: {len(X_test)}")

preprocess = ColumnTransformer([
    ("num", Pipeline([("fill", SimpleImputer(strategy="median")),
                      ("scale", StandardScaler())]), NUMERIC),
    ("cat", Pipeline([("fill", SimpleImputer(strategy="most_frequent")),
                      ("encode", OneHotEncoder(handle_unknown="ignore"))]),
     CATEGORICAL),
])

models = {
    "Logistic Regression": LogisticRegression(max_iter=1000),
    "KNN": KNeighborsClassifier(n_neighbors=7),
    "SVM": SVC(),
    "Random Forest": RandomForestClassifier(n_estimators=200, random_state=42),
}

results = {}
pipelines = {}
for name, model in models.items():
    pipeline = Pipeline([("prep", preprocess), ("model", model)])
    pipeline.fit(X_train, y_train)
    accuracy = accuracy_score(y_test, pipeline.predict(X_test))
    results[name] = accuracy
    pipelines[name] = pipeline
    print(f"{name}: accuracy = {accuracy:.3f}")

best_name = max(results, key=results.get)
print(f"\nBest model: {best_name} (accuracy {results[best_name]:.3f})")
print("\nClassification report for best model:")
print(classification_report(y_test, pipelines[best_name].predict(X_test),
                            target_names=["Did not survive", "Survived"]))

with open("titanic_model.pkl", "wb") as f:
    pickle.dump(pipelines[best_name], f)
print("Saved titanic_model.pkl")
