"""Clean the raw data, add AQI and category, and draw EDA charts."""
import matplotlib
matplotlib.use("Agg")  # save charts to files without opening windows
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from common import (RAW_FILE, CLEAN_FILE, OUTPUT_DIR, LIMITS, POLLUTANTS,
                    WEATHER, CATEGORIES, calculate_aqi, category_of)


def clean_data():
    df = pd.read_csv(RAW_FILE, parse_dates=["date"])
    before = len(df)
    df = df.drop_duplicates(subset="date").sort_values("date")
    print("Duplicate rows removed:", before - len(df))

    columns = POLLUTANTS + WEATHER
    print("Missing values before cleaning:", int(df[columns].isna().sum().sum()))
    invalid = 0
    for column in columns:
        low, high = LIMITS[column]
        bad = (df[column] < low) | (df[column] > high)
        invalid += int(bad.sum())
        df.loc[bad, column] = np.nan
    print("Impossible values removed:", invalid)

    # Fill gaps from neighbouring days
    df[columns] = df[columns].interpolate(limit_direction="both")
    df["month"] = df["date"].dt.month

    results = df.apply(calculate_aqi, axis=1)
    df["aqi"] = [aqi for aqi, _ in results]
    df["main_pollutant"] = [main for _, main in results]
    df["category"] = df["aqi"].apply(category_of)
    df.to_csv(CLEAN_FILE, index=False)
    return df


def save_chart(name):
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / name, dpi=150)
    plt.close()


def draw_charts(df):
    OUTPUT_DIR.mkdir(exist_ok=True)

    plt.figure(figsize=(12, 4))
    plt.plot(df["date"], df["aqi"], linewidth=0.7)
    plt.title("Daily AQI over time (synthetic data)")
    plt.ylabel("AQI")
    save_chart("1_aqi_over_time.png")

    monthly = df.groupby("month")["aqi"].mean()
    colors = ["firebrick" if m in (11, 12, 1) else "steelblue" for m in monthly.index]
    plt.figure(figsize=(8, 4))
    plt.bar(monthly.index, monthly.values, color=colors)
    plt.xticks(range(1, 13))
    plt.title("Monthly average AQI (red = smog season, Nov-Jan)")
    plt.xlabel("Month")
    plt.ylabel("Average AQI")
    save_chart("2_monthly_average.png")

    columns = POLLUTANTS + WEATHER + ["aqi"]
    corr = df[columns].corr()
    plt.figure(figsize=(9, 8))
    plt.imshow(corr, cmap="coolwarm", vmin=-1, vmax=1)
    plt.colorbar()
    plt.xticks(range(len(columns)), columns, rotation=90)
    plt.yticks(range(len(columns)), columns)
    for i in range(len(columns)):
        for j in range(len(columns)):
            plt.text(j, i, f"{corr.iloc[i, j]:.1f}", ha="center", va="center", fontsize=7)
    plt.title("Correlation heatmap")
    save_chart("3_correlation_heatmap.png")

    plt.figure(figsize=(6, 5))
    plt.scatter(df["pm25"], df["aqi"], s=8, alpha=0.5)
    plt.title("PM2.5 vs AQI")
    plt.xlabel("PM2.5 (ug/m3)")
    plt.ylabel("AQI")
    save_chart("4_pm25_vs_aqi.png")

    counts = df["category"].value_counts().reindex(CATEGORIES, fill_value=0)
    plt.figure(figsize=(9, 5))
    plt.barh(counts.index, counts.values)
    plt.gca().invert_yaxis()
    plt.title("AQI category distribution")
    plt.xlabel("Number of days")
    save_chart("5_category_distribution.png")

    drivers = df["main_pollutant"].value_counts()
    plt.figure(figsize=(7, 4))
    plt.bar(drivers.index, drivers.values)
    plt.title("Which pollutant set the daily AQI")
    plt.ylabel("Number of days")
    save_chart("6_main_pollutant.png")

    season = np.where(df["month"].isin([11, 12, 1]), "Smog season", "Rest of year")
    print("\nAverage AQI by season:")
    print(df.groupby(season)["aqi"].mean().round(1).to_string())


if __name__ == "__main__":
    draw_charts(clean_data())
    print("Charts saved in", OUTPUT_DIR)
