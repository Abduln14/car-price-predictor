# Car Price Predictor: Unlocking Insights for Used Car Buyers and Sellers

Welcome to the Car Price Predictor ML Application! This end-to-end Machine Learning web application helps buyers make informed purchase decisions and sellers price their cars competitively.

## Features

1. **Price Prediction Engine**: Enter car details (Brand, Model, Year, Fuel Type, etc.) to get an accurate price estimate along with a confidence range.
2. **Market Insights**: View price trends over the years for your selected car and compare your prediction with actual market values (Average, Min, Max).
3. **Buyer vs. Seller Mode**: 
   - *Buyer Mode*: Evaluates if a seller's asking price is a good deal or overpriced.
   - *Seller Mode*: Provides negotiation tips and a suggested listing price.
4. **Similar Car Recommender**: Recommends 5 similar alternatives within the budget of the predicted price.
5. **Financial Calculators**: 
   - *Depreciation Calculator*: Visualizes how the car's value will depreciate over the next 1, 2, 3, and 5 years.
   - *EMI Calculator*: Computes the monthly EMI and total interest for a car loan based on the predicted value.
6. **Car Health Score**: Generates a health score (0-100) based on age, km driven, and ownership history.

## Tech Stack
- **Python**: Core programming language.
- **Machine Learning**: Scikit-Learn, XGBoost. Evaluates Linear Regression, Random Forest, XGBoost, and Gradient Boosting to pick the best pipeline.
- **Data Manipulation**: Pandas, Numpy.
- **Frontend**: Streamlit, leveraging modern user-friendly UI tabs.
- **Visualization**: Plotly, Seaborn, Matplotlib.

## Setup & Running Locally

1. **Install Requirements:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Generate/Download Data:**
   (If you don't already have `car_data.csv`)
   ```bash
   python fetch_data.py
   ```

3. **Train the ML Model:**
   This script evaluates multiple algorithms, handles missing values, encodes categorical features, and saves the best model as `best_model.pkl`.
   ```bash
   python train_model.py
   ```

4. **Run the Application:**
   The easiest way to run the app on Windows is to double-click the `launch.bat` file. Alternatively, use:
   ```bash
   python run_app.py
   ```

## Exploratory Data Analysis (EDA)
You can explore the generated dataset and its statistical properties using the Jupyter Notebook:
`eda_analysis.ipynb`

## Disclaimer
The dataset used in this application might be synthetically generated to mimic real-world used car distributions (such as CarDekho/Kaggle datasets) guaranteeing that the application is fully functional out of the box. You may swap `car_data.csv` with a real dataset containing the exact same columns and re-run `train_model.py` for personalized insights.
