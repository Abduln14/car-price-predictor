from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import pandas as pd
import joblib
import numpy as np
from fastapi.middleware.cors import CORSMiddleware
import os

app = FastAPI(title="CarValue Pro API")

# Enable CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load resources
MODEL_PATH = 'best_model.pkl'
DATA_PATH = 'car_data.csv'

model = None
df = None

def load_resources():
    global model, df
    if os.path.exists(MODEL_PATH):
        model = joblib.load(MODEL_PATH)
    if os.path.exists(DATA_PATH):
        df = pd.read_csv(DATA_PATH)

load_resources()

class CarRequest(BaseModel):
    Brand: str
    Model: str
    Year: int
    Fuel_Type: str
    Transmission: str
    Kilometers_Driven: float
    Engine_CC: float
    Mileage: float
    Seats: int
    Owner: int
    State: str = "Maharashtra"
    Registration_Year: int = None
    RTO_Tax_Rate: float = None

@app.get("/health")
def health_check():
    return {"status": "healthy", "model_loaded": model is not None, "data_loaded": df is not None}

@app.post("/predict")
def predict_price(car: CarRequest):
    if model is None:
        raise HTTPException(status_code=500, detail="Model not loaded")
    
    car_dict = car.dict()
    # Handle optional and default parameters
    if car_dict['Registration_Year'] is None:
        car_dict['Registration_Year'] = car_dict['Year']
        
    if car_dict['RTO_Tax_Rate'] is None:
        state = car_dict['State']
        if df is not None and state in df['State'].unique():
            car_dict['RTO_Tax_Rate'] = float(df[df['State'] == state]['RTO_Tax_Rate'].iloc[0])
        else:
            car_dict['RTO_Tax_Rate'] = 11.0 # Default RTO rate
            
    input_data = pd.DataFrame([car_dict])
    prediction = model.predict(input_data)[0]
    
    # Calculate intervals
    low = float(prediction * 0.94)
    high = float(prediction * 1.06)
    
    return {
        "predicted_price": float(prediction),
        "range": {"low": low, "high": high},
        "currency": "INR",
        "accuracy_score": 0.9524
    }

@app.get("/stats")
def get_stats():
    if df is None:
        raise HTTPException(status_code=500, detail="Data not loaded")
    
    brands = df['Brand'].unique().tolist()
    avg_price_by_year = df.groupby('Year')['Price'].mean().to_dict()
    brand_counts = df['Brand'].value_counts().head(10).to_dict()
    
    return {
        "brands": brands,
        "avg_price_by_year": avg_price_by_year,
        "top_brands": brand_counts,
        "total_samples": len(df)
    }

@app.get("/state-stats")
def get_state_stats():
    if df is None:
        raise HTTPException(status_code=500, detail="Data not loaded")
    
    # Average resale price per state
    state_avg = df.groupby('State')['Price'].mean().to_dict()
    
    # Top brand per state
    brand_counts = df.groupby(['State', 'Brand']).size().reset_index(name='Listings')
    idx = brand_counts.groupby('State')['Listings'].transform(max) == brand_counts['Listings']
    top_brands = brand_counts[idx].drop_duplicates(subset=['State'])
    top_brand_per_state = dict(zip(top_brands['State'], top_brands['Brand']))
    
    # RTO Tax rates
    rto_rates = df.groupby('State')['RTO_Tax_Rate'].first().to_dict()
    
    # Top 3 states for best resale prices
    best_resale_states = df.groupby('State')['Price'].mean().nlargest(3).index.tolist()
    
    return {
        "state_avg_prices": state_avg,
        "top_brand_per_state": top_brand_per_state,
        "rto_rates": rto_rates,
        "best_resale_states": best_resale_states
    }

@app.get("/cars/{brand}")
def get_models(brand: str):
    if df is None:
        raise HTTPException(status_code=500, detail="Data not loaded")
    
    models = sorted(df[df['Brand'] == brand]['Model'].unique().tolist())
    return {"models": models}

@app.get("/recommendations")
def get_recommendations(price: float, brand: str = None, state: str = None):
    if df is None:
        raise HTTPException(status_code=500, detail="Data not loaded")
    
    mask = (df['Price'] >= price * 0.85) & (df['Price'] <= price * 1.15)
    if brand:
        mask &= (df['Brand'] == brand)
    if state:
        mask &= (df['State'] == state)
        
    matching_df = df[mask]
    if len(matching_df) == 0:
        # Fallback to general price-based recommendations
        mask = (df['Price'] >= price * 0.80) & (df['Price'] <= price * 1.20)
        matching_df = df[mask]
        
    recs = matching_df.sample(min(5, len(matching_df))).to_dict('records')
    return {"recommendations": recs}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
