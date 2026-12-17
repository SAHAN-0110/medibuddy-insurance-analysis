"""Predict the insurance charges (in INR) for one customer.

Usage from the command line:
    python predict.py --age 45 --sex male --bmi 34 --children 2 --smoker yes --region southeast

Usage from Python:
    from predict import predict_charges
    predict_charges(age=45, sex="male", bmi=34, children=2, smoker="yes", region="southeast")

The trained model (Ridge regression) expects engineered features, so this script builds
them from the raw inputs in the same way as the analysis notebook.
Load the model with the same scikit-learn version it was saved with (see requirements.txt),
and only load model files you trust.
"""
import argparse
from pathlib import Path

import joblib
import pandas as pd

MODEL_PATH = Path(__file__).resolve().parent / "models" / "medibuddy_model.pkl"
REGIONS = ("northeast", "northwest", "southeast", "southwest")
_model = None


def _load_model(model_path=MODEL_PATH):
    global _model
    if _model is None:
        if not Path(model_path).exists():
            raise FileNotFoundError(f"Model file not found: {model_path}")
        _model = joblib.load(model_path)
    return _model


def build_features(age, sex, bmi, children, smoker, region):
    """Turn raw customer inputs into the model's feature row (one-row DataFrame)."""
    sex, smoker, region = str(sex).lower(), str(smoker).lower(), str(region).lower()
    if sex not in ("male", "female"):
        raise ValueError("sex must be 'male' or 'female'")
    if smoker not in ("yes", "no"):
        raise ValueError("smoker must be 'yes' or 'no'")
    if region not in REGIONS:
        raise ValueError(f"region must be one of {REGIONS}")
    if not 18 <= age <= 64:
        print("Warning: age is outside the 18-64 range the model was trained on; treat the result with caution.")
    if not 15 <= bmi <= 54:
        print("Warning: BMI is outside the 15-54 range the model was trained on; treat the result with caution.")
    if children < 0 or int(children) != children:
        raise ValueError("children must be a whole number, 0 or more")

    row = {
        "age": age,
        "sex": int(sex == "male"),
        "bmi": bmi,
        "children": children,
        "smoker": int(smoker == "yes"),
        "region_northwest": int(region == "northwest"),
        "region_southeast": int(region == "southeast"),
        "region_southwest": int(region == "southwest"),
    }
    row["obese"] = int(bmi >= 30)
    row["smoker_bmi"] = row["smoker"] * bmi
    row["smoker_obese"] = row["smoker"] * row["obese"]
    row["age_smoker"] = age * row["smoker"]
    row["age_sq"] = age ** 2
    row["bmi_sq"] = bmi ** 2
    row["smoker_obese_age"] = row["smoker_obese"] * age
    return pd.DataFrame([row])


def predict_charges(age, sex, bmi, children, smoker, region, model_path=MODEL_PATH):
    """Return the predicted charges in INR for one customer."""
    model = _load_model(model_path)
    features = build_features(age, sex, bmi, children, smoker, region)
    features = features[list(model.feature_names_in_)]  # same columns, same order as training
    return float(model.predict(features)[0])


def main():
    parser = argparse.ArgumentParser(description="Predict insurance charges (INR) for one customer.")
    parser.add_argument("--age", type=int, required=True)
    parser.add_argument("--sex", required=True, choices=["male", "female"])
    parser.add_argument("--bmi", type=float, required=True)
    parser.add_argument("--children", type=int, required=True)
    parser.add_argument("--smoker", required=True, choices=["yes", "no"])
    parser.add_argument("--region", required=True, choices=REGIONS)
    args = parser.parse_args()
    result = predict_charges(args.age, args.sex, args.bmi, args.children, args.smoker, args.region)
    print(f"Predicted charges: INR {result:,.0f}")


if __name__ == "__main__":
    main()
