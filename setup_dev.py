#!/usr/bin/env python3
"""
Development setup script for CropAI
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def run_command(command: str, description: str) -> bool:
    """Run a command and return success status"""
    logger.info(f"Running: {description}")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        logger.info(f"✓ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"✗ {description} failed: {e.stderr}")
        return False

def create_directories():
    """Create necessary directories"""
    directories = [
        'logs',
        'data',
        'models',
        'translations',
        'tests',
        'docs',
        'static/css',
        'static/js',
        'mobile/icons',
        'ssl'
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        logger.info(f"Created directory: {directory}")

def install_dependencies():
    """Install Python dependencies"""
    commands = [
        ("pip install --upgrade pip", "Upgrading pip"),
        ("pip install -r requirements.txt", "Installing dependencies"),
        ("pip install pytest pytest-cov pytest-mock", "Installing test dependencies"),
        ("pip install black flake8 mypy", "Installing development tools")
    ]
    
    for command, description in commands:
        if not run_command(command, description):
            return False
    return True

def setup_pre_commit():
    """Setup pre-commit hooks"""
    if not run_command("pre-commit install", "Installing pre-commit hooks"):
        logger.warning("Pre-commit installation failed, continuing without it")
    return True

def setup_git_hooks():
    """Setup Git hooks"""
    hooks_dir = Path('.git/hooks')
    if hooks_dir.exists():
        # Create pre-commit hook
        pre_commit_hook = hooks_dir / 'pre-commit'
        pre_commit_content = '''#!/bin/bash
# Run tests before commit
echo "Running tests..."
python -m pytest tests/ -v --tb=short
if [ $? -ne 0 ]; then
    echo "Tests failed. Commit aborted."
    exit 1
fi

# Run linting
echo "Running linting..."
python -m flake8 src/ tests/
if [ $? -ne 0 ]; then
    echo "Linting failed. Commit aborted."
    exit 1
fi

echo "All checks passed!"
'''
        pre_commit_hook.write_text(pre_commit_content)
        pre_commit_hook.chmod(0o755)
        logger.info("Created pre-commit Git hook")

def create_env_file():
    """Create .env file from template"""
    env_file = Path('.env')
    if not env_file.exists():
        env_template = '''# CropAI Environment Configuration

# Flask Configuration
FLASK_ENV=development
FLASK_DEBUG=True
FLASK_HOST=0.0.0.0
FLASK_PORT=5000

# Security
SECRET_KEY=your-secret-key-change-in-production
JWT_SECRET=your-jwt-secret-change-in-production
ENCRYPTION_KEY=your-encryption-key-change-in-production

# Database
DATABASE_URL=sqlite:///cropai.db
DB_POOL_SIZE=10
DB_MAX_OVERFLOW=20

# Redis
REDIS_URL=redis://localhost:6379
REDIS_DB=0

# Weather API
OPENWEATHER_API_KEY=your-openweather-api-key

# ML Configuration
HYPERPARAMETER_OPTIMIZATION=True
ENSEMBLE_ENABLED=True
DEEP_LEARNING_ENABLED=True
CV_FOLDS=5
TEST_SIZE=0.2

# API Configuration
RATE_LIMIT_PER_HOUR=1000
RATE_LIMIT_PER_MINUTE=100
PREDICTION_RATE_LIMIT=10

# Monitoring
PROMETHEUS_ENABLED=True
LOG_LEVEL=INFO
HEALTH_CHECK_INTERVAL=30

# Feature Flags
FEATURE_ADVANCED_ML=True
FEATURE_UNCERTAINTY=True
FEATURE_REAL_TIME_ANALYTICS=True
FEATURE_MULTI_LANGUAGE=True
FEATURE_MOBILE_PWA=True
FEATURE_WEATHER_INTEGRATION=True
FEATURE_SOIL_DATA=True
FEATURE_RECOMMENDATION_ENGINE=True
'''
        env_file.write_text(env_template)
        logger.info("Created .env file")

def train_models():
    """Train initial models"""
    logger.info("Training initial models...")
    if run_command("python src/ml_models.py", "Training ML models"):
        logger.info("✓ Models trained successfully")
        return True
    else:
        logger.warning("✗ Model training failed")
        return False

def run_tests():
    """Run initial tests"""
    logger.info("Running initial tests...")
    if run_command("python -m pytest tests/ -v", "Running tests"):
        logger.info("✓ All tests passed")
        return True
    else:
        logger.warning("✗ Some tests failed")
        return False

def create_docker_files():
    """Create Docker configuration files"""
    # Create .dockerignore
    dockerignore_content = '''__pycache__
*.pyc
*.pyo
*.pyd
.Python
env
pip-log.txt
pip-delete-this-directory.txt
.tox
.coverage
.coverage.*
.cache
nosetests.xml
coverage.xml
*.cover
*.log
.git
.mypy_cache
.pytest_cache
.hypothesis
.DS_Store
.vscode
.idea
*.swp
*.swo
*~
'''
    Path('.dockerignore').write_text(dockerignore_content)
    
    # Create docker-compose.dev.yml
    docker_compose_dev = '''version: '3.8'

services:
  cropai-dev:
    build: .
    ports:
      - "5000:5000"
    environment:
      - FLASK_ENV=development
      - FLASK_DEBUG=True
    volumes:
      - .:/app
      - ./models:/app/models
      - ./data:/app/data
      - ./logs:/app/logs
    depends_on:
      - redis-dev
    command: python app.py

  redis-dev:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_dev_data:/data

volumes:
  redis_dev_data:
'''
    Path('docker-compose.dev.yml').write_text(docker_compose_dev)
    
    logger.info("Created Docker configuration files")

def create_scripts():
    """Create utility scripts"""
    scripts_dir = Path('scripts')
    scripts_dir.mkdir(exist_ok=True)
    
    # Create start_dev.sh
    start_dev_script = '''#!/bin/bash
# Start development server

echo "Starting CropAI development server..."

# Check if virtual environment is activated
if [[ "$VIRTUAL_ENV" == "" ]]; then
    echo "Warning: Virtual environment not activated"
    echo "Consider running: source venv/bin/activate"
fi

# Start Redis if not running
if ! pgrep -x "redis-server" > /dev/null; then
    echo "Starting Redis..."
    redis-server --daemonize yes
fi

# Start the application
python app.py
'''
    (scripts_dir / 'start_dev.sh').write_text(start_dev_script)
    (scripts_dir / 'start_dev.sh').chmod(0o755)
    
    # Create test.sh
    test_script = '''#!/bin/bash
# Run tests

echo "Running CropAI tests..."

# Run unit tests
echo "Running unit tests..."
python -m pytest tests/ -v --tb=short

# Run linting
echo "Running linting..."
python -m flake8 src/ tests/

# Run type checking
echo "Running type checking..."
python -m mypy src/

echo "All checks completed!"
'''
    (scripts_dir / 'test.sh').write_text(test_script)
    (scripts_dir / 'test.sh').chmod(0o755)
    
    # Create train_models.sh
    train_script = '''#!/bin/bash
# Train ML models

echo "Training CropAI ML models..."

python src/ml_models.py

echo "Model training completed!"
'''
    (scripts_dir / 'train_models.sh').write_text(train_script)
    (scripts_dir / 'train_models.sh').chmod(0o755)
    
    logger.info("Created utility scripts")

def main():
    """Main setup function"""
    logger.info("Setting up CropAI development environment...")
    
    steps = [
        ("Creating directories", create_directories),
        ("Installing dependencies", install_dependencies),
        ("Creating .env file", create_env_file),
        ("Setting up Git hooks", setup_git_hooks),
        ("Creating Docker files", create_docker_files),
        ("Creating utility scripts", create_scripts),
        ("Training initial models", train_models),
        ("Running initial tests", run_tests)
    ]
    
    failed_steps = []
    
    for step_name, step_func in steps:
        logger.info(f"\n--- {step_name} ---")
        try:
            if not step_func():
                failed_steps.append(step_name)
        except Exception as e:
            logger.error(f"Error in {step_name}: {e}")
            failed_steps.append(step_name)
    
    logger.info("\n" + "="*50)
    logger.info("SETUP COMPLETE")
    logger.info("="*50)
    
    if failed_steps:
        logger.warning(f"Some steps failed: {', '.join(failed_steps)}")
        logger.info("You may need to run these steps manually")
    else:
        logger.info("✓ All setup steps completed successfully!")
    
    logger.info("\nNext steps:")
    logger.info("1. Update .env file with your API keys")
    logger.info("2. Start Redis server: redis-server")
    logger.info("3. Run the application: python app.py")
    logger.info("4. Visit http://localhost:5000")
    logger.info("5. API docs available at http://localhost:5000/api/docs/")
    
    logger.info("\nDevelopment commands:")
    logger.info("- Run tests: python -m pytest tests/ -v")
    logger.info("- Run linting: python -m flake8 src/ tests/")
    logger.info("- Train models: python src/ml_models.py")
    logger.info("- Start dev server: python app.py")

if __name__ == "__main__":
    main()
