"""
Comprehensive tests for ML models
"""

import pytest
import numpy as np
import pandas as pd
from unittest.mock import Mock, patch
import sys
import os

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from ml_models import CropYieldPredictor, RecommendationEngine
from data_preprocessing import DataPreprocessor


class TestCropYieldPredictor:
    """Test cases for CropYieldPredictor class"""
    
    @pytest.fixture
    def predictor(self):
        """Create predictor instance for testing"""
        return CropYieldPredictor()
    
    @pytest.fixture
    def sample_data(self):
        """Create sample data for testing"""
        return pd.DataFrame({
            'Crop': ['Rice', 'Wheat'],
            'Crop_Year': [2020, 2021],
            'Season': ['Kharif', 'Rabi'],
            'State': ['Punjab', 'Haryana'],
            'Area': [1000, 800],
            'Production': [3000, 2400],
            'Annual_Rainfall': [1200, 800],
            'Fertilizer': [80000, 64000],
            'Pesticide': [5000, 4000]
        })
    
    @pytest.fixture
    def mock_preprocessor(self):
        """Create mock preprocessor"""
        preprocessor = Mock()
        preprocessor.transform_new_data.return_value = np.array([[1, 2, 3, 4, 5]])
        preprocessor.scalers = {}
        return preprocessor
    
    def test_initialization(self, predictor):
        """Test predictor initialization"""
        assert predictor.models == {}
        assert predictor.model_scores == {}
        assert predictor.best_model is None
        assert predictor.preprocessor is not None
        assert predictor.ensemble_model is None
        assert predictor.neural_network_model is None
        assert predictor.model_performance_history == []
        assert predictor.feature_importance_cache is None
    
    def test_initialize_advanced_models(self, predictor):
        """Test advanced models initialization"""
        models = predictor.initialize_advanced_models()
        
        # Check that all expected models are present
        expected_models = [
            'Random Forest', 'Gradient Boosting', 'XGBoost', 'LightGBM',
            'Extra Trees', 'AdaBoost', 'Linear Regression', 'Ridge Regression',
            'Lasso Regression', 'Elastic Net', 'Support Vector Regression',
            'K-Nearest Neighbors', 'Neural Network'
        ]
        
        for model_name in expected_models:
            assert model_name in models
            assert models[model_name] is not None
    
    @patch('src.ml_models.logger')
    def test_train_models_basic(self, mock_logger, predictor, sample_data):
        """Test basic model training"""
        # Mock the preprocessor
        predictor.preprocessor = Mock()
        predictor.preprocessor.transform_new_data.return_value = np.array([[1, 2, 3, 4, 5]])
        predictor.preprocessor.scalers = {}
        
        # Create mock training data
        X_train = np.random.rand(100, 5)
        y_train = np.random.rand(100)
        X_test = np.random.rand(20, 5)
        y_test = np.random.rand(20)
        
        # Mock the models to avoid actual training
        with patch.object(predictor, 'initialize_advanced_models') as mock_init:
            mock_models = {}
            for name in ['Random Forest', 'Gradient Boosting', 'Linear Regression']:
                mock_model = Mock()
                mock_model.fit.return_value = None
                mock_model.predict.return_value = np.random.rand(20)
                mock_models[name] = mock_model
            
            mock_init.return_value = mock_models
            predictor.models = mock_models
            
            # Mock cross_val_score
            with patch('src.ml_models.cross_val_score') as mock_cv:
                mock_cv.return_value = np.array([0.8, 0.85, 0.82, 0.88, 0.86])
                
                scores = predictor.train_models(X_train, y_train, X_test, y_test, optimize_hyperparameters=False)
                
                assert isinstance(scores, dict)
                assert len(scores) > 0
                mock_logger.info.assert_called()
    
    def test_predict_yield_basic(self, predictor, sample_data):
        """Test basic yield prediction"""
        # Mock the best model
        mock_model = Mock()
        mock_model.predict.return_value = np.array([2.5])
        predictor.best_model = mock_model
        
        # Mock preprocessor
        predictor.preprocessor = Mock()
        predictor.preprocessor.transform_new_data.return_value = np.array([[1, 2, 3, 4, 5]])
        predictor.preprocessor.scalers = {}
        
        result = predictor.predict_yield(sample_data)
        
        assert isinstance(result, float)
        assert result == 2.5
        mock_model.predict.assert_called_once()
    
    def test_predict_yield_with_confidence(self, predictor, sample_data):
        """Test yield prediction with confidence"""
        # Mock the best model
        mock_model = Mock()
        mock_model.predict.return_value = np.array([2.5])
        predictor.best_model = mock_model
        
        # Mock ensemble model
        mock_ensemble = Mock()
        mock_ensemble.predict.return_value = np.array([2.4])
        predictor.ensemble_model = mock_ensemble
        
        # Mock preprocessor
        predictor.preprocessor = Mock()
        predictor.preprocessor.transform_new_data.return_value = np.array([[1, 2, 3, 4, 5]])
        predictor.preprocessor.scalers = {}
        
        result = predictor.predict_yield(sample_data, return_confidence=True)
        
        assert isinstance(result, dict)
        assert 'prediction' in result
        assert 'confidence' in result
        assert 'model_used' in result
        assert 'timestamp' in result
        assert result['prediction'] == 2.5
    
    def test_predict_with_uncertainty(self, predictor, sample_data):
        """Test prediction with uncertainty quantification"""
        # Mock ensemble model
        mock_ensemble = Mock()
        mock_ensemble.predict.return_value = np.array([2.5])
        predictor.ensemble_model = mock_ensemble
        
        # Mock preprocessor
        predictor.preprocessor = Mock()
        predictor.preprocessor.transform_new_data.return_value = np.array([[1, 2, 3, 4, 5]])
        predictor.preprocessor.scalers = {}
        
        result = predictor.predict_with_uncertainty(sample_data, n_samples=10)
        
        assert isinstance(result, dict)
        assert 'mean_prediction' in result
        assert 'std_prediction' in result
        assert 'confidence_interval_95' in result
        assert 'confidence_interval_68' in result
        assert 'all_predictions' in result
    
    def test_get_model_performance_summary(self, predictor):
        """Test model performance summary"""
        # Add mock scores
        predictor.model_scores = {
            'Model1': {'test_r2': 0.85, 'test_rmse': 0.1},
            'Model2': {'test_r2': 0.80, 'test_rmse': 0.12},
            'Model3': {'test_r2': 0.75, 'test_rmse': 0.15}
        }
        
        summary = predictor.get_model_performance_summary()
        
        assert isinstance(summary, dict)
        assert 'best_model' in summary
        assert 'best_score' in summary
        assert 'average_r2' in summary
        assert 'average_rmse' in summary
        assert 'total_models' in summary
        assert 'model_rankings' in summary
        assert summary['best_model'] == 'Model1'
        assert summary['best_score'] == 0.85
        assert summary['total_models'] == 3
    
    def test_get_feature_importance(self, predictor):
        """Test feature importance extraction"""
        # Mock model with feature_importances_
        mock_model = Mock()
        mock_model.feature_importances_ = np.array([0.3, 0.2, 0.1, 0.4])
        predictor.best_model = mock_model
        
        # Mock preprocessor
        predictor.preprocessor = Mock()
        predictor.preprocessor.feature_columns = ['feature1', 'feature2', 'feature3', 'feature4']
        
        importance_df = predictor.get_feature_importance()
        
        assert importance_df is not None
        assert isinstance(importance_df, pd.DataFrame)
        assert 'feature' in importance_df.columns
        assert 'importance' in importance_df.columns
        assert len(importance_df) == 4
    
    def test_save_and_load_models(self, predictor, tmp_path):
        """Test model saving and loading"""
        # Mock models and scores
        predictor.models = {'TestModel': Mock()}
        predictor.model_scores = {'TestModel': {'test_r2': 0.8}}
        predictor.best_model = Mock()
        
        # Test saving
        save_dir = tmp_path / "models"
        predictor.save_models(str(save_dir))
        
        # Check that files were created
        assert (save_dir / "testmodel_model.pkl").exists()
        assert (save_dir / "best_model.pkl").exists()
        assert (save_dir / "model_scores.pkl").exists()
        
        # Test loading
        new_predictor = CropYieldPredictor()
        new_predictor.load_models(str(save_dir))
        
        assert 'TestModel' in new_predictor.models
        assert 'TestModel' in new_predictor.model_scores
        assert new_predictor.best_model is not None


class TestRecommendationEngine:
    """Test cases for RecommendationEngine class"""
    
    @pytest.fixture
    def recommender(self):
        """Create recommendation engine instance"""
        return RecommendationEngine()
    
    def test_initialization(self, recommender):
        """Test recommendation engine initialization"""
        assert recommender.crop_recommendations is not None
        assert isinstance(recommender.crop_recommendations, dict)
        assert 'Rice' in recommender.crop_recommendations
        assert 'Wheat' in recommender.crop_recommendations
        assert 'Maize' in recommender.crop_recommendations
    
    def test_get_recommendations_rice(self, recommender):
        """Test recommendations for Rice"""
        recommendations = recommender.get_recommendations(
            'Rice', 1500, 75, 8, 2.5
        )
        
        assert isinstance(recommendations, dict)
        assert 'crop' in recommendations
        assert 'predicted_yield' in recommendations
        assert 'irrigation' in recommendations
        assert 'fertilization' in recommendations
        assert 'pest_control' in recommendations
        assert 'optimization_suggestions' in recommendations
        
        assert recommendations['crop'] == 'Rice'
        assert recommendations['predicted_yield'] == 2.5
        assert isinstance(recommendations['irrigation'], list)
        assert isinstance(recommendations['fertilization'], list)
        assert isinstance(recommendations['pest_control'], list)
        assert isinstance(recommendations['optimization_suggestions'], list)
    
    def test_get_recommendations_unknown_crop(self, recommender):
        """Test recommendations for unknown crop"""
        recommendations = recommender.get_recommendations(
            'Unknown Crop', 1000, 50, 5, 2.0
        )
        
        assert isinstance(recommendations, dict)
        assert 'crop' in recommendations
        assert recommendations['crop'] == 'Unknown Crop'
        assert 'irrigation' in recommendations
        assert 'fertilization' in recommendations
        assert 'pest_control' in recommendations
        assert 'optimization_suggestions' in recommendations
    
    def test_optimization_suggestions_low_rainfall(self, recommender):
        """Test optimization suggestions for low rainfall"""
        recommendations = recommender.get_recommendations(
            'Rice', 500, 75, 8, 2.5  # Low rainfall
        )
        
        suggestions = recommendations['optimization_suggestions']
        assert any('below optimal range' in suggestion for suggestion in suggestions)
        assert any('supplemental irrigation' in suggestion for suggestion in suggestions)
    
    def test_optimization_suggestions_high_fertilizer(self, recommender):
        """Test optimization suggestions for high fertilizer usage"""
        recommendations = recommender.get_recommendations(
            'Rice', 1500, 150, 8, 2.5  # High fertilizer
        )
        
        suggestions = recommendations['optimization_suggestions']
        assert any('above optimal range' in suggestion for suggestion in suggestions)
        assert any('reducing fertilizer' in suggestion for suggestion in suggestions)


class TestDataPreprocessor:
    """Test cases for DataPreprocessor class"""
    
    @pytest.fixture
    def preprocessor(self):
        """Create preprocessor instance"""
        return DataPreprocessor()
    
    @pytest.fixture
    def sample_csv_data(self, tmp_path):
        """Create sample CSV data for testing"""
        data = pd.DataFrame({
            'Crop': ['Rice', 'Wheat', 'Maize'],
            'Crop_Year': [2020, 2021, 2022],
            'Season': ['Kharif', 'Rabi', 'Kharif'],
            'State': ['Punjab', 'Haryana', 'Karnataka'],
            'Area': [1000, 800, 1200],
            'Production': [3000, 2400, 3600],
            'Annual_Rainfall': [1200, 800, 1000],
            'Fertilizer': [80000, 64000, 96000],
            'Pesticide': [5000, 4000, 6000],
            'Yield': [3.0, 3.0, 3.0]
        })
        
        csv_path = tmp_path / "test_data.csv"
        data.to_csv(csv_path, index=False)
        return str(csv_path)
    
    def test_load_data(self, preprocessor, sample_csv_data):
        """Test data loading"""
        df = preprocessor.load_data(sample_csv_data)
        
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 3
        assert 'Crop' in df.columns
        assert 'Yield' in df.columns
    
    def test_clean_data(self, preprocessor, sample_csv_data):
        """Test data cleaning"""
        df = preprocessor.load_data(sample_csv_data)
        cleaned_df = preprocessor.clean_data()
        
        assert isinstance(cleaned_df, pd.DataFrame)
        assert 'Fertilizer_per_area' in cleaned_df.columns
        assert 'Pesticide_per_area' in cleaned_df.columns
        assert 'Production_per_area' in cleaned_df.columns
        assert 'Crop_encoded' in cleaned_df.columns
        assert 'Season_encoded' in cleaned_df.columns
        assert 'State_encoded' in cleaned_df.columns
    
    def test_prepare_features_target(self, preprocessor, sample_csv_data):
        """Test feature and target preparation"""
        df = preprocessor.load_data(sample_csv_data)
        cleaned_df = preprocessor.clean_data()
        X_scaled, y_scaled, X, y = preprocessor.prepare_features_target()
        
        assert isinstance(X_scaled, np.ndarray)
        assert isinstance(y_scaled, np.ndarray)
        assert isinstance(X, pd.DataFrame)
        assert isinstance(y, pd.Series)
        assert X_scaled.shape[0] == len(y_scaled)
        assert X.shape[0] == len(y)
    
    def test_split_data(self, preprocessor, sample_csv_data):
        """Test data splitting"""
        df = preprocessor.load_data(sample_csv_data)
        cleaned_df = preprocessor.clean_data()
        X_scaled, y_scaled, X, y = preprocessor.prepare_features_target()
        X_train, X_test, y_train, y_test = preprocessor.split_data(X_scaled, y_scaled)
        
        assert isinstance(X_train, np.ndarray)
        assert isinstance(X_test, np.ndarray)
        assert isinstance(y_train, np.ndarray)
        assert isinstance(y_test, np.ndarray)
        assert len(X_train) + len(X_test) == len(X_scaled)
        assert len(y_train) + len(y_test) == len(y_scaled)
    
    def test_transform_new_data(self, preprocessor, sample_csv_data):
        """Test new data transformation"""
        # First train the preprocessor
        df = preprocessor.load_data(sample_csv_data)
        cleaned_df = preprocessor.clean_data()
        preprocessor.prepare_features_target()
        
        # Test new data transformation
        new_data = pd.DataFrame({
            'Crop': ['Rice'],
            'Crop_Year': [2023],
            'Season': ['Kharif'],
            'State': ['Punjab'],
            'Area': [1000],
            'Production': [3000],
            'Annual_Rainfall': [1200],
            'Fertilizer': [80000],
            'Pesticide': [5000]
        })
        
        X_scaled = preprocessor.transform_new_data(new_data)
        
        assert isinstance(X_scaled, np.ndarray)
        assert X_scaled.shape[1] == len(preprocessor.feature_columns)


if __name__ == "__main__":
    pytest.main([__file__])
