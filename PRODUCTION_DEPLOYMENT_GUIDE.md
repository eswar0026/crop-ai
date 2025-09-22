# 🚀 CropAI Production Deployment Guide

## Overview
This guide covers deploying the CropAI platform to production with camera integration, monitoring, and scaling considerations.

## 📋 Prerequisites

### System Requirements
- **CPU**: 4+ cores (8+ recommended for production)
- **RAM**: 8GB+ (16GB+ recommended)
- **Storage**: 50GB+ SSD
- **GPU**: Optional but recommended for faster inference
- **OS**: Ubuntu 20.04+ / CentOS 8+ / Windows Server 2019+

### Software Requirements
- Python 3.8+
- Docker & Docker Compose
- Nginx (for reverse proxy)
- Redis (for caching and rate limiting)
- PostgreSQL (for production database)

## 🐳 Docker Deployment

### 1. Create Production Dockerfile

```dockerfile
# Dockerfile.prod
FROM python:3.9-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    libgcc-s1 \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create non-root user
RUN useradd -m -u 1000 cropai && chown -R cropai:cropai /app
USER cropai

# Expose port
EXPOSE 5000

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:5000/health || exit 1

# Run application
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "4", "--timeout", "120", "app:app"]
```

### 2. Create Production Docker Compose

```yaml
# docker-compose.prod.yml
version: '3.8'

services:
  cropai:
    build:
      context: .
      dockerfile: Dockerfile.prod
    ports:
      - "5000:5000"
    environment:
      - FLASK_ENV=production
      - REDIS_URL=redis://redis:6379/0
      - DATABASE_URL=postgresql://cropai:password@postgres:5432/cropai
      - ENCRYPTION_KEY=${ENCRYPTION_KEY}
    volumes:
      - ./models:/app/models
      - ./logs:/app/logs
    depends_on:
      - redis
      - postgres
    restart: unless-stopped
    deploy:
      resources:
        limits:
          memory: 4G
        reservations:
          memory: 2G

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    restart: unless-stopped
    command: redis-server --appendonly yes

  postgres:
    image: postgres:13
    environment:
      - POSTGRES_DB=cropai
      - POSTGRES_USER=cropai
      - POSTGRES_PASSWORD=password
    volumes:
      - postgres_data:/var/lib/postgresql/data
    restart: unless-stopped

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - cropai
    restart: unless-stopped

volumes:
  redis_data:
  postgres_data:
```

### 3. Production Nginx Configuration

```nginx
# nginx.conf
events {
    worker_connections 1024;
}

http {
    upstream cropai {
        server cropai:5000;
    }

    # Rate limiting
    limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;
    limit_req_zone $binary_remote_addr zone=vision:10m rate=5r/s;

    server {
        listen 80;
        server_name your-domain.com;
        return 301 https://$server_name$request_uri;
    }

    server {
        listen 443 ssl http2;
        server_name your-domain.com;

        # SSL configuration
        ssl_certificate /etc/nginx/ssl/cert.pem;
        ssl_certificate_key /etc/nginx/ssl/key.pem;
        ssl_protocols TLSv1.2 TLSv1.3;
        ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512;

        # Security headers
        add_header X-Frame-Options DENY;
        add_header X-Content-Type-Options nosniff;
        add_header X-XSS-Protection "1; mode=block";

        # Client max body size for image uploads
        client_max_body_size 16M;

        # API endpoints with rate limiting
        location /api/vision/ {
            limit_req zone=vision burst=10 nodelay;
            proxy_pass http://cropai;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            proxy_read_timeout 120s;
        }

        location /api/ {
            limit_req zone=api burst=20 nodelay;
            proxy_pass http://cropai;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        # Static files
        location /static/ {
            proxy_pass http://cropai;
            expires 1y;
            add_header Cache-Control "public, immutable";
        }

        # Main application
        location / {
            proxy_pass http://cropai;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }
    }
}
```

## 🔧 Environment Configuration

### 1. Create Production Environment File

