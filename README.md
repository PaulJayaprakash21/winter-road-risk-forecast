# Winter Road Risk Forecast

An independent, solo-built decision support tool that pulls live weather forecasts and generates road winter-maintenance risk scores and recommendations, with automated PDF reporting.

This project is inspired by the general concept of weather-driven winter road maintenance planning, but is a fresh, original implementation — my own code, my own risk-scoring logic, and my own thresholds, built from scratch with no proprietary or client-derived content.

## What it does

- Pulls a live hourly weather forecast (temperature, precipitation, snowfall, wind, humidity) from the free, public [Open-Meteo API](https://open-meteo.com/) — no API key required
- Scores each forecast hour into a LOW / MODERATE / HIGH road-risk band based on temperature, snowfall rate, and wind-driven drifting risk
- Maps each risk band to a plain-language maintenance recommendation (e.g., "Deploy plows; apply salt/brine pretreatment")
- Generates a PDF report: summary stats, a risk-over-time chart, and an hour-by-hour recommendation table
- Runs in Docker for scheduled, hands-off execution

## Stack

- **Python** — data pipeline and risk modeling
- **Open-Meteo API** (via `requests`) — free public weather forecast data
- **pandas** — forecast data handling
- **matplotlib** — risk-over-time chart
- **fpdf2** — PDF report generation
- **Docker** — containerized scheduled execution

## Files

```
.
├── fetch_weather.py     # pulls hourly forecast from Open-Meteo
├── risk_model.py        # risk classification + maintenance recommendations
├── report.py            # PDF report generation with chart + table
├── sample_outputs/      # example generated report and chart
├── Dockerfile
├── requirements.txt
└── .gitignore
```

## Running locally

```bash
pip install -r requirements.txt
python3 fetch_weather.py    # pulls live forecast, saves forecast_data.csv
python3 report.py           # scores the forecast and builds the PDF report
```

## Sample output

`sample_outputs/winter_risk_report.pdf` and `sample_outputs/risk_chart.png` show the report generated from a sample forecast run, so you can see the output without running the pipeline yourself.

## Notes on the risk model

The risk thresholds (e.g., temperature ≤ -2°C with snowfall > 1.0 mm/hr → HIGH) are illustrative, generic winter-maintenance rules of thumb I designed myself — not derived from or matching any specific proprietary system. They're meant to demonstrate the pipeline end-to-end, not to be operationally tuned for a real municipality without further calibration against historical incident data.
