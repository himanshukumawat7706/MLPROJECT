#!/usr/bin/env python3
"""
Test script to verify the prediction functionality
"""

import pandas as pd
import numpy as np
import datetime as dt
import joblib

def test_prediction():
    try:
        # Load model and data
        print("Loading model...")
        model = joblib.load('model.pkl')
        print("Model loaded successfully!")
        
        print("Loading features data...")
        fet = pd.read_csv('all_features.csv')
        print("Features data loaded successfully!")
        
        # Test with valid data from the dataset
        test_store = 1
        test_dept = 1
        test_date = "2010-02-05"
        test_holiday = False
        
        print(f"\nTesting with:")
        print(f"Store: {test_store}")
        print(f"Department: {test_dept}")
        print(f"Date: {test_date}")
        print(f"IsHoliday: {test_holiday}")
        
        # Find matching data
        df = fet[(fet['Store']==test_store) & (fet['IsHoliday']==test_holiday) & (fet['Date']==test_date)]
        
        if df.shape[0] == 0:
            print("ERROR: No matching data found!")
            return False
            
        print(f"Found {df.shape[0]} matching records")
        
        # Build feature array
        f_features = []
        d = dt.datetime.strptime(test_date, '%Y-%m-%d')
        
        # Determine store type
        c = 1 if df['Type'].iloc[0] == 'C' else 0
        
        # Build feature array (same as in app.py)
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
        
        print(f"Features: {f_features}")
        
        # Make prediction
        final_features = [np.array(f_features)]
        output = model.predict(final_features)[0]
        
        print(f"\nPrediction successful!")
        print(f"Predicted sales: ${output:.2f}")
        
        # Check actual sales from training data
        train_data = pd.read_csv('data/train.csv')
        actual = train_data[(train_data['Store']==test_store) & 
                          (train_data['Dept']==test_dept) & 
                          (train_data['Date']==test_date)]
        
        if actual.shape[0] > 0:
            actual_sales = actual['Weekly_Sales'].iloc[0]
            print(f"Actual sales: ${actual_sales:.2f}")
            print(f"Prediction accuracy: {((output - actual_sales) / actual_sales * 100):.1f}% error")
        
        return True
        
    except Exception as e:
        print(f"ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_prediction()
