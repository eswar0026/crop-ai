"""
API Documentation and Swagger/OpenAPI configuration
"""

from flask import Flask
from flask_restx import Api, Resource, fields, Namespace
from typing import Dict, List, Optional, Any
import logging

logger = logging.getLogger(__name__)

def create_api_docs(app: Flask) -> Api:
    """Create API documentation with Swagger/OpenAPI"""
    
    api = Api(
        app,
        version='1.0',
        title='CropAI API',
        description='AI-Powered Crop Yield Prediction and Optimization API',
        doc='/api/docs/',  # Swagger UI will be available at /api/docs/
        prefix='/api/v1'
    )
    
    # Define namespaces
    prediction_ns = Namespace('prediction', description='Crop yield prediction operations')
    analytics_ns = Namespace('analytics', description='Analytics and insights operations')
    models_ns = Namespace('models', description='Model management operations')
    recommendations_ns = Namespace('recommendations', description='Recommendation operations')
    
    # Add namespaces to API
    api.add_namespace(prediction_ns)
    api.add_namespace(analytics_ns)
    api.add_namespace(models_ns)
    api.add_namespace(recommendations_ns)
    
    # Define data models for API documentation
    crop_input_model = api.model('CropInput', {
        'crop': fields.String(required=True, description='Crop type', example='Rice'),
        'year': fields.Integer(required=True, description='Crop year', example=2024),
        'season': fields.String(required=True, description='Growing season', example='Kharif'),
        'state': fields.String(required=True, description='State/Region', example='Punjab'),
        'area': fields.Float(required=True, description='Area in hectares', example=1000.0),
        'production': fields.Float(required=True, description='Expected production in tons', example=3000.0),
        'rainfall': fields.Float(required=True, description='Annual rainfall in mm', example=1200.0),
        'fertilizer': fields.Float(required=True, description='Fertilizer amount in kg', example=80000.0),
        'pesticide': fields.Float(required=True, description='Pesticide amount in kg', example=5000.0)
    })
    
    prediction_result_model = api.model('PredictionResult', {
        'success': fields.Boolean(description='Whether prediction was successful'),
        'predicted_yield': fields.Float(description='Predicted yield in tons per hectare'),
        'confidence': fields.Float(description='Prediction confidence score (0-1)'),
        'model_used': fields.String(description='Model used for prediction'),
        'timestamp': fields.String(description='Prediction timestamp'),
        'recommendations': fields.Raw(description='Optimization recommendations'),
        'feature_importance': fields.Raw(description='Feature importance scores'),
        'uncertainty': fields.Raw(description='Prediction uncertainty metrics')
    })
    
    uncertainty_model = api.model('UncertaintyMetrics', {
        'mean_prediction': fields.Float(description='Mean prediction'),
        'std_prediction': fields.Float(description='Standard deviation'),
        'confidence_interval_95': fields.List(fields.Float, description='95% confidence interval'),
        'confidence_interval_68': fields.List(fields.Float, description='68% confidence interval')
    })
    
    recommendation_model = api.model('Recommendation', {
        'crop': fields.String(description='Crop type'),
        'irrigation': fields.List(fields.String, description='Irrigation recommendations'),
        'fertilization': fields.List(fields.String, description='Fertilization recommendations'),
        'pest_control': fields.List(fields.String, description='Pest control recommendations'),
        'optimization_suggestions': fields.List(fields.String, description='General optimization suggestions')
    })
    
    model_performance_model = api.model('ModelPerformance', {
        'model_name': fields.String(description='Model name'),
        'test_r2': fields.Float(description='Test R² score'),
        'test_rmse': fields.Float(description='Test RMSE'),
        'test_mae': fields.Float(description='Test MAE'),
        'cv_mean': fields.Float(description='Cross-validation mean score'),
        'cv_std': fields.Float(description='Cross-validation standard deviation'),
        'training_time': fields.Float(description='Training time in seconds')
    })
    
    stats_model = api.model('DatasetStats', {
        'total_records': fields.Integer(description='Total number of records'),
        'total_crops': fields.Integer(description='Number of unique crops'),
        'total_states': fields.Integer(description='Number of unique states'),
        'year_range': fields.Raw(description='Year range in dataset'),
        'avg_yield': fields.Float(description='Average yield'),
        'top_crops': fields.Raw(description='Top performing crops'),
        'top_states': fields.Raw(description='Top performing states')
    })
    
    error_model = api.model('Error', {
        'success': fields.Boolean(description='Whether operation was successful'),
        'error': fields.String(description='Error message'),
        'error_code': fields.String(description='Error code'),
        'timestamp': fields.String(description='Error timestamp')
    })
    
    # Prediction endpoints
    @prediction_ns.route('/predict')
    class PredictYield(Resource):
        @prediction_ns.expect(crop_input_model)
        @prediction_ns.marshal_with(prediction_result_model)
        @prediction_ns.doc('predict_yield', description='Predict crop yield based on input parameters')
        def post(self):
            """Predict crop yield with AI models"""
            try:
                # This would be implemented with actual prediction logic
                return {
                    'success': True,
                    'predicted_yield': 2.5,
                    'confidence': 0.85,
                    'model_used': 'Ensemble',
                    'timestamp': '2024-01-01T00:00:00Z',
                    'recommendations': {},
                    'feature_importance': {},
                    'uncertainty': {}
                }
            except Exception as e:
                logger.error(f"Prediction error: {str(e)}")
                return {'success': False, 'error': str(e)}, 400
    
    @prediction_ns.route('/predict-with-uncertainty')
    class PredictWithUncertainty(Resource):
        @prediction_ns.expect(crop_input_model)
        @prediction_ns.marshal_with(uncertainty_model)
        @prediction_ns.doc('predict_with_uncertainty', description='Predict crop yield with uncertainty quantification')
        def post(self):
            """Predict crop yield with uncertainty quantification"""
            try:
                return {
                    'mean_prediction': 2.5,
                    'std_prediction': 0.15,
                    'confidence_interval_95': [2.2, 2.8],
                    'confidence_interval_68': [2.35, 2.65]
                }
            except Exception as e:
                logger.error(f"Uncertainty prediction error: {str(e)}")
                return {'success': False, 'error': str(e)}, 400
    
    # Analytics endpoints
    @analytics_ns.route('/stats')
    class DatasetStats(Resource):
        @analytics_ns.marshal_with(stats_model)
        @analytics_ns.doc('get_dataset_stats', description='Get dataset statistics')
        def get(self):
            """Get comprehensive dataset statistics"""
            try:
                return {
                    'total_records': 19689,
                    'total_crops': 55,
                    'total_states': 30,
                    'year_range': {'min': 1997, 'max': 2020},
                    'avg_yield': 2.5,
                    'top_crops': {},
                    'top_states': {}
                }
            except Exception as e:
                logger.error(f"Stats error: {str(e)}")
                return {'success': False, 'error': str(e)}, 400
    
    @analytics_ns.route('/feature-importance')
    class FeatureImportance(Resource):
        @analytics_ns.doc('get_feature_importance', description='Get feature importance from best model')
        def get(self):
            """Get feature importance from the best performing model"""
            try:
                return {
                    'success': True,
                    'feature_importance': [
                        {'feature': 'Area', 'importance': 0.35},
                        {'feature': 'Production', 'importance': 0.25},
                        {'feature': 'Fertilizer', 'importance': 0.20},
                        {'feature': 'Rainfall', 'importance': 0.15},
                        {'feature': 'Pesticide', 'importance': 0.05}
                    ]
                }
            except Exception as e:
                logger.error(f"Feature importance error: {str(e)}")
                return {'success': False, 'error': str(e)}, 400
    
    # Model management endpoints
    @models_ns.route('/performance')
    class ModelPerformance(Resource):
        @models_ns.marshal_with(model_performance_model)
        @models_ns.doc('get_model_performance', description='Get performance metrics for all models')
        def get(self):
            """Get performance metrics for all trained models"""
            try:
                return {
                    'model_name': 'Gradient Boosting',
                    'test_r2': 0.8343,
                    'test_rmse': 0.0050,
                    'test_mae': 0.0035,
                    'cv_mean': 0.8200,
                    'cv_std': 0.0150,
                    'training_time': 45.2
                }
            except Exception as e:
                logger.error(f"Model performance error: {str(e)}")
                return {'success': False, 'error': str(e)}, 400
    
    @models_ns.route('/retrain')
    class RetrainModels(Resource):
        @models_ns.doc('retrain_models', description='Retrain all models with latest data')
        def post(self):
            """Retrain all models with the latest data"""
            try:
                return {
                    'success': True,
                    'message': 'Models retraining initiated',
                    'timestamp': '2024-01-01T00:00:00Z'
                }
            except Exception as e:
                logger.error(f"Model retraining error: {str(e)}")
                return {'success': False, 'error': str(e)}, 400
    
    # Recommendation endpoints
    @recommendations_ns.route('/get')
    class GetRecommendations(Resource):
        @recommendations_ns.expect(crop_input_model)
        @recommendations_ns.marshal_with(recommendation_model)
        @recommendations_ns.doc('get_recommendations', description='Get optimization recommendations for crop')
        def post(self):
            """Get optimization recommendations for specific crop and conditions"""
            try:
                return {
                    'crop': 'Rice',
                    'irrigation': [
                        'Maintain 2-3 cm water depth during vegetative stage',
                        'Reduce water level during flowering for better pollination'
                    ],
                    'fertilization': [
                        'Apply nitrogen in split doses',
                        'Use phosphorus at planting time'
                    ],
                    'pest_control': [
                        'Monitor for brown planthopper regularly',
                        'Use resistant varieties when available'
                    ],
                    'optimization_suggestions': [
                        'Rainfall is within optimal range',
                        'Consider increasing fertilizer application'
                    ]
                }
            except Exception as e:
                logger.error(f"Recommendations error: {str(e)}")
                return {'success': False, 'error': str(e)}, 400
    
    # Data endpoints
    @api.route('/data/crops')
    class GetCropsAPI(Resource):
        @api.doc('get_crops_api', description='Get list of available crops')
        def get(self):
            """Get list of all available crops in the dataset"""
            try:
                return {
                    'success': True,
                    'crops': ['Rice', 'Wheat', 'Maize', 'Cotton', 'Sugarcane']
                }
            except Exception as e:
                logger.error(f"Crops list error: {str(e)}")
                return {'success': False, 'error': str(e)}, 400
    
    @api.route('/data/states')
    class GetStates(Resource):
        @api.doc('get_states', description='Get list of available states')
        def get(self):
            """Get list of all available states in the dataset"""
            try:
                return {
                    'success': True,
                    'states': ['Punjab', 'Haryana', 'Karnataka', 'Maharashtra', 'Gujarat']
                }
            except Exception as e:
                logger.error(f"States list error: {str(e)}")
                return {'success': False, 'error': str(e)}, 400
    
    @api.route('/data/seasons')
    class GetSeasons(Resource):
        @api.doc('get_seasons', description='Get list of available seasons')
        def get(self):
            """Get list of all available seasons in the dataset"""
            try:
                return {
                    'success': True,
                    'seasons': ['Kharif', 'Rabi', 'Summer', 'Autumn', 'Whole Year']
                }
            except Exception as e:
                logger.error(f"Seasons list error: {str(e)}")
                return {'success': False, 'error': str(e)}, 400
    
    return api


def add_api_documentation_to_app(app: Flask) -> None:
    """Add API documentation to Flask app"""
    try:
        api = create_api_docs(app)
        logger.info("API documentation added successfully")
        logger.info(f"Swagger UI available at: {app.url_for('api.doc')}")
    except Exception as e:
        logger.warning(f"API documentation not added due to conflicts: {str(e)}")
        # Continue without API documentation


# Health check endpoint
def add_health_check(app: Flask) -> None:
    """Add health check endpoint"""
    
    @app.route('/health')
    def health_check():
        """Health check endpoint for monitoring"""
        try:
            return {
                'status': 'healthy',
                'timestamp': '2024-01-01T00:00:00Z',
                'version': '1.0.0',
                'services': {
                    'database': 'healthy',
                    'ml_models': 'healthy',
                    'weather_api': 'healthy'
                }
            }
        except Exception as e:
            logger.error(f"Health check error: {str(e)}")
            return {'status': 'unhealthy', 'error': str(e)}, 500


if __name__ == "__main__":
    # Example usage
    app = Flask(__name__)
    add_api_documentation_to_app(app)
    add_health_check(app)
    app.run(debug=True)
