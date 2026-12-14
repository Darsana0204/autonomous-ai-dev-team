
from pathlib import Path
import pandas as pd

# Locate the ML project directory automatically
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = PROJECT_DIR / "data" / "house_prices.csv"

# Load dataset
data = pd.read_csv(DATA_PATH)


print("\n===== DATASET PREVIEW =====")
print(data.head())

print("\n===== DATASET INFORMATION =====")
print(data.info())

print("\n===== STATISTICAL SUMMARY =====")
print(data.describe())

print("\n===== MISSING VALUES =====")
print(data.isnull().sum())

print("\n===== DATASET SHAPE =====")
print(data.shape)
