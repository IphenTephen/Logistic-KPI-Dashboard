#!/usr/bin/env python
# coding: utf-8

# In[3]:


import streamlit as st
from datetime import timedelta
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
import streamlit.components.v1 as components
from streamlit_extras.dataframe_explorer import dataframe_explorer
from sqlalchemy import create_engine, text
 
# ----------------------
# Page config
# ----------------------
st.set_page_config(layout="wide")
 
# ----------------------
# Load data
# ----------------------
os.chdir(r"C:\Users\Christopher Stephen\Downloads\Global Jet Cargo\签收\原规划")
df = pd.read_csv("summary_edited.csv", delimiter=";", dayfirst=True)
 
# ----------------------
# Date handling (must be before sidebar)
# ----------------------
df["Tanggal Query"] = pd.to_datetime(df["Tanggal Query"], format="%d/%m/%Y")
min_date = df["Tanggal Query"].min()
max_date = df["Tanggal Query"].max()
 
# ----------------------
# Sidebar filters
# ----------------------
st.sidebar.header("🔍 Filters")
 
# Area filter
all_areas = df["area"].dropna().unique().tolist()
default_areas = all_areas[:5]
 
selected_area = st.sidebar.multiselect(
    "Select Area",
    options=["All"] + all_areas,
    default=default_areas
)
area = all_areas if "All" in selected_area else selected_area
 
# Outlet filter
all_outlets = df["Pencapaian Outlet"].dropna().unique().tolist()
 
selected_outlet = st.sidebar.multiselect(
    "Select Outlet",
    options=["All"] + all_outlets,
    default=["All"]
)
outlet = all_outlets if "All" in selected_outlet else selected_outlet
 
# Date range
st.sidebar.subheader("Select Date Range")
start_date = st.sidebar.date_input("Start Date", value=min_date)
end_date = st.sidebar.date_input("End Date", value=max_date)
 
# ----------------------
# Current period filter
# ----------------------
df_filtered = df[
    (df["Tanggal Query"] >= pd.to_datetime(start_date)) &
    (df["Tanggal Query"] <= pd.to_datetime(end_date)) &
    (df["area"].isin(area)) &
    (df["Pencapaian Outlet"].isin(outlet))
]
 
# ----------------------
# Current KPIs
# ----------------------
awb_total = df_filtered["AWB yang seharusnya di TTD"].sum()
 
TTD_Ontime = (
    df_filtered["Jumlah paket TTD yang tepat waktu"].sum() / awb_total
    if awb_total > 0 else 0
)
 
AWB_Telat = df_filtered[
    "Jumlah paket ttd tertunda (sudah ditandatangani)"
].sum()
 
# ----------------------
# Previous period filter
# ----------------------
date_range_days = (pd.to_datetime(end_date) - pd.to_datetime(start_date)).days + 1
prev_end = pd.to_datetime(start_date) - timedelta(days=1)
prev_start = prev_end - timedelta(days=date_range_days - 1)
 
df_prev = df[
    (df["Tanggal Query"] >= prev_start) &
    (df["Tanggal Query"] <= prev_end) &
    (df["area"].isin(area)) &
    (df["Pencapaian Outlet"].isin(outlet))
]
 
# ----------------------
# Previous KPIs
# ----------------------
if len(df_prev) > 0 and df_prev["AWB yang seharusnya di TTD"].sum() > 0:
    TTD_Ontime_prev = (
        df_prev["Jumlah paket TTD yang tepat waktu"].sum()
        / df_prev["AWB yang seharusnya di TTD"].sum()
    )
    TTD_delta = TTD_Ontime - TTD_Ontime_prev
    AWB_Telat_prev = df_prev[
        "Jumlah paket ttd tertunda (sudah ditandatangani)"
    ].sum()
    AWB_Telat_delta = AWB_Telat - AWB_Telat_prev
else:
    TTD_delta = None
    AWB_Telat_delta = None
 
