# Dataset Preparer

A small reusable toolkit for loading, cleaning and exploring CSV datasets before regression. It is shared-style code used as the data layer for the regression projects: read a CSV, normalize it, build a pandas DataFrame, split into features/target, compute correlations, and plot feature relationships interactively.

## What it does

- `src/data_ops.py`
  - `read(filename)` — reads a CSV, lowercases/normalizes headers and cells, converts `true/false/yes/no` to `1/0`, and parses numeric values.
  - `print_info(filename, fields, rows)` — prints a short dataset summary (filename, row/field counts, first row structure).
  - `make_df(fields, rows)` — builds a DataFrame, drops missing rows, one-hot encodes categorical columns.
  - `make_x_y(df)` — splits into `X` (all but last column) and `y` (last column).
- `src/math_ops.py`
  - `calc_r(xs, ys)` — Pearson correlation of each feature with the target.
  - `plot(df)` — interactive scatter plots of chosen feature columns against the target.

## Sample data

The `data/` folder contains several example datasets to experiment with (`insurance.csv`, `student_marks.csv`, `student_perfomance.csv`, `wine.csv`, `train_energy_data.csv`, `test_energy_data.csv`, `datatab.csv`). The default in `main.py` is `data/train_energy_data.csv`.

## Project structure

```
Dataset-Preparer/
├── data/               # example CSV datasets
├── src/
│   ├── data_ops.py     # read, print_info, make_df, make_x_y
│   └── math_ops.py     # calc_r, plot
├── main.py
└── README.md
```

## Requirements

- Python 3
- `pandas`, `numpy`, `matplotlib`, `seaborn`

```bash
pip install pandas numpy matplotlib seaborn
```

## Run

```bash
git clone https://github.com/YarKolot/Erasmus-Portfolio.git
cd Erasmus-Portfolio/AIML/Regressions/Dataset-Preparer
python main.py
```

To use a different dataset, change `filename` in `main.py`. After the correlations print, the script interactively asks which feature columns to plot against the target.