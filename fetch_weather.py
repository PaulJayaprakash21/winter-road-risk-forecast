"""
fetch_weather.py

Pulls hourly forecast data from the free, public Open-Meteo API for a
configurable location and stores it as a pandas DataFrame / CSV for the
risk model to consume.

No API key required — Open-Meteo's forecast endpoint is open access.
"""

import requests
import pandas as pd
from datetime import datetime

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"

HOURLY_VARIABLES = [
    "temperature_2m",
    "precipitation",
    "snowfall",
    "snow_depth",
    "wind_speed_10m",
    "relative_humidity_2m",
]


def fetch_forecast(latitude: float, longitude: float, forecast_days: int = 5) -> pd.DataFrame:
    """
    Fetch an hourly forecast for a single location.

    Parameters
    ----------
    latitude, longitude : float
        Coordinates of the location to forecast.
    forecast_days : int
        Number of days ahead to forecast (Open-Meteo supports up to 16).

    Returns
    -------
    pd.DataFrame with one row per forecast hour.
    """
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": ",".join(HOURLY_VARIABLES),
        "forecast_days": forecast_days,
        "timezone": "auto",
    }

    response = requests.get(OPEN_METEO_URL, params=params, timeout=15)
    response.raise_for_status()
    payload = response.json()

    hourly = payload["hourly"]
    df = pd.DataFrame(hourly)
    df["time"] = pd.to_datetime(df["time"])
    return df


def save_forecast(df: pd.DataFrame, path: str = "forecast_data.csv") -> None:
    df.to_csv(path, index=False)
    print(f"Saved {len(df)} rows of forecast data to {path}")


if __name__ == "__main__":
    # Example: Toronto, ON (public coordinates, no location-specific
    # confidentiality concerns — swap in any lat/long you need).
    df = fetch_forecast(latitude=43.6532, longitude=-79.3832, forecast_days=5)
    print(f"Fetched forecast at {datetime.now().isoformat()}")
    print(df.head())
    save_forecast(df)
