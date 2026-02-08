#!/usr/bin/env python3
"""
Improved Walmart Sales Forecasting Model
This script creates a high-accuracy model with better hyperparameters and feature engineering
"""

import pandas as pd
import numpy as np
import datetime as dt
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.model_selection import train_test_split, GridSearchCV, cross_val_score
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.preprocessing import StandardScaler
import joblib
import warnings
warnings.filterwarnings('ignore')

def load_and_prepare_data():
    """Load and prepare the data with improved feature engineering"""
    print("Loading data...")
    
    # Load datasets
    train = pd.read_csv('data/train.csv', parse_dates=['Date'])
    features = pd.read_csv('data/features.csv', parse_dates=['Date'])
    stores = pd.read_csv('data/stores.csv')
    
    # Merge datasets
    df1 = pd.merge(features, stores, on=['Store'])
    df1.drop(['MarkDown1','MarkDown2','MarkDown3','MarkDown4','MarkDown5'], axis=1, inplace=True)
    
    # Merge with training data
    data = pd.merge(train, df1, on=['Date','Store','IsHoliday'])
    
    # Extract date features
    data['Year'] = data['Date'].dt.year
    data['Month'] = data['Date'].dt.month
    data['Day'] = data['Date'].dt.day
    data['WeekOfYear'] = data['Date'].dt.isocalendar().week
    data['DayOfWeek'] = data['Date'].dt.dayofweek
    data['IsWeekend'] = (data['DayOfWeek'] >= 5).astype(int)
    
    # Create additional features
    data['Store_Dept'] = data['Store'].astype(str) + '_' + data['Dept'].astype(str)
    data['Size_per_Dept'] = data['Size'] / data['Dept']
    
    # Handle missing values
    numeric_cols = data.select_dtypes(include=[np.number]).columns
    data[numeric_cols] = data[numeric_cols].fillna(data[numeric_cols].median())
    
    # Handle outliers using IQR method
    for col in ['Weekly_Sales', 'Temperature', 'Fuel_Price', 'CPI', 'Unemployment']:
        Q1 = data[col].quantile(0.25)
        Q3 = data[col].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        data[col] = data[col].clip(lower=lower_bound, upper=upper_bound)
    
    # Create dummy variables
    data = pd.get_dummies(data, columns=['Type'], drop_first=True)
    data['IsHoliday'] = data['IsHoliday'].astype(int)
    
    # Drop unnecessary columns
    data.drop(['Date'], axis=1, inplace=True)
    
    print(f"Data shape: {data.shape}")
    return data

def train_improved_model(data):
    """Train an improved Random Forest model with better hyperparameters"""
    print("Training improved model...")
    
    # Prepare features and target
    X = data.drop(['Weekly_Sales'], axis=1)
    y = data['Weekly_Sales']
    
    # Split the data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    print(f"Training set size: {X_train.shape[0]}")
    print(f"Test set size: {X_test.shape[0]}")
    
    # Define improved hyperparameters
    param_grid = {
        'n_estimators': [100, 200, 300],
        'max_depth': [15, 20, 25],
        'min_samples_split': [2, 5, 10],
        'min_samples_leaf': [1, 2, 4],
        'max_features': ['sqrt', 'log2', 0.8],
        'bootstrap': [True, False]
    }
    
    # Use RandomizedSearchCV for faster search
    from sklearn.model_selection import RandomizedSearchCV
    
    rf = RandomForestRegressor(random_state=42, n_jobs=-1)
    
    # Perform randomized search
    random_search = RandomizedSearchCV(
        estimator=rf,
        param_distributions=param_grid,
        n_iter=20,  # Number of parameter settings sampled
        cv=3,       # 3-fold cross validation
        scoring='neg_mean_squared_error',
        random_state=42,
        n_jobs=-1,
        verbose=1
    )
    
    print("Performing hyperparameter optimization...")
    random_search.fit(X_train, y_train)
    
    # Get best parameters
    best_params = random_search.best_params_
    print(f"Best parameters: {best_params}")
    
    # Train final model with best parameters
    best_rf = RandomForestRegressor(**best_params, random_state=42, n_jobs=-1)
    best_rf.fit(X_train, y_train)
    
    # Make predictions
    y_train_pred = best_rf.predict(X_train)
    y_test_pred = best_rf.predict(X_test)
    
    # Calculate metrics
    train_mae = mean_absolute_error(y_train, y_train_pred)
    test_mae = mean_absolute_error(y_test, y_test_pred)
    train_rmse = np.sqrt(mean_squared_error(y_train, y_train_pred))
    test_rmse = np.sqrt(mean_squared_error(y_test, y_test_pred))
    train_r2 = r2_score(y_train, y_train_pred)
    test_r2 = r2_score(y_test, y_test_pred)
    
    print("\n=== Model Performance ===")
    print(f"Train MAE: ${train_mae:.2f}")
    print(f"Test MAE: ${test_mae:.2f}")
    print(f"Train RMSE: ${train_rmse:.2f}")
    print(f"Test RMSE: ${test_rmse:.2f}")
    print(f"Train R²: {train_r2:.4f}")
    print(f"Test R²: {test_r2:.4f}")
    
    # Calculate accuracy percentage
    train_accuracy = (1 - train_mae / y_train.mean()) * 100
    test_accuracy = (1 - test_mae / y_test.mean()) * 100
    
    print(f"Train Accuracy: {train_accuracy:.2f}%")
    print(f"Test Accuracy: {test_accuracy:.2f}%")
    
    # Feature importance
    feature_importance = pd.DataFrame({
        'feature': X.columns,
        'importance': best_rf.feature_importances_
    }).sort_values('importance', ascending=False)
    
    print("\n=== Top 10 Most Important Features ===")
    print(feature_importance.head(10))
    
    return best_rf, X.columns, feature_importance