# ----------------------
# KPI Card Function
# ----------------------
def kpi_card(label, value, delta, is_percentage=True, higher_is_good=True):

    if delta is None:
        delta_text = "No previous period data"
        delta_color = "#999"
        arrow = ""
        badge_bg = "#f0f0f0"
        badge_color = "#999"
    else:
        is_positive = delta > 0
        is_good = (
            (is_positive and higher_is_good)
            or (not is_positive and not higher_is_good)
        )
        delta_color = "#2e7d32" if is_good else "#c62828"
        badge_bg = "#e8f5e9" if is_good else "#ffebee"
        badge_color = delta_color
        arrow = "▲" if is_positive else "▼"

        if is_percentage:
            delta_text = f"{arrow} {delta:+.1%} vs previous period"
        else:
            delta_text = f"{arrow} {delta:+,.0f} vs previous period"

    display_value = f"{value:.1%}" if is_percentage else f"{value:,.0f}"

    return f"""
    <div style="
        background: linear-gradient(135deg, #ffffff, #f8f9fa);
        padding: 20px 28px;
        border-radius: 16px;
        box-shadow: 0 2px 12px rgba(0,0,0,0.08);
        border-left: 5px solid {'#2e7d32' if (delta is not None and ((delta > 0 and higher_is_good) or (delta < 0 and not higher_is_good))) else '#c62828' if delta is not None else '#ccc'};
        display: flex;
        flex-direction: column;
        gap: 6px;
        height: 140px;
    ">
        <div style="
            font-size: 13px;
            font-weight: 600;
            color: #888;
            text-transform: uppercase;
            letter-spacing: 0.08em;
        ">{label}</div>

        <div style="
            font-size: 38px;
            font-weight: 700;
            color: #1a1a2e;
            line-height: 1.1;
        ">{display_value}</div>

        <div style="
            display: inline-block;
            background-color: {badge_bg};
            color: {badge_color};
            font-size: 12px;
            font-weight: 600;
            padding: 3px 10px;
            border-radius: 20px;
            width: fit-content;
        ">{delta_text}</div>
    </div>
    """
 
# ----------------------
# Render KPI Cards
# ----------------------
col1, col2 = st.columns(2)

with col1:
    components.html(
        kpi_card(
            label="Delivery Ontime Rate",
            value=TTD_Ontime,
            delta=TTD_delta,
            is_percentage=True,
            higher_is_good=True
        ),
        height=170
    )

with col2:
    components.html(
        kpi_card(
            label="Jumlah Telat Delivery",
            value=AWB_Telat,
            delta=AWB_Telat_delta,
            is_percentage=False,
            higher_is_good=False
        ),
        height=170
    )
 
# ----------------------
# Prepare Chart 1 - Top 10 Outlet Telat
# ----------------------
outlet_10 = (
    df_filtered
    .groupby("Pencapaian Outlet")["Jumlah paket ttd tertunda (sudah ditandatangani)"]
    .sum()
    .reset_index()
    .sort_values("Jumlah paket ttd tertunda (sudah ditandatangani)", ascending=False)
    .head(10)
)
 
fig = px.bar(
    outlet_10,
    x="Jumlah paket ttd tertunda (sudah ditandatangani)",
    y="Pencapaian Outlet",
    title="Top 10 Outlet Telat Delivery",
    orientation="h"
)
fig.update_traces(textposition="outside")
fig.update_layout(
    xaxis_title="Jumlah Late Delivery",
    yaxis_title="Outlet Delivery",
    height=500,
    title_x=0.5,
    showlegend=False
)
fig.update_yaxes(categoryorder="total descending")
 
# ----------------------
# Prepare Chart 2 - Ontime Rate by Area
# ----------------------
df_agg = (
    df_filtered
    .groupby(["Tanggal Query", "area"], as_index=False)
    .agg(
        jumlah_paket=("AWB yang seharusnya di TTD", "sum"),
        sudah_TTD=("Jumlah paket TTD yang tepat waktu", "sum")
    )
)
df_agg["rate"] = df_agg["sudah_TTD"] / df_agg["jumlah_paket"]
df_agg = df_agg.sort_values("Tanggal Query")
 
