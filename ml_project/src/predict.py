
from pathlib import Path
import pandas as pd
import joblib

# Locate saved model
PROJECT_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = PROJECT_DIR / "models" / "house_price_model.pkl"

# Load trained model
model = joblib.load(MODEL_PATH)

print("\n===== HOUSE PRICE PREDICTION SYSTEM =====")

# Get house details
area = float(input("Enter house area (sq ft): "))
bedrooms = int(input("Enter number of bedrooms: "))
bathrooms = int(input("Enter number of bathrooms: "))
age = int(input("Enter house age (years): "))
location_score = float(input("Enter location score (1-10): "))

# Prepare input data
new_house = pd.DataFrame([{
    "area": area,
    "bedrooms": bedrooms,
    "bathrooms": bathrooms,
    "age": age,
    "location_score": location_score
}])

# Predict price
predicted_price = model.predict(new_house)[0]

print("\n===== PREDICTION RESULT =====")
print(f"Estimated House Price: Rs. {predicted_price:,.2f}")
