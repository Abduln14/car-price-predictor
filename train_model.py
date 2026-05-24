import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor, HistGradientBoostingRegressor
from xgboost import XGBRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import joblib
import warnings
warnings.filterwarnings('ignore')

def main():
    print("Loading data...")
    try:
        df = pd.read_csv('car_data.csv')
    except Exception as e:
        print("Data not found. Run fetch_data.py first.")
        return

    print("Data Shape:", df.shape)
    
    # Feature Engineering / Preprocessing inside pandas before pipeline if necessary
    # Remove outliers (extreme price)
    df = df[df['Price'] < 10000000]
    
    X = df.drop('Price', axis=1)
    y = df['Price']

    # Define features - Including State, RTO_Tax_Rate, and Registration_Year
    categorical_features = ['Brand', 'Model', 'State', 'Fuel_Type', 'Transmission']
    numeric_features = ['Year', 'Kilometers_Driven', 'Engine_CC', 'Mileage', 'Seats', 'Owner', 'RTO_Tax_Rate', 'Registration_Year']

    # Preprocessing for numerical data: impute missing with median, then scale
    numeric_transformer = Pipeline(steps=[
        ('imputer', SimpleImputer(strategy='median')),
        ('scaler', StandardScaler())
    ])

    # Preprocessing for categorical data: impute missing with most frequent, then one-hot encode
    categorical_transformer = Pipeline(steps=[
        ('imputer', SimpleImputer(strategy='most_frequent')),
        ('onehot', OneHotEncoder(handle_unknown='ignore', sparse_output=False))
    ])

    # Bundle preprocessing
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', numeric_transformer, numeric_features),
            ('cat', categorical_transformer, categorical_features)
        ])

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Models to test - Optimized for speed
    models = {
        "Linear Regression": LinearRegression(),
        "Fast Forest": RandomForestRegressor(n_estimators=50, n_jobs=-1, random_state=42),
        "XGBoost": XGBRegressor(n_estimators=50, n_jobs=-1, random_state=42),
        "Gradient Boosting": HistGradientBoostingRegressor(random_state=42)
    }

    best_model = None
    best_r2 = -np.inf
    best_name = ""
    fitted_pipelines = {}

    print("\nTraining and evaluating models...")
    for name, model in models.items():
        # Append model to preprocessing pipeline
        clf = Pipeline(steps=[('preprocessor', preprocessor),
                              ('model', model)])
        
        # Train model
        clf.fit(X_train, y_train)
        
        # Predict
        y_pred = clf.predict(X_test)
        
        # Evaluate
        mae = mean_absolute_error(y_test, y_pred)
        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        r2 = r2_score(y_test, y_pred)
        
        print(f"--- {name} ---")
        print(f"MAE:  {mae:,.2f}")
        print(f"RMSE: {rmse:,.2f}")
        print(f"R²:   {r2:.4f}\n")
        
        fitted_pipelines[name] = clf
        
        if r2 > best_r2:
            best_r2 = r2
            best_model = clf
            best_name = name

    print(f"Best Model: {best_name} (R²: {best_r2:.4f})")
    
    # Save the best model
    joblib.dump(best_model, 'best_model.pkl')
    print("Saved best model to 'best_model.pkl'")

    # --- Feature Importance Analysis ---
    try:
        print("\nAnalyzing Feature Importances from best tree-based model (XGBoost)...")
        # Use XGBoost pipeline for feature importance since it is tree-based and has high performance
        tree_pipeline = fitted_pipelines.get("XGBoost") or fitted_pipelines.get("Fast Forest")
        
        preprocessor_fitted = tree_pipeline.named_steps['preprocessor']
        model_fitted = tree_pipeline.named_steps['model']
        
        # Get feature names after onehot encoder
        cat_encoder = preprocessor_fitted.named_transformers_['cat'].named_steps['onehot']
        cat_cols = list(cat_encoder.get_feature_names_out(categorical_features))
        all_feature_names = numeric_features + cat_cols
        
        if hasattr(model_fitted, 'feature_importances_'):
            importances = model_fitted.feature_importances_
            
            # Aggregate back to high-level features
            high_level_importances = {}
            for col in numeric_features:
                if col in all_feature_names:
                    idx = all_feature_names.index(col)
                    high_level_importances[col] = importances[idx]
            
            for col in categorical_features:
                high_level_importances[col] = 0.0
                for i, f_name in enumerate(all_feature_names):
                    if f_name.startswith(col + "_"):
                        high_level_importances[col] += importances[i]
            
            # Normalize to sum to 1
            total_imp = sum(high_level_importances.values())
            if total_imp > 0:
                high_level_importances = {k: v / total_imp for k, v in high_level_importances.items()}
                
            sorted_importances = sorted(high_level_importances.items(), key=lambda x: x[1], reverse=True)
            print("High-Level Feature Importances:")
            for rank, (feat, imp) in enumerate(sorted_importances, 1):
                print(f"  {rank}. {feat}: {imp*100:.2f}%")
                
            # Check if State is in Top 5
            top_5 = [f for f, _ in sorted_importances[:5]]
            if 'State' in top_5:
                print(f"\n[SUCCESS] 'State' is a major predictor, ranking at position {top_5.index('State') + 1}!")
            else:
                state_rank = [f for f, _ in sorted_importances].index('State') + 1
                print(f"\n[INFO] 'State' ranks at position {state_rank} in the high-level features.")
        else:
            print("Feature importances not directly available.")
    except Exception as e:
        print(f"Could not perform feature importance analysis: {e}")

if __name__ == "__main__":
    main()
