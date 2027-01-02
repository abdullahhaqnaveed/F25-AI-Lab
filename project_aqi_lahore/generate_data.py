"""Create a SYNTHETIC (not real) daily dataset that follows Lahore-like patterns."""
import numpy as np
import pandas as pd
from common import RAW_FILE

rng = np.random.default_rng(42)  # fixed seed: same data every run
dates = pd.date_range("2022-01-01", "2026-12-31", freq="D")
n = len(dates)
month = dates.month.to_numpy()

# Typical monthly level, January to December
temp_month = np.array([13, 16, 22, 28, 33, 34, 32, 31, 30, 26, 20, 15])
smog_month = np.array([2.2, 1.6, 1.1, 0.9, 1.0, 0.9, 0.6, 0.6, 0.8, 1.4, 2.5, 2.4])
rain_chance = np.array([.08, .12, .15, .10, .10, .18, .45, .42, .22, .04, .03, .05])

temperature = temp_month[month - 1] + rng.normal(0, 2.5, n)
humidity = np.clip(75 - 1.2 * (temperature - 13) + rng.normal(0, 8, n), 15, 100)
wind = np.clip(rng.gamma(4, 0.6, n), 0.2, 12)
rain = np.where(rng.random(n) < rain_chance[month - 1], rng.exponential(9, n), 0)

# Calm wind traps smoke; rain washes particles out
factor = (smog_month[month - 1] * np.exp(-0.12 * (wind - 2.4))
          * np.where(rain > 1, 0.65, 1.0) * rng.lognormal(0, 0.25, n))

df = pd.DataFrame({
    "date": dates,
    "pm25": 70 * factor,
    "pm10": 140 * factor * rng.lognormal(0, 0.15, n),
    "no2": 30 * factor ** 0.6 * rng.lognormal(0, 0.2, n),
    "so2": 12 * factor ** 0.5 * rng.lognormal(0, 0.25, n),
    "co": 1.2 * factor ** 0.7 * rng.lognormal(0, 0.2, n),
    "o3": np.clip(15 + 1.1 * temperature + rng.normal(0, 7, n), 3, None),
    "temperature": temperature,
    "humidity": humidity,
    "wind_speed": wind,
    "rainfall": rain,
})
df[df.columns[1:]] = df[df.columns[1:]].round(2)

# Add problems on purpose so that cleaning can be demonstrated
for column in df.columns[1:]:
    df.loc[rng.choice(n, int(0.03 * n), replace=False), column] = np.nan
for column in ["pm25", "pm10", "no2"]:
    df.loc[rng.choice(n, 6, replace=False), column] = 9999   # sensor error
    df.loc[rng.choice(n, 4, replace=False), column] = -999   # invalid reading
df = pd.concat([df, df.sample(15, random_state=42)]).sort_values("date")

RAW_FILE.parent.mkdir(exist_ok=True)
df.to_csv(RAW_FILE, index=False)
print(f"Saved SYNTHETIC data: {RAW_FILE} ({len(df)} rows)")
