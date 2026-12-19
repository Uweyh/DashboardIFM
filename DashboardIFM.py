from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="MGS Yield Curve Dashboard", layout="wide")

DATA_SOURCE_URL = "https://data.bnm.gov.my/data-catalogue/benchmark_yields"
START_DATE = pd.Timestamp("2025-12-01")
END_DATE = pd.Timestamp("2026-11-30")
TENORS = ["3y", "5y", "7y", "10y"]
TENOR_LABELS = {"3y": "3-Year", "5y": "5-Year", "7y": "7-Year", "10y": "10-Year"}

csv_file = Path(__file__).with_name("mgs_yields_clean.csv")
if not csv_file.exists():
    st.error(f"Fail tidak dijumpai: {csv_file}. Pastikan mgs_yields_clean.csv berada dalam folder yang sama dengan app.py.")
    st.stop()

df = pd.read_csv(csv_file)
df["date"] = pd.to_datetime(df["date"])
df = df.set_index("date").sort_index()

row_start = df.loc[START_DATE]
row_end = df.loc[END_DATE]

# ==========================================================
# 1. TAJUK UTAMA, SUMBER DATA & TARIKH
# ==========================================================
st.title("Malaysian Government Securities (MGS) Yield Curve Dashboard")
st.info(
    f"**Data Source:** Bank Negara Malaysia (BNM) — {DATA_SOURCE_URL} (daily)  \n"
    f"**Period:** 1 Dec 2025 – 30 Nov 2026 | **Compare:** 1 Dec 2025 vs 30 Nov 2026 | "
    f"**Clean Trading Days:** {len(df)}"
)

# ==========================================================
# 2. DISPLAY DATA (KPI CARDS & JADUAL YIELD)
# ==========================================================
st.subheader("Data Summary (1 Dec 2025 vs 30 Nov 2026)")

slope_start_bps = (row_start["10y"] - row_start["3y"]) * 100.0
slope_end_bps = (row_end["10y"] - row_end["3y"]) * 100.0
slope_diff_bps = slope_end_bps - slope_start_bps
curve_state = "Steeper" if slope_diff_bps > 0 else ("Flatter" if slope_diff_bps < 0 else "Unchanged")

k1, k2, k3 = st.columns(3)
k1.metric("Slope (1 Dec 2025): 10Y − 3Y", f"{slope_start_bps:.0f} bps", f"{row_start['10y']:.2f}% − {row_start['3y']:.2f}%", delta_color="off")
k2.metric("Slope (30 Nov 2026): 10Y − 3Y", f"{slope_end_bps:.0f} bps", f"{slope_diff_bps:+.0f} bps vs 1 Dec 2025")
k3.metric("Curve Shift", curve_state, f"10Y: {(row_end['10y'] - row_start['10y']) * 100:+.0f} bps | 3Y: {(row_end['3y'] - row_start['3y']) * 100:+.0f} bps", delta_color="off")

comparison_df = pd.DataFrame({
    "Tenor": [TENOR_LABELS[t] for t in TENORS],
    "1 Dec 2025 (% p.a.)": [f"{row_start[t]:.2f}%" for t in TENORS],
    "30 Nov 2026 (% p.a.)": [f"{row_end[t]:.2f}%" for t in TENORS],
    "Change (bps)": [f"{(row_end[t] - row_start[t]) * 100:+.0f}" for t in TENORS],
})
st.dataframe(comparison_df, hide_index=True, use_container_width=True)

st.divider()

# ==========================================================
# 3. GRAF YANG SOALAN INGINKAN
# ==========================================================
st.subheader("Yield Curve & Time Series Charts")

available_dates = df.index.to_pydatetime().tolist()
default_idx = available_dates.index(END_DATE.to_pydatetime())
selected_dt = st.selectbox(
    "Optional Date Selector (changes 2nd line on Yield Curve chart):",
    options=available_dates,
    index=default_idx,
    format_func=lambda d: pd.Timestamp(d).strftime("%Y-%m-%d"),
)
selected_ts = pd.Timestamp(selected_dt)
row_sel = df.loc[selected_ts]

# Graf 1: Yield Curve (3Y, 5Y, 7Y, 10Y)
x_labels = [TENOR_LABELS[t] for t in TENORS]
fig_curve = go.Figure()
fig_curve.add_trace(
    go.Scatter(
        x=x_labels,
        y=[row_start[t] for t in TENORS],
        mode="lines+markers+text",
        name="1 Dec 2025",
        text=[f"{row_start[t]:.2f}%" for t in TENORS],
        textposition="bottom center",
    )
)
fig_curve.add_trace(
    go.Scatter(
        x=x_labels,
        y=[row_sel[t] for t in TENORS],
        mode="lines+markers+text",
        name=selected_ts.strftime("%d %b %Y"),
        text=[f"{row_sel[t]:.2f}%" for t in TENORS],
        textposition="top center",
    )
)
fig_curve.update_layout(
    title="MGS Yield Curve (3Y, 5Y, 7Y, 10Y)",
    xaxis_title="Maturity Tenor",
    yaxis_title="Yield (% p.a.)",
    template="plotly_white",
)

# Graf 2: Time Series (3Y & 10Y)
fig_ts = go.Figure()
fig_ts.add_trace(go.Scatter(x=df.index, y=df["3y"], mode="lines", name="3-Year MGS"))
fig_ts.add_trace(go.Scatter(x=df.index, y=df["10y"], mode="lines", name="10-Year MGS"))
fig_ts.update_layout(
    title="Daily MGS Yields (3-Year vs 10-Year): 1 Dec 2025 – 30 Nov 2026",
    xaxis_title="Date",
    yaxis_title="Yield (% p.a.)",
    template="plotly_white",
)

c_left, c_right = st.columns(2)
c_left.plotly_chart(fig_curve, use_container_width=True)
c_right.plotly_chart(fig_ts, use_container_width=True)