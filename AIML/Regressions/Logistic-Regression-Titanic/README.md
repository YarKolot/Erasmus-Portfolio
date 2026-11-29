# Logistic Regression — Titanic Survival Prediction

A from-scratch implementation of logistic regression trained on the Titanic dataset. The model predicts whether a passenger survived (`1`) or not (`0`) and is evaluated with accuracy, precision, recall and F1.

## What it does

1. **Loads** `data/train.csv` and `data/tested.csv`.
2. **Cleans and engineers features** (`src/test_data_ops.py::prepare_data`):
   - Extracts a `Title` column from `Name` (grouped into `Rare/Mr/Miss/Mrs/Master`).
   - Fills missing `Age` with the median per `Pclass`/`Sex` group.
   - Drops rows missing `Fare` or `Embarked`.
   - Drops `PassengerId`, `Ticket`, `Cabin`, `Name`.
   - One-hot encodes `Title`, `Sex`, `Embarked`.
   - Creates `FamilySize = SibSp + Parch + 1` and drops the originals.
   - Normalizes `Age`, `Fare`, `FamilySize`; moves `Survived` to the end.
3. **Trains** via gradient descent (`src/test_model_ops.py::train_model`):
   - Sigmoid + binary cross-entropy loss.
   - `LEARNING_RATE = 0.05`, `EPOCHS = 5000`.
   - Prints the loss curve and final weights/bias.
4. **Predicts** on the test set (threshold `0.5`) and **evaluates** with scikit-learn metrics.

## Results

| Metric    | Value   |
|-----------|---------|
| Accuracy  | 93.53%  |
| Precision | 88.82%  |
| Recall    | 94.08%  |
| F1 Score  | 91.37%  |

## Project structure

```
Logistic-Regression-Titanic/
├── data/
│   ├── train.csv
│   └── tested.csv
├── src/
│   ├── test_data_ops.py    # cleaning, feature engineering, X/y split, weight init
│   └── test_model_ops.py   # z, sigmoid, loss, gradients, train, predict, evaluate
├── main.py
├── requirements.txt
└── README.md
```

## Requirements

- Python 3
- `scikit-learn`, `pandas`, `numpy`, `matplotlib`

```bash
pip install -r requirements.txt
```

## Run

```bash
git clone https://github.com/YarKolot/Erasmus-Portfolio.git
cd Erasmus-Portfolio/AIML/Regressions/Logistic-Regression-Titanic
python main.py
```

The script prints dataset info before/after preparation, trains the model, shows the loss curve, and prints the evaluation metrics.