# MediBuddy Health Insurance: What Drives Claim Costs, and Can We Predict Them?

An end-to-end data analysis and machine-learning project on 1,338 health-insurance policies. It answers eight business questions about what drives the amount spent on a policy, then builds, validates and tunes a model that predicts it.

**Full write-up:** [reports/MediBuddy_Insurance_Analysis_Report.pdf](reports/MediBuddy_Insurance_Analysis_Report.pdf)

**Live app:**  https://medibuddy-insurance-analysis-app-r.streamlit.app/


## Key findings

| Question | Finding |
|---|---|
| Does gender matter? | **No.** Medians are identical; the small gap in the mean comes from more male smokers (regression p = 0.69). |
| Average spend per policy | **Mean ₹13,270, median ₹9,382.** Smokers are 20.5% of customers but 49.5% of total spend. |
| Separate policies by region? | **Not justified.** Differences are about ₹1,000 or less; region explains under 1% of the variation. |
| Do dependents matter? | **Slightly:** about ₹476 per child, other factors equal. |
| Does BMI help? | **Yes, mainly for smokers.** Obese smokers average ₹41,558 vs ₹19,942 for normal-BMI smokers. |
| Is smoker status needed? | **Yes.** Smokers cost about 3.8× more; it is the strongest single driver. |
| Does age create a barrier? | **No,** a steady rise (about ₹267 per year for non-smokers). |
| BMI-based discounts? | **Targeted yes:** modest for non-smokers, strong case for loadings or wellness incentives for obese smokers. |

![BMI matters mainly for smokers](figures/Q5_bmi.png)

## Model

Final model: **Ridge regression with engineered features** (for example smoker × BMI, which captures that BMI matters mainly for smokers).

| Metric (held-out test set) | Value |
|---|---|
| R² | 0.886 |
| RMSE | ₹4,100 |
| MAE | ₹2,215 |

- Validation: 80/20 split stratified by smoker status, plus 5-fold cross-validation (and repeated CV for the finalists).
- Tuning: grid and randomised search on the training data only; the test set was used once at the end.
- Models compared: baseline, linear, Ridge, decision tree, random forest, gradient boosting, XGBoost. After tuning the top models are statistically tied, so the simplest one was chosen.
- Strong for smokers (R² 0.91), weaker for non-smokers (R² 0.47): large non-smoker claims depend on information the data does not contain (medical history, accidents).

## Repository contents

```
├── README.md
├── requirements.txt
├── data/                                # the two source Excel files
├── MediBuddy_Insurance_Analysis.ipynb   # full analysis, charts and model (outputs included)
├── reports/                             # written report (PDF and Word)
├── figures/                             # charts produced by the notebook
├── models/                              # trained model
└── predict.py                           # predict the cost for a new customer
```

## How to run

1. Install the dependencies: `pip install -r requirements.txt`
2. The two source Excel files are in `data/`. The notebook finds them by the words "price" and "personal" in their file names, in the notebook's folder, in `data/`, or in Colab's `/content`.
3. Open `MediBuddy_Insurance_Analysis.ipynb` and run all cells (it takes about a minute). It also works in Google Colab: upload the notebook and the two Excel files, then choose Runtime → Run all.

## Data

Two Excel files describing 1,338 policies, joined on `Policy no.`:

- Health checkup and price: age, sex, BMI, charges in INR
- Personal details: number of children, smoker, region

The source files are in the `data/` folder.

## Predict for a new customer

```
python predict.py --age 45 --sex male --bmi 34 --children 2 --smoker yes --region southeast
```

This prints the predicted charges (about INR 42,100 for this customer). The same BMI for a 30-year-old non-smoking woman changes the prediction by only about INR 300, which shows the smoker × BMI effect found in the analysis.

## Cost estimator app

An interactive Streamlit app that estimates the charges for a customer and shows how BMI and age change the estimate.
The app has two pages: a cost estimator and a filterable data explorer.

```
pip install -r requirements.txt
streamlit run app.py
```

## Limitations

- No medical history or claim details, so large claims from non-smokers cannot be predicted well.
- Small groups (4 to 5 children, underweight customers) give unreliable averages.
- Observational data shows association, not cause; the claim period is unknown.
- Average claims cost is not a premium: any pricing decision needs actuarial, regulatory and fairness review.

## Tools

Python, pandas, NumPy, SciPy, statsmodels, scikit-learn, XGBoost, matplotlib, seaborn.
