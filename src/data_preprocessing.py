"""
Data preprocessing module for crop yield prediction
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, StandardScaler, MinMaxScaler
from sklearn.model_selection import train_test_split
import joblib
import os

class DataPreprocessor:
    def __init__(self):
        self.label_encoders = {}
        self.scalers = {}
        self.feature_columns = []
        self.target_column = 'Yield'
        
    def load_data(self, file_path):
        """Load the crop yield dataset"""
        self.df = pd.read_csv(file_path)
        print(f"Dataset loaded: {self.df.shape}")
        return self.df
    
    def clean_data(self):
        """Clean and preprocess the data"""
        # Remove any rows with missing values
        self.df = self.df.dropna()
        
        # Remove outliers in Yield (keep values between 0.1 and 1000)
        self.df = self.df[(self.df['Yield'] >= 0.1) & (self.df['Yield'] <= 1000)]
        
        # Create additional features
        self.df['Fertilizer_per_area'] = self.df['Fertilizer'] / (self.df['Area'] + 1)
        self.df['Pesticide_per_area'] = self.df['Pesticide'] / (self.df['Area'] + 1)
        self.df['Production_per_area'] = self.df['Production'] / (self.df['Area'] + 1)
        
        # Encode categorical variables
        categorical_columns = ['Crop', 'Season', 'State']
        for col in categorical_columns:
            le = LabelEncoder()
            self.df[f'{col}_encoded'] = le.fit_transform(self.df[col])
            self.label_encoders[col] = le
        
        # Define feature columns
        self.feature_columns = [
            'Crop_Year', 'Area', 'Production', 'Annual_Rainfall', 
            'Fertilizer', 'Pesticide', 'Fertilizer_per_area', 
            'Pesticide_per_area', 'Production_per_area',
            'Crop_encoded', 'Season_encoded', 'State_encoded'
        ]
        
        print(f"Data cleaned: {self.df.shape}")
        return self.df
    
    def prepare_features_target(self):
        """Prepare features and target variables"""
        X = self.df[self.feature_columns].copy()
        y = self.df[self.target_column].copy()
        
        # Scale features
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        self.scalers['features'] = scaler
        
        # Scale target (optional, for some models)
        target_scaler = MinMaxScaler()
        y_scaled = target_scaler.fit_transform(y.values.reshape(-1, 1)).flatten()
        self.scalers['target'] = target_scaler
        
        return X_scaled, y_scaled, X, y
    
    def split_data(self, X, y, test_size=0.2, random_state=42):
        """Split data into train and test sets"""
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=None
        )
        
        print(f"Training set: {X_train.shape}, Test set: {X_test.shape}")
        return X_train, X_test, y_train, y_test
    
    def save_preprocessors(self, save_dir='models'):
        """Save preprocessors for later use"""
        os.makedirs(save_dir, exist_ok=True)
        
        # Save label encoders
        for col, encoder in self.label_encoders.items():
            joblib.dump(encoder, f'{save_dir}/{col}_encoder.pkl')
        
        # Save scalers
        for name, scaler in self.scalers.items():
            joblib.dump(scaler, f'{save_dir}/{name}_scaler.pkl')
        
        # Save feature columns
        joblib.dump(self.feature_columns, f'{save_dir}/feature_columns.pkl')
        
        print("Preprocessors saved successfully")
    
    def load_preprocessors(self, load_dir='models'):
        """Load preprocessors"""
        # Load label encoders
        for col in ['Crop', 'Season', 'State']:
            self.label_encoders[col] = joblib.load(f'{load_dir}/{col}_encoder.pkl')
        
        # Load scalers
        self.scalers['features'] = joblib.load(f'{load_dir}/features_scaler.pkl')
        self.scalers['target'] = joblib.load(f'{load_dir}/target_scaler.pkl')
        
        # Load feature columns
        self.feature_columns = joblib.load(f'{load_dir}/feature_columns.pkl')
        
        print("Preprocessors loaded successfully")
    
    def transform_new_data(self, new_data):
        """Transform new data using saved preprocessors"""
        # Create a copy
        data = new_data.copy()
        
        # Add derived features
        data['Fertilizer_per_area'] = data['Fertilizer'] / (data['Area'] + 1)
        data['Pesticide_per_area'] = data['Pesticide'] / (data['Area'] + 1)
        data['Production_per_area'] = data['Production'] / (data['Area'] + 1)
        
        # Encode categorical variables with handling for unseen labels
        for col in ['Crop', 'Season', 'State']:
            # Handle unseen labels by using the most common class
            unique_values = self.label_encoders[col].classes_
            data[col] = data[col].apply(lambda x: x if x in unique_values else unique_values[0])
            data[f'{col}_encoded'] = self.label_encoders[col].transform(data[col])
        
        # Select features and scale
        X = data[self.feature_columns]
        X_scaled = self.scalers['features'].transform(X)
        
        return X_scaled

if __name__ == "__main__":
    # Test the preprocessor
    preprocessor = DataPreprocessor()
    df = preprocessor.load_data('archive/crop_yield.csv')
    df = preprocessor.clean_data()
    X_scaled, y_scaled, X, y = preprocessor.prepare_features_target()
    X_train, X_test, y_train, y_test = preprocessor.split_data(X_scaled, y_scaled)
    preprocessor.save_preprocessors()
    
    print("Data preprocessing completed successfully!")