fig2 = go.Figure()
for area_name in df_agg["area"].unique():
    df_area = df_agg[df_agg["area"] == area_name]
    fig2.add_trace(go.Scatter(
        x=df_area["Tanggal Query"],
        y=df_area["rate"],
        name=area_name,
        mode="lines+markers"
    ))
 
fig2.update_layout(
    title="Pencapaian Area",
    title_x=0.5,
    yaxis=dict(tickformat=".0%", range=[0, 1]),
    xaxis_title="Date",
    yaxis_title="Ketepatan Delivery %",
    height=500,
    showlegend=False
)
 
import pandas as pd
from sqlalchemy import create_engine, text
import os

os.chdir(r"C:\Users\Christopher Stephen\Downloads\Global Jet Cargo\签收\原规划")

engine = create_engine("sqlite:///my_database.db")

# ----------------------
# Aggregate Chart 3 - Problem Package
# ----------------------
with engine.connect() as conn:
    df_problem = pd.read_sql(text('''
        SELECT
            "Tanggal Query",
            "Nama Agent area",
            "Jenis 2 paket bermasalah",
            COUNT("Kode Waybill") AS jumlah
        FROM "Detail"
        WHERE "Apakah paket bermasalahnya valid" = '是'
        GROUP BY
            "Tanggal Query",
            "Nama Agent area",
            "Jenis 2 paket bermasalah"
        ORDER BY jumlah DESC
    '''), con=conn)

df_problem.to_csv("problem_summary.csv", index=False)
print(f"problem_summary.csv saved — {len(df_problem)} rows, {df_problem.memory_usage().sum() / 1024:.1f} KB")

# ----------------------
# Aggregate Chart 4 - HUB Delay
# ----------------------
with engine.connect() as conn:
    df_hub = pd.read_sql(text('''
        SELECT
            "Tanggal Query",
            "Nama Agent area",
            REPLACE(
                "Nama Outlet Gateway untuk Scan Kirim",
                'GW-',
                'HUB-'
            ) AS hub_name,
            "waktu keberangkatan yang ditentukan",
            "Waktu keberangkatan sebenarnya"
        FROM Detail
        WHERE
            "Nama Outlet Gateway untuk Scan Kirim" IS NOT NULL
            AND "waktu keberangkatan yang ditentukan" IS NOT NULL
            AND "Waktu keberangkatan sebenarnya" IS NOT NULL
    '''), con=conn)

# Calculate delay
df_hub["waktu keberangkatan yang ditentukan"] = pd.to_datetime(
    df_hub["waktu keberangkatan yang ditentukan"], errors="coerce"
)
df_hub["Waktu keberangkatan sebenarnya"] = pd.to_datetime(
    df_hub["Waktu keberangkatan sebenarnya"], errors="coerce"
)
df_hub["departure_delay_minutes"] = (
    df_hub["Waktu keberangkatan sebenarnya"]
    - df_hub["waktu keberangkatan yang ditentukan"]
).dt.total_seconds() / 60

# Keep only positive delays and aggregate
df_hub = df_hub[df_hub["departure_delay_minutes"] > 0]

df_hub_agg = (
    df_hub
    .groupby(["Tanggal Query", "Nama Agent area", "hub_name"], as_index=False)
    .agg(
        avg_delay=("departure_delay_minutes", "mean"),
        total_shipments=("hub_name", "count")
    )
)

df_hub_agg.to_csv("hub_summary.csv", index=False)
print(f"hub_summary.csv saved — {len(df_hub_agg)} rows, {df_hub_agg.memory_usage().sum() / 1024:.1f} KB")

print("Done! Both files are ready for GitHub.")


# ----------------------
# Chart 3 - load from CSV instead of SQLite
# ----------------------
@st.cache_data
def load_problem_data():
    df_p = pd.read_csv("problem_summary.csv")
    df_p["Tanggal Query"] = pd.to_datetime(df_p["Tanggal Query"], errors="coerce")
    return df_p

