# Model Evaluation Report

## Setup

- **Dataset:** `data/raw/bank-full.csv` (`45,211` rows, `15` pre-call features after dropping `duration`)
- **Split:** `80%` train (`36,168` rows) / `20%` test (`9,043` rows), stratified on `y` (`11.70%` positive rate, `random_state=42`)
- **Preprocessing (`ColumnTransformer`, `50` output features):**
  - `StandardScaler` on `age`, `balance`, `day`, `campaign`, `pdays`, `previous`
  - `OneHotEncoder(handle_unknown="ignore", sparse_output=False)` on `job`, `marital`, `education`, `default`, `housing`, `loan`, `contact`, `month`, `poutcome`
- **Class Imbalance:** Handled via `class_weight="balanced"` with standard `0.5` classification threshold.

## 5-Fold Cross-Validation (Training Set)

| Model | CV Accuracy | CV Precision | CV Recall | CV F1-Score | CV ROC-AUC |
|---|---|---|---|---|---|
| Logistic Regression | 0.7550 | 0.2660 | 0.6218 | 0.3726 | 0.7637 |
| Decision Tree (`max_depth=8`) | 0.8099 | 0.3282 | 0.5729 | 0.4156 | 0.7551 |
| Random Forest (`n_estimators=100, max_depth=12`) | 0.8250 | 0.3525 | 0.5878 | 0.4404 | 0.7915 |

## `GridSearchCV` Tuning (3-Fold CV on Training Set)

- **Logistic Regression:** `C=0.1` (`CV ROC-AUC = 0.7636`)
- **Decision Tree:** `max_depth=10, min_samples_leaf=20` (`CV ROC-AUC = 0.7675`)
- **Random Forest:** `n_estimators=200, max_depth=20, min_samples_leaf=5` (`CV ROC-AUC = 0.7940`)

## Held-Out Test Set Results (`9,043` Samples)

| Model | Accuracy | Precision | Recall | F1-Score | ROC-AUC |
|---|---|---|---|---|---|
| Logistic Regression | 0.7542 | 0.2678 | 0.6352 | 0.3768 | 0.7725 |
| Decision Tree | 0.8146 | 0.3360 | 0.5992 | 0.4306 | 0.7785 |
| **Random Forest (Selected)** | **0.8380** | **0.3801** | **0.6096** | **0.4682** | **0.8042** |

### Confusion Matrix — Random Forest

| | Predicted No | Predicted Yes |
|---|---|---|
| **Actual No (`7,985`)** | 6,933 (TN) | 1,052 (FP) |
| **Actual Yes (`1,058`)** | 413 (FN) | 645 (TP) |

## Top Feature Importances (Random Forest)

1. `num__balance` (`0.1007`)
2. `num__age` (`0.0970`)
3. `num__day` (`0.0859`)
4. `cat__poutcome_success` (`0.0773`)
5. `num__pdays` (`0.0574`)
6. `cat__contact_unknown` (`0.0558`)
7. `num__campaign` (`0.0461`)
8. `cat__housing_yes` (`0.0380`)

## Saved Model

- `models/bank_marketing_pipeline.joblib` (`37.37 MB`) — Complete `ColumnTransformer` + tuned `RandomForestClassifier` pipeline.
