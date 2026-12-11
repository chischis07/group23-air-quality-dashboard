import os
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Dash, Input, Output, dcc, html

# 1. Load & prepare data
HERE = os.path.dirname(os.path.abspath(__file__))
df = pd.read_csv(os.path.join(HERE, "group23_cleaned_air_quality_weather.csv"), parse_dates=["date"])
df = df.sort_values(["city", "date"]).reset_index(drop=True)

df["year"] = df["date"].dt.year
df["month"] = df["date"].dt.month
df["month_name"] = df["date"].dt.strftime("%b")
df["season"] = np.where(df["month"].isin([11, 12, 1, 2, 3]), "Harmattan / Dry (Nov–Mar)", "Rainy Season (Apr–Oct)")
df["above_who"] = df["pm25_daily"] > 15.0

MONTH_ORDER = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
CITY_COLORS = {"Abuja": "#1f4e78", "Lagos": "#d95f02"}
SEASONS = ["Harmattan / Dry (Nov–Mar)", "Rainy Season (Apr–Oct)"]
CITIES = ["Abuja", "Lagos"]

# Headline KPIs from full cleaned dataset
total_rows = len(df)
abuja_med = df[df["city"] == "Abuja"]["pm25_daily"].median()
lagos_med = df[df["city"] == "Lagos"]["pm25_daily"].median()
who_pct = df["above_who"].mean() * 100

app = Dash(__name__, title="Group 23 | Air Quality in Lagos & Abuja")
server = app.server  # Required by Gunicorn on Render

# Helper styles
CARD_STYLE = {
    "backgroundColor": "#ffffff",
    "borderRadius": "10px",
    "padding": "20px",
    "marginBottom": "20px",
    "boxShadow": "0 2px 6px rgba(0,0,0,0.08)",
}
FINDING_BOX = {
    "backgroundColor": "#eef5f0",
    "borderLeft": "4px solid #1b5e20",
    "padding": "10px 14px",
    "borderRadius": "6px",
    "marginBottom": "14px",
    "fontSize": "14px",
    "color": "#1a2e22",
}

def kpi_card(big_value, label):
    return html.Div(
        [
            html.Div(big_value, style={"fontSize": "28px", "fontWeight": "700", "color": "#163a24"}),
            html.Div(label, style={"fontSize": "13px", "color": "#555"}),
        ],
        style={
            "backgroundColor": "#ffffff",
            "borderRadius": "10px",
            "padding": "16px 20px",
            "boxShadow": "0 2px 6px rgba(0,0,0,0.08)",
            "flex": "1",
            "minWidth": "180px",
        },
    )

