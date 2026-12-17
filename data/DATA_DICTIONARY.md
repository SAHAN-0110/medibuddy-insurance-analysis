# Data dictionary

Two Excel files, 1,338 rows each, joined on `Policy no.` (every policy number matches; no missing values).

## `medibuddy_price_data.xlsx` (health checkup and price)

| Column | Type | Description | Values in this data |
|---|---|---|---|
| `Policy no.` | text | Unique policy ID (join key) | e.g. PLC156898; all unique |
| `age` | integer | Age of the policyholder at the pre-policy checkup (years) | 18 to 64 |
| `sex` | text | Sex of the policyholder | female, male |
| `bmi` | decimal | Body Mass Index from the pre-policy checkup (kg/m²) | 15.96 to 53.13 |
| `charges in INR` | decimal | Amount spent on the policy (target to predict), in Indian rupees | ₹1,122 to ₹63,770 |

## `medibuddy_personal_details.xlsx` (personal details)

| Column | Type | Description | Values in this data |
|---|---|---|---|
| `Policy no.` | text | Unique policy ID (join key) | all unique |
| `children` | integer | Number of children / dependents covered | 0 to 5 |
| `smoker` | text | Whether the policyholder smokes | yes, no |
| `region` | text | Region the policyholder is from | northeast, northwest, southeast, southwest |

## Derived columns (created in the notebook)

| Column | How it is built | Used for |
|---|---|---|
| `bmi_cat` | BMI bands: under 18.5 = Underweight, 18.5 to 25 = Normal, 25 to 30 = Overweight, 30 and above = Obese | Analysis of BMI (Q5, Q8) |
| `age_grp` | Age bands: 18-24, 25-34, 35-44, 45-54, 55-64 | Analysis of age (Q7) |
| `obese` | 1 if BMI is 30 or more, else 0 | Model feature |
| `smoker_bmi` | smoker (0/1) × BMI | Model feature: BMI matters mainly for smokers |
| `smoker_obese` | smoker × obese | Model feature |
| `age_smoker`, `age_sq`, `bmi_sq`, `smoker_obese_age` | age × smoker, age², BMI², smoker_obese × age | Model features |

For modelling, `sex` and `smoker` are coded 0/1, `region` is one-hot encoded (northeast is the reference group), and `Policy no.` is dropped.

## Notes
- `charges in INR` is strongly right-skewed (mean about ₹13,270, median about ₹9,382).
- The claim period covered by the charges is not stated in the source data.
- The data contains no medical history, diagnoses or claim details.
