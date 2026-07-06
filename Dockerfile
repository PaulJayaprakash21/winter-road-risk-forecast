FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY fetch_weather.py risk_model.py report.py ./

CMD ["python3", "-c", "\
from fetch_weather import fetch_forecast, save_forecast; \
from risk_model import score_forecast, summarize; \
from report import build_report; \
df = fetch_forecast(43.6532, -79.3832); \
save_forecast(df); \
scored = score_forecast(df); \
summary = summarize(scored); \
build_report(scored, summary)"]
