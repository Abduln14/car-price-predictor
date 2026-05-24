import pandas as pd
import numpy as np
import os

def create_synthetic_dataset(filepath='car_data.csv'):
    np.random.seed(42)
    n_samples = 10000
    
    brands_models = {
        'Maruti': ['Swift', 'Alto', 'Celerio', 'Ertiga', 'Baleno', 'Wagon R', 'Brezza', 'Dzire', 'Ignis', 'Grand Vitara', 'S-Presso', 'XL6'],
        'Hyundai': ['i20', 'i10', 'Creta', 'Verna', 'Venue', 'Tucson', 'Alcazar', 'Exter', 'Kona Electric', 'Ioniq 5'],
        'Honda': ['City', 'Amaze', 'Civic', 'Jazz', 'WR-V', 'CR-V', 'Elevate'],
        'Toyota': ['Innova', 'Fortuner', 'Corolla', 'Camry', 'Glanza', 'Urban Cruiser', 'Hylander', 'Vellfire', 'Hilux'],
        'Ford': ['EcoSport', 'Endeavour', 'Figo', 'Freestyle', 'Aspire', 'Mustang'],
        'Tata': ['Nexon', 'Harrier', 'Safari', 'Altroz', 'Tiago', 'Tigor', 'Punch', 'Curvv'],
        'Mahindra': ['Thar', 'XUV700', 'Scorpio', 'XUV300', 'Bolero', 'XUV500', 'XUV400', 'Marazzo'],
        'Kia': ['Seltos', 'Sonet', 'Carens', 'Carnival', 'EV6'],
        'MG': ['Hector', 'Astor', 'Gloster', 'ZS EV', 'Comet EV'],
        'Volkswagen': ['Polo', 'Vento', 'Taigun', 'Virtus', 'T-Roc', 'Tiguan'],
        'Skoda': ['Slavia', 'Kushaq', 'Octavia', 'Superb', 'Rapid', 'Kodiaq'],
        'Renault': ['Duster', 'Kwid', 'Kiger', 'Triber'],
        'Nissan': ['Magnite', 'Sunny', 'Terrano', 'Kicks', 'X-Trail'],
        'Jeep': ['Compass', 'Wrangler', 'Meridian', 'Grand Cherokee'],
        'BMW': ['3 Series', '5 Series', 'X1', 'X3', 'X5', '7 Series', 'X7', 'iX'],
        'Mercedes-Benz': ['C-Class', 'E-Class', 'GLC', 'GLE', 'S-Class', 'GLA', 'GLS', 'EQS'],
        'Audi': ['A4', 'A6', 'Q3', 'Q5', 'Q7', 'A8', 'e-tron'],
        'Volvo': ['XC40', 'XC60', 'XC90', 'S90', 'V90'],
        'Lexus': ['ES', 'NX', 'RX', 'LX', 'LS'],
        'Land Rover': ['Defender', 'Range Rover', 'Discovery', 'Evoque', 'Velar'],
        'Porsche': ['911', 'Cayenne', 'Panamera', 'Macan', 'Taycan'],
        'Ferrari': ['F8 Tributo', 'Roma', 'Portofino'],
        'Lamborghini': ['Urus', 'Huracan', 'Aventador'],
        'Rolls-Royce': ['Phantom', 'Ghost', 'Cullinan'],
        'Bentley': ['Continental GT', 'Flying Spur', 'Bentayga']
    }
    
    # 28 States and 8 UTs
    states = [
        'Maharashtra', 'Delhi', 'Karnataka', 'Tamil Nadu', 'Gujarat', 
        'Telangana', 'Rajasthan', 'Uttar Pradesh', 'Kerala', 'West Bengal',
        'Andhra Pradesh', 'Arunachal Pradesh', 'Assam', 'Bihar', 'Chhattisgarh', 
        'Goa', 'Haryana', 'Himachal Pradesh', 'Jharkhand', 'Madhya Pradesh', 
        'Manipur', 'Meghalaya', 'Mizoram', 'Nagaland', 'Odisha', 
        'Punjab', 'Sikkim', 'Tripura', 'Uttarakhand', 
        'Andaman and Nicobar Islands', 'Chandigarh', 
        'Dadra and Nagar Haveli and Daman and Diu', 'Jammu and Kashmir', 
        'Ladakh', 'Lakshadweep', 'Puducherry'
    ]
    
    # Sampling Weights (MH, DL, KA, TN: 8% each; GJ, TG, RJ, UP, KL, WB: 7% each; remaining 26: 1% each)
    weights = [
        0.08, 0.08, 0.08, 0.08, # Metro states
        0.07, 0.07, 0.07, 0.07, 0.07, 0.07, # Tier-2 priority states
        0.01, 0.01, 0.01, 0.01, 0.01, 0.01, 0.01, 0.01, 0.01, 0.01, # Other states / UTs
        0.01, 0.01, 0.01, 0.01, 0.01, 0.01, 0.01, 0.01, 0.01, 0.01,
        0.01, 0.01, 0.01, 0.01, 0.01, 0.01
    ]
    
    # Ensure they sum perfectly to 1.0
    weights = np.array(weights)
    weights = weights / weights.sum()
    
    # RTO Tax Rates
    rto_rates = {
        'Kerala': 20.0,
        'Karnataka': 18.0,
        'Maharashtra': 11.0,
        'Delhi': 12.5,
        'Tamil Nadu': 12.0,
        'Uttar Pradesh': 10.0,
        'Andhra Pradesh': 13.0,
        'Arunachal Pradesh': 8.5,
        'Assam': 9.0,
        'Bihar': 11.5,
        'Chhattisgarh': 10.0,
        'Goa': 9.0,
        'Gujarat': 8.0,
        'Haryana': 12.0,
        'Himachal Pradesh': 8.0,
        'Jharkhand': 9.0,
        'Madhya Pradesh': 12.0,
        'Manipur': 8.0,
        'Meghalaya': 8.0,
        'Mizoram': 8.0,
        'Nagaland': 8.0,
        'Odisha': 10.0,
        'Punjab': 11.0,
        'Rajasthan': 10.5,
        'Sikkim': 8.0,
        'Telangana': 14.0,
        'Tripura': 8.0,
        'Uttarakhand': 10.0,
        'West Bengal': 10.0,
        'Andaman and Nicobar Islands': 8.0,
        'Chandigarh': 8.0,
        'Dadra and Nagar Haveli and Daman and Diu': 8.0,
        'Jammu and Kashmir': 9.0,
        'Ladakh': 8.0,
        'Lakshadweep': 8.0,
        'Puducherry': 8.0
    }
    
    data = []
    for _ in range(n_samples):
        brand = np.random.choice(list(brands_models.keys()))
        model = np.random.choice(brands_models[brand])
        year = np.random.randint(2010, 2024)
        age = 2024 - year
        
        # State Selection
        state = np.random.choice(states, p=weights)
        
        # State-wise fuel preference bias
        if state == 'Delhi':
            fuel_type = np.random.choice(['Petrol', 'Diesel', 'CNG'], p=[0.45, 0.25, 0.30])
        elif state == 'Kerala':
            fuel_type = np.random.choice(['Petrol', 'Diesel', 'CNG'], p=[0.45, 0.50, 0.05])
        elif state == 'Maharashtra':
            fuel_type = np.random.choice(['Petrol', 'Diesel', 'CNG'], p=[0.55, 0.35, 0.10])
        else:
            fuel_type = np.random.choice(['Petrol', 'Diesel', 'CNG'], p=[0.60, 0.35, 0.05])
            
        transmission = np.random.choice(['Manual', 'Automatic'], p=[0.7, 0.3])
        owner = np.random.choice([1, 2, 3], p=[0.6, 0.3, 0.1])
        
        # Base engine cc and mileage
        if brand in ['Maruti', 'Hyundai', 'Honda', 'Tata', 'Renault', 'Nissan', 'Volkswagen', 'Skoda']:
            engine_cc = np.random.choice([1000, 1197, 1498])
            mileage = np.random.uniform(15, 24)
        elif brand in ['BMW', 'Mercedes-Benz', 'Audi', 'Jeep', 'MG', 'Porsche', 'Ferrari', 'Lamborghini', 'Rolls-Royce', 'Bentley']:
            engine_cc = np.random.choice([1998, 2998, 3998, 4998, 5998])
            mileage = np.random.uniform(4, 14)
        else:
            engine_cc = np.random.choice([1498, 1998, 2184, 2494, 2755])
            mileage = np.random.uniform(10, 18)
            
        seven_seater_models = ['Innova', 'Fortuner', 'Ertiga', 'Safari', 'XUV700', 'Scorpio', 'Carens', 'Carnival', 'Hector Plus', 'Gloster', 'Triber', 'Meridian', 'GLS', 'Q7', 'Alcazar', 'Bolero', 'XUV500', 'Endeavour']
        seats = 7 if model in seven_seater_models else 5
        
        # Km driven correlates with age
        km_driven = int(np.random.uniform(5000, 15000) * age) + np.random.randint(1000, 10000)
        
        # Base Price Logic
        base_price = engine_cc * 500  # arbitrary scale
        if brand in ['Rolls-Royce', 'Ferrari', 'Lamborghini', 'Bentley']: base_price *= 10.0
        elif brand in ['Porsche']: base_price *= 6.0
        elif brand in ['BMW', 'Mercedes-Benz', 'Audi']: base_price *= 3.5
        elif brand in ['Jeep', 'MG']: base_price *= 1.8
        elif brand in ['Toyota', 'Skoda', 'Volkswagen']: base_price *= 1.5
        elif brand in ['Honda', 'Kia']: base_price *= 1.3
        elif brand in ['Mahindra', 'Tata', 'Ford']: base_price *= 1.15
        
        # State-wise price multiplier (applied to base price)
        if state in ['Maharashtra', 'Delhi', 'Karnataka', 'Tamil Nadu']:
            state_multiplier = np.random.uniform(1.10, 1.18)
        elif state in ['Gujarat', 'Rajasthan', 'Uttar Pradesh', 'West Bengal', 'Kerala']:
            state_multiplier = np.random.uniform(0.95, 1.05)
        elif state in ['Himachal Pradesh', 'Jammu and Kashmir', 'Arunachal Pradesh', 'Assam', 'Manipur', 'Meghalaya', 'Mizoram', 'Nagaland', 'Sikkim', 'Tripura']:
            state_multiplier = np.random.uniform(0.85, 0.92)
        else:
            state_multiplier = np.random.uniform(0.93, 1.03)
            
        base_price *= state_multiplier
        
        if fuel_type == 'Diesel': base_price *= 1.2
        if transmission == 'Automatic': base_price *= 1.2
        
        # Depreciation
        depreciation = (0.9 ** age)
        
        # Random variance
        variance = np.random.uniform(0.9, 1.1)
        
        selling_price = base_price * depreciation * variance - (km_driven * 0.5) - (owner * 50000)
        selling_price = max(100000, selling_price) # min price 1 Lakh
        
        # Add RTO Tax Rate and Registration Year
        rto_tax_rate = rto_rates[state]
        reg_delay = np.random.choice([0, 1, 2], p=[0.7, 0.2, 0.1])
        registration_year = min(year + reg_delay, 2024)
        
        data.append([brand, model, year, state, fuel_type, transmission, km_driven, engine_cc, mileage, seats, owner, rto_tax_rate, registration_year, selling_price])
        
    df = pd.DataFrame(data, columns=['Brand', 'Model', 'Year', 'State', 'Fuel_Type', 'Transmission', 'Kilometers_Driven', 'Engine_CC', 'Mileage', 'Seats', 'Owner', 'RTO_Tax_Rate', 'Registration_Year', 'Price'])
    
    # Introduce some realistic nan values for EDA
    null_idx = np.random.choice(df.index, size=int(n_samples*0.05), replace=False)
    df.loc[null_idx, 'Mileage'] = np.nan
    df.loc[np.random.choice(df.index, size=int(n_samples*0.02), replace=False), 'Engine_CC'] = np.nan
    
    # Introduce outliers
    df.loc[0, 'Price'] = 50000000 # 5 Cr
    df.loc[1, 'Kilometers_Driven'] = 999999
    
    df.to_csv(filepath, index=False)
    print(f"Generated synthetic dataset with {n_samples} samples at {filepath}")

if __name__ == "__main__":
    create_synthetic_dataset()
