"""Page 2: explore the 1,338 policies with filters (used by app.py)."""
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

DATA_DIR = Path(__file__).resolve().parent / "data"
BLUE, ORANGE = "#4C72B0", "#DD8452"
SMALL_N = 30  # groups smaller than this are flagged as unreliable
SMOKER_COLORS = alt.Scale(domain=["no", "yes"], range=[BLUE, ORANGE])
BMI_ORDER = ["Underweight", "Normal", "Overweight", "Obese"]
AGE_ORDER = ["18-24", "25-34", "35-44", "45-54", "55-64"]


def inr(x):
    return f"₹{x:,.0f}"


@st.cache_data
def load_data():
    """Read and join the two Excel files in data/ (found by 'price' and 'personal' in the file name)."""
    def find(keyword):
        hits = sorted(p for p in DATA_DIR.glob("*.xlsx") if keyword in p.name.lower())
        if not hits:
            raise FileNotFoundError(f"No .xlsx file with '{keyword}' in its name in {DATA_DIR}")
        return hits[0]

    price = pd.read_excel(find("price"))
    personal = pd.read_excel(find("personal"))
    price.columns = price.columns.str.strip()
    personal.columns = personal.columns.str.strip()
    df = price.merge(personal, on="Policy no.", how="inner").rename(columns={"charges in INR": "charges"})
    df["bmi_band"] = pd.cut(df["bmi"], [0, 18.5, 25, 30, 100], right=False, labels=BMI_ORDER)
    df["age_group"] = pd.cut(df["age"], [17, 24, 34, 44, 54, 64], labels=AGE_ORDER)
    return df


def summarise(df, by):
    """Count and mean charges for each group, split by smoker status."""
    g = df.groupby([by, "smoker"], observed=True)["charges"].agg(n="count", mean="mean").reset_index()
    g[by] = g[by].astype(str)
    g["small"] = g["n"] < SMALL_N
    return g


def grouped_bars(df, by, title, order=None):
    g = summarise(df, by)
    return alt.Chart(g).mark_bar().encode(
        x=alt.X(f"{by}:N", sort=order, title=title, axis=alt.Axis(labelAngle=0)),
        xOffset=alt.XOffset("smoker:N"),
        y=alt.Y("mean:Q", title="Average charges (INR)"),
        color=alt.Color("smoker:N", scale=SMOKER_COLORS, title="Smoker"),
        opacity=alt.condition("datum.small", alt.value(0.35), alt.value(1.0)),
        tooltip=[alt.Tooltip(f"{by}:N", title=title), alt.Tooltip("smoker:N", title="Smoker"),
                 alt.Tooltip("n:Q", title="Policies"), alt.Tooltip("mean:Q", title="Average (INR)", format=",.0f")],
    ).properties(height=320)


def histogram(df):
    bars = alt.Chart(df).mark_bar().encode(
        x=alt.X("charges:Q", bin=alt.Bin(maxbins=40), title="Charges (INR)"),
        y=alt.Y("count():Q", title="Policies"),
        color=alt.Color("smoker:N", scale=SMOKER_COLORS, title="Smoker"),
        tooltip=[alt.Tooltip("count():Q", title="Policies")],
    )
    rules = pd.DataFrame({"value": [df["charges"].mean(), df["charges"].median()], "label": ["Mean", "Median"]})
    lines = alt.Chart(rules).mark_rule(strokeDash=[6, 4], size=2).encode(
        x="value:Q", color=alt.Color("label:N", scale=alt.Scale(domain=["Mean", "Median"], range=["#C44E52", "#2E8B57"]), title="Marker"))
    return alt.layer(bars, lines).resolve_scale(color="independent").properties(height=340)