def test_specific_prediction(model, feature_columns):
    """Test the model with a specific example"""
    print("\n=== Testing Specific Prediction ===")
    
    # Load features data for testing
    fet = pd.read_csv('all_features.csv')
    
    # Test with the same example as before
    test_store = 1
    test_dept = 1
    test_date = "2010-02-05"
    test_holiday = False
    
    print(f"Testing with Store: {test_store}, Dept: {test_dept}, Date: {test_date}, Holiday: {test_holiday}")
    
    # Find matching data
    df = fet[(fet['Store']==test_store) & (fet['IsHoliday']==test_holiday) & (fet['Date']==test_date)]
    
    if df.shape[0] == 0:
        print("No matching data found!")
        return
    
    # Build feature array (same as in Flask app)
    f_features = []
    d = dt.datetime.strptime(test_date, '%Y-%m-%d')
    
    # Determine store type
    c = 1 if df['Type'].iloc[0] == 'C' else 0
    
    # Build feature array
    f_features.append(df['CPI'].iloc[0])
    f_features.append(d.date().day)
    f_features.append(test_dept)
    f_features.append(df['Fuel_Price'].iloc[0])
    f_features.append(1 if test_holiday else 0)
    f_features.append(d.date().month)
    f_features.append(df['Size'].iloc[0])
    f_features.append(test_store)
    f_features.append(df['Temperature'].iloc[0])
    f_features.append(c)
    f_features.append(df['Unemployment'].iloc[0])
    f_features.append(d.date().year)
    
    # Create a DataFrame with the same columns as training data
    test_data = pd.DataFrame([f_features], columns=feature_columns)
    
    # Make prediction
    prediction = model.predict(test_data)[0]
    
    # Check actual sales
    train_data = pd.read_csv('data/train.csv')
    actual = train_data[(train_data['Store']==test_store) & 
                       (train_data['Dept']==test_dept) & 
                       (train_data['Date']==test_date)]
    
    if actual.shape[0] > 0:
        actual_sales = actual['Weekly_Sales'].iloc[0]
        error_percent = ((prediction - actual_sales) / actual_sales) * 100
        
        print(f"Predicted sales: ${prediction:.2f}")
        print(f"Actual sales: ${actual_sales:.2f}")
        print(f"Error: {error_percent:.2f}%")
        
        # Calculate accuracy
        accuracy = 100 - abs(error_percent)
        print(f"Accuracy: {accuracy:.2f}%")
        
        return accuracy > 80
    else:
        print("No actual sales data found for comparison")
        return False

def main():
    """Main function to train and save the improved model"""
    print("=== Walmart Sales Forecasting - Improved Model ===")
    
    # Load and prepare data
    data = load_and_prepare_data()
    
    # Train improved model
    model, feature_columns, feature_importance = train_improved_model(data)
    
    # Test specific prediction
    is_accurate = test_specific_prediction(model, feature_columns)
    
    if is_accurate:
        print("\n✅ Model meets accuracy requirements!")
        
        # Save the improved model
        joblib.dump(model, 'best_model.pkl')
        print("Improved model saved as 'best_model.pkl'")
        
        # Save feature columns for Flask app
        pd.Series(feature_columns).to_csv('feature_columns.csv', index=False)
        print("Feature columns saved as 'feature_columns.csv'")
        
        # Save feature importance
        feature_importance.to_csv('feature_importance.csv', index=False)
        print("Feature importance saved as 'feature_importance.csv'")
        
    else:
        print("\n❌ Model accuracy needs improvement. Consider:")
        print("1. More feature engineering")
        print("2. Different algorithms (XGBoost, LightGBM)")
        print("3. Ensemble methods")
        print("4. More data preprocessing")

if __name__ == "__main__":
    main()

