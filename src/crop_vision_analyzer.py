"""
Crop Vision Analyzer Module
Computer vision system for crop identification and health assessment
"""

import cv2
import numpy as np
import tensorflow as tf
from tensorflow.keras.models import Sequential, load_model
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Dense, Flatten, Dropout, BatchNormalization
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau
from tensorflow.keras.preprocessing.image import ImageDataGenerator
import pandas as pd
from typing import Dict, List, Tuple, Optional, Any
import logging
from datetime import datetime
import os
import json
import base64
from PIL import Image
import io
import requests

logger = logging.getLogger(__name__)

class CropVisionAnalyzer:
    """Computer vision system for crop analysis"""
    
    def __init__(self, model_path: str = "models/crop_vision_models/"):
        self.model_path = model_path
        os.makedirs(model_path, exist_ok=True)
        
        # Initialize crop classes first
        self.crop_classes = [
            'Rice', 'Wheat', 'Maize', 'Cotton', 'Sugarcane', 'Potato', 'Tomato',
            'Onion', 'Chili', 'Brinjal', 'Okra', 'Cabbage', 'Cauliflower',
            'Carrot', 'Radish', 'Spinach', 'Lettuce', 'Cucumber', 'Pumpkin',
            'Watermelon', 'Muskmelon', 'Banana', 'Mango', 'Orange', 'Lemon',
            'Grapes', 'Pomegranate', 'Papaya', 'Coconut', 'Cashew', 'Groundnut',
            'Soybean', 'Sunflower', 'Mustard', 'Sesame', 'Chickpea', 'Lentil',
            'Black Gram', 'Green Gram', 'Pigeon Pea', 'Cowpea', 'Finger Millet',
            'Pearl Millet', 'Sorghum', 'Barley', 'Oats', 'Rye', 'Quinoa',
            'Turmeric', 'Ginger', 'Garlic', 'Cardamom', 'Cinnamon', 'Pepper'
        ]
        
        # Health status classes
        self.health_classes = ['Healthy', 'Mild Stress', 'Moderate Stress', 'Severe Stress', 'Diseased']
        
        # Common pests and diseases
        self.pest_classes = [
            'Aphids', 'Whiteflies', 'Thrips', 'Mites', 'Caterpillars', 'Beetles',
            'Grasshoppers', 'Locusts', 'Mealybugs', 'Scale Insects', 'Leaf Miners',
            'Stem Borers', 'Fruit Flies', 'Nematodes', 'No Pest Detected'
        ]
        
        self.disease_classes = [
            'Bacterial Blight', 'Fungal Leaf Spot', 'Powdery Mildew', 'Downy Mildew',
            'Rust', 'Smut', 'Anthracnose', 'Bacterial Wilt', 'Fusarium Wilt',
            'Root Rot', 'Stem Rot', 'Fruit Rot', 'Viral Mosaic', 'Yellow Leaf Curl',
            'No Disease Detected'
        ]
        
        # Initialize models
        self.crop_classifier = None
        self.health_assessor = None
        self.pest_detector = None
        self.disease_detector = None
        
        # Load or create models
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialize or load pre-trained models"""
        try:
            # Try to load existing models
            self.crop_classifier = self._load_model('crop_classifier.h5')
            self.health_assessor = self._load_model('health_assessor.h5')
            self.pest_detector = self._load_model('pest_detector.h5')
            self.disease_detector = self._load_model('disease_detector.h5')
            
            logger.info("Pre-trained models loaded successfully")
            
        except Exception as e:
            logger.warning(f"Could not load pre-trained models: {str(e)}")
            logger.info("Creating new models...")
            
            # Create new models
            self.crop_classifier = self._create_crop_classifier()
            self.health_assessor = self._create_health_assessor()
            self.pest_detector = self._create_pest_detector()
            self.disease_detector = self._create_disease_detector()
    
    def _load_model(self, model_name: str):
        """Load a pre-trained model"""
        model_file = os.path.join(self.model_path, model_name)
        if os.path.exists(model_file):
            return load_model(model_file)
        raise FileNotFoundError(f"Model {model_name} not found")
    
    def _create_crop_classifier(self):
        """Create crop classification model"""
        model = Sequential([
            Conv2D(32, (3, 3), activation='relu', input_shape=(224, 224, 3)),
            BatchNormalization(),
            MaxPooling2D(2, 2),
            
            Conv2D(64, (3, 3), activation='relu'),
            BatchNormalization(),
            MaxPooling2D(2, 2),
            
            Conv2D(128, (3, 3), activation='relu'),
            BatchNormalization(),
            MaxPooling2D(2, 2),
            
            Conv2D(256, (3, 3), activation='relu'),
            BatchNormalization(),
            MaxPooling2D(2, 2),
            
            Flatten(),
            Dense(512, activation='relu'),
            Dropout(0.5),
            Dense(256, activation='relu'),
            Dropout(0.3),
            Dense(len(self.crop_classes), activation='softmax')
        ])
        
        model.compile(
            optimizer=Adam(learning_rate=0.001),
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
        
        return model
    
    def _create_health_assessor(self):
        """Create crop health assessment model"""
        model = Sequential([
            Conv2D(32, (3, 3), activation='relu', input_shape=(224, 224, 3)),
            BatchNormalization(),
            MaxPooling2D(2, 2),
            
            Conv2D(64, (3, 3), activation='relu'),
            BatchNormalization(),
            MaxPooling2D(2, 2),
            
            Conv2D(128, (3, 3), activation='relu'),
            BatchNormalization(),
            MaxPooling2D(2, 2),
            
            Flatten(),
            Dense(256, activation='relu'),
            Dropout(0.5),
            Dense(128, activation='relu'),
            Dropout(0.3),
            Dense(len(self.health_classes), activation='softmax')
        ])
        
        model.compile(
            optimizer=Adam(learning_rate=0.001),
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
        
        return model
    
    def _create_pest_detector(self):
        """Create pest detection model"""
        model = Sequential([
            Conv2D(32, (3, 3), activation='relu', input_shape=(224, 224, 3)),
            BatchNormalization(),
            MaxPooling2D(2, 2),
            
            Conv2D(64, (3, 3), activation='relu'),
            BatchNormalization(),
            MaxPooling2D(2, 2),
            
            Conv2D(128, (3, 3), activation='relu'),
            BatchNormalization(),
            MaxPooling2D(2, 2),
            
            Flatten(),
            Dense(256, activation='relu'),
            Dropout(0.5),
            Dense(len(self.pest_classes), activation='softmax')
        ])
        
        model.compile(
            optimizer=Adam(learning_rate=0.001),
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
        
        return model
    
    def _create_disease_detector(self):
        """Create disease detection model"""
        model = Sequential([
            Conv2D(32, (3, 3), activation='relu', input_shape=(224, 224, 3)),
            BatchNormalization(),
            MaxPooling2D(2, 2),
            
            Conv2D(64, (3, 3), activation='relu'),
            BatchNormalization(),
            MaxPooling2D(2, 2),
            
            Conv2D(128, (3, 3), activation='relu'),
            BatchNormalization(),
            MaxPooling2D(2, 2),
            
            Flatten(),
            Dense(256, activation='relu'),
            Dropout(0.5),
            Dense(len(self.disease_classes), activation='softmax')
        ])
        
        model.compile(
            optimizer=Adam(learning_rate=0.001),
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
        
        return model
    
    def preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """Preprocess image for model input"""
        # Resize to model input size
        image = cv2.resize(image, (224, 224))
        
        # Convert BGR to RGB
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Normalize pixel values
        image = image.astype(np.float32) / 255.0
        
        # Add batch dimension
        image = np.expand_dims(image, axis=0)
        
        return image
    
    def analyze_crop_image(self, image: np.ndarray) -> Dict[str, Any]:
        """Comprehensive crop image analysis"""
        try:
            # Preprocess image
            processed_image = self.preprocess_image(image)
            
            # Get predictions from all models
            crop_prediction = self._predict_crop(processed_image)
            health_prediction = self._predict_health(processed_image)
            pest_prediction = self._predict_pests(processed_image)
            disease_prediction = self._predict_diseases(processed_image)
            
            # Combine results
            analysis_result = {
                'crop_identification': crop_prediction,
                'health_assessment': health_prediction,
                'pest_detection': pest_prediction,
                'disease_detection': disease_prediction,
                'overall_health_score': self._calculate_overall_health_score(
                    health_prediction, pest_prediction, disease_prediction
                ),
                'recommendations': self._generate_visual_recommendations(
                    crop_prediction, health_prediction, pest_prediction, disease_prediction
                ),
                'timestamp': datetime.now().isoformat()
            }
            
            return analysis_result
            
        except Exception as e:
            logger.error(f"Error analyzing crop image: {str(e)}")
            return {'error': str(e)}
    
    def _predict_crop(self, image: np.ndarray) -> Dict[str, Any]:
        """Predict crop type from image"""
        if self.crop_classifier is None:
            return {'predicted_crop': 'Unknown', 'confidence': 0.0, 'error': 'Model not loaded'}
        
        try:
            predictions = self.crop_classifier.predict(image, verbose=0)
            predicted_class_idx = np.argmax(predictions[0])
            confidence = float(predictions[0][predicted_class_idx])
            
            return {
                'predicted_crop': self.crop_classes[predicted_class_idx],
                'confidence': confidence,
                'all_predictions': {
                    self.crop_classes[i]: float(predictions[0][i]) 
                    for i in range(len(self.crop_classes))
                }
            }
        except Exception as e:
            return {'predicted_crop': 'Unknown', 'confidence': 0.0, 'error': str(e)}
    
    def _predict_health(self, image: np.ndarray) -> Dict[str, Any]:
        """Predict crop health from image"""
        if self.health_assessor is None:
            return {'health_status': 'Unknown', 'confidence': 0.0, 'error': 'Model not loaded'}
        
        try:
            predictions = self.health_assessor.predict(image, verbose=0)
            predicted_class_idx = np.argmax(predictions[0])
            confidence = float(predictions[0][predicted_class_idx])
            
            return {
                'health_status': self.health_classes[predicted_class_idx],
                'confidence': confidence,
                'health_score': self._calculate_health_score(predicted_class_idx),
                'all_predictions': {
                    self.health_classes[i]: float(predictions[0][i]) 
                    for i in range(len(self.health_classes))
                }
            }
        except Exception as e:
            return {'health_status': 'Unknown', 'confidence': 0.0, 'error': str(e)}
    
    def _predict_pests(self, image: np.ndarray) -> Dict[str, Any]:
        """Predict pest presence from image"""
        if self.pest_detector is None:
            return {'detected_pests': [], 'confidence': 0.0, 'error': 'Model not loaded'}
        
        try:
            predictions = self.pest_detector.predict(image, verbose=0)
            predicted_class_idx = np.argmax(predictions[0])
            confidence = float(predictions[0][predicted_class_idx])
            
            # Get top 3 pest predictions
            top_indices = np.argsort(predictions[0])[-3:][::-1]
            detected_pests = []
            
            for idx in top_indices:
                if predictions[0][idx] > 0.1:  # Threshold for detection
                    detected_pests.append({
                        'pest': self.pest_classes[idx],
                        'confidence': float(predictions[0][idx])
                    })
            
            return {
                'detected_pests': detected_pests,
                'confidence': confidence,
                'pest_risk_level': self._calculate_pest_risk_level(detected_pests)
            }
        except Exception as e:
            return {'detected_pests': [], 'confidence': 0.0, 'error': str(e)}
    
    def _predict_diseases(self, image: np.ndarray) -> Dict[str, Any]:
        """Predict disease presence from image"""
        if self.disease_detector is None:
            return {'detected_diseases': [], 'confidence': 0.0, 'error': 'Model not loaded'}
        
        try:
            predictions = self.disease_detector.predict(image, verbose=0)
            predicted_class_idx = np.argmax(predictions[0])
            confidence = float(predictions[0][predicted_class_idx])
            
            # Get top 3 disease predictions
            top_indices = np.argsort(predictions[0])[-3:][::-1]
            detected_diseases = []
            
            for idx in top_indices:
                if predictions[0][idx] > 0.1:  # Threshold for detection
                    detected_diseases.append({
                        'disease': self.disease_classes[idx],
                        'confidence': float(predictions[0][idx])
                    })
            
            return {
                'detected_diseases': detected_diseases,
                'confidence': confidence,
                'disease_risk_level': self._calculate_disease_risk_level(detected_diseases)
            }
        except Exception as e:
            return {'detected_diseases': [], 'confidence': 0.0, 'error': str(e)}
    
    def _calculate_health_score(self, health_class_idx: int) -> float:
        """Calculate numerical health score (0-100)"""
        health_scores = {
            0: 100.0,  # Healthy
            1: 75.0,   # Mild Stress
            2: 50.0,   # Moderate Stress
            3: 25.0,   # Severe Stress
            4: 0.0     # Diseased
        }
        return health_scores.get(health_class_idx, 50.0)
    
    def _calculate_pest_risk_level(self, detected_pests: List[Dict]) -> str:
        """Calculate pest risk level"""
        if not detected_pests:
            return 'Low'
        
        max_confidence = max(pest['confidence'] for pest in detected_pests)
        
        if max_confidence > 0.8:
            return 'High'
        elif max_confidence > 0.5:
            return 'Medium'
        else:
            return 'Low'
    
    def _calculate_disease_risk_level(self, detected_diseases: List[Dict]) -> str:
        """Calculate disease risk level"""
        if not detected_diseases:
            return 'Low'
        
        max_confidence = max(disease['confidence'] for disease in detected_diseases)
        
        if max_confidence > 0.8:
            return 'High'
        elif max_confidence > 0.5:
            return 'Medium'
        else:
            return 'Low'
    
    def _calculate_overall_health_score(self, health_pred: Dict, pest_pred: Dict, 
                                      disease_pred: Dict) -> float:
        """Calculate overall health score combining all factors"""
        health_score = health_pred.get('health_score', 50.0)
        
        # Adjust for pests
        pest_risk = pest_pred.get('pest_risk_level', 'Low')
        pest_adjustment = {'Low': 0, 'Medium': -10, 'High': -20}.get(pest_risk, 0)
        
        # Adjust for diseases
        disease_risk = disease_pred.get('disease_risk_level', 'Low')
        disease_adjustment = {'Low': 0, 'Medium': -15, 'High': -30}.get(disease_risk, 0)
        
        overall_score = health_score + pest_adjustment + disease_adjustment
        return max(0.0, min(100.0, overall_score))
    
    def _generate_visual_recommendations(self, crop_pred: Dict, health_pred: Dict,
                                       pest_pred: Dict, disease_pred: Dict) -> List[str]:
        """Generate recommendations based on visual analysis"""
        recommendations = []
        
        # Health-based recommendations
        health_status = health_pred.get('health_status', 'Unknown')
        if health_status == 'Severe Stress':
            recommendations.append("Immediate intervention required - crop shows severe stress")
        elif health_status == 'Moderate Stress':
            recommendations.append("Monitor closely and consider treatment options")
        elif health_status == 'Diseased':
            recommendations.append("Urgent treatment needed - disease detected")
        
        # Pest-based recommendations
        detected_pests = pest_pred.get('detected_pests', [])
        if detected_pests:
            pest_names = [pest['pest'] for pest in detected_pests if pest['confidence'] > 0.5]
            if pest_names:
                recommendations.append(f"Pest control needed: {', '.join(pest_names)}")
        
        # Disease-based recommendations
        detected_diseases = disease_pred.get('detected_diseases', [])
        if detected_diseases:
            disease_names = [disease['disease'] for disease in detected_diseases if disease['confidence'] > 0.5]
            if disease_names:
                recommendations.append(f"Disease treatment needed: {', '.join(disease_names)}")
        
        # General recommendations
        overall_score = self._calculate_overall_health_score(health_pred, pest_pred, disease_pred)
        if overall_score < 30:
            recommendations.append("Consider consulting agricultural expert for detailed analysis")
        elif overall_score < 60:
            recommendations.append("Regular monitoring and maintenance recommended")
        else:
            recommendations.append("Crop appears healthy - maintain current practices")
        
        return recommendations
    
    def save_models(self):
        """Save trained models"""
        if self.crop_classifier:
            self.crop_classifier.save(os.path.join(self.model_path, 'crop_classifier.h5'))
        if self.health_assessor:
            self.health_assessor.save(os.path.join(self.model_path, 'health_assessor.h5'))
        if self.pest_detector:
            self.pest_detector.save(os.path.join(self.model_path, 'pest_detector.h5'))
        if self.disease_detector:
            self.disease_detector.save(os.path.join(self.model_path, 'disease_detector.h5'))
        
        logger.info("Models saved successfully")
    
    def train_models(self, training_data_path: str):
        """Train models with provided data"""
        # This would implement training with actual data
        # For now, we'll create a placeholder
        logger.info("Training models with data from: " + training_data_path)
        # Implementation would go here
        pass

class ImageProcessor:
    """Image processing utilities for crop analysis"""
    
    @staticmethod
    def decode_base64_image(base64_string: str) -> np.ndarray:
        """Decode base64 image string to numpy array"""
        try:
            # Remove data URL prefix if present
            if ',' in base64_string:
                base64_string = base64_string.split(',')[1]
            
            # Decode base64
            image_data = base64.b64decode(base64_string)
            
            # Convert to PIL Image
            image = Image.open(io.BytesIO(image_data))
            
            # Convert to numpy array
            image_array = np.array(image)
            
            return image_array
            
        except Exception as e:
            logger.error(f"Error decoding base64 image: {str(e)}")
            return None
    
    @staticmethod
    def enhance_image(image: np.ndarray) -> np.ndarray:
        """Enhance image for better analysis"""
        # Convert to LAB color space
        lab = cv2.cvtColor(image, cv2.COLOR_RGB2LAB)
        
        # Apply CLAHE to L channel
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        lab[:, :, 0] = clahe.apply(lab[:, :, 0])
        
        # Convert back to RGB
        enhanced = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
        
        return enhanced
    
    @staticmethod
    def detect_plant_regions(image: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """Detect plant regions in image using color segmentation"""
        # Convert to HSV
        hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)
        
        # Define green color range
        lower_green = np.array([35, 40, 40])
        upper_green = np.array([85, 255, 255])
        
        # Create mask
        mask = cv2.inRange(hsv, lower_green, upper_green)
        
        # Find contours
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Get bounding boxes
        regions = []
        for contour in contours:
            if cv2.contourArea(contour) > 1000:  # Minimum area threshold
                x, y, w, h = cv2.boundingRect(contour)
                regions.append((x, y, w, h))
        
        return regions

# Integration with existing ML models
def enhance_crop_data_with_vision(crop_data: pd.DataFrame, 
                                vision_analyzer: CropVisionAnalyzer,
                                image_paths: List[str]) -> pd.DataFrame:
    """Enhance crop data with visual analysis results"""
    enhanced_data = crop_data.copy()
    
    # Add vision analysis columns
    enhanced_data['visual_health_score'] = 50.0
    enhanced_data['pest_risk_level'] = 'Low'
    enhanced_data['disease_risk_level'] = 'Low'
    enhanced_data['visual_crop_confidence'] = 0.0
    
    # Process each image
    for idx, image_path in enumerate(image_paths):
        if idx < len(enhanced_data):
            try:
                # Load and analyze image
                image = cv2.imread(image_path)
                if image is not None:
                    analysis = vision_analyzer.analyze_crop_image(image)
                    
                    # Update data with visual analysis
                    enhanced_data.loc[idx, 'visual_health_score'] = analysis.get('overall_health_score', 50.0)
                    enhanced_data.loc[idx, 'pest_risk_level'] = analysis.get('pest_detection', {}).get('pest_risk_level', 'Low')
                    enhanced_data.loc[idx, 'disease_risk_level'] = analysis.get('disease_detection', {}).get('disease_risk_level', 'Low')
                    enhanced_data.loc[idx, 'visual_crop_confidence'] = analysis.get('crop_identification', {}).get('confidence', 0.0)
            
            except Exception as e:
                logger.error(f"Error processing image {image_path}: {str(e)}")
    
    return enhanced_data

if __name__ == "__main__":
    # Test the crop vision analyzer
    analyzer = CropVisionAnalyzer()
    
    # Create a sample image (in practice, this would be loaded from file)
    sample_image = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
    
    # Analyze the image
    result = analyzer.analyze_crop_image(sample_image)
    print("Crop Analysis Result:")
    print(json.dumps(result, indent=2))
    
    # Test image processing
    processor = ImageProcessor()
    enhanced_image = processor.enhance_image(sample_image)
    regions = processor.detect_plant_regions(sample_image)
    print(f"Detected {len(regions)} plant regions")
