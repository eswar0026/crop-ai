"""
Configuration management for CropAI application
"""

import os
from typing import Dict, Any, Optional
from dataclasses import dataclass
from pathlib import Path

@dataclass
class DatabaseConfig:
    """Database configuration"""
    url: str = os.getenv('DATABASE_URL', 'sqlite:///cropai.db')
    pool_size: int = int(os.getenv('DB_POOL_SIZE', '10'))
    max_overflow: int = int(os.getenv('DB_MAX_OVERFLOW', '20'))
    echo: bool = os.getenv('DB_ECHO', 'False').lower() == 'true'

@dataclass
class RedisConfig:
    """Redis configuration"""
    url: str = os.getenv('REDIS_URL', 'redis://localhost:6379')
    password: Optional[str] = os.getenv('REDIS_PASSWORD')
    db: int = int(os.getenv('REDIS_DB', '0'))
    max_connections: int = int(os.getenv('REDIS_MAX_CONNECTIONS', '50'))

@dataclass
class SecurityConfig:
    """Security configuration"""
    secret_key: str = os.getenv('SECRET_KEY', 'your-secret-key-change-in-production')
    jwt_secret: str = os.getenv('JWT_SECRET', secret_key)
    encryption_key: Optional[str] = os.getenv('ENCRYPTION_KEY')
    token_expiry: int = int(os.getenv('TOKEN_EXPIRY', '3600'))  # 1 hour
    password_min_length: int = int(os.getenv('PASSWORD_MIN_LENGTH', '8'))
    max_login_attempts: int = int(os.getenv('MAX_LOGIN_ATTEMPTS', '5'))

@dataclass
class MLConfig:
    """Machine Learning configuration"""
    model_retrain_interval: int = int(os.getenv('MODEL_RETRAIN_INTERVAL', '86400'))  # 24 hours
    hyperparameter_optimization: bool = os.getenv('HYPERPARAMETER_OPTIMIZATION', 'True').lower() == 'true'
    ensemble_enabled: bool = os.getenv('ENSEMBLE_ENABLED', 'True').lower() == 'true'
    deep_learning_enabled: bool = os.getenv('DEEP_LEARNING_ENABLED', 'True').lower() == 'true'
    cross_validation_folds: int = int(os.getenv('CV_FOLDS', '5'))
    test_size: float = float(os.getenv('TEST_SIZE', '0.2'))

@dataclass
class APIConfig:
    """API configuration"""
    rate_limit_per_hour: int = int(os.getenv('RATE_LIMIT_PER_HOUR', '1000'))
    rate_limit_per_minute: int = int(os.getenv('RATE_LIMIT_PER_MINUTE', '100'))
    prediction_rate_limit: int = int(os.getenv('PREDICTION_RATE_LIMIT', '10'))
    max_request_size: int = int(os.getenv('MAX_REQUEST_SIZE', '16777216'))  # 16MB
    timeout: int = int(os.getenv('API_TIMEOUT', '30'))

@dataclass
class MonitoringConfig:
    """Monitoring configuration"""
    prometheus_enabled: bool = os.getenv('PROMETHEUS_ENABLED', 'True').lower() == 'true'
    metrics_retention_days: int = int(os.getenv('METRICS_RETENTION_DAYS', '30'))
    log_level: str = os.getenv('LOG_LEVEL', 'INFO')
    log_file: str = os.getenv('LOG_FILE', 'logs/app.log')
    health_check_interval: int = int(os.getenv('HEALTH_CHECK_INTERVAL', '30'))

@dataclass
class WeatherConfig:
    """Weather API configuration"""
    openweather_api_key: Optional[str] = os.getenv('OPENWEATHER_API_KEY')
    weather_cache_ttl: int = int(os.getenv('WEATHER_CACHE_TTL', '3600'))  # 1 hour
    fallback_enabled: bool = os.getenv('WEATHER_FALLBACK_ENABLED', 'True').lower() == 'true'

@dataclass
class AppConfig:
    """Main application configuration"""
    # Flask settings
    debug: bool = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    host: str = os.getenv('FLASK_HOST', '0.0.0.0')
    port: int = int(os.getenv('FLASK_PORT', '5000'))
    threaded: bool = os.getenv('FLASK_THREADED', 'True').lower() == 'true'
    
    # Application settings
    app_name: str = os.getenv('APP_NAME', 'CropAI')
    version: str = os.getenv('APP_VERSION', '1.0.0')
    environment: str = os.getenv('ENVIRONMENT', 'development')
    
    # File paths
    data_dir: Path = Path(os.getenv('DATA_DIR', 'data'))
    models_dir: Path = Path(os.getenv('MODELS_DIR', 'models'))
    logs_dir: Path = Path(os.getenv('LOGS_DIR', 'logs'))
    translations_dir: Path = Path(os.getenv('TRANSLATIONS_DIR', 'translations'))
    
    # Feature flags
    features: Dict[str, bool] = None
    
    def __post_init__(self):
        """Initialize feature flags"""
        if self.features is None:
            self.features = {
                'advanced_ml': os.getenv('FEATURE_ADVANCED_ML', 'True').lower() == 'true',
                'uncertainty_quantification': os.getenv('FEATURE_UNCERTAINTY', 'True').lower() == 'true',
                'real_time_analytics': os.getenv('FEATURE_REAL_TIME_ANALYTICS', 'True').lower() == 'true',
                'multi_language': os.getenv('FEATURE_MULTI_LANGUAGE', 'True').lower() == 'true',
                'mobile_pwa': os.getenv('FEATURE_MOBILE_PWA', 'True').lower() == 'true',
                'weather_integration': os.getenv('FEATURE_WEATHER_INTEGRATION', 'True').lower() == 'true',
                'soil_data': os.getenv('FEATURE_SOIL_DATA', 'True').lower() == 'true',
                'recommendation_engine': os.getenv('FEATURE_RECOMMENDATION_ENGINE', 'True').lower() == 'true'
            }
        
        # Create directories
        self.data_dir.mkdir(exist_ok=True)
        self.models_dir.mkdir(exist_ok=True)
        self.logs_dir.mkdir(exist_ok=True)
        self.translations_dir.mkdir(exist_ok=True)

