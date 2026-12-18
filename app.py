"""Streamlit entry point: two pages, a cost estimator and a data explorer.

Run locally:  streamlit run app.py
"""
import streamlit as st

st.set_page_config(page_title="Health insurance costs", page_icon="🩺", layout="wide")

pages = [
    st.Page("estimator_page.py", title="Cost estimator", icon="🩺", default=True),
    st.Page("dashboard_page.py", title="Explore the data", icon="📊"),
]
st.navigation(pages).run()
