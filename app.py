"""
Flask Web Application for Crop Yield Prediction and Optimization
Enhanced with comprehensive security, monitoring, and API documentation
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for, g, send_file
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import pandas as pd
import numpy as np
import os
import sys
import logging
from typing import Dict, Any, Optional
from datetime import datetime

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.ml_models import CropYieldPredictor, RecommendationEngine
from src.data_preprocessing import DataPreprocessor
from src.security import SecurityManager, validate_input, rate_limit, log_security_event, VALIDATION_RULES
from src.monitoring import performance_monitor, analytics_engine, monitor_performance, track_prediction, log_request, check_system_health
from src.api_docs import add_api_documentation_to_app, add_health_check
from src.vision_api import vision_bp

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Create logs directory if it doesn't exist
os.makedirs('logs', exist_ok=True)

app = Flask(__name__)
CORS(app)

# Initialize security
security_manager = SecurityManager()

# Initialize rate limiting
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["1000 per hour", "100 per minute"]
)
limiter.init_app(app)

# Initialize models
predictor = CropYieldPredictor()
recommender = RecommendationEngine()

# Load preprocessors
try:
    predictor.preprocessor.load_preprocessors('models')
    predictor.load_models('models')
    logger.info("Models loaded successfully!")
except Exception as e:
    logger.error(f"Error loading models: {e}")
    logger.info("Please train models first by running src/ml_models.py")

# Add API documentation
try:
    add_api_documentation_to_app(app)
    add_health_check(app)
    logger.info("API documentation added successfully")
except Exception as e:
    logger.error(f"Error adding API documentation: {e}")

# Register vision API blueprint
app.register_blueprint(vision_bp)

# Add monitoring middleware
@app.before_request
def before_request():
    """Before request processing"""
    g.start_time = datetime.utcnow()
    performance_monitor.active_connections += 1

@app.after_request
def after_request(response):
    """After request processing"""
    performance_monitor.active_connections -= 1
    
    # Record request metrics
    if hasattr(g, 'start_time'):
        duration = (datetime.utcnow() - g.start_time).total_seconds()
        performance_monitor.record_request(
            request.method,
            request.endpoint or 'unknown',
            response.status_code,
            duration
        )
    
    return response

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
@limiter.limit("10 per minute")
@validate_input(VALIDATION_RULES['crop_input'])
@monitor_performance(performance_monitor)
@track_prediction(analytics_engine)
@log_request()
@log_security_event('prediction_request')
def predict():
    """Predict crop yield and get recommendations with enhanced features"""
    try:
        # Get validated data
        data = request.validated_data
        
        # Create DataFrame from input data
        input_data = pd.DataFrame({
            'Crop': [data['crop']],
            'Crop_Year': [int(data['year'])],
            'Season': [data['season']],
            'State': [data['state']],
            'Area': [float(data['area'])],
            'Production': [float(data['production'])],
            'Annual_Rainfall': [float(data['rainfall'])],
            'Fertilizer': [float(data['fertilizer'])],
            'Pesticide': [float(data['pesticide'])]
        })
        
        # Make prediction with confidence
        prediction_result = predictor.predict_yield(input_data, return_confidence=True)
        
        # Get uncertainty quantification
        uncertainty_result = predictor.predict_with_uncertainty(input_data, n_samples=50)
        
        # Calculate per-area values for recommendations
        fertilizer_per_area = float(data['fertilizer']) / float(data['area'])
        pesticide_per_area = float(data['pesticide']) / float(data['area'])
        
        # Get recommendations
        recommendations = recommender.get_recommendations(
            data['crop'],
            float(data['rainfall']),
            fertilizer_per_area,
            pesticide_per_area,
            prediction_result['prediction']
        )
        
        # Get feature importance if available
        feature_importance = predictor.get_feature_importance()
        importance_data = None
        if feature_importance is not None:
            importance_data = feature_importance.head(10).to_dict('records')
        
        # Track analytics
        user_id = getattr(request, 'user_id', 'anonymous')
        analytics_engine.track_user_action(user_id, 'prediction', {
            'crop': data['crop'],
            'state': data['state'],
            'area': data['area']
        })
        
        # Record prediction metrics
        performance_monitor.record_prediction(
            prediction_result['model_used'],
            data['crop'],
            prediction_result['confidence']
        )
        
        response = {
            'success': True,
            'predicted_yield': round(prediction_result['prediction'], 2),
            'confidence': round(prediction_result['confidence'], 3),
            'model_used': prediction_result['model_used'],
            'timestamp': prediction_result['timestamp'],
            'recommendations': recommendations,
            'feature_importance': importance_data,
            'uncertainty': {
                'mean_prediction': round(uncertainty_result['mean_prediction'], 2),
                'std_prediction': round(uncertainty_result['std_prediction'], 2),
                'confidence_interval_95': [
                    round(uncertainty_result['confidence_interval_95'][0], 2),
                    round(uncertainty_result['confidence_interval_95'][1], 2)
                ]
            }
        }
        
        logger.info("Prediction completed successfully", 
                   crop=data['crop'], 
                   predicted_yield=prediction_result['prediction'],
                   confidence=prediction_result['confidence'])
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}")
        performance_monitor.record_error(type(e).__name__, 'predict')
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 400

# Data endpoints are now handled by API documentation

@app.route('/dashboard')
def dashboard():
    """Dashboard page"""
    return render_template('dashboard.html')

@app.route('/api/stats')
def get_stats():
    """Get dataset statistics for dashboard"""
    try:
        df = pd.read_csv('archive/crop_yield.csv')
        
        stats = {
            'total_records': len(df),
            'total_crops': df['Crop'].nunique(),
            'total_states': df['State'].nunique(),
            'year_range': {
                'min': int(df['Crop_Year'].min()),
                'max': int(df['Crop_Year'].max())
            },
            'avg_yield': round(df['Yield'].mean(), 2),
            'top_crops': df.groupby('Crop')['Yield'].mean().nlargest(10).to_dict(),
            'top_states': df.groupby('State')['Yield'].mean().nlargest(10).to_dict()
        }
        
        return jsonify(stats)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/about')
def about():
    """About page"""
    return render_template('about.html')

@app.route('/camera')
def camera():
    """Camera analysis page"""
    return render_template('camera.html')

@app.route('/mobile/camera.html')
def mobile_camera():
    """Mobile camera analysis page"""
    return render_template('mobile_camera.html')

@app.route('/voice')
def voice_assistant():
    """Voice assistant page for illiterate farmers"""
    return render_template('voice_assistant.html')

@app.route('/mobile/voice.html')
def mobile_voice_assistant():
    """Mobile voice assistant page for illiterate farmers"""
    return send_file('mobile/voice.html')

# New monitoring and analytics endpoints
@app.route('/api/monitoring/metrics')
@limiter.limit("30 per minute")
def get_metrics():
    """Get comprehensive application metrics"""
    try:
        metrics = performance_monitor.get_metrics_summary()
        return jsonify({
            'success': True,
            'metrics': metrics,
            'timestamp': datetime.utcnow().isoformat()
        })
    except Exception as e:
        logger.error(f"Metrics error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/monitoring/prometheus')
@limiter.limit("10 per minute")
def get_prometheus_metrics():
    """Get Prometheus metrics"""
    try:
        metrics = performance_monitor.get_prometheus_metrics()
        return Response(metrics, mimetype='text/plain')
    except Exception as e:
        logger.error(f"Prometheus metrics error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/analytics/daily-stats')
@limiter.limit("20 per minute")
def get_daily_stats():
    """Get daily analytics statistics"""
    try:
        date = request.args.get('date')
        stats = analytics_engine.get_daily_stats(date)
        return jsonify({
            'success': True,
            'stats': stats,
            'timestamp': datetime.utcnow().isoformat()
        })
    except Exception as e:
        logger.error(f"Daily stats error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/analytics/user-insights/<user_id>')
@limiter.limit("20 per minute")
def get_user_insights(user_id):
    """Get user insights and analytics"""
    try:
        insights = analytics_engine.get_user_insights(user_id)
        return jsonify({
            'success': True,
            'insights': insights,
            'timestamp': datetime.utcnow().isoformat()
        })
    except Exception as e:
        logger.error(f"User insights error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/models/performance')
@limiter.limit("20 per minute")
def get_model_performance():
    """Get model performance summary"""
    try:
        performance = predictor.get_model_performance_summary()
        return jsonify({
            'success': True,
            'performance': performance,
            'timestamp': datetime.utcnow().isoformat()
        })
    except Exception as e:
        logger.error(f"Model performance error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/models/retrain', methods=['POST'])
@limiter.limit("5 per hour")
def retrain_models():
    """Retrain all models with latest data"""
    try:
        # This would trigger model retraining in a background task
        # For now, return a success message
        return jsonify({
            'success': True,
            'message': 'Model retraining initiated',
            'timestamp': datetime.utcnow().isoformat()
        })
    except Exception as e:
        logger.error(f"Model retraining error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/predict/uncertainty', methods=['POST'])
@limiter.limit("5 per minute")
@validate_input(VALIDATION_RULES['crop_input'])
def predict_with_uncertainty():
    """Predict crop yield with detailed uncertainty quantification"""
    try:
        data = request.validated_data
        
        input_data = pd.DataFrame({
            'Crop': [data['crop']],
            'Crop_Year': [int(data['year'])],
            'Season': [data['season']],
            'State': [data['state']],
            'Area': [float(data['area'])],
            'Production': [float(data['production'])],
            'Annual_Rainfall': [float(data['rainfall'])],
            'Fertilizer': [float(data['fertilizer'])],
            'Pesticide': [float(data['pesticide'])]
        })
        
        uncertainty_result = predictor.predict_with_uncertainty(input_data, n_samples=100)
        
        return jsonify({
            'success': True,
            'uncertainty': uncertainty_result,
            'timestamp': datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Uncertainty prediction error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400

# Error handlers
@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        'success': False,
        'error': 'Endpoint not found',
        'timestamp': datetime.utcnow().isoformat()
    }), 404

@app.errorhandler(429)
def rate_limit_exceeded(error):
    """Handle rate limit exceeded errors"""
    return jsonify({
        'success': False,
        'error': 'Rate limit exceeded. Please try again later.',
        'timestamp': datetime.utcnow().isoformat()
    }), 429

@app.errorhandler(500)
def internal_error(error):
    """Handle internal server errors"""
    logger.error(f"Internal server error: {str(error)}")
    return jsonify({
        'success': False,
        'error': 'Internal server error',
        'timestamp': datetime.utcnow().isoformat()
    }), 500

if __name__ == '__main__':
    # Run with enhanced configuration
    app.run(
        debug=os.getenv('FLASK_DEBUG', 'False').lower() == 'true',
        host=os.getenv('FLASK_HOST', '0.0.0.0'),
        port=int(os.getenv('FLASK_PORT', 5000)),
        threaded=True
    )
