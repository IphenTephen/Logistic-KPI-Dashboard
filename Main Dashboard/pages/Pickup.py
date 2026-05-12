import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
from streamlit_extras.dataframe_explorer import dataframe_explorer

# ----------------------
# Path setup
# ----------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MAIN_DIR = os.path.dirname(BASE_DIR)

# ----------------------
# Load data
# ----------------------
df = pd.read_csv(os.path.join(MAIN_DIR, "keseluruhan.csv"), delimiter=";", dayfirst=True)

# ----------------------
# Date handling
# ----------------------
df["date (buat hitung)"] = pd.to_datetime(df["date (buat hitung)"], format="%d/%m/%Y")
df["month"] = df["date (buat hitung)"].dt.month_name()

min_date = df["date (buat hitung)"].min()
max_date = df["date (buat hitung)"].max()

# ----------------------
# Sidebar filters
# ----------------------
st.sidebar.header("🔍 Filters")

all_areas = df["nama_agent_area"].unique().tolist()
default_areas = all_areas[:5]

selected_area = st.sidebar.multiselect(
    "Select Area",
    options=["All"] + all_areas,
    default=default_areas
)
area = all_areas if "All" in selected_area else selected_area

all_outlets = df["outlet_pengirim"].unique().tolist()

selected_outlet = st.sidebar.multiselect(
    "Select Outlet",
    options=["All"] + all_outlets,
    default=all_outlets
)
outlet = all_outlets if "All" in selected_outlet else selected_outlet

with st.sidebar:
    st.title("Select date range")
    start_date = st.date_input(label="Start Date", value=min_date)

with st.sidebar:
    end_date = st.date_input(label="End Date", value=max_date)

# ----------------------
# Filter
# ----------------------
df_filtered = df[
    (df["date (buat hitung)"] >= pd.to_datetime(start_date)) &
    (df["date (buat hitung)"] <= pd.to_datetime(end_date)) &
    (df["nama_agent_area"].isin(area)) &
    (df["outlet_pengirim"].isin(outlet))
]

# ----------------------
# KPIs
# ----------------------
KPI_Overall = df_filtered["total_order_all"].sum()
PU_OnTime = df_filtered["sudah_PU"].sum()

Attempt_PU = (
    df_filtered["sudah_PU"].sum()
    + df_filtered["belum PU tapi sudah scan failed PU"].sum()
) / (df_filtered["total_order_all"].sum() - df_filtered["cancel order N+0"].sum())

Ontime_PU_Rate = df_filtered["sudah_PU"].sum() / (
    df_filtered["total_order_all"].sum() - df_filtered["cancel order N+0"].sum()
)

# ----------------------
# Chart data preparation
# ----------------------
df_grouped = (
    df_filtered
    .groupby("nama_agent_area")["total_order_all"]
    .sum()
    .reset_index()
    .sort_values("total_order_all", ascending=False)
)

outlet_10 = (
    df_filtered
    .groupby("outlet_pengirim")["sudah_PU"]
    .sum()
    .reset_index()
    .sort_values("sudah_PU", ascending=False)
    .head(10)
)

df_agg = (
    df_filtered
    .groupby(["date (buat hitung)", "nama_agent_area"], as_index=False)
    .agg(
        sudah_PU=("sudah_PU", "sum"),
        total_order_all=("total_order_all", "sum"),
        cancel_n0=("cancel order N+0", "sum")
    )
)
df_agg["rate"] = df_agg["sudah_PU"] / (df_agg["total_order_all"] - df_agg["cancel_n0"])
df_agg = df_agg.sort_values("date (buat hitung)")

# ----------------------
# Charts
# ----------------------
fig4 = go.Figure()
for area_name in df_agg["nama_agent_area"].unique():
    df_area = df_agg[df_agg["nama_agent_area"] == area_name]
    fig4.add_trace(go.Scatter(
        x=df_area["date (buat hitung)"],
        y=df_area["rate"],
        name=area_name,
        mode="lines+markers"
    ))
fig4.update_layout(
    title="Pencapaian Area",
    title_x=0.5,
    yaxis=dict(tickformat=".0%", range=[0, 1]),
    xaxis_title="Date",
    yaxis_title="Pickup %",
    height=500,
    showlegend=False
)

fig = px.bar(
    df_grouped,
    x="nama_agent_area",
    y="total_order_all",
    title="Total Order Masuk"
)
fig.update_traces(textposition="outside")
fig.update_layout(
    xaxis_title="Area",
    yaxis_title="Total Order",
    height=500,
    title_x=0.5,
    showlegend=False
)
fig.update_xaxes(categoryorder="total descending")

fig2 = px.bar(
    outlet_10,
    x="sudah_PU",
    y="outlet_pengirim",
    title="Top 10 Outlet Pickup Ontime",
    orientation="h"
)
fig2.update_traces(textposition="outside")
fig2.update_layout(
    xaxis_title="Jumlah Pickup Ontime",
    yaxis_title="Outlet Pickup",
    height=500,
    title_x=0.5,
    showlegend=False
)
fig2.update_xaxes(categoryorder="total ascending")

pie_cols = [
    "count barang seller belum ready",
    "count seller melakukan perubahan jadwal",
    "count Seller tutup tidak dapat dihubungi dan tidak melakukan perubahan jadwal mengikuti operasional hari kerja outlet",
    "count force majeure",
    "count order fiktif",
    "count cancel order",
    "count barang terlarang",
    "count di luar area operasional PU outlet"
]
pie_data = df_filtered[pie_cols].sum().reset_index()
pie_data.columns = ["Category", "Total"]

fig3 = px.pie(
    pie_data,
    names="Category",
    values="Total",
    title="Alasan Gagal Pickup",
    hover_data=["Category"],
    height=500
)
fig3.update_traces(
    textinfo="none",
    hovertemplate="<b>%{label}</b><br>Jumlah: %{value}<br>(%{percent})<extra></extra>",
    domain=dict(y=[0, 0.85])
)
fig3.update_layout(
    title_x=0.5,
    showlegend=False,
    margin=dict(t=40, b=40, l=40, r=40)
)

# ----------------------
# Render
# ----------------------
col1, col2, col3, col4 = st.columns(4)
col1.metric("Jumlah Harus Pickup", KPI_Overall)
col2.metric("Total Ontime Pickup", PU_OnTime)
col3.metric("Attempt Pickup%", f"{Attempt_PU:.2%}")
col4.metric("Ontime Pickup%", f"{Ontime_PU_Rate:.2%}")

row1_col1, row1_col2 = st.columns([3, 2])
with row1_col1:
    st.plotly_chart(fig4, use_container_width=True)
with row1_col2:
    st.plotly_chart(fig, use_container_width=True)

row2_col1, row2_col2 = st.columns([2, 3])
with row2_col1:
    st.plotly_chart(fig2, use_container_width=True)
with row2_col2:
    st.plotly_chart(fig3, use_container_width=True)