app.layout = html.Div(
    style={"fontFamily": "Segoe UI, Arial, sans-serif", "backgroundColor": "#f4f6f8", "minHeight": "100vh", "padding": "0 0 40px 0"},
    children=[
        # Header Banner
        html.Div(
            style={"backgroundColor": "#163a24", "color": "white", "padding": "24px 36px", "marginBottom": "24px"},
            children=[
                html.H1("Air Quality in Lagos and Abuja — PM2.5 & Weather Monitor", style={"margin": "0 0 6px 0", "fontSize": "26px"}),
                html.P(
                    "SEN 381 Data Science Project (Group 23) | Sources: OpenAQ Ground Sensors & NASA POWER Daily Meteorology (2021–2026)",
                    style={"margin": 0, "opacity": 0.88, "fontSize": "14px"},
                ),
            ],
        ),

        html.Div(
            style={"maxWidth": "1200px", "margin": "0 auto", "padding": "0 20px"},
            children=[
                # KPI Row
                html.Div(
                    style={"display": "flex", "gap": "16px", "flexWrap": "wrap", "marginBottom": "20px"},
                    children=[
                        kpi_card(f"{total_rows:,}", "cleaned daily records (906 Abuja, 427 Lagos)"),
                        kpi_card(f"{who_pct:.1f}%", "of recorded days exceed WHO 24h limit (15 µg/m³)"),
                        kpi_card(f"{abuja_med:.1f} µg/m³", "Abuja median daily PM2.5 (2021–2025)"),
                        kpi_card(f"{lagos_med:.1f} µg/m³", "Lagos median daily PM2.5 (2025–2026)"),
                    ],
                ),

                # Interactive Filter Bar (2+ Filters as required)
                html.Div(
                    style={**CARD_STYLE, "display": "flex", "gap": "28px", "flexWrap": "wrap", "alignItems": "center"},
                    children=[
                        html.Div(
                            style={"minWidth": "220px"},
                            children=[
                                html.Label("Filter by City", style={"fontWeight": "600", "display": "block", "marginBottom": "6px"}),
                                dcc.Checklist(
                                    id="city-filter",
                                    options=[{"label": f" {c}", "value": c} for c in CITIES],
                                    value=CITIES,
                                    inline=True,
                                    inputStyle={"marginRight": "5px"},
                                    labelStyle={"marginRight": "16px"},
                                ),
                            ],
                        ),
                        html.Div(
                            style={"minWidth": "300px"},
                            children=[
                                html.Label("Filter by Season", style={"fontWeight": "600", "display": "block", "marginBottom": "6px"}),
                                dcc.Checklist(
                                    id="season-filter",
                                    options=[{"label": f" {s}", "value": s} for s in SEASONS],
                                    value=SEASONS,
                                    inline=True,
                                    inputStyle={"marginRight": "5px"},
                                    labelStyle={"marginRight": "16px"},
                                ),
                            ],
                        ),
                        html.Div(
                            style={"flex": "1", "minWidth": "240px"},
                            children=[
                                html.Label("Weather Driver (for Q3 Scatter Plot)", style={"fontWeight": "600", "display": "block", "marginBottom": "6px"}),
                                dcc.Dropdown(
                                    id="weather-var",
                                    options=[
                                        {"label": "Relative Humidity (%)", "value": "rel_humidity_pct"},
                                        {"label": "Minimum Temperature (°C)", "value": "temp_min_c"},
                                        {"label": "Average Temperature (°C)", "value": "temp_avg_c"},
                                        {"label": "Wind Speed (m/s)", "value": "wind_speed_ms"},
                                        {"label": "Rainfall / Precipitation (mm)", "value": "precipitation_mm"},
                                    ],
                                    value="rel_humidity_pct",
                                    clearable=False,
                                ),
                            ],
                        ),
                    ],
                ),

                # Card 1: Monthly Cycle & WHO Threshold
                html.Div(
                    style=CARD_STYLE,
                    children=[
                        html.Div("Q1  MONTHLY CYCLE & WHO GUIDELINE COMPLIANCE", style={"color": "#d95f02", "fontWeight": "700", "fontSize": "12px"}),
                        html.H3("How do monthly PM2.5 levels vary across the year, and how often do cities breach the WHO limit?", style={"margin": "4px 0 10px 0"}),
                        html.Div(id="q1-finding", style=FINDING_BOX),
                        dcc.Graph(id="monthly-chart"),
                    ],
                ),

                # Card 2: Harmattan vs Rainy Season
                html.Div(
                    style=CARD_STYLE,
                    children=[
                        html.Div("Q2  THE HARMATTAN EFFECT", style={"color": "#d95f02", "fontWeight": "700", "fontSize": "12px"}),
                        html.H3("How sharply does PM2.5 jump during the dry Harmattan season compared to the rainy season?", style={"margin": "4px 0 10px 0"}),
                        html.Div(id="q2-finding", style=FINDING_BOX),
                        dcc.Graph(id="seasonal-chart"),
                    ],
                ),

                # Card 3: Weather Drivers
                html.Div(
                    style=CARD_STYLE,
                    children=[
                        html.Div("Q3  METEOROLOGICAL DRIVERS", style={"color": "#d95f02", "fontWeight": "700", "fontSize": "12px"}),
                        html.H3("Which daily weather conditions relate most strongly to daily PM2.5 concentrations?", style={"margin": "4px 0 10px 0"}),
                        html.Div(id="q3-finding", style=FINDING_BOX),
                        dcc.Graph(id="weather-chart"),
                    ],
                ),

                # Card 4: Multi-Year & City Sensor Timeline
                html.Div(
                    style=CARD_STYLE,
                    children=[
                        html.Div("Q4  DAILY TIMELINE & PREDICTIVE SIGNAL", style={"color": "#d95f02", "fontWeight": "700", "fontSize": "12px"}),
                        html.H3("How do daily PM2.5 spikes behave across each city's recorded sensor window?", style={"margin": "4px 0 10px 0"}),
                        html.Div(
                            "Abuja (Feb 2021–Mar 2025) exhibits recurring winter Harmattan surges well above 100 µg/m³, whereas Lagos (Aug 2025–Nov 2026) shows lower overall peaks due to coastal humidity.",
                            style=FINDING_BOX,
                        ),
                        dcc.Graph(id="timeline-chart"),
                    ],
                ),
            ],
        ),
    ],
)

