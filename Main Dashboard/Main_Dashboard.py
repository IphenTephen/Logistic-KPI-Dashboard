#!/usr/bin/env python
# coding: utf-8

# In[1]:


import streamlit as st

st.title("🚚 Logistic KPI Dashboard")
st.markdown("---")

st.markdown("""
### Welcome! Please select a dashboard from the sidebar.

- 📦 **Delivery** — TTD ontime rate, late deliveries, problem packages, HUB delays
- 🛵 **Pickup** — Pickup ontime rate, attempt rate, failed pickup reasons
""")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

df = pd.read_csv(os.path.join(BASE_DIR, "summary_edited.csv"), delimiter=";", dayfirst=True)


# In[ ]:




