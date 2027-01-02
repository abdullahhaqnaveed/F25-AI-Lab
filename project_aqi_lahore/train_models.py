"""Train and compare models, then save the best regressor and classifier."""
import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.ensemble import (RandomForestRegressor, RandomForestClassifier,
                              GradientBoostingRegressor, GradientBoostingClassifier)
from sklearn.metrics import (mean_absolute_error, mean_squared_error, r2_score,
                             accuracy_score, f1_score, ConfusionMatrixDisplay)
from sklearn.model_selection import TimeSeriesSplit, cross_val_score
from common import CLEAN_FILE, OUTPUT_DIR, MODEL_DIR, FEATURES, WEATHER, CATEGORIES

df = pd.read_csv(CLEAN_FILE, parse_dates=["date"])
train = df[df["date"] < "2026-01-01"]   # learn from 2022-2025
test = df[df["date"] >= "2026-01-01"]   # test on unseen 2026
print(f"Train rows: {len(train)}, Test rows: {len(test)}")

# Experiment 2 removes pollutants to show the effect of data leakage
FEATURE_SETS = {"all_features": FEATURES, "weather_only": WEATHER + ["month"]}
cv = TimeSeriesSplit(n_splits=4)


def regressors():
    return {"Random Forest": RandomForestRegressor(n_estimators=200, random_state=42),
            "Gradient Boosting": GradientBoostingRegressor(random_state=42)}


def classifiers():
    return {"Random Forest": RandomForestClassifier(n_estimators=200, random_state=42),
            "Gradient Boosting": GradientBoostingClassifier(random_state=42)}


reg_rows, clf_rows = [], []
best_reg, best_clf = None, None   # (cv score, name, model)

for set_name, columns in FEATURE_SETS.items():
    X_train, X_test = train[columns], test[columns]

    for name, model in regressors().items():
        # Best model is chosen using training data only
        score = cross_val_score(model, X_train, train["aqi"], cv=cv,
                                scoring="neg_mean_absolute_error").mean()
        model.fit(X_train, train["aqi"])
        pred = model.predict(X_test)
        reg_rows.append({"features": set_name, "model": name, "CV_MAE": -score,
                         "MAE": mean_absolute_error(test["aqi"], pred),
                         "RMSE": mean_squared_error(test["aqi"], pred) ** 0.5,
                         "R2": r2_score(test["aqi"], pred)})
        if set_name == "all_features" and (best_reg is None or score > best_reg[0]):
            best_reg = (score, name, model)

    for name, model in classifiers().items():
        score = cross_val_score(model, X_train, train["category"], cv=cv,
                                scoring="accuracy").mean()
        model.fit(X_train, train["category"])
        pred = model.predict(X_test)
        clf_rows.append({"features": set_name, "model": name, "CV_accuracy": score,
                         "accuracy": accuracy_score(test["category"], pred),
                         "F1_weighted": f1_score(test["category"], pred, average="weighted"),
                         "F1_macro": f1_score(test["category"], pred, average="macro")})
        if set_name == "all_features" and (best_clf is None or score > best_clf[0]):
            best_clf = (score, name, model)

OUTPUT_DIR.mkdir(exist_ok=True)
MODEL_DIR.mkdir(exist_ok=True)
for title, rows, filename in [("Regression", reg_rows, "regression_results.csv"),
                              ("Classification", clf_rows, "classification_results.csv")]:
    table = pd.DataFrame(rows).round(3)
    table.to_csv(OUTPUT_DIR / filename, index=False)
    print(f"\n{title} results:\n{table.to_string(index=False)}")

_, reg_name, reg_model = best_reg
_, clf_name, clf_model = best_clf
joblib.dump(reg_model, MODEL_DIR / "aqi_regressor.joblib")
joblib.dump(clf_model, MODEL_DIR / "aqi_classifier.joblib")
print(f"\nSaved regressor: {reg_name}\nSaved classifier: {clf_name}")

labels = [c for c in CATEGORIES if c in set(df["category"])]
fig, ax = plt.subplots(figsize=(9, 8))
ConfusionMatrixDisplay.from_estimator(clf_model, test[FEATURES], test["category"],
                                      labels=labels, ax=ax, xticks_rotation=45)
ax.set_title(f"Confusion matrix: {clf_name} (test year 2026)")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "7_confusion_matrix.png", dpi=150)
plt.close()

importance = pd.Series(reg_model.feature_importances_, index=FEATURES).sort_values()
plt.figure(figsize=(8, 5))
plt.barh(importance.index, importance.values)
plt.title(f"Feature importance: {reg_name} regressor")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "8_feature_importance.png", dpi=150)
plt.close()