```bash
# .env.prod
FLASK_ENV=production
SECRET_KEY=your-super-secret-key-here
ENCRYPTION_KEY=your-encryption-key-here
DATABASE_URL=postgresql://cropai:password@localhost:5432/cropai
REDIS_URL=redis://localhost:6379/0
WEATHER_API_KEY=your-weather-api-key
SOIL_API_KEY=your-soil-api-key

# Model paths
MODEL_PATH=models/crop_vision_models/
TRAINED_MODELS_PATH=models/

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/app.log

# Monitoring
ENABLE_MONITORING=true
MONITORING_INTERVAL=300

# Security
MAX_CONTENT_LENGTH=16777216  # 16MB
RATE_LIMIT_STORAGE_URL=redis://localhost:6379/1
```

### 2. Production Requirements

```txt
# requirements.prod.txt
Flask==2.3.3
gunicorn==21.2.0
redis==4.6.0
psycopg2-binary==2.9.7
opencv-python==4.8.1.78
Pillow==10.0.1
tensorflow==2.13.0
numpy==1.24.3
pandas==2.0.3
scikit-learn==1.3.0
flask-limiter==3.5.0
flask-cors==4.0.0
requests==2.31.0
python-dotenv==1.0.0
```

## 📊 Monitoring and Analytics

### 1. Application Monitoring

```python
# src/production_monitoring.py
import logging
import time
from functools import wraps
from flask import request, g
import psutil
import redis

class ProductionMonitor:
    def __init__(self, redis_client):
        self.redis = redis_client
        self.logger = logging.getLogger(__name__)
    
    def track_request(self, f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            start_time = time.time()
            
            # Track request
            self.redis.incr('requests:total')
            self.redis.incr(f'requests:{request.endpoint}')
            
            try:
                result = f(*args, **kwargs)
                self.redis.incr('requests:success')
                return result
            except Exception as e:
                self.redis.incr('requests:error')
                self.logger.error(f"Request error: {str(e)}")
                raise
            finally:
                # Track response time
                response_time = time.time() - start_time
                self.redis.lpush('response_times', response_time)
                self.redis.ltrim('response_times', 0, 999)  # Keep last 1000
                
                # Track system metrics
                self.track_system_metrics()
        
        return decorated_function
    
    def track_system_metrics(self):
        """Track system performance metrics"""
        cpu_percent = psutil.cpu_percent()
        memory_percent = psutil.virtual_memory().percent
        disk_percent = psutil.disk_usage('/').percent
        
        self.redis.hset('system_metrics', mapping={
            'cpu_percent': cpu_percent,
            'memory_percent': memory_percent,
            'disk_percent': disk_percent,
            'timestamp': time.time()
        })
    
    def get_metrics(self):
        """Get current metrics"""
        return {
            'requests_total': int(self.redis.get('requests:total') or 0),
            'requests_success': int(self.redis.get('requests:success') or 0),
            'requests_error': int(self.redis.get('requests:error') or 0),
            'response_times': [float(x) for x in self.redis.lrange('response_times', 0, -1)],
            'system_metrics': self.redis.hgetall('system_metrics')
        }
```

### 2. Health Check Endpoint

```python
# Add to app.py
@app.route('/health')
def health_check():
    """Comprehensive health check"""
    try:
        # Check database
        db_status = "healthy" if check_database() else "unhealthy"
        
        # Check Redis
        redis_status = "healthy" if check_redis() else "unhealthy"
        
        # Check models
        models_status = "healthy" if check_models() else "unhealthy"
        
        # Get system metrics
        cpu_percent = psutil.cpu_percent()
        memory_percent = psutil.virtual_memory().percent
        
        overall_status = "healthy" if all([
            db_status == "healthy",
            redis_status == "healthy",
            models_status == "healthy",
            cpu_percent < 90,
            memory_percent < 90
        ]) else "unhealthy"
        
        return jsonify({
            "status": overall_status,
            "timestamp": datetime.utcnow().isoformat(),
            "services": {
                "database": db_status,
                "redis": redis_status,
                "models": models_status
            },
            "system": {
                "cpu_percent": cpu_percent,
                "memory_percent": memory_percent
            }
        }), 200 if overall_status == "healthy" else 503
        
    except Exception as e:
        return jsonify({
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat()
        }), 503
```

