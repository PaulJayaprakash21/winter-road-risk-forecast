"""
report.py

Generates a PDF summary report from a scored forecast DataFrame:
a header, a summary block, a risk-over-time chart, and an hour-by-hour
recommendation table.
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from fpdf import FPDF
from datetime import datetime

RISK_COLOR = {"LOW": "#34D399", "MODERATE": "#FBBF24", "HIGH": "#F87171"}


class WinterRiskReport(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 14)
        self.cell(0, 10, "Winter Road Risk Forecast Report", new_x="LMARGIN", new_y="NEXT", align="C")
        self.set_font("Helvetica", "", 9)
        self.cell(0, 6, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", new_x="LMARGIN", new_y="NEXT", align="C")
        self.ln(4)


def make_risk_chart(df: pd.DataFrame, path: str = "risk_chart.png") -> str:
    risk_rank = {"LOW": 0, "MODERATE": 1, "HIGH": 2}
    y = df["risk"].map(risk_rank)
    colors = [RISK_COLOR[r] for r in df["risk"]]

    fig, ax = plt.subplots(figsize=(9, 3))
    ax.scatter(df["time"], y, c=colors, s=25)
    ax.plot(df["time"], y, color="#94a3b8", linewidth=0.8, alpha=0.5)
    ax.set_yticks([0, 1, 2])
    ax.set_yticklabels(["LOW", "MODERATE", "HIGH"])
    ax.set_title("Forecast Risk Level Over Time")
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
    return path


def build_report(df: pd.DataFrame, summary: dict, output_path: str = "winter_risk_report.pdf") -> str:
    chart_path = make_risk_chart(df)

    pdf = WinterRiskReport(orientation="L", unit="mm", format="A4")
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 8, "Summary", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 6, f"Worst expected risk: {summary['worst_risk']} at {summary['worst_risk_time']}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, f"Total forecast snowfall: {summary['total_forecast_snowfall_cm']} cm", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, f"Hours at HIGH risk: {summary['hours_at_high_risk']}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, f"Hours at MODERATE risk: {summary['hours_at_moderate_risk']}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    pdf.image(chart_path, w=260)
    pdf.ln(4)

    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(40, 7, "Time", border=1)
    pdf.cell(30, 7, "Temp (C)", border=1)
    pdf.cell(30, 7, "Snowfall", border=1)
    pdf.cell(30, 7, "Risk", border=1)
    pdf.cell(0, 7, "Recommendation", border=1, new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "", 9)
    for _, row in df.head(24).iterrows():  # first 24 hours for the table
        pdf.cell(40, 6, str(row["time"]), border=1)
        pdf.cell(30, 6, f"{row['temperature_2m']:.1f}", border=1)
        pdf.cell(30, 6, f"{row['snowfall']:.2f}", border=1)
        pdf.cell(30, 6, row["risk"], border=1)
        pdf.cell(0, 6, row["recommendation"], border=1, new_x="LMARGIN", new_y="NEXT")

    pdf.output(output_path)
    print(f"Report saved to {output_path}")
    return output_path


if __name__ == "__main__":
    from risk_model import score_forecast, summarize

    df = pd.read_csv("forecast_data.csv", parse_dates=["time"])
    scored = score_forecast(df)
    summary = summarize(scored)
    build_report(scored, summary)
