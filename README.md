# Bank Marketing Campaign Prediction

A machine learning classification project that predicts whether a bank customer will subscribe to a term deposit (`yes` or `no`), built with scikit-learn, Jupyter Notebooks, and a Flask web application.

## Project Overview

A Portuguese bank runs phone marketing campaigns to promote term deposits. Most calls end without a subscription (`88.3%` no vs `11.7%` yes), so predicting which customers are more likely to subscribe helps the marketing team focus its calls better.

## Dataset

- **Source:** UCI Bank Marketing Dataset (`data/raw/bank-full.csv`, semicolon-separated), from Moro, Cortez, & Rita (2014).
- **Size:** `45,211` rows and `17` columns.
- **Target (`y`):** `no` = `39,922` (`88.3%`), `yes` = `5,289` (`11.7%`).
- **Excluded column:** `duration` (call duration in seconds) is removed before modeling because it is only known after a call finishes.

## Tech Stack

- Python 3.14, Jupyter Notebook
- pandas, NumPy, Matplotlib, Seaborn
- scikit-learn, Joblib
- Flask, Flask-CORS, Gunicorn
- HTML, CSS, JavaScript

## Workflow (Four Notebooks)

Run the notebooks in `notebooks/` in order:

1. `01_data_understanding_eda.ipynb` — Inspects the dataset, checks missing/unknown values and duplicates, and plots univariate and bivariate subscription rates.
2. `02_data_cleaning_preprocessing.ipynb` — Drops `duration`, creates an `80/20` stratified train-test split (`36,168` train / `9,043` test), and builds a `ColumnTransformer` (`StandardScaler` + `OneHotEncoder`).
3. `03_model_training_evaluation.ipynb` — Compares Logistic Regression, Decision Tree, and Random Forest (`class_weight="balanced"`) with 5-fold cross-validation, tunes with `GridSearchCV`, evaluates on the test set, and saves `models/bank_marketing_pipeline.joblib`.
4. `04_final_model_predictions.ipynb` — Loads the saved pipeline and runs predictions on sample customer records.

## Key EDA Findings

- **Job:** Students (`28.7%`) and retired customers (`22.8%`) subscribe more often than blue-collar workers (`7.3%`).
- **Age:** Customers aged `18–25` (`24.0%`) and `65+` (`42.6%`) subscribe at higher rates than ages `36–55` (`9.4%`).
- **Loans:** Customers without a housing loan (`16.7%` vs `7.7%`) or personal loan (`12.6%` vs `6.7%`) are more likely to subscribe.
- **Previous campaign:** Customers with `poutcome == "success"` convert at `64.7%`.
- **Contact frequency:** Subscription rate drops as campaign contacts increase (`14.6%` on 1st contact vs `5.8%` at `6+` contacts).

![Subscription Rate by Job](docs/screenshots/eda_subscription.png)

## Model Results

All models used `class_weight="balanced"` to address class imbalance and the standard `0.5` classification threshold.

### 5-Fold Cross-Validation (Training Set)

| Model | CV Accuracy | CV Precision | CV Recall | CV F1-Score | CV ROC-AUC |
|---|---|---|---|---|---|
| Logistic Regression | 0.7550 | 0.2660 | 0.6218 | 0.3726 | 0.7637 |
| Decision Tree | 0.8099 | 0.3282 | 0.5729 | 0.4156 | 0.7551 |
| Random Forest | 0.8250 | 0.3525 | 0.5878 | 0.4404 | 0.7915 |

### Held-Out Test Set (`9,043` Samples, After `GridSearchCV`)

| Model | Tuned Parameters | Accuracy | Precision | Recall | F1-Score | ROC-AUC |
|---|---|---|---|---|---|---|
| Logistic Regression | `C=0.1` | 0.7542 | 0.2678 | 0.6352 | 0.3768 | 0.7725 |
| Decision Tree | `max_depth=10, min_samples_leaf=20` | 0.8146 | 0.3360 | 0.5992 | 0.4306 | 0.7785 |
| **Random Forest (Selected)** | **`n_estimators=200, max_depth=20, min_samples_leaf=5`** | **0.8380** | **0.3801** | **0.6096** | **0.4682** | **0.8042** |

Random Forest was selected because it achieved the highest ROC-AUC (`0.8042`) and F1-score (`0.4682`). On the test set, it correctly identifies `645` of `1,058` subscribers (`60.96%` recall) with `1,052` false positives (`TN=6,933`, `FN=413`).

![Model Comparison](docs/screenshots/model_comparison.png)

![ROC Curve](docs/screenshots/roc_curve.png)

![Confusion Matrix](docs/screenshots/confusion_matrix.png)

![Feature Importance](docs/screenshots/feature_importance.png)

## Application Screenshots

![Application Homepage](docs/screenshots/homepage.png)

![Likely to Subscribe Prediction](docs/screenshots/prediction_yes.png)

![Unlikely to Subscribe Prediction](docs/screenshots/prediction_no.png)

## How to Run Locally

```bash
# 1. Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start the Flask app (model is already saved in models/)
PORT=5055 python app/app.py
```

Open `http://127.0.0.1:5055` in your browser to use the form.

To run the API smoke tests while the server is running:

```bash
bash tests/test_api.sh http://127.0.0.1:5055
```

## Flask API Usage

- `GET /` — Web prediction form (`index.html`).
- `GET /api` — API endpoint summary.
- `GET /health` — Returns `{"status": "healthy", "model_loaded": true}`.
- `POST /predict` — Accepts 15 JSON fields and returns `prediction` (`yes`/`no`), `subscribe_probability` (`%`), and `message`.

Example request:

```bash
curl -X POST http://127.0.0.1:5055/predict \
  -H "Content-Type: application/json" \
  -d '{
    "age": 68, "job": "retired", "marital": "married", "education": "secondary",
    "default": "no", "balance": 4500, "housing": "no", "loan": "no",
    "contact": "cellular", "day": 10, "month": "oct", "campaign": 1,
    "pdays": 180, "previous": 2, "poutcome": "success"
  }'
```

Example response:

```json
{
  "prediction": "yes",
  "subscribe_probability": 95.75,
  "message": "Customer is LIKELY to subscribe (probability: 95.75%)."
}
```

## Project Structure

```
bank marketing/
├── app/
│   ├── app.py
│   ├── templates/index.html
│   └── static/
│       ├── css/style.css
│       └── js/script.js
├── data/
│   ├── raw/bank-full.csv
│   └── processed/
├── docs/screenshots/
├── models/
│   └── bank_marketing_pipeline.joblib
├── notebooks/
│   ├── 01_data_understanding_eda.ipynb
│   ├── 02_data_cleaning_preprocessing.ipynb
│   ├── 03_model_training_evaluation.ipynb
│   └── 04_final_model_predictions.ipynb
├── reports/
│   ├── business_insights.md
│   └── model_evaluation.md
├── tests/
│   └── test_api.sh
├── visuals/
├── .gitignore
├── PROJECT_STATUS.md
├── README.md
├── render.yaml
└── requirements.txt
```

## Deployment

`render.yaml` is included (`gunicorn app.app:app --bind 0.0.0.0:$PORT`) for Render deployment. The repository has not been pushed to GitHub or deployed to a live URL yet.

## Limitations

- The dataset comes from one Portuguese bank (2008–2010), so patterns may not generalize directly to other banks or time periods.
- Excluding `duration` is necessary for pre-call predictions, which limits precision (`38.01%`) and ROC-AUC (`0.8042`).
- Because `class_weight="balanced"` is used during training, raw `predict_proba` scores reflect balanced class weights rather than true population base rates.
