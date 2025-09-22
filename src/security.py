"""
Security module for CropAI application
"""

import os
import hashlib
import secrets
import jwt
import bcrypt
from datetime import datetime, timedelta
from typing import Dict, Optional, Any, List
from functools import wraps
import logging
import re
from flask import request, jsonify, current_app
import redis
from cryptography.fernet import Fernet

logger = logging.getLogger(__name__)

class SecurityManager:
    """Comprehensive security manager for the application"""
    
    def __init__(self, secret_key: Optional[str] = None):
        self.secret_key = secret_key or os.getenv('SECRET_KEY', secrets.token_hex(32))
        self.jwt_secret = os.getenv('JWT_SECRET', self.secret_key)
        self.redis_client = None
        self._init_redis()
        self._init_encryption()
    
    def _init_redis(self) -> None:
        """Initialize Redis connection for session management"""
        try:
            redis_url = os.getenv('REDIS_URL', 'redis://localhost:6379')
            self.redis_client = redis.from_url(redis_url, decode_responses=True)
            self.redis_client.ping()
            logger.info("Redis connection established")
        except Exception as e:
            logger.warning(f"Redis connection failed: {str(e)}")
            self.redis_client = None
    
    def _init_encryption(self) -> None:
        """Initialize encryption for sensitive data"""
        try:
            encryption_key = os.getenv('ENCRYPTION_KEY')
            if encryption_key:
                self.cipher = Fernet(encryption_key.encode())
            else:
                # Generate new key for development
                key = Fernet.generate_key()
                self.cipher = Fernet(key)
                logger.warning("Generated new encryption key. Set ENCRYPTION_KEY environment variable for production.")
        except Exception as e:
            logger.error(f"Encryption initialization failed: {str(e)}")
            self.cipher = None
    
    def hash_password(self, password: str) -> str:
        """Hash password using bcrypt"""
        try:
            salt = bcrypt.gensalt()
            hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
            return hashed.decode('utf-8')
        except Exception as e:
            logger.error(f"Password hashing failed: {str(e)}")
            raise
    
    def verify_password(self, password: str, hashed_password: str) -> bool:
        """Verify password against hash"""
        try:
            return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))
        except Exception as e:
            logger.error(f"Password verification failed: {str(e)}")
            return False
    
    def generate_token(self, user_id: str, expires_in: int = 3600) -> str:
        """Generate JWT token"""
        try:
            payload = {
                'user_id': user_id,
                'exp': datetime.utcnow() + timedelta(seconds=expires_in),
                'iat': datetime.utcnow(),
                'jti': secrets.token_hex(16)  # JWT ID for token revocation
            }
            token = jwt.encode(payload, self.jwt_secret, algorithm='HS256')
            return token
        except Exception as e:
            logger.error(f"Token generation failed: {str(e)}")
            raise
    
    def verify_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Verify JWT token"""
        try:
            payload = jwt.decode(token, self.jwt_secret, algorithms=['HS256'])
            
            # Check if token is blacklisted
            if self.is_token_blacklisted(token):
                return None
            
            return payload
        except jwt.ExpiredSignatureError:
            logger.warning("Token has expired")
            return None
        except jwt.InvalidTokenError as e:
            logger.warning(f"Invalid token: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Token verification failed: {str(e)}")
            return None
    
    def blacklist_token(self, token: str) -> bool:
        """Add token to blacklist"""
        try:
            if self.redis_client:
                # Store token in Redis with expiration
                payload = jwt.decode(token, self.jwt_secret, algorithms=['HS256'], options={"verify_exp": False})
                exp_timestamp = payload.get('exp', 0)
                current_timestamp = datetime.utcnow().timestamp()
                ttl = int(exp_timestamp - current_timestamp)
                
                if ttl > 0:
                    self.redis_client.setex(f"blacklist:{token}", ttl, "1")
                
                return True
            return False
        except Exception as e:
            logger.error(f"Token blacklisting failed: {str(e)}")
            return False
    
    def is_token_blacklisted(self, token: str) -> bool:
        """Check if token is blacklisted"""
        try:
            if self.redis_client:
                return self.redis_client.exists(f"blacklist:{token}") > 0
            return False
        except Exception as e:
            logger.error(f"Token blacklist check failed: {str(e)}")
            return False
    
    def encrypt_sensitive_data(self, data: str) -> str:
        """Encrypt sensitive data"""
        try:
            if self.cipher:
                encrypted_data = self.cipher.encrypt(data.encode())
                return encrypted_data.decode()
            else:
                logger.warning("Encryption not available, returning original data")
                return data
        except Exception as e:
            logger.error(f"Data encryption failed: {str(e)}")
            return data
    
    def decrypt_sensitive_data(self, encrypted_data: str) -> str:
        """Decrypt sensitive data"""
        try:
            if self.cipher:
                decrypted_data = self.cipher.decrypt(encrypted_data.encode())
                return decrypted_data.decode()
            else:
                logger.warning("Decryption not available, returning original data")
                return encrypted_data
        except Exception as e:
            logger.error(f"Data decryption failed: {str(e)}")
            return encrypted_data
    
    def validate_input(self, data: Dict[str, Any], rules: Dict[str, Any]) -> Dict[str, List[str]]:
        """Validate input data against rules"""
        errors = {}
        
        for field, rule in rules.items():
            field_errors = []
            value = data.get(field)
            
            # Required field check
            if rule.get('required', False) and (value is None or value == ''):
                field_errors.append(f"{field} is required")
                continue
            
            if value is not None:
                # Type validation
                expected_type = rule.get('type')
                if expected_type == 'string' and not isinstance(value, str):
                    field_errors.append(f"{field} must be a string")
                elif expected_type == 'number' and not isinstance(value, (int, float)):
                    field_errors.append(f"{field} must be a number")
                elif expected_type == 'integer' and not isinstance(value, int):
                    field_errors.append(f"{field} must be an integer")
                
                # Range validation
                if 'min' in rule and value < rule['min']:
                    field_errors.append(f"{field} must be at least {rule['min']}")
                if 'max' in rule and value > rule['max']:
                    field_errors.append(f"{field} must be at most {rule['max']}")
                
                # Pattern validation
                if 'pattern' in rule and not re.match(rule['pattern'], str(value)):
                    field_errors.append(f"{field} format is invalid")
                
                # Custom validation
                if 'validator' in rule and not rule['validator'](value):
                    field_errors.append(f"{field} validation failed")
            
            if field_errors:
                errors[field] = field_errors
        
        return errors
    
    def sanitize_input(self, data: str) -> str:
        """Sanitize input data to prevent injection attacks"""
        try:
            # Remove potentially dangerous characters
            sanitized = re.sub(r'[<>"\']', '', data)
            # Remove SQL injection patterns
            sanitized = re.sub(r'(union|select|insert|update|delete|drop|create|alter)', '', sanitized, flags=re.IGNORECASE)
            # Remove script tags
            sanitized = re.sub(r'<script.*?</script>', '', sanitized, flags=re.IGNORECASE | re.DOTALL)
            return sanitized.strip()
        except Exception as e:
            logger.error(f"Input sanitization failed: {str(e)}")
            return data
    
    def rate_limit_check(self, identifier: str, limit: int = 100, window: int = 3600) -> bool:
        """Check if request is within rate limit"""
        try:
            if self.redis_client:
                key = f"rate_limit:{identifier}"
                current_count = self.redis_client.get(key)
                
                if current_count is None:
                    self.redis_client.setex(key, window, 1)
                    return True
                elif int(current_count) < limit:
                    self.redis_client.incr(key)
                    return True
                else:
                    return False
            return True  # Allow if Redis is not available
        except Exception as e:
            logger.error(f"Rate limit check failed: {str(e)}")
            return True  # Allow on error
    
    def log_security_event(self, event_type: str, details: Dict[str, Any]) -> None:
        """Log security events"""
        try:
            log_entry = {
                'timestamp': datetime.utcnow().isoformat(),
                'event_type': event_type,
                'ip_address': request.remote_addr if request else 'unknown',
                'user_agent': request.headers.get('User-Agent') if request else 'unknown',
                'details': details
            }
            logger.warning(f"Security event: {log_entry}")
        except Exception as e:
            logger.error(f"Security event logging failed: {str(e)}")


# Input validation rules for API endpoints
VALIDATION_RULES = {
    'crop_input': {
        'crop': {'required': True, 'type': 'string', 'pattern': r'^[a-zA-Z\s]+$'},
        'year': {'required': True, 'type': 'integer', 'min': 1997, 'max': 2030},
        'season': {'required': True, 'type': 'string', 'pattern': r'^[a-zA-Z\s]+$'},
        'state': {'required': True, 'type': 'string', 'pattern': r'^[a-zA-Z\s]+$'},
        'area': {'required': True, 'type': 'number', 'min': 0.1, 'max': 1000000},
        'production': {'required': True, 'type': 'number', 'min': 0, 'max': 10000000},
        'rainfall': {'required': True, 'type': 'number', 'min': 0, 'max': 10000},
        'fertilizer': {'required': True, 'type': 'number', 'min': 0, 'max': 10000000},
        'pesticide': {'required': True, 'type': 'number', 'min': 0, 'max': 1000000}
    }
}


# Decorators for security
def require_auth(f):
    """Decorator to require authentication"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'error': 'Authorization token required'}), 401
        
        if token.startswith('Bearer '):
            token = token[7:]
        
        security_manager = SecurityManager()
        payload = security_manager.verify_token(token)
        if not payload:
            return jsonify({'error': 'Invalid or expired token'}), 401
        
        # Add user info to request context
        request.user_id = payload.get('user_id')
        return f(*args, **kwargs)
    
    return decorated_function