def main():
    st.title("Explore the data")
    try:
        df = load_data()
    except Exception as exc:  # missing or unreadable data files
        st.error(f"Could not load the data files: {exc}")
        st.stop()

    smokers = df[df["smoker"] == "yes"]
    st.info(f"**Smokers are {len(smokers) / len(df):.1%} of customers but {smokers['charges'].sum() / df['charges'].sum():.1%} "
            f"of total spend**, and cost about {smokers['charges'].mean() / df[df['smoker'] == 'no']['charges'].mean():.1f}× as much on average. "
            "Use the filters on the left to see how the picture changes.")

    # ---------------- filters ----------------
    with st.sidebar:
        st.header("Filters")
        smoker_sel = st.multiselect("Smoker", ["no", "yes"], default=["no", "yes"])
        sex_sel = st.multiselect("Sex", ["female", "male"], default=["female", "male"])
        region_sel = st.multiselect("Region", sorted(df["region"].unique()), default=sorted(df["region"].unique()))
        age_lo, age_hi = st.slider("Age", int(df["age"].min()), int(df["age"].max()), (int(df["age"].min()), int(df["age"].max())))
        bmi_sel = st.multiselect("BMI band", BMI_ORDER, default=BMI_ORDER)
        ch_lo, ch_hi = st.slider("Children", 0, int(df["children"].max()), (0, int(df["children"].max())))

    f = df[df["smoker"].isin(smoker_sel) & df["sex"].isin(sex_sel) & df["region"].isin(region_sel)
           & df["age"].between(age_lo, age_hi) & df["bmi_band"].isin(bmi_sel) & df["children"].between(ch_lo, ch_hi)]

    if f.empty:
        st.warning("No policies match these filters. Widen a filter to see results.")
        st.stop()

    # ---------------- headline numbers ----------------
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Policies", f"{len(f):,}", help=f"{len(f) / len(df):.1%} of all {len(df):,} policies")
    c2.metric("Average charges", inr(f["charges"].mean()))
    c3.metric("Median charges", inr(f["charges"].median()))
    c4.metric("Total spend", inr(f["charges"].sum()))
    c5.metric("Share of all spend", f"{f['charges'].sum() / df['charges'].sum():.1%}",
              help="The selected policies' share of the total spend of all policies")
    if len(f) < SMALL_N:
        st.warning(f"Only {len(f)} policies match: small sample, interpret with caution.")

    # ---------------- charts ----------------
    tab1, tab2, tab3, tab4 = st.tabs(["Who costs more?", "What matters less?", "Distribution", "Largest claims"])

    with tab1:
        a, b = st.columns(2)
        with a:
            st.subheader("BMI band × smoking")
            st.altair_chart(grouped_bars(f, "bmi_band", "BMI band", BMI_ORDER), width="stretch")
        with b:
            st.subheader("Age group × smoking")
            st.altair_chart(grouped_bars(f, "age_group", "Age group", AGE_ORDER), width="stretch")
        st.caption(f"Faded bars have fewer than {SMALL_N} policies. For non-smokers BMI adds little; for smokers cost jumps at BMI 30+. "
                   "Cost rises steadily with age in both groups.")

    with tab2:
        factor = st.radio("Compare by", ["Sex", "Region", "Number of children"], horizontal=True)
        col = {"Sex": "sex", "Region": "region", "Number of children": "children"}[factor]
        view = f.assign(children=f["children"].astype(str)) if col == "children" else f
        order = sorted(view[col].unique())
        st.altair_chart(grouped_bars(view, col, factor, order), width="stretch")
        table = view.groupby(col)["charges"].agg(Policies="count", Average="mean", Median="median").reset_index()
        table[col] = pd.Categorical(table[col], categories=order, ordered=True)
        st.dataframe(table.sort_values(col).rename(columns={col: factor}), hide_index=True, width="stretch",
                     column_config={"Average": st.column_config.NumberColumn(format="₹%.0f"),
                                    "Median": st.column_config.NumberColumn(format="₹%.0f")})
        st.caption("Within each smoker group the bars are close: sex and region add little once smoking is accounted for. "
                   "Number of children has a small effect, and the groups with 4 or 5 children are tiny.")

    with tab3:
        st.altair_chart(histogram(f), width="stretch")
        st.caption(f"Mean {inr(f['charges'].mean())} vs median {inr(f['charges'].median())}: a few very large claims pull the average above the typical policy.")

    with tab4:
        st.subheader("20 largest claims in the current selection")
        top = f.nlargest(20, "charges")[["Policy no.", "age", "sex", "bmi", "children", "smoker", "region", "charges"]]
        st.dataframe(top, hide_index=True, width="stretch",
                     column_config={"charges": st.column_config.NumberColumn("Charges", format="₹%.0f"),
                                    "bmi": st.column_config.NumberColumn("BMI", format="%.1f")})
        st.download_button("Download the filtered data (CSV)", f.drop(columns=["bmi_band", "age_group"]).to_csv(index=False),
                           file_name="filtered_policies.csv", mime="text/csv")

    with st.expander("How to read this dashboard"):
        st.markdown(
            "- **Data:** 1,338 policies (health checkup + personal details), joined on the policy number.\n"
            "- **Associations, not causes:** the charts show how costs differ between groups; they do not prove why.\n"
            f"- **Small groups:** fewer than {SMALL_N} policies are flagged because their averages are unreliable.\n"
            "- **Missing information:** there is no medical history, so large claims from non-smokers cannot be explained by these charts.\n"
            "- **Not a price list:** these are average claims costs, not premiums.")


if __name__ == "__main__":
    main()
