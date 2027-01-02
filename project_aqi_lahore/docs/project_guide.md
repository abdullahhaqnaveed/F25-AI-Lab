# Project guide

## 1. Plan and timeline
| Date | Phase | Done when |
|---|---|---|
| Sat 2 Jan | Setup, run all scripts, check app | Charts, tables and models exist |
| Sun 3 Jan | Read code, note your results, write report | You can explain each file |
| Mon 4 Jan | Slides, viva practice, testing checklist | Full demo works twice |
| Tue 5 Jan | Viva | Laptop charged, outputs saved as backup |

## 2. Report outline
1. Title page
2. Abstract (state that data is synthetic)
3. Problem: Lahore smog and why AQI matters
4. Objectives
5. Dataset: columns, units, generation method, seed, injected errors
6. Cleaning: duplicates, invalid values, interpolation
7. EDA: charts 1-6, one or two sentences on what each shows
8. Method: features, AQI formula, two models, time-based split, cross-validation
9. Results: both CSV tables, confusion matrix, feature importance (copy after running)
10. Web app: screenshot, validation, advice
11. Limitations: synthetic data, leakage, rare classes, no forecasting
12. Conclusion and future work: real station data, next-day forecasting
13. References: US EPA AQI documentation, scikit-learn documentation

## 3. Slide outline (9 slides)
1. Title and student details
2. Problem and objectives
3. Synthetic dataset and cleaning
4. Smog season (charts 1 and 2)
5. Relationships (charts 3, 4, 6)
6. Models and evaluation method
7. Results and leakage experiment
8. Live demo
9. Limitations and future work

## 4. Viva questions
1. **What is AQI?** A single number from 0 to 500 showing how polluted the air is.
2. **How do you calculate it?** A sub-index for each pollutant; the highest one is the AQI.
3. **Is your data real?** No. It is synthetic with seed 42, designed with Lahore-like patterns.
4. **Why is smog higher in Nov-Jan?** In Lahore, crop burning, emissions and calm, cool weather trap pollution. In my data this pattern was built in, so the charts do not prove it.
5. **Regression vs classification?** Regression predicts the number; classification predicts the category.
6. **What is Random Forest?** Many decision trees on random samples; their outputs are averaged or voted.
7. **What is Gradient Boosting?** Trees added one by one, each correcting earlier errors.
8. **Why not XGBoost?** To avoid an extra dependency; scikit-learn boosting is enough here.
9. **Why split by date?** To test on a later, unseen year, like real use.
10. **What is TimeSeriesSplit?** Cross-validation that always trains on the past and validates on what follows.
11. **MAE, RMSE, R2?** Average error; error that punishes big mistakes more; share of variation explained.
12. **Accuracy vs F1?** Accuracy is the share correct; F1 balances precision and recall. Macro F1 treats rare classes equally.
13. **What is data leakage here?** AQI is computed from the pollutant inputs, so high scores are expected and do not show real forecasting skill.
14. **How would you fix it?** Predict tomorrow's AQI using only today's and earlier readings.
15. **Why use ML if a formula exists?** As a lab exercise; for same-day AQI the formula is actually better.
16. **What does feature importance mean?** How much the model relied on a feature. It is not proof of cause.
17. **Which pollutant drives AQI?** Answer from charts 6 and 8, and say it refers to synthetic data.
18. **Why can classifier and formula disagree?** The classifier is an approximation, mostly wrong near category borders.
19. **Why interpolation?** Nearby days are similar, so it is a simple, reasonable gap filler.
20. **Why can the test matrix have few "Good" days?** Lahore-like levels are high, so that class is rare.

## 5. Testing checklist (run inside the project folder)
- [ ] Install: `pip install -r requirements.txt`
- [ ] Data: `python generate_data.py`
- [ ] Cleaning and charts: `python clean_and_eda.py` (6 charts)
- [ ] Models: `python train_models.py` (2 CSV tables, 2 models, charts 7 and 8)
- [ ] No missing values: `python -c "import pandas as pd; print(pd.read_csv('data/lahore_aqi_clean.csv').isna().sum().sum())"` prints 0
- [ ] Formula: `python -c "from common import *; print(calculate_aqi(dict(pm25=35.4,pm10=0,no2=0,so2=0,co=0,o3=0)))"` prints (100, 'pm25')
- [ ] Valid request: `python -c "from app import app; d=dict(pm25=180,pm10=300,no2=60,so2=20,co=2,o3=35,temperature=15,humidity=75,wind_speed=1,rainfall=0,month=11); print('Predicted AQI' in app.test_client().post('/',data=d).get_data(as_text=True))"` prints True
- [ ] Invalid request: `python -c "from app import app; print('enter a number' in app.test_client().post('/',data={}).get_data(as_text=True))"` prints True
- [ ] Browser: `python app.py`, open http://127.0.0.1:5000, try a summer and a winter example