df_problem = load_problem_data()
 
df_problem_filtered = df_problem[
    (df_problem["Tanggal Query"] >= pd.to_datetime(start_date)) &
    (df_problem["Tanggal Query"] <= pd.to_datetime(end_date)) &
    (df_problem["Nama Agent area"].isin(area))
]
 
df_treemap = (
    df_problem_filtered
    .groupby("Jenis 2 paket bermasalah", as_index=False)["jumlah"]
    .sum()
    .sort_values("jumlah", ascending=False)
    .head(5)
)
 
total = df_treemap["jumlah"].sum()
df_treemap["pct"] = (df_treemap["jumlah"] / total * 100).round(1) if total > 0 else 0
 

# ----------------------
# Chart 4 - load from CSV instead of SQLite
# ----------------------
@st.cache_data
def load_hub_delay_data():
    df_h = pd.read_csv("hub_summary.csv")
    df_h["Tanggal Query"] = pd.to_datetime(df_h["Tanggal Query"], errors="coerce")
    return df_h

# Chart 4 - re-aggregate after sidebar filter
df_hub = load_hub_delay_data()

df_hub_filtered = df_hub[
    (df_hub["Tanggal Query"] >= pd.to_datetime(start_date)) &
    (df_hub["Tanggal Query"] <= pd.to_datetime(end_date)) &
    (df_hub["Nama Agent area"].isin(area))
]

df_hub_chart = (
    df_hub_filtered
    .groupby("hub_name", as_index=False)
    .agg(
        avg_delay=("avg_delay", "mean"),
        total_shipments=("total_shipments", "sum")
    )
)
df_hub_chart = df_hub_chart[df_hub_chart["total_shipments"] >= 5]






# ----------------------
# Render charts in 2x2 grid
# ----------------------
row1_col1, row1_col2 = st.columns(2)
row2_col1, row2_col2 = st.columns(2)
 
with row1_col1:
    st.plotly_chart(fig, use_container_width=True)
 
with row1_col2:
    st.plotly_chart(fig2, use_container_width=True)
 
with row2_col1:
    if len(df_treemap) == 0:
        st.warning("No problem package data found for the selected filters.")
    else:
        fig3 = px.treemap(
            df_treemap,
            path=["Jenis 2 paket bermasalah"],
            values="jumlah",
            title="Top 5 Jenis Masalah",
            color="jumlah",
            color_continuous_scale="RdYlGn_r",
            custom_data=["pct"]
        )
        fig3.update_traces(
            texttemplate="<b>%{label}</b><br>%{customdata[0]}%<br>%{value} paket",
            textposition="middle center",
            hovertemplate="<b>%{label}</b><br>Jumlah: %{value}<br>Proporsi: %{customdata[0]}%<extra></extra>"
        )
        fig3.update_layout(
            title_x=0.5,
            height=500,
            margin=dict(t=50, l=10, r=10, b=10),
            coloraxis_showscale=False
        )
        st.plotly_chart(fig3, use_container_width=True)
 
with row2_col2:
    if len(df_hub_chart) == 0:
        st.warning("No HUB delay data found for selected filters.")
    else:
        fig4 = px.scatter(
            df_hub_chart,
            x="total_shipments",
            y="avg_delay",
            size="total_shipments",
            color="avg_delay",
            custom_data=["hub_name"],
            color_continuous_scale="Reds"
        )
        fig4.update_traces(
            hovertemplate="<b>%{customdata[0]}</b><br>Total Shipments: %{x:,.0f}<br>Avg Delay: %{y:.1f} min<extra></extra>"
        )
        fig4.update_layout(
            title="HUB Delays VS Shipment Volume",
            title_x=0.5,
            title_xanchor="center",
            xaxis_title="Total Shipments Processed",
            yaxis_title="Average Delay (Minutes)",
            coloraxis_showscale=False,
            showlegend=False,
            height=500
        )
        st.plotly_chart(fig4, use_container_width=True)


# In[ ]:





# In[ ]:




