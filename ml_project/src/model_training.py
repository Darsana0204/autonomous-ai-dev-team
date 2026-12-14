
from pathlib import Path
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# Project paths
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = PROJECT_DIR / "data" / "house_prices.csv"
MODEL_PATH = PROJECT_DIR / "models" / "house_price_model.pkl"

# Load dataset
data = pd.read_csv(DATA_PATH)

# Features and target
X = data.drop(columns=["price"])
y = data["price"]

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42
)

# Create and train model
model = LinearRegression()
model.fit(X_train, y_train)

# Make predictions
predictions = model.predict(X_test)

# Evaluate model
mae = mean_absolute_error(y_test, predictions)
mse = mean_squared_error(y_test, predictions)
r2 = r2_score(y_test, predictions)

print("===== MODEL TRAINING RESULTS =====")
print("Mean Absolute Error:", round(mae, 2))
print("Mean Squared Error:", round(mse, 2))
print("R2 Score:", round(r2, 4))

print("\n===== ACTUAL VS PREDICTED PRICES =====")

for actual, predicted in zip(y_test, predictions):
    print(
        f"Actual: {actual:,.0f} | "
        f"Predicted: {predicted:,.0f}"
    )

# Save trained model
MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
joblib.dump(model, MODEL_PATH)

print("\nModel saved successfully at:", MODEL_PATH)
