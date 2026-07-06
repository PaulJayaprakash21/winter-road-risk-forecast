"""
risk_model.py

An independently-designed road winter risk model. Converts hourly
weather forecast data into a simple risk score and maintenance
recommendation per hour.

The thresholds here are illustrative, generic winter-maintenance rules
of thumb (freezing point, snowfall accumulation rate, wind chill effect
on drifting) — not derived from any proprietary or client-specific
model.
"""

import pandas as pd


def classify_risk(row: pd.Series) -> str:
    """Classify a single hour's conditions into a risk band."""
    temp = row["temperature_2m"]
    snowfall = row["snowfall"]
    wind_speed = row["wind_speed_10m"]

    if temp <= -2 and snowfall > 1.0:
        return "HIGH"
    if temp <= 0 and (snowfall > 0.2 or row["precipitation"] > 0.5):
        return "MODERATE"
    if -1 <= temp <= 2 and wind_speed > 30 and snowfall > 0:
        return "MODERATE"  # drifting snow risk even with light accumulation
    return "LOW"


def recommend_action(risk: str, temp: float) -> str:
    """Map a risk band (plus temperature) to a maintenance action."""
    if risk == "HIGH":
        return "Deploy plows; apply salt/brine pretreatment"
    if risk == "MODERATE" and temp <= 0:
        return "Monitor closely; pretreat high-risk routes"
    if risk == "MODERATE":
        return "Monitor for drifting snow on exposed routes"
    return "No action required"


def score_forecast(df: pd.DataFrame) -> pd.DataFrame:
    """Apply risk classification and recommendations across a forecast DataFrame."""
    df = df.copy()
    df["risk"] = df.apply(classify_risk, axis=1)
    df["recommendation"] = df.apply(
        lambda r: recommend_action(r["risk"], r["temperature_2m"]), axis=1
    )
    return df


def summarize(df: pd.DataFrame) -> dict:
    """Produce a short summary: worst risk band expected, and when."""
    risk_order = {"LOW": 0, "MODERATE": 1, "HIGH": 2}
    df = df.copy()
    df["risk_rank"] = df["risk"].map(risk_order)
    worst = df.loc[df["risk_rank"].idxmax()]
    return {
        "worst_risk": worst["risk"],
        "worst_risk_time": worst["time"],
        "total_forecast_snowfall_cm": round(df["snowfall"].sum(), 1),
        "hours_at_high_risk": int((df["risk"] == "HIGH").sum()),
        "hours_at_moderate_risk": int((df["risk"] == "MODERATE").sum()),
    }


if __name__ == "__main__":
    import pandas as pd

    df = pd.read_csv("forecast_data.csv", parse_dates=["time"])
    scored = score_forecast(df)
    print(scored[["time", "temperature_2m", "snowfall", "risk", "recommendation"]].head(10))
    print()
    print("Summary:", summarize(scored))
