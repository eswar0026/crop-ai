#!/usr/bin/env python3
"""
CropAI Quick Start Training Script
Creates sample data and trains basic models for immediate testing
"""

import os
import sys
import numpy as np
import cv2
from pathlib import Path
import logging

# Add src to path
sys.path.append('src')

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def create_sample_training_data():
    """Create sample training data for immediate testing"""
    logger.info("Creating sample training data...")
    
    # Create data directory structure
    data_dir = Path("data/vision_training")
    datasets = {
        'crops': ['Rice', 'Wheat', 'Maize', 'Tomato', 'Potato'],
        'health': ['Healthy', 'Mild_Stress', 'Moderate_Stress', 'Severe_Stress', 'Diseased'],
        'pests': ['Aphids', 'Whiteflies', 'Caterpillars', 'No_Pest'],
        'diseases': ['Bacterial_Blight', 'Fungal_Leaf_Spot', 'Powdery_Mildew', 'No_Disease']
    }
    
    for dataset_name, classes in datasets.items():
        dataset_path = data_dir / dataset_name
        dataset_path.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Creating {dataset_name} dataset...")
        
        for class_name in classes:
            class_path = dataset_path / class_name
            class_path.mkdir(parents=True, exist_ok=True)
            
            # Create 50 sample images per class
            for i in range(50):
                # Create synthetic image with class-specific characteristics
                image = create_synthetic_crop_image(class_name, dataset_name)
                
                # Save image
                image_path = class_path / f"sample_{i:03d}.jpg"
                cv2.imwrite(str(image_path), image)
        
        logger.info(f"Created {len(classes)} classes with 50 images each for {dataset_name}")
    
    logger.info(f"Sample training data created at: {data_dir}")
    return data_dir

def create_synthetic_crop_image(class_name: str, dataset_type: str) -> np.ndarray:
    """Create a synthetic crop image with class-specific characteristics"""
    # Base image size
    height, width = 224, 224
    image = np.zeros((height, width, 3), dtype=np.uint8)
    
    if dataset_type == 'crops':
        # Create crop-specific patterns
        if class_name == 'Rice':
            # Green with water-like patterns
            image[:, :, 1] = np.random.randint(100, 150, (height, width))
            # Add water reflection effect
            for i in range(0, height, 20):
                image[i:i+5, :] = [50, 100, 150]  # Water lines
        
        elif class_name == 'Wheat':
            # Golden yellow with vertical lines
            image[:, :, 0] = np.random.randint(200, 255, (height, width))  # Red
            image[:, :, 1] = np.random.randint(200, 255, (height, width))  # Green
            # Add vertical wheat stalks
            for i in range(0, width, 10):
                image[:, i:i+2] = [139, 69, 19]  # Brown stalks
        
        elif class_name == 'Maize':
            # Green with corn-like patterns
            image[:, :, 1] = np.random.randint(120, 180, (height, width))
            # Add corn kernel patterns
            for i in range(20, height-20, 30):
                for j in range(20, width-20, 30):
                    cv2.circle(image, (j, i), 5, (255, 255, 0), -1)  # Yellow kernels
        
        elif class_name == 'Tomato':
            # Red with green leaves
            image[:, :, 0] = np.random.randint(150, 255, (height, width))  # Red
            # Add green leaves
            for i in range(0, height, 40):
                for j in range(0, width, 40):
                    cv2.circle(image, (j, i), 15, (0, 150, 0), -1)  # Green leaves
        
        elif class_name == 'Potato':
            # Brown with potato-like shapes
            image[:, :, 0] = np.random.randint(100, 150, (height, width))  # Red
            image[:, :, 1] = np.random.randint(80, 120, (height, width))   # Green
            image[:, :, 2] = np.random.randint(50, 100, (height, width))   # Blue
            # Add potato shapes
            for i in range(30, height-30, 50):
                for j in range(30, width-30, 50):
                    cv2.ellipse(image, (j, i), (20, 15), 0, 0, 360, (80, 60, 40), -1)
    
    elif dataset_type == 'health':
        # Create health-specific patterns
        if class_name == 'Healthy':
            # Bright green
            image[:, :, 1] = np.random.randint(150, 255, (height, width))
            image[:, :, 0] = np.random.randint(0, 50, (height, width))
            image[:, :, 2] = np.random.randint(0, 50, (height, width))
        
        elif class_name == 'Mild_Stress':
            # Slightly yellow-green
            image[:, :, 1] = np.random.randint(120, 180, (height, width))
            image[:, :, 0] = np.random.randint(100, 150, (height, width))
            image[:, :, 2] = np.random.randint(0, 50, (height, width))
        
        elif class_name == 'Moderate_Stress':
            # More yellow
            image[:, :, 1] = np.random.randint(100, 150, (height, width))
            image[:, :, 0] = np.random.randint(150, 200, (height, width))
            image[:, :, 2] = np.random.randint(0, 50, (height, width))
        
        elif class_name == 'Severe_Stress':
            # Brownish
            image[:, :, 0] = np.random.randint(100, 150, (height, width))
            image[:, :, 1] = np.random.randint(80, 120, (height, width))
            image[:, :, 2] = np.random.randint(50, 100, (height, width))
        
        elif class_name == 'Diseased':
            # Dark with spots
            image[:, :, 0] = np.random.randint(50, 100, (height, width))
            image[:, :, 1] = np.random.randint(50, 100, (height, width))
            image[:, :, 2] = np.random.randint(50, 100, (height, width))
            # Add disease spots
            for _ in range(20):
                x = np.random.randint(0, width)
                y = np.random.randint(0, height)
                cv2.circle(image, (x, y), 5, (0, 0, 0), -1)
    
    elif dataset_type == 'pests':
        # Create pest-specific patterns
        if class_name == 'Aphids':
            # Green with small dots
            image[:, :, 1] = np.random.randint(100, 150, (height, width))
            # Add aphid dots
            for _ in range(50):
                x = np.random.randint(0, width)
                y = np.random.randint(0, height)
                cv2.circle(image, (x, y), 2, (0, 255, 0), -1)
        
        elif class_name == 'Whiteflies':
            # Green with white dots
            image[:, :, 1] = np.random.randint(100, 150, (height, width))
            # Add whitefly dots
            for _ in range(30):
                x = np.random.randint(0, width)
                y = np.random.randint(0, height)
                cv2.circle(image, (x, y), 3, (255, 255, 255), -1)
        
        elif class_name == 'Caterpillars':
            # Green with worm-like shapes
            image[:, :, 1] = np.random.randint(100, 150, (height, width))
            # Add caterpillar shapes
            for _ in range(10):
                x = np.random.randint(20, width-20)
                y = np.random.randint(20, height-20)
                cv2.ellipse(image, (x, y), (15, 5), np.random.randint(0, 180), 0, 360, (0, 100, 0), -1)
        
        elif class_name == 'No_Pest':
            # Clean green
            image[:, :, 1] = np.random.randint(120, 180, (height, width))
            image[:, :, 0] = np.random.randint(0, 50, (height, width))
            image[:, :, 2] = np.random.randint(0, 50, (height, width))
    
    elif dataset_type == 'diseases':
        # Create disease-specific patterns
        if class_name == 'Bacterial_Blight':
            # Green with dark spots
            image[:, :, 1] = np.random.randint(100, 150, (height, width))
            # Add blight spots
            for _ in range(15):
                x = np.random.randint(0, width)
                y = np.random.randint(0, height)
                cv2.circle(image, (x, y), 8, (50, 50, 50), -1)
        
        elif class_name == 'Fungal_Leaf_Spot':
            # Green with circular spots
            image[:, :, 1] = np.random.randint(100, 150, (height, width))
            # Add fungal spots
            for _ in range(20):
                x = np.random.randint(0, width)
                y = np.random.randint(0, height)
                cv2.circle(image, (x, y), 6, (100, 100, 100), -1)
        
        elif class_name == 'Powdery_Mildew':
            # Green with white powdery coating
            image[:, :, 1] = np.random.randint(100, 150, (height, width))
            # Add powdery coating
            for _ in range(100):
                x = np.random.randint(0, width)
                y = np.random.randint(0, height)
                cv2.circle(image, (x, y), 1, (200, 200, 200), -1)
        
        elif class_name == 'No_Disease':
            # Clean green
            image[:, :, 1] = np.random.randint(120, 180, (height, width))
            image[:, :, 0] = np.random.randint(0, 50, (height, width))
            image[:, :, 2] = np.random.randint(0, 50, (height, width))
    
    # Add some noise and variation
    noise = np.random.randint(-20, 20, (height, width, 3))
    image = np.clip(image.astype(np.int16) + noise, 0, 255).astype(np.uint8)
    
    # Convert RGB to BGR for OpenCV
    image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
    
    return image

def train_quick_models():
    """Train quick models with sample data"""
    logger.info("Training quick models...")
    
    try:
        # Import training script
        from train_vision_models import VisionModelTrainer
        
        # Create trainer
        trainer = VisionModelTrainer("data/vision_training", "models/crop_vision_models")
        trainer.epochs = 10  # Quick training
        trainer.batch_size = 16
        
        # Train models
        logger.info("Training crop classifier...")
        trainer.train_crop_classifier('mobilenet')
        
        logger.info("Training health assessor...")
        trainer.train_health_assessor('mobilenet')
        
        logger.info("Training pest detector...")
        trainer.train_pest_detector('mobilenet')
        
        logger.info("Training disease detector...")
        trainer.train_disease_detector('mobilenet')
        
        logger.info("Quick model training completed!")
        
        # Evaluate models
        logger.info("Evaluating models...")
        results = trainer.evaluate_models()
        
        logger.info("Model evaluation results:")
        for model_name, metrics in results.items():
            logger.info(f"{model_name}: Accuracy = {metrics['accuracy']:.3f}")
        
        return True
        
    except Exception as e:
        logger.error(f"Error training models: {str(e)}")
        return False

def main():
    """Main quick start function"""
    print("🌾 CropAI Quick Start Training")
    print("=" * 50)
    
    # Create sample data
    data_dir = create_sample_training_data()
    
    # Train models
    success = train_quick_models()
    
    if success:
        print("\n✅ Quick start training completed successfully!")
        print("\n📱 You can now:")
        print("   - Test the camera integration: http://localhost:5000/camera")
        print("   - Use the mobile interface: http://localhost:5000/mobile/camera.html")
        print("   - Check API endpoints: http://localhost:5000/api/vision/supported-crops")
        print("\n🔧 For production deployment:")
        print("   - Replace sample data with real crop images")
        print("   - Train models with more epochs: python train_vision_models.py --train_all --epochs 100")
        print("   - Follow PRODUCTION_DEPLOYMENT_GUIDE.md")
    else:
        print("\n❌ Training failed. Please check the logs and try again.")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
