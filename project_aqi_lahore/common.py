"""Shared settings and the AQI formula, used by all other files."""
from pathlib import Path
import numpy as np

BASE = Path(__file__).resolve().parent
RAW_FILE = BASE / "data" / "lahore_aqi_raw.csv"
CLEAN_FILE = BASE / "data" / "lahore_aqi_clean.csv"
OUTPUT_DIR = BASE / "outputs"
MODEL_DIR = BASE / "models"

POLLUTANTS = ["pm25", "pm10", "no2", "so2", "co", "o3"]
WEATHER = ["temperature", "humidity", "wind_speed", "rainfall"]
FEATURES = POLLUTANTS + WEATHER + ["month"]

# Allowed range of each input (used for cleaning and for the web form)
# Units: PM in ug/m3, NO2/SO2/O3 in ppb, CO in ppm
LIMITS = {
    "pm25": (0, 1000), "pm10": (0, 1500), "no2": (0, 500), "so2": (0, 300),
    "co": (0, 40), "o3": (0, 300), "temperature": (-5, 52),
    "humidity": (0, 100), "wind_speed": (0, 30), "rainfall": (0, 300),
    "month": (1, 12),
}

# US EPA style breakpoints (simplified and applied to daily values)
AQI_POINTS = [0, 50, 100, 150, 200, 300, 500]
BREAKPOINTS = {
    "pm25": [0, 9, 35.4, 55.4, 125.4, 225.4, 325.4],
    "pm10": [0, 54, 154, 254, 354, 424, 604],
    "no2": [0, 53, 100, 360, 649, 1249, 2049],
    "so2": [0, 35, 75, 185, 304, 604, 1004],
    "co": [0, 4.4, 9.4, 12.4, 15.4, 30.4, 50.4],
    "o3": [0, 54, 70, 85, 105, 200, 604],
}

CATEGORIES = ["Good", "Moderate", "Unhealthy for Sensitive Groups",
              "Unhealthy", "Very Unhealthy", "Hazardous"]

ADVICE = {
    "Good": "Air is clean. Normal outdoor activity is fine.",
    "Moderate": "Unusually sensitive people should limit long outdoor exertion.",
    "Unhealthy for Sensitive Groups": "Children, elderly and asthma patients should reduce outdoor activity.",
    "Unhealthy": "Wear a mask outdoors and limit outdoor exercise.",
    "Very Unhealthy": "Avoid outdoor activity. Keep windows closed and use an air purifier if possible.",
    "Hazardous": "Stay indoors. Wear an N95 mask if you must go out. Seek medical help for breathing problems.",
}


def sub_index(pollutant, value):
    """AQI of a single pollutant (straight-line interpolation, capped at 500)."""
    return np.interp(value, BREAKPOINTS[pollutant], AQI_POINTS)


def calculate_aqi(values):
    """Return (AQI, main pollutant). AQI is the highest sub-index."""
    scores = {p: float(sub_index(p, values[p])) for p in POLLUTANTS}
    main = max(scores, key=scores.get)
    return round(scores[main]), main


def category_of(aqi):
    for limit, name in zip(AQI_POINTS[1:-1], CATEGORIES[:-1]):
        if aqi <= limit:
            return name
    return "Hazardous"
