#!/usr/bin/env python3
"""
Comprehensive Model Evaluation and Training Script for Walmart Store Sales Forecasting
This script provides:
1. Model accuracy evaluation
2. Cross-validation
3. Feature importance analysis
4. Model retraining with different algorithms
5. Performance comparison
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import joblib
import warnings
from datetime import datetime

warnings.filterwarnings('ignore')

class ModelEvaluator:
    def __init__(self):
        self.models = {}
        self.results = {}
        
    def load_data(self):
        """Load and preprocess the data"""
        print("Loading data...")
        
        # Load the data
        self.train = pd.read_csv('data/train.csv', parse_dates=['Date'])
        self.features = pd.read_csv('data/features.csv', parse_dates=['Date'])
        self.stores = pd.read_csv('data/stores.csv')
        
        print("Preprocessing data...")
        
        # Merge features and stores data
        df1 = pd.merge(self.features, self.stores, on=['Store'])
        
        # Drop markdown columns (as done in original notebook)
        df1.drop(['MarkDown1','MarkDown2','MarkDown3','MarkDown4','MarkDown5'], axis=1, inplace=True)
        
        # Merge with training data
        self.data = pd.merge(self.train, df1, on=['Date','Store','IsHoliday'])
        
        # Extract date features
        self.data['Year'] = self.data['Date'].dt.year
        self.data['Month'] = self.data['Date'].dt.month
        self.data['Day'] = self.data['Date'].dt.day
        
        # Create Type encoding (C=1, others=0)
        self.data['Type_encoded'] = (self.data['Type'] == 'C').astype(int)
        
        # Prepare features (same as in original notebook)
        self.feature_columns = ['CPI', 'Day', 'Dept', 'Fuel_Price', 'IsHoliday', 'Month', 'Size', 'Store', 'Temperature', 'Type_encoded', 'Unemployment', 'Year']
        
        # Convert IsHoliday to int
        self.data['IsHoliday'] = self.data['IsHoliday'].astype(int)
        
        # Prepare X and y
        self.X = self.data[self.feature_columns].values
        self.y = self.data['Weekly_Sales'].values
        
        print(f"Data shape: {self.X.shape}")
        print(f"Target shape: {self.y.shape}")
        
        # Split the data
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            self.X, self.y, test_size=0.2, random_state=42
        )
        
        print(f"Training set: {self.X_train.shape}")
        print(f"Test set: {self.X_test.shape}")
        
    def evaluate_current_model(self):
        """Evaluate the current model.pkl"""
        print("\n" + "="*50)
        print("EVALUATING CURRENT MODEL")
        print("="*50)
        
        try:
            model = joblib.load('model.pkl')
            print(f"Model type: {type(model)}")
            
            # Make predictions
            y_pred = model.predict(self.X_test)
            
            # Calculate metrics
            mse = mean_squared_error(self.y_test, y_pred)
            rmse = np.sqrt(mse)
            mae = mean_absolute_error(self.y_test, y_pred)
            r2 = r2_score(self.y_test, y_pred)
            
            print(f"\nModel Performance:")
            print(f"RMSE: {rmse:.2f}")
            print(f"MAE: {mae:.2f}")
            print(f"R² Score: {r2:.4f}")
            
            # Calculate MAPE (Mean Absolute Percentage Error)
            mape = np.mean(np.abs((self.y_test - y_pred) / self.y_test)) * 100
            print(f"MAPE: {mape:.2f}%")
            
            return {
                'RMSE': rmse,
                'MAE': mae,
                'R2': r2,
                'MAPE': mape,
                'model': model
            }
            
        except Exception as e:
            print(f"Error loading current model: {e}")
            return None
    
    def train_multiple_models(self):
        """Train and compare multiple models"""
        print("\n" + "="*50)
        print("TRAINING MULTIPLE MODELS")
        print("="*50)
        
        models = {
            'Random Forest': RandomForestRegressor(n_estimators=100, max_depth=14, random_state=42),
            'Gradient Boosting': GradientBoostingRegressor(n_estimators=100, max_depth=6, learning_rate=0.1, random_state=42),
            'Linear Regression': LinearRegression(),
            'Decision Tree': DecisionTreeRegressor(max_depth=14, random_state=42)
        }
        
        results = {}
        
        for name, model in models.items():
            print(f"\nTraining {name}...")
            
            # Train the model
            model.fit(self.X_train, self.y_train)
            
            # Make predictions
            y_pred = model.predict(self.X_test)
            
            # Calculate metrics
            mse = mean_squared_error(self.y_test, y_pred)
            rmse = np.sqrt(mse)
            mae = mean_absolute_error(self.y_test, y_pred)
            r2 = r2_score(self.y_test, y_pred)
            mape = np.mean(np.abs((self.y_test - y_pred) / self.y_test)) * 100
            
            results[name] = {
                'RMSE': rmse,
                'MAE': mae,
                'R2': r2,
                'MAPE': mape,
                'model': model
            }
            
            print(f"RMSE: {rmse:.2f}, MAE: {mae:.2f}, R²: {r2:.4f}, MAPE: {mape:.2f}%")
        
        return results
    
    def cross_validation_analysis(self, model, cv=5):
        """Perform cross-validation analysis"""
        print(f"\nCross-validation analysis (CV={cv})...")
        
        # Perform cross-validation
        cv_scores = cross_val_score(model, self.X_train, self.y_train, cv=cv, scoring='neg_mean_squared_error')
        cv_rmse = np.sqrt(-cv_scores)
        
        print(f"CV RMSE: {cv_rmse.mean():.2f} (+/- {cv_rmse.std() * 2:.2f})")
        print(f"CV Scores: {cv_rmse}")
        
        return cv_rmse
    
    def feature_importance_analysis(self, model):
        """Analyze feature importance"""
        print("\nFeature Importance Analysis:")
        
        if hasattr(model, 'feature_importances_'):
            importance = model.feature_importances_
            feature_importance = pd.DataFrame({
                'feature': self.feature_columns,
                'importance': importance
            }).sort_values('importance', ascending=False)
            
            print(feature_importance)
            
            # Plot feature importance
            plt.figure(figsize=(10, 6))
            sns.barplot(data=feature_importance, x='importance', y='feature')
            plt.title('Feature Importance')
            plt.tight_layout()
            plt.savefig('feature_importance.png', dpi=300, bbox_inches='tight')
            plt.show()
            
            return feature_importance
        else:
            print("Model doesn't support feature importance analysis")
            return None
    
    def hyperparameter_tuning(self):
        """Perform hyperparameter tuning for Random Forest"""
        print("\n" + "="*50)
        print("HYPERPARAMETER TUNING")
        print("="*50)
        
        # Define parameter grid
        param_grid = {
            'n_estimators': [50, 100, 200],
            'max_depth': [10, 14, 18],
            'min_samples_split': [2, 5, 10],
            'min_samples_leaf': [1, 2, 4]
        }
        
        # Create base model
        rf = RandomForestRegressor(random_state=42)
        
        # Perform grid search
        print("Performing grid search...")
        grid_search = GridSearchCV(
            rf, param_grid, cv=3, scoring='neg_mean_squared_error', 
            n_jobs=-1, verbose=1
        )
        
        grid_search.fit(self.X_train, self.y_train)
        
        print(f"Best parameters: {grid_search.best_params_}")
        print(f"Best score: {np.sqrt(-grid_search.best_score_):.2f}")
        
        return grid_search.best_estimator_
    
    def save_best_model(self, model, filename='best_model.pkl'):
        """Save the best model"""
        joblib.dump(model, filename)
        print(f"Best model saved as {filename}")
    
    def generate_report(self, current_results, comparison_results):
        """Generate a comprehensive evaluation report"""
        print("\n" + "="*60)
        print("COMPREHENSIVE MODEL EVALUATION REPORT")
        print("="*60)
        
        print(f"Report generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Dataset size: {self.X.shape[0]} samples, {self.X.shape[1]} features")
        print(f"Training set: {self.X_train.shape[0]} samples")
        print(f"Test set: {self.X_test.shape[0]} samples")
        
        print("\n" + "-"*40)
        print("CURRENT MODEL PERFORMANCE")
        print("-"*40)
        if current_results:
            print(f"RMSE: {current_results['RMSE']:.2f}")
            print(f"MAE: {current_results['MAE']:.2f}")
            print(f"R² Score: {current_results['R2']:.4f}")
            print(f"MAPE: {current_results['MAPE']:.2f}%")
        
        print("\n" + "-"*40)
        print("MODEL COMPARISON")
        print("-"*40)
        
        # Create comparison DataFrame
        comparison_df = pd.DataFrame(comparison_results).T
        comparison_df = comparison_df.sort_values('RMSE')
        
        print(comparison_df.round(4))
        
        # Find best model
        best_model_name = comparison_df.index[0]
        best_model = comparison_results[best_model_name]['model']
        
        print(f"\nBest performing model: {best_model_name}")
        print(f"Best RMSE: {comparison_df.iloc[0]['RMSE']:.2f}")
        
        return best_model, best_model_name

def main():
    """Main execution function"""
    evaluator = ModelEvaluator()
    
    # Load data
    evaluator.load_data()
    
    # Evaluate current model
    current_results = evaluator.evaluate_current_model()
    
    # Train and compare multiple models
    comparison_results = evaluator.train_multiple_models()
    
    # Generate comprehensive report
    best_model, best_model_name = evaluator.generate_report(current_results, comparison_results)
    
    # Feature importance analysis for the best model
    if hasattr(best_model, 'feature_importances_'):
        evaluator.feature_importance_analysis(best_model)
    
    # Cross-validation analysis
    evaluator.cross_validation_analysis(best_model)
    
    # Hyperparameter tuning (optional - takes time)
    print("\nWould you like to perform hyperparameter tuning? (This may take several minutes)")
    print("Uncomment the following lines to enable:")
    print("# best_tuned_model = evaluator.hyperparameter_tuning()")
    print("# evaluator.save_best_model(best_tuned_model, 'tuned_model.pkl')")
    
    # Save the best model
    evaluator.save_best_model(best_model, 'best_model.pkl')
    
    print("\n" + "="*60)
    print("EVALUATION COMPLETE!")
    print("="*60)
    print("Files generated:")
    print("- best_model.pkl: Best performing model")
    print("- feature_importance.png: Feature importance plot")
    print("\nTo use the best model in your Flask app, replace 'model.pkl' with 'best_model.pkl'")

if __name__ == "__main__":
    main()