@app.callback(
    Output("monthly-chart", "figure"),
    Output("q1-finding", "children"),
    Output("seasonal-chart", "figure"),
    Output("q2-finding", "children"),
    Output("weather-chart", "figure"),
    Output("q3-finding", "children"),
    Output("timeline-chart", "figure"),
    Input("city-filter", "value"),
    Input("season-filter", "value"),
    Input("weather-var", "value"),
)
def update_dashboard(selected_cities, selected_seasons, weather_col):
    cities = selected_cities or CITIES
    seasons = selected_seasons or SEASONS
    dff = df[df["city"].isin(cities) & df["season"].isin(seasons)].copy()

    if dff.empty:
        empty_fig = px.scatter(title="No rows match current filter selection — select at least one city and season.")
        return empty_fig, "No data selected.", empty_fig, "No data selected.", empty_fig, "No data selected.", empty_fig

    # 1. Monthly Median Line Chart
    mon = dff.groupby(["city", "month", "month_name"], as_index=False)["pm25_daily"].median()
    fig1 = px.line(
        mon, x="month_name", y="pm25_daily", color="city", markers=True,
        category_orders={"month_name": MONTH_ORDER}, color_discrete_map=CITY_COLORS,
        labels={"month_name": "Month", "pm25_daily": "Median Daily PM2.5 (µg/m³)", "city": "City"},
        title="Monthly Median PM2.5 Concentration (µg/m³) vs. WHO 24h Safe Guideline",
    )
    fig1.add_hline(y=15.0, line_dash="dash", line_color="red", annotation_text="WHO 24h Limit (15 µg/m³)")
    fig1.update_layout(template="plotly_white", hovermode="x unified")

    who_rate = dff["above_who"].mean() * 100
    peak_row = mon.loc[mon["pm25_daily"].idxmax()]
    clean_row = mon.loc[mon["pm25_daily"].idxmin()]
    q1_text = (
        f"Across the selected selection ({len(dff):,} days), {who_rate:.1f}% of days exceed the WHO 15 µg/m³ guideline. "
        f"Median PM2.5 peaks in {peak_row['month_name']} ({peak_row['pm25_daily']:.1f} µg/m³ in {peak_row['city']}) "
        f"and drops lowest in {clean_row['month_name']} ({clean_row['pm25_daily']:.1f} µg/m³ in {clean_row['city']})."
    )

    # 2. Seasonal Boxplot (using full selected cities so Harmattan vs Rainy comparison stays visible)
    df_city = df[df["city"].isin(cities)]
    fig2 = px.box(
        df_city, x="city", y="pm25_daily", color="season",
        color_discrete_map={"Harmattan / Dry (Nov–Mar)": "#d95f02", "Rainy Season (Apr–Oct)": "#2b8cbe"},
        labels={"city": "City", "pm25_daily": "Daily PM2.5 (µg/m³)", "season": "Season"},
        title="Distribution of Daily PM2.5: Dry Harmattan (Nov–Mar) vs. Rainy Season (Apr–Oct)",
    )
    fig2.add_hline(y=15.0, line_dash="dash", line_color="red")
    fig2.update_layout(template="plotly_white")

    seas_med = df_city.groupby(["city", "season"])["pm25_daily"].median().unstack()
    parts = []
    for c in cities:
        if "Harmattan / Dry (Nov–Mar)" in seas_med.columns and "Rainy Season (Apr–Oct)" in seas_med.columns:
            h_val = seas_med.loc[c, "Harmattan / Dry (Nov–Mar)"]
            r_val = seas_med.loc[c, "Rainy Season (Apr–Oct)"]
            pct = ((h_val - r_val) / r_val) * 100
            parts.append(f"{c}: {h_val:.1f} vs. {r_val:.1f} µg/m³ (+{pct:.0f}%)")
    q2_text = "Dry Harmattan median PM2.5 surges sharply compared to the rainy season — " + "; ".join(parts) + "."

    # 3. Weather Scatter Plot
    var_labels = {
        "rel_humidity_pct": "Relative Humidity (%)",
        "temp_min_c": "Minimum Temperature (°C)",
        "temp_avg_c": "Average Temperature (°C)",
        "wind_speed_ms": "Wind Speed (m/s)",
        "precipitation_mm": "Daily Rainfall (mm)",
    }
    fig3 = px.scatter(
        dff, x=weather_col, y="pm25_daily", color="city", opacity=0.55,
        color_discrete_map=CITY_COLORS,
        labels={weather_col: var_labels[weather_col], "pm25_daily": "Daily PM2.5 (µg/m³)", "city": "City"},
        title=f"Daily PM2.5 (µg/m³) vs. {var_labels[weather_col]}",
    )
    fig3.update_layout(template="plotly_white")

    r_val = dff["pm25_daily"].corr(dff[weather_col])
    q3_text = (
        f"Pearson correlation between daily PM2.5 and {var_labels[weather_col]} is r = {r_val:.2f} across the filtered records "
        f"(drier air and cooler Harmattan nights trap particulates near ground level)."
    )

    # 4. Daily Time-Series Line Chart
    fig4 = px.line(
        dff, x="date", y="pm25_daily", color="city",
        color_discrete_map=CITY_COLORS,
        labels={"date": "Date", "pm25_daily": "Daily PM2.5 (µg/m³)", "city": "City"},
        title="Daily PM2.5 Time Series Across Recorded Sensor Periods",
    )
    fig4.add_hline(y=15.0, line_dash="dash", line_color="red")
    fig4.update_layout(template="plotly_white")

    return fig1, q1_text, fig2, q2_text, fig3, q3_text, fig4

if __name__ == "__main__":
    app.run(debug=True)