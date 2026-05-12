import streamlit as st

st.set_page_config(
    page_title="Logistic KPI Dashboard",
    layout="wide"
)

st.title("🚚 Logistic KPI Dashboard")
st.markdown("---")
st.markdown("""
### Welcome! Please select a dashboard from the sidebar.

- 📦 **Delivery** — TTD ontime rate, late deliveries, problem packages, HUB delays
- 🛵 **Pickup** — Pickup ontime rate, attempt rate, failed pickup reasons
""")
