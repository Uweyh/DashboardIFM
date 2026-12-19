from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

csv_path = Path(__file__).with_name("benchmark_yields_daily.csv")
df = pd.read_csv(csv_path)

df["date"] = pd.to_datetime(df["date"], errors="coerce")
df["instrument"] = df["instrument"].astype(str).str.strip().str.lower()
df["tenure"] = df["tenure"].astype(str).str.strip().str.lower()
df["close"] = pd.to_numeric(df["close"], errors="coerce")

tenors = ["3y", "5y", "7y", "10y"]
df_mgs = df[
    (df["date"] >= "2025-12-01")
    & (df["date"] <= "2026-11-30")
    & (df["instrument"] == "mgs")
    & (df["tenure"].isin(tenors))
]

pivot = df_mgs.pivot_table(index="date", columns="tenure", values="close", aggfunc="first")
pivot = pivot.reindex(columns=tenors).dropna()

start_ts, end_ts = pd.Timestamp("2025-12-01"), pd.Timestamp("2026-11-30")
if start_ts not in pivot.index or end_ts not in pivot.index:
    st.error(f"Missing boundary dates. Available range: {pivot.index.min()} to {pivot.index.max()}")
    st.stop()

row_start, row_end = pivot.loc[start_ts], pivot.loc[end_ts]
st.metric("Slope 1 Dec 2025", f"{(row_start['10y'] - row_start['3y']) * 100:.0f} bps")
st.metric("Slope 30 Nov 2026", f"{(row_end['10y'] - row_end['3y']) * 100:.0f} bps")

fig = go.Figure()
fig.add_trace(go.Scatter(x=tenors, y=row_start.values, mode="lines+markers", name="1 Dec 2025"))
fig.add_trace(go.Scatter(x=tenors, y=row_end.values, mode="lines+markers", name="30 Nov 2026"))
st.plotly_chart(fig)