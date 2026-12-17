# Project Status — Bank Marketing Campaign Prediction

## Completed Work

| Component | Status | Notes |
|---|---|---|
| `notebooks/01_data_understanding_eda.ipynb` | ✅ Done | EDA, data quality checks, 13 EDA plots in `visuals/` |
| `notebooks/02_data_cleaning_preprocessing.ipynb` | ✅ Done | Dropped `duration`, 80/20 stratified split, `ColumnTransformer` (`StandardScaler` + `OneHotEncoder`) |
| `notebooks/03_model_training_evaluation.ipynb` | ✅ Done | 5-fold CV, `GridSearchCV`, test evaluation, ROC/CM/feature importance, saved `bank_marketing_pipeline.joblib` (`37.37 MB`) |
| `notebooks/04_final_model_predictions.ipynb` | ✅ Done | Loaded saved pipeline, tested 4 sample profiles, saved `sample_predictions.csv` |
| `app/app.py` + Frontend | ✅ Verified | Simple Flask API + HTML/CSS/JS form; 12/12 Gunicorn API tests passed and live Chrome UI verified (`95.75%` YES, `4.35%` NO, Reset works) |
| `docs/screenshots/` | ✅ Done | Saved 4 live Chrome UI screenshots + 5 notebook charts |
| `README.md` & `reports/` | ✅ Updated | Concise, accurate documentation matching executed notebooks and verified UI |

## Remaining External Item

- Push to GitHub and connect Render (`render.yaml`) when ready to deploy.

*Last updated: 2026-12-17*
