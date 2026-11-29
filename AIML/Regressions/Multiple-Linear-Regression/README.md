# Multiple Linear Regression — Energy Data

A from-scratch implementation of multiple linear regression (ordinary least squares) on an energy dataset. Coefficients are derived by hand (per-feature slope + intercept) and the model is evaluated on a held-out test set.

## What it does

1. **Loads** `data/train_energy_data.csv` via `src/data_ops.py` (normalizes headers/values, coerces `true/false/yes/no` to `1/0`, parses numerics).
2. **Builds a DataFrame** with one-hot encoding for categorical columns (`make_df`) and splits into `X` / `y` (`make_x_y`, last column is the target).
3. **Correlation** of each feature with the target (`calc_r`).
4. **Coefficients**:
   - `calc_b1` — per-feature slope `cov(x,y)/var(x)`.
   - `calc_b0` — intercept `mean_y - Σ b1·mean_x`.
   - `normal_calc_betas` — closed-form OLS via the normal equation `(XᵀX)⁻¹Xᵀy` (available as an alternative).
5. **Predicts** on `data/test_energy_data.csv` (`calc_predict`).
6. **Evaluates**: prints an actual-vs-predicted comparison table, **R² score** (`calc_r_squared`) and **RMSE** (`calc_rmse`).
7. **Interactive plotting** (`plot`) — choose feature columns to scatter against the target.

## Project structure

```
Multiple-Linear-Regression/
├── data/
│   ├── train_energy_data.csv
│   └── test_energy_data.csv
├── src/
│   ├── data_ops.py    # read, print_info, make_df, make_x_y
│   └── math_ops.py    # correlations, coefficients, predict, R², RMSE, plot
├── main.py
├── requirements.txt
└── README.md
```

## Requirements

- Python 3
- `pandas`, `numpy`, `matplotlib`, `seaborn`

```bash
pip install -r requirements.txt
```

## Run

```bash
git clone https://github.com/YarKolot/Erasmus-Portfolio.git
cd Erasmus-Portfolio/AIML/Regressions/Multiple-Linear-Regression
python main.py
```

The script prints correlations, trains on the train set, then reports the comparison table, R² and RMSE on the test set.