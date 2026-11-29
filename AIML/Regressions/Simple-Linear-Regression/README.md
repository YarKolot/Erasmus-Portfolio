# Simple Linear Regression — Salary Prediction

A from-scratch implementation of simple (single-feature) linear regression that predicts **Salary** from **YearsExperience**. The goal is to understand the math behind the regression line rather than rely on a library's `.fit()`.

Dataset: [Salary Dataset (Kaggle)](https://www.kaggle.com/datasets/abhishek14398/salary-dataset-simple-linear-regression), stored locally as `salary_dataset.csv` (columns: `YearsExperience`, `Salary`).

## What it does

1. **Loads and prints** the dataset in a readable table.
2. **Correlation coefficient** between experience and salary, computed three ways and cross-checked:
   - `calculate_correlation_coefficient_v1` — two-pass manual formula.
   - `calculate_correlation_coefficient_v2` — single-pass, fewer redundant sums.
   - `calculate_correlation_coefficient_builtin` — `np.corrcoef`.
3. **Standard deviation** (sample, `n-1`) and **mean** for both variables.
4. **Regression coefficients**:
   - slope `b = r * (std_y / std_x)`
   - intercept `a = mean_y - b * mean_x`
5. **Visualization** — scatter plot of the data with the fitted regression line.
6. **Prediction** — prompts for a `YearsExperience` value and prints the predicted salary.

## Project structure

```
SimpleLinearRegression/
├── salary_dataset.csv   # (YearsExperience, Salary)
├── main.py              # all logic: loading, math, plotting, prediction
└── README.md
```

## Requirements

- Python 3
- `numpy`, `matplotlib`

```bash
pip install numpy matplotlib
```

## Run

```bash
git clone https://github.com/YarKolot/Erasmus-Portfolio.git
cd Erasmus-Portfolio/AIML/Regressions/Simple-Linear-Regression
python main.py
```

After the plot appears, enter a number of years of experience to get a salary prediction.