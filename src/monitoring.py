"""
Monitoring and analytics module for CropAI application
"""

import time
import logging
import json
try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False
    print("Warning: psutil not available. Some system monitoring features will be disabled.")
import threading
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Callable
from functools import wraps
import structlog
from prometheus_client import Counter, Histogram, Gauge, CollectorRegistry, generate_latest
from flask import request, Response, g
try:
    import redis
    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False
    print("Warning: redis not available. Redis-based features will be disabled.")
import os

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()

class PerformanceMonitor:
    """Performance monitoring and metrics collection"""
    
    def __init__(self):
        self.start_time = time.time()
        self.request_count = 0
        self.error_count = 0
        self.response_times = []
        self.active_connections = 0
        self.memory_usage = []
        self.cpu_usage = []
        
        # Prometheus metrics
        self.registry = CollectorRegistry()
        self._init_prometheus_metrics()
        
        # Start background monitoring
        self._start_background_monitoring()
    
    def _init_prometheus_metrics(self):
        """Initialize Prometheus metrics"""
        self.request_counter = Counter(
            'cropai_requests_total',
            'Total number of requests',
            ['method', 'endpoint', 'status'],
            registry=self.registry
        )
        
        self.request_duration = Histogram(
            'cropai_request_duration_seconds',
            'Request duration in seconds',
            ['method', 'endpoint'],
            registry=self.registry
        )
        
        self.active_connections_gauge = Gauge(
            'cropai_active_connections',
            'Number of active connections',
            registry=self.registry
        )
        
        self.memory_usage_gauge = Gauge(
            'cropai_memory_usage_bytes',
            'Memory usage in bytes',
            registry=self.registry
        )
        
        self.cpu_usage_gauge = Gauge(
            'cropai_cpu_usage_percent',
            'CPU usage percentage',
            registry=self.registry
        )
        
        self.prediction_counter = Counter(
            'cropai_predictions_total',
            'Total number of predictions',
            ['model_type', 'crop_type'],
            registry=self.registry
        )
        
        self.prediction_accuracy = Histogram(
            'cropai_prediction_accuracy',
            'Prediction accuracy',
            ['model_type'],
            registry=self.registry
        )
        
        self.error_counter = Counter(
            'cropai_errors_total',
            'Total number of errors',
            ['error_type', 'endpoint'],
            registry=self.registry
        )
    
    def _start_background_monitoring(self):
        """Start background system monitoring"""
        def monitor_system():
            while True:
                try:
                    # Memory usage
                    memory_info = psutil.virtual_memory()
                    self.memory_usage_gauge.set(memory_info.used)
                    self.memory_usage.append({
                        'timestamp': datetime.utcnow().isoformat(),
                        'used': memory_info.used,
                        'available': memory_info.available,
                        'percent': memory_info.percent
                    })
                    
                    # CPU usage
                    cpu_percent = psutil.cpu_percent(interval=1)
                    self.cpu_usage_gauge.set(cpu_percent)
                    self.cpu_usage.append({
                        'timestamp': datetime.utcnow().isoformat(),
                        'percent': cpu_percent
                    })
                    
                    # Keep only last 1000 entries
                    if len(self.memory_usage) > 1000:
                        self.memory_usage = self.memory_usage[-1000:]
                    if len(self.cpu_usage) > 1000:
                        self.cpu_usage = self.cpu_usage[-1000:]
                    
                    time.sleep(30)  # Monitor every 30 seconds
                except Exception as e:
                    logger.error("Background monitoring error", error=str(e))
                    time.sleep(60)
        
        monitor_thread = threading.Thread(target=monitor_system, daemon=True)
        monitor_thread.start()
    
    def record_request(self, method: str, endpoint: str, status_code: int, duration: float):
        """Record request metrics"""
        self.request_count += 1
        self.response_times.append(duration)
        
        # Update Prometheus metrics
        self.request_counter.labels(
            method=method,
            endpoint=endpoint,
            status=str(status_code)
        ).inc()
        
        self.request_duration.labels(
            method=method,
            endpoint=endpoint
        ).observe(duration)
        
        # Keep only last 1000 response times
        if len(self.response_times) > 1000:
            self.response_times = self.response_times[-1000:]
    
    def record_prediction(self, model_type: str, crop_type: str, accuracy: Optional[float] = None):
        """Record prediction metrics"""
        self.prediction_counter.labels(
            model_type=model_type,
            crop_type=crop_type
        ).inc()
        
        if accuracy is not None:
            self.prediction_accuracy.labels(model_type=model_type).observe(accuracy)
    
    def record_error(self, error_type: str, endpoint: str):
        """Record error metrics"""
        self.error_count += 1
        self.error_counter.labels(
            error_type=error_type,
            endpoint=endpoint
        ).inc()
    
    def get_metrics_summary(self) -> Dict[str, Any]:
        """Get comprehensive metrics summary"""
        current_time = time.time()
        uptime = current_time - self.start_time
        
        avg_response_time = sum(self.response_times) / len(self.response_times) if self.response_times else 0
        
        return {
            'uptime_seconds': uptime,
            'uptime_human': str(timedelta(seconds=int(uptime))),
            'total_requests': self.request_count,
            'total_errors': self.error_count,
            'error_rate': self.error_count / max(self.request_count, 1),
            'average_response_time': avg_response_time,
            'active_connections': self.active_connections,
            'memory_usage': self.memory_usage[-1] if self.memory_usage else {},
            'cpu_usage': self.cpu_usage[-1] if self.cpu_usage else {},
            'timestamp': datetime.utcnow().isoformat()
        }
    
    def get_prometheus_metrics(self) -> str:
        """Get Prometheus metrics in text format"""
        return generate_latest(self.registry).decode('utf-8')


class AnalyticsEngine:
    """Analytics engine for business metrics"""
    
    def __init__(self, redis_client: Optional[redis.Redis] = None):
        self.redis_client = redis_client
        self.daily_stats = {}
        self.user_behavior = {}
    
    def track_user_action(self, user_id: str, action: str, metadata: Dict[str, Any] = None):
        """Track user actions for analytics"""
        try:
            timestamp = datetime.utcnow()
            action_data = {
                'user_id': user_id,
                'action': action,
                'timestamp': timestamp.isoformat(),
                'metadata': metadata or {}
            }
            
            # Store in Redis if available
            if self.redis_client:
                key = f"user_action:{user_id}:{timestamp.strftime('%Y%m%d')}"
                self.redis_client.lpush(key, json.dumps(action_data))
                self.redis_client.expire(key, 86400 * 30)  # Keep for 30 days
            
            # Store in memory
            if user_id not in self.user_behavior:
                self.user_behavior[user_id] = []
            self.user_behavior[user_id].append(action_data)
            
            logger.info("User action tracked", user_id=user_id, action=action)
            
        except Exception as e:
            logger.error("Failed to track user action", error=str(e))
    
    def track_prediction_usage(self, user_id: str, crop_type: str, model_used: str, 
                             prediction_result: float, confidence: float):
        """Track prediction usage for analytics"""
        try:
            prediction_data = {
                'user_id': user_id,
                'crop_type': crop_type,
                'model_used': model_used,
                'prediction_result': prediction_result,
                'confidence': confidence,
                'timestamp': datetime.utcnow().isoformat()
            }
            
            # Store in Redis
            if self.redis_client:
                key = f"prediction:{datetime.utcnow().strftime('%Y%m%d')}"
                self.redis_client.lpush(key, json.dumps(prediction_data))
                self.redis_client.expire(key, 86400 * 365)  # Keep for 1 year
            
            logger.info("Prediction usage tracked", **prediction_data)
            
        except Exception as e:
            logger.error("Failed to track prediction usage", error=str(e))
    
    def get_daily_stats(self, date: Optional[str] = None) -> Dict[str, Any]:
        """Get daily statistics"""
        if not date:
            date = datetime.utcnow().strftime('%Y%m%d')
        
        try:
            stats = {
                'date': date,
                'total_predictions': 0,
                'unique_users': 0,
                'top_crops': {},
                'model_usage': {},
                'average_confidence': 0,
                'prediction_distribution': {}
            }
            
            if self.redis_client:
                # Get predictions for the day
                prediction_key = f"prediction:{date}"
                predictions = self.redis_client.lrange(prediction_key, 0, -1)
                
                confidences = []
                users = set()
                
                for prediction_json in predictions:
                    prediction = json.loads(prediction_json)
                    stats['total_predictions'] += 1
                    users.add(prediction['user_id'])
                    
                    # Track crop usage
                    crop = prediction['crop_type']
                    stats['top_crops'][crop] = stats['top_crops'].get(crop, 0) + 1
                    
                    # Track model usage
                    model = prediction['model_used']
                    stats['model_usage'][model] = stats['model_usage'].get(model, 0) + 1
                    
                    # Track confidence
                    confidences.append(prediction['confidence'])
                
                stats['unique_users'] = len(users)
                stats['average_confidence'] = sum(confidences) / len(confidences) if confidences else 0
            
            return stats
            
        except Exception as e:
            logger.error("Failed to get daily stats", error=str(e))
            return {}
    
    def get_user_insights(self, user_id: str) -> Dict[str, Any]:
        """Get insights for a specific user"""
        try:
            insights = {
                'user_id': user_id,
                'total_predictions': 0,
                'favorite_crops': {},
                'model_preferences': {},
                'average_confidence': 0,
                'prediction_trends': []
            }
            
            if self.redis_client:
                # Get user's recent predictions
                pattern = f"prediction:*"
                keys = self.redis_client.keys(pattern)
                
                user_predictions = []
                confidences = []
                
                for key in keys:
                    predictions = self.redis_client.lrange(key, 0, -1)
                    for prediction_json in predictions:
                        prediction = json.loads(prediction_json)
                        if prediction['user_id'] == user_id:
                            user_predictions.append(prediction)
                            confidences.append(prediction['confidence'])
                
                insights['total_predictions'] = len(user_predictions)
                
                # Analyze crop preferences
                for prediction in user_predictions:
                    crop = prediction['crop_type']
                    insights['favorite_crops'][crop] = insights['favorite_crops'].get(crop, 0) + 1
                    
                    model = prediction['model_used']
                    insights['model_preferences'][model] = insights['model_preferences'].get(model, 0) + 1
                
                insights['average_confidence'] = sum(confidences) / len(confidences) if confidences else 0
                
                # Sort by frequency
                insights['favorite_crops'] = dict(sorted(
                    insights['favorite_crops'].items(), 
                    key=lambda x: x[1], reverse=True
                ))
                insights['model_preferences'] = dict(sorted(
                    insights['model_preferences'].items(), 
                    key=lambda x: x[1], reverse=True
                ))
            
            return insights
            
        except Exception as e:
            logger.error("Failed to get user insights", error=str(e))
            return {}


# Decorators for monitoring
def monitor_performance(monitor: PerformanceMonitor):
    """Decorator to monitor function performance"""
    def decorator(f: Callable) -> Callable:
        @wraps(f)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = f(*args, **kwargs)
                duration = time.time() - start_time
                
                # Record metrics
                endpoint = f.__name__
                method = getattr(request, 'method', 'UNKNOWN') if request else 'UNKNOWN'
                monitor.record_request(method, endpoint, 200, duration)
                
                return result
            except Exception as e:
                duration = time.time() - start_time
                endpoint = f.__name__
                method = getattr(request, 'method', 'UNKNOWN') if request else 'UNKNOWN'
                
                monitor.record_request(method, endpoint, 500, duration)
                monitor.record_error(type(e).__name__, endpoint)
                
                logger.error("Function execution error", 
                           function=f.__name__, 
                           error=str(e), 
                           duration=duration)
                raise
        
        return wrapper
    return decorator


def track_prediction(analytics: AnalyticsEngine):
    """Decorator to track prediction usage"""
    def decorator(f: Callable) -> Callable:
        @wraps(f)
        def wrapper(*args, **kwargs):
            try:
                result = f(*args, **kwargs)
                
                # Extract prediction data from result
                if isinstance(result, dict) and 'predicted_yield' in result:
                    user_id = getattr(request, 'user_id', 'anonymous')
                    crop_type = kwargs.get('crop', 'unknown')
                    model_used = result.get('model_used', 'unknown')
                    prediction_result = result.get('predicted_yield', 0)
                    confidence = result.get('confidence', 0)
                    
                    analytics.track_prediction_usage(
                        user_id, crop_type, model_used, prediction_result, confidence
                    )
                
                return result
            except Exception as e:
                logger.error("Prediction tracking error", error=str(e))
                return f(*args, **kwargs)
        
        return wrapper
    return decorator