class Config:
    """Main configuration class"""
    
    def __init__(self):
        self.database = DatabaseConfig()
        self.redis = RedisConfig()
        self.security = SecurityConfig()
        self.ml = MLConfig()
        self.api = APIConfig()
        self.monitoring = MonitoringConfig()
        self.weather = WeatherConfig()
        self.app = AppConfig()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary"""
        return {
            'database': self.database.__dict__,
            'redis': self.redis.__dict__,
            'security': {k: v for k, v in self.security.__dict__.items() if 'key' not in k.lower()},
            'ml': self.ml.__dict__,
            'api': self.api.__dict__,
            'monitoring': self.monitoring.__dict__,
            'weather': {k: v for k, v in self.weather.__dict__.items() if 'key' not in k.lower()},
            'app': self.app.__dict__
        }
    
    def validate(self) -> bool:
        """Validate configuration"""
        errors = []
        
        # Check required settings
        if self.app.environment == 'production':
            if self.security.secret_key == 'your-secret-key-change-in-production':
                errors.append("SECRET_KEY must be set in production")
            
            if not self.security.encryption_key:
                errors.append("ENCRYPTION_KEY must be set in production")
            
            if self.app.debug:
                errors.append("DEBUG must be False in production")
        
        # Check feature dependencies
        if self.app.features['weather_integration'] and not self.weather.openweather_api_key:
            errors.append("OPENWEATHER_API_KEY required for weather integration")
        
        if errors:
            raise ValueError(f"Configuration validation failed: {'; '.join(errors)}")
        
        return True
    
    def get_feature_config(self, feature_name: str) -> Dict[str, Any]:
        """Get configuration for a specific feature"""
        feature_configs = {
            'ml': {
                'hyperparameter_optimization': self.ml.hyperparameter_optimization,
                'ensemble_enabled': self.ml.ensemble_enabled,
                'deep_learning_enabled': self.ml.deep_learning_enabled,
                'cross_validation_folds': self.ml.cross_validation_folds,
                'test_size': self.ml.test_size
            },
            'api': {
                'rate_limit_per_hour': self.api.rate_limit_per_hour,
                'rate_limit_per_minute': self.api.rate_limit_per_minute,
                'prediction_rate_limit': self.api.prediction_rate_limit,
                'max_request_size': self.api.max_request_size,
                'timeout': self.api.timeout
            },
            'monitoring': {
                'prometheus_enabled': self.monitoring.prometheus_enabled,
                'metrics_retention_days': self.monitoring.metrics_retention_days,
                'log_level': self.monitoring.log_level,
                'health_check_interval': self.monitoring.health_check_interval
            },
            'security': {
                'token_expiry': self.security.token_expiry,
                'password_min_length': self.security.password_min_length,
                'max_login_attempts': self.security.max_login_attempts
            }
        }
        
        return feature_configs.get(feature_name, {})

# Environment-specific configurations
class DevelopmentConfig(Config):
    """Development configuration"""
    def __init__(self):
        super().__init__()
        self.app.debug = True
        self.app.environment = 'development'
        self.monitoring.log_level = 'DEBUG'
        self.ml.hyperparameter_optimization = False  # Faster training in dev

class ProductionConfig(Config):
    """Production configuration"""
    def __init__(self):
        super().__init__()
        self.app.debug = False
        self.app.environment = 'production'
        self.monitoring.log_level = 'INFO'
        self.ml.hyperparameter_optimization = True
        self.api.rate_limit_per_hour = 10000
        self.api.rate_limit_per_minute = 1000

class TestingConfig(Config):
    """Testing configuration"""
    def __init__(self):
        super().__init__()
        self.app.debug = True
        self.app.environment = 'testing'
        self.database.url = 'sqlite:///:memory:'
        self.redis.url = 'redis://localhost:6379/1'  # Use different DB
        self.ml.test_size = 0.5  # Larger test set for testing
        self.ml.cross_validation_folds = 3  # Faster CV

# Configuration factory
def get_config(environment: Optional[str] = None) -> Config:
    """Get configuration based on environment"""
    env = environment or os.getenv('ENVIRONMENT', 'development')
    
    configs = {
        'development': DevelopmentConfig,
        'production': ProductionConfig,
        'testing': TestingConfig
    }
    
    config_class = configs.get(env, DevelopmentConfig)
    config = config_class()
    config.validate()
    
    return config

# Global configuration instance
config = get_config()

if __name__ == "__main__":
    # Print configuration for debugging
    import json
    print(json.dumps(config.to_dict(), indent=2))
