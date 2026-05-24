import joblib
import os
import pandas as pd

try:
    print("Checking model...")
    model = joblib.load('best_model.pkl')
    print("Model loaded successfully.")
    print("Model type:", type(model))
    
    print("Checking data...")
    df = pd.read_csv('car_data.csv')
    print("Data loaded successfully.")
    print("Data shape:", df.shape)
    
    # Try a dummy prediction
    sample = df.head(1).drop('Price', axis=1, errors='ignore')
    # Match the columns expected by app.py
    cols = ['Brand', 'Model', 'Year', 'Fuel_Type', 'Transmission', 'Kilometers_Driven', 'Engine_CC', 'Mileage', 'Seats', 'Owner']
    sample = df[cols].head(1)
    
    pred = model.predict(sample)
    print("Sample prediction:", pred)
    print("ALL OK")
except Exception as e:
    print("ERROR:", e)
