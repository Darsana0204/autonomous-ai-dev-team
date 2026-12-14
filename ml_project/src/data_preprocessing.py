
from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split

# Locate project and dataset
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = PROJECT_DIR / "data" / "house_prices.csv"

# Load dataset
data = pd.read_csv(DATA_PATH)

# Separate features and target
X = data.drop(columns=["price"])
y = data["price"]

# Split into training and testing data
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.25,
    random_state=42
)

print("===== DATA PREPROCESSING RESULTS =====")
print("Total records:", len(data))
print("Training records:", len(X_train))
print("Testing records:", len(X_test))

print("\nTraining features:")
print(X_train)

print("\nTraining target:")
print(y_train)

print("\nTesting features:")
print(X_test)

print("\nTesting target:")
print(y_test)
