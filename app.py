"""Streamlit app: estimate health-insurance charges for one customer.

Run locally:  streamlit run app.py
"""
import altair as alt
import pandas as pd
import streamlit as st

from predict import MODEL_PATH, predict_charges

OVERALL_MEAN = 13270     # average charges per policy in the training data (INR)
OVERALL_MEDIAN = 9382    # median charges per policy in the training data (INR)

st.set_page_config(page_title="Insurance cost estimator", page_icon="🩺", layout="wide")


def inr(x):
    return f"−₹{-x:,.0f}" if x < 0 else f"₹{x:,.0f}"


st.title("Health insurance cost estimator")
st.caption("Estimates the amount spent on a policy from age, BMI, smoking status and a few other details, "
           "using a Ridge regression model trained on 1,338 policies.")

if not MODEL_PATH.exists():
    st.error(f"Model file not found at {MODEL_PATH}. Add models/medibuddy_model.pkl to the repository.")
    st.stop()

# ---------------- inputs ----------------
with st.sidebar:
    st.header("Customer details")
    age = st.slider("Age", 18, 64, 35)
    sex = st.radio("Sex", ["female", "male"], horizontal=True)
    bmi = st.slider("BMI", 15.0, 54.0, 27.0, step=0.1)
    children = st.number_input("Children covered", min_value=0, max_value=5, value=0, step=1)
    smoker = st.radio("Smoker", ["no", "yes"], horizontal=True)
    region = st.selectbox("Region", ["northeast", "northwest", "southeast", "southwest"])
    st.caption("BMI bands: under 18.5 underweight · 18.5–24.9 normal · 25–29.9 overweight · 30+ obese")

estimate = predict_charges(age, sex, bmi, int(children), smoker, region)

# ---------------- result ----------------
c1, c2, c3 = st.columns(3)
c1.metric("Estimated charges", inr(estimate))
c2.metric("vs average policy", inr(estimate - OVERALL_MEAN), delta=f"{(estimate / OVERALL_MEAN - 1) * 100:+.0f}%",
          delta_color="off", help=f"Average policy in the data: {inr(OVERALL_MEAN)} (median {inr(OVERALL_MEDIAN)})")
band = "Underweight" if bmi < 18.5 else "Normal" if bmi < 25 else "Overweight" if bmi < 30 else "Obese"
c3.metric("BMI band", band)

if smoker == "yes" and bmi >= 30:
    st.warning("Obese smoker: this is the highest-cost group in the data (about 2× a normal-BMI smoker).")
elif smoker == "yes":
    st.info("Smoking status is the strongest cost driver in the data: smokers cost about 3.8× as much on average.")

# ---------------- what-if charts ----------------
st.subheader("What changes the estimate?")
tab_bmi, tab_age = st.tabs(["BMI", "Age"])


def curves(x_name, x_values):
    rows = []
    for s in ("no", "yes"):
        for v in x_values:
            kwargs = dict(age=age, sex=sex, bmi=bmi, children=int(children), smoker=s, region=region)
            kwargs[x_name] = v
            rows.append({x_name: v, "Smoker": s, "Estimated charges": predict_charges(**kwargs)})
    return pd.DataFrame(rows)


def chart(df, x_name, x_title, current):
    line = alt.Chart(df).mark_line().encode(
        x=alt.X(f"{x_name}:Q", title=x_title, scale=alt.Scale(zero=False)),
        y=alt.Y("Estimated charges:Q", title="Estimated charges (INR)"),
        color=alt.Color("Smoker:N", scale=alt.Scale(domain=["no", "yes"], range=["#4C72B0", "#DD8452"])))
    point = alt.Chart(pd.DataFrame({x_name: [current], "Estimated charges": [estimate]})).mark_point(
        size=140, filled=True, color="#C44E52").encode(x=f"{x_name}:Q", y="Estimated charges:Q")
    return (line + point).properties(height=340)


with tab_bmi:
    st.altair_chart(chart(curves("bmi", [round(b * 0.5, 1) for b in range(32, 109)]), "bmi", "BMI", bmi), width="stretch")
    st.caption("Other details held fixed. For non-smokers the line is almost flat; for smokers cost jumps around BMI 30. "
               "The red dot is the current customer.")
with tab_age:
    st.altair_chart(chart(curves("age", list(range(18, 65))), "age", "Age (years)", age), width="stretch")
    st.caption("Other details held fixed. Cost rises steadily with age for both groups; the red dot is the current customer.")

# ---------------- notes ----------------
with st.expander("How this works and its limits"):
    st.markdown(
        "- **Model:** Ridge regression with engineered features (for example smoker × BMI), tuned with cross-validation. "
        "On unseen customers it explains about 88.6% of the variation, with a typical error of about ₹2,200.\n"
        "- **Stronger for smokers, weaker for non-smokers:** large claims from non-smokers depend on medical history "
        "that the data does not contain.\n"
        "- **Not a quote or a price:** this is an estimate of average claims cost from 1,338 policies. Real pricing needs "
        "actuarial, regulatory and fairness review.\n"
        "- Inputs outside the training range (age 18–64, BMI about 16–53) are not supported.")
