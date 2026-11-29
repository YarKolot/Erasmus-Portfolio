# AIML

Educational implementations of classic machine-learning algorithms **from scratch** (with minimal use of high-level ML libraries). Each subproject focuses on understanding the underlying math and data flow rather than just calling a ready-made API.

## Structure

```
AIML/
├── Regressions/
│   ├── SimpleLinearRegression/      # Salary vs. Experience (single-feature linear regression)
│   ├── MultipleLinearRegression/    # Energy dataset (multiple linear regression)
│   ├── LogisticRegressionTitanic/   # Titanic survival prediction (logistic regression)
│   └── DatasetPreparer/             # Shared utilities for loading/cleaning CSV data
└── README.md
```

## Subprojects

### `Regressions/SimpleLinearRegression`
Predicts salary from years of experience using simple linear regression. The correlation coefficient is computed three ways (manual, optimized, and `numpy.corrcoef`), standard deviations and regression coefficients are derived by hand, and the result is visualized with a regression line. Includes an interactive prediction prompt.

### `Regressions/MultipleLinearRegression`
Multiple linear regression on an energy dataset (`train_energy_data.csv` / `test_energy_data.csv`). Computes regression coefficients from scratch, then reports predictions, R² score, and RMSE on the test set.

### `Regressions/LogisticRegressionTitanic`
Logistic regression implemented from scratch on the Titanic dataset. Covers data cleaning, feature engineering (`FamilySize`, normalization), training via gradient descent (lr=0.05, 5000 epochs), and evaluation (accuracy, precision, recall, F1). Achieves ~93.5% accuracy.

### `Regressions/DatasetPreparer`
Reusable helpers (`src/data_ops.py`, `src/math_ops.py`) for reading CSV files, normalizing fields, building a pandas DataFrame, splitting into X/y, computing correlations, and plotting feature relationships interactively.

## Requirements

- Python 3
- Common dependencies across projects: `pandas`, `numpy`, `matplotlib`, `seaborn`, `scikit-learn`

Each subproject that needs them ships its own `requirements.txt`.

## Running a subproject

```bash
git clone https://github.com/YarKolot/Erasmus-Portfolio.git
cd Erasmus-Portfolio/AIML/Regressions/<ProjectName>
pip install -r requirements.txt   # if present
python main.py
```

For `SimpleLinearRegression` and `DatasetPreparer` (no `requirements.txt`), install manually:

```bash
pip install numpy matplotlib pandas seaborn
```