## 🚀 Deployment Steps

### 1. Prepare Production Environment

```bash
# Clone repository
git clone https://github.com/your-org/cropai.git
cd cropai

# Create production environment
python -m venv venv_prod
source venv_prod/bin/activate  # On Windows: venv_prod\Scripts\activate

# Install production dependencies
pip install -r requirements.prod.txt

# Set environment variables
cp .env.prod .env
# Edit .env with your production values
```

### 2. Train Models (Optional)

```bash
# Create sample dataset structure
python train_vision_models.py --create_sample --data_dir data/vision_training

# Add your real crop images to the dataset directories
# data/vision_training/crops/
# data/vision_training/health/
# data/vision_training/pests/
# data/vision_training/diseases/

# Train models
python train_vision_models.py --train_all --data_dir data/vision_training --epochs 50
```

### 3. Deploy with Docker

```bash
# Build and start services
docker-compose -f docker-compose.prod.yml up -d

# Check logs
docker-compose -f docker-compose.prod.yml logs -f

# Scale application
docker-compose -f docker-compose.prod.yml up -d --scale cropai=3
```

### 4. SSL Certificate Setup

```bash
# Using Let's Encrypt
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com

# Or use your own certificates
# Place cert.pem and key.pem in ./ssl/ directory
```

## 📈 Performance Optimization

### 1. Model Optimization

```python
# src/model_optimization.py
import tensorflow as tf
from tensorflow.keras.models import load_model

def optimize_model_for_production(model_path: str, output_path: str):
    """Optimize model for production deployment"""
    
    # Load model
    model = load_model(model_path)
    
    # Convert to TensorFlow Lite for mobile deployment
    converter = tf.lite.TFLiteConverter.from_keras_model(model)
    converter.optimizations = [tf.lite.Optimize.DEFAULT]
    tflite_model = converter.convert()
    
    with open(output_path, 'wb') as f:
        f.write(tflite_model)
    
    # Quantize model for smaller size
    converter = tf.lite.TFLiteConverter.from_keras_model(model)
    converter.optimizations = [tf.lite.Optimize.DEFAULT]
    converter.target_spec.supported_types = [tf.float16]
    quantized_model = converter.convert()
    
    with open(output_path.replace('.tflite', '_quantized.tflite'), 'wb') as f:
        f.write(quantized_model)
```

### 2. Caching Strategy

```python
# src/caching.py
import redis
import json
import hashlib
from functools import wraps

class CacheManager:
    def __init__(self, redis_client, default_ttl=3600):
        self.redis = redis_client
        self.default_ttl = default_ttl
    
    def cache_result(self, ttl=None):
        def decorator(f):
            @wraps(f)
            def decorated_function(*args, **kwargs):
                # Create cache key
                cache_key = f"{f.__name__}:{hashlib.md5(str(args).encode()).hexdigest()}"
                
                # Try to get from cache
                cached_result = self.redis.get(cache_key)
                if cached_result:
                    return json.loads(cached_result)
                
                # Execute function and cache result
                result = f(*args, **kwargs)
                self.redis.setex(
                    cache_key, 
                    ttl or self.default_ttl, 
                    json.dumps(result, default=str)
                )
                
                return result
            return decorated_function
        return decorator
```

## 🔒 Security Considerations

### 1. API Security

```python
# src/security.py
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import redis

# Rate limiting
limiter = Limiter(
    app,
    key_func=get_remote_address,
    storage_uri="redis://localhost:6379/1",
    default_limits=["1000 per hour", "100 per minute"]
)

# API key authentication
def require_api_key(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        api_key = request.headers.get('X-API-Key')
        if not api_key or not validate_api_key(api_key):
            return jsonify({'error': 'Invalid API key'}), 401
        return f(*args, **kwargs)
    return decorated_function
```

### 2. Input Validation