def rate_limit(limit: int = 100, window: int = 3600):
    """Decorator for rate limiting"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            identifier = request.remote_addr or 'unknown'
            security_manager = SecurityManager()
            
            if not security_manager.rate_limit_check(identifier, limit, window):
                security_manager.log_security_event('rate_limit_exceeded', {
                    'identifier': identifier,
                    'limit': limit,
                    'window': window
                })
                return jsonify({'error': 'Rate limit exceeded'}), 429
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def validate_input(rules: Dict[str, Any]):
    """Decorator for input validation"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            data = request.get_json() or {}
            security_manager = SecurityManager()
            
            errors = security_manager.validate_input(data, rules)
            if errors:
                return jsonify({'error': 'Validation failed', 'details': errors}), 400
            
            # Sanitize string inputs
            for field, value in data.items():
                if isinstance(value, str):
                    data[field] = security_manager.sanitize_input(value)
            
            request.validated_data = data
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def log_security_event(event_type: str):
    """Decorator to log security events"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            try:
                result = f(*args, **kwargs)
                security_manager = SecurityManager()
                security_manager.log_security_event(event_type, {
                    'endpoint': request.endpoint,
                    'method': request.method,
                    'status_code': result[1] if isinstance(result, tuple) else 200
                })
                return result
            except Exception as e:
                security_manager = SecurityManager()
                security_manager.log_security_event('error', {
                    'endpoint': request.endpoint,
                    'method': request.method,
                    'error': str(e)
                })
                raise
        return decorated_function
    return decorator


# Security middleware
class SecurityMiddleware:
    """Security middleware for Flask application"""
    
    def __init__(self, app=None):
        self.app = app
        if app:
            self.init_app(app)
    
    def init_app(self, app):
        """Initialize security middleware"""
        app.before_request(self.before_request)
        app.after_request(self.after_request)
    
    def before_request(self):
        """Security checks before request processing"""
        # Add security headers
        pass
    
    def after_request(self, response):
        """Add security headers after request processing"""
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['X-XSS-Protection'] = '1; mode=block'
        response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
        response.headers['Content-Security-Policy'] = "default-src 'self'"
        return response


# Password strength checker
def check_password_strength(password: str) -> Dict[str, Any]:
    """Check password strength"""
    score = 0
    feedback = []
    
    if len(password) < 8:
        feedback.append("Password should be at least 8 characters long")
    else:
        score += 1
    
    if not re.search(r'[a-z]', password):
        feedback.append("Password should contain lowercase letters")
    else:
        score += 1
    
    if not re.search(r'[A-Z]', password):
        feedback.append("Password should contain uppercase letters")
    else:
        score += 1
    
    if not re.search(r'\d', password):
        feedback.append("Password should contain numbers")
    else:
        score += 1
    
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        feedback.append("Password should contain special characters")
    else:
        score += 1
    
    strength_levels = ['Very Weak', 'Weak', 'Fair', 'Good', 'Strong']
    strength = strength_levels[min(score, len(strength_levels) - 1)]
    
    return {
        'score': score,
        'strength': strength,
        'feedback': feedback,
        'is_strong': score >= 4
    }


if __name__ == "__main__":
    # Example usage
    security = SecurityManager()
    
    # Test password hashing
    password = "test_password_123"
    hashed = security.hash_password(password)
    print(f"Password hashed: {hashed}")
    print(f"Password verification: {security.verify_password(password, hashed)}")
    
    # Test token generation
    token = security.generate_token("user123")
    print(f"Generated token: {token}")
    
    # Test token verification
    payload = security.verify_token(token)
    print(f"Token payload: {payload}")
    
    # Test password strength
    strength = check_password_strength("MyStr0ng!Pass")
    print(f"Password strength: {strength}")