def log_request():
    """Decorator to log HTTP requests"""
    def decorator(f: Callable) -> Callable:
        @wraps(f)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            
            # Log request start
            logger.info("Request started",
                       method=request.method,
                       path=request.path,
                       remote_addr=request.remote_addr,
                       user_agent=request.headers.get('User-Agent', 'Unknown'))
            
            try:
                result = f(*args, **kwargs)
                duration = time.time() - start_time
                
                # Log request completion
                status_code = result[1] if isinstance(result, tuple) else 200
                logger.info("Request completed",
                           method=request.method,
                           path=request.path,
                           status_code=status_code,
                           duration=duration)
                
                return result
            except Exception as e:
                duration = time.time() - start_time
                logger.error("Request failed",
                           method=request.method,
                           path=request.path,
                           error=str(e),
                           duration=duration)
                raise
        
        return wrapper
    return decorator


# Health check functions
def check_system_health() -> Dict[str, Any]:
    """Check system health status"""
    try:
        # Memory check
        memory = psutil.virtual_memory()
        memory_healthy = memory.percent < 90
        
        # CPU check
        cpu_percent = psutil.cpu_percent(interval=1)
        cpu_healthy = cpu_percent < 90
        
        # Disk check
        disk = psutil.disk_usage('/')
        disk_healthy = disk.percent < 90
        
        # Overall health
        overall_healthy = memory_healthy and cpu_healthy and disk_healthy
        
        return {
            'status': 'healthy' if overall_healthy else 'unhealthy',
            'timestamp': datetime.utcnow().isoformat(),
            'checks': {
                'memory': {
                    'status': 'healthy' if memory_healthy else 'unhealthy',
                    'usage_percent': memory.percent,
                    'available_gb': memory.available / (1024**3)
                },
                'cpu': {
                    'status': 'healthy' if cpu_healthy else 'unhealthy',
                    'usage_percent': cpu_percent
                },
                'disk': {
                    'status': 'healthy' if disk_healthy else 'unhealthy',
                    'usage_percent': disk.percent,
                    'free_gb': disk.free / (1024**3)
                }
            }
        }
    except Exception as e:
        logger.error("Health check failed", error=str(e))
        return {
            'status': 'unhealthy',
            'timestamp': datetime.utcnow().isoformat(),
            'error': str(e)
        }


# Initialize global instances
performance_monitor = PerformanceMonitor()
analytics_engine = AnalyticsEngine()

if __name__ == "__main__":
    # Example usage
    monitor = PerformanceMonitor()
    analytics = AnalyticsEngine()
    
    # Test monitoring
    monitor.record_request('GET', '/api/test', 200, 0.1)
    monitor.record_prediction('Random Forest', 'Rice', 0.85)
    
    # Test analytics
    analytics.track_user_action('user123', 'prediction', {'crop': 'Rice'})
    analytics.track_prediction_usage('user123', 'Rice', 'Random Forest', 2.5, 0.85)
    
    # Get metrics
    metrics = monitor.get_metrics_summary()
    print(f"Metrics: {json.dumps(metrics, indent=2)}")
    
    # Health check
    health = check_system_health()
    print(f"Health: {json.dumps(health, indent=2)}")