```python
# src/validation.py
from marshmallow import Schema, fields, validate

class ImageUploadSchema(Schema):
    image = fields.Raw(required=True, validate=validate.Length(max=16777216))  # 16MB max
    enhance_image = fields.Boolean(missing=True)
    analyze_regions = fields.Boolean(missing=False)

def validate_image_upload(data):
    schema = ImageUploadSchema()
    return schema.load(data)
```

## 📱 Mobile App Integration

### 1. Progressive Web App (PWA)

```javascript
// static/js/pwa.js
if ('serviceWorker' in navigator) {
    navigator.serviceWorker.register('/sw.js')
        .then(registration => console.log('SW registered'))
        .catch(error => console.log('SW registration failed'));
}

// Offline functionality
self.addEventListener('fetch', event => {
    if (event.request.url.includes('/api/vision/')) {
        event.respondWith(
            caches.match(event.request)
                .then(response => response || fetch(event.request))
        );
    }
});
```

### 2. Mobile Camera API

```javascript
// static/js/mobile-camera.js
class MobileCamera {
    async capturePhoto() {
        const stream = await navigator.mediaDevices.getUserMedia({
            video: { facingMode: 'environment' }
        });
        
        const video = document.createElement('video');
        video.srcObject = stream;
        video.play();
        
        // Capture photo
        const canvas = document.createElement('canvas');
        const context = canvas.getContext('2d');
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        context.drawImage(video, 0, 0);
        
        return canvas.toBlob();
    }
}
```

## 🚨 Troubleshooting

### Common Issues

1. **Model Loading Errors**
   ```bash
   # Check model files exist
   ls -la models/crop_vision_models/
   
   # Verify model integrity
   python -c "import tensorflow as tf; tf.keras.models.load_model('models/crop_vision_models/crop_classifier.h5')"
   ```

2. **Memory Issues**
   ```bash
   # Monitor memory usage
   docker stats
   
   # Increase memory limits
   # In docker-compose.prod.yml
   deploy:
     resources:
       limits:
         memory: 8G
   ```

3. **Performance Issues**
   ```bash
   # Enable GPU support
   # In Dockerfile.prod
   ENV TF_FORCE_GPU_ALLOW_GROWTH=true
   
   # Use optimized models
   python src/model_optimization.py
   ```

## 📊 Monitoring Dashboard

### 1. Create Monitoring Dashboard

```python
# src/monitoring_dashboard.py
from flask import Blueprint, render_template, jsonify
import psutil
import redis

monitoring_bp = Blueprint('monitoring', __name__)

@monitoring_bp.route('/dashboard')
def dashboard():
    """Monitoring dashboard"""
    return render_template('monitoring_dashboard.html')

@monitoring_bp.route('/api/metrics')
def get_metrics():
    """Get real-time metrics"""
    r = redis.Redis(host='localhost', port=6379, db=0)
    
    return jsonify({
        'cpu_percent': psutil.cpu_percent(),
        'memory_percent': psutil.virtual_memory().percent,
        'disk_percent': psutil.disk_usage('/').percent,
        'requests_total': int(r.get('requests:total') or 0),
        'active_connections': len(psutil.net_connections()),
        'uptime': time.time() - psutil.boot_time()
    })
```

## 🎯 Production Checklist

- [ ] SSL certificates configured
- [ ] Environment variables set
- [ ] Database migrations applied
- [ ] Models trained and optimized
- [ ] Monitoring configured
- [ ] Backup strategy implemented
- [ ] Security headers configured
- [ ] Rate limiting enabled
- [ ] Logging configured
- [ ] Health checks working
- [ ] Performance testing completed
- [ ] Documentation updated

## 📞 Support

For production support and issues:
- **Email**: support@cropai.com
- **Documentation**: https://docs.cropai.com
- **Status Page**: https://status.cropai.com
- **GitHub Issues**: https://github.com/your-org/cropai/issues

---

**Note**: This guide assumes a Linux production environment. Adjust commands and paths for your specific OS and infrastructure setup.
