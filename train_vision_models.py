#!/usr/bin/env python3
"""
CropAI Vision Models Training Script
Trains computer vision models for crop identification, health assessment, pest detection, and disease diagnosis
"""

import os
import sys
import json
import logging
import argparse
from pathlib import Path
from typing import Dict, List, Tuple
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau, ModelCheckpoint
from tensorflow.keras.applications import MobileNetV2, ResNet50, EfficientNetB0
from tensorflow.keras.layers import Dense, GlobalAveragePooling2D, Dropout
from tensorflow.keras.models import Model
from tensorflow.keras.optimizers import Adam
import cv2
from PIL import Image
import matplotlib.pyplot as plt
import seaborn as sns

# Add src to path
sys.path.append('src')
from crop_vision_analyzer import CropVisionAnalyzer

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class VisionModelTrainer:
    """Trainer for crop vision models"""
    
    def __init__(self, data_dir: str, model_dir: str = "models/crop_vision_models/"):
        self.data_dir = Path(data_dir)
        self.model_dir = Path(model_dir)
        self.model_dir.mkdir(parents=True, exist_ok=True)
        
        # Model configurations
        self.img_size = (224, 224)
        self.batch_size = 32
        self.epochs = 100
        self.learning_rate = 0.001
        
        # Data augmentation
        self.train_datagen = ImageDataGenerator(
            rescale=1./255,
            rotation_range=20,
            width_shift_range=0.2,
            height_shift_range=0.2,
            horizontal_flip=True,
            zoom_range=0.2,
            shear_range=0.2,
            fill_mode='nearest',
            validation_split=0.2
        )
        
        self.val_datagen = ImageDataGenerator(
            rescale=1./255,
            validation_split=0.2
        )
        
        # Callbacks
        self.callbacks = [
            EarlyStopping(patience=10, restore_best_weights=True),
            ReduceLROnPlateau(factor=0.5, patience=5, min_lr=1e-7),
            ModelCheckpoint(
                filepath=str(self.model_dir / 'best_model.h5'),
                save_best_only=True,
                monitor='val_accuracy'
            )
        ]
    
    def prepare_data(self, dataset_type: str) -> Tuple[ImageDataGenerator, ImageDataGenerator]:
        """Prepare data generators for training"""
        data_path = self.data_dir / dataset_type
        
        if not data_path.exists():
            raise FileNotFoundError(f"Dataset directory not found: {data_path}")
        
        logger.info(f"Preparing data from: {data_path}")
        
        # Create data generators
        train_generator = self.train_datagen.flow_from_directory(
            data_path,
            target_size=self.img_size,
            batch_size=self.batch_size,
            class_mode='categorical',
            subset='training',
            shuffle=True
        )
        
        val_generator = self.val_datagen.flow_from_directory(
            data_path,
            target_size=self.img_size,
            batch_size=self.batch_size,
            class_mode='categorical',
            subset='validation',
            shuffle=False
        )
        
        logger.info(f"Found {train_generator.samples} training samples")
        logger.info(f"Found {val_generator.samples} validation samples")
        logger.info(f"Classes: {train_generator.class_indices}")
        
        return train_generator, val_generator
    
    def create_transfer_learning_model(self, base_model_name: str, num_classes: int) -> Model:
        """Create a transfer learning model"""
        
        if base_model_name == 'mobilenet':
            base_model = MobileNetV2(
                weights='imagenet',
                include_top=False,
                input_shape=(*self.img_size, 3)
            )
        elif base_model_name == 'resnet':
            base_model = ResNet50(
                weights='imagenet',
                include_top=False,
                input_shape=(*self.img_size, 3)
            )
        elif base_model_name == 'efficientnet':
            base_model = EfficientNetB0(
                weights='imagenet',
                include_top=False,
                input_shape=(*self.img_size, 3)
            )
        else:
            raise ValueError(f"Unknown base model: {base_model_name}")
        
        # Freeze base model layers
        base_model.trainable = False
        
        # Add custom layers
        x = base_model.output
        x = GlobalAveragePooling2D()(x)
        x = Dense(512, activation='relu')(x)
        x = Dropout(0.5)(x)
        x = Dense(256, activation='relu')(x)
        x = Dropout(0.3)(x)
        predictions = Dense(num_classes, activation='softmax')(x)
        
        # Create model
        model = Model(inputs=base_model.input, outputs=predictions)
        
        # Compile model
        model.compile(
            optimizer=Adam(learning_rate=self.learning_rate),
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
        
        return model
    
    def train_crop_classifier(self, base_model: str = 'mobilenet'):
        """Train crop classification model"""
        logger.info("Training crop classifier...")
        
        # Prepare data
        train_gen, val_gen = self.prepare_data('crops')
        
        # Create model
        model = self.create_transfer_learning_model(base_model, len(train_gen.class_indices))
        
        # Train model
        history = model.fit(
            train_gen,
            epochs=self.epochs,
            validation_data=val_gen,
            callbacks=self.callbacks,
            verbose=1
        )
        
        # Save model
        model.save(self.model_dir / 'crop_classifier.h5')
        
        # Save class indices
        with open(self.model_dir / 'crop_classes.json', 'w') as f:
            json.dump(train_gen.class_indices, f, indent=2)
        
        # Plot training history
        self.plot_training_history(history, 'crop_classifier')
        
        logger.info("Crop classifier training completed!")
        return history
    
    def train_health_assessor(self, base_model: str = 'mobilenet'):
        """Train health assessment model"""
        logger.info("Training health assessor...")
        
        # Prepare data
        train_gen, val_gen = self.prepare_data('health')
        
        # Create model
        model = self.create_transfer_learning_model(base_model, len(train_gen.class_indices))
        
        # Train model
        history = model.fit(
            train_gen,
            epochs=self.epochs,
            validation_data=val_gen,
            callbacks=self.callbacks,
            verbose=1
        )
        
        # Save model
        model.save(self.model_dir / 'health_assessor.h5')
        
        # Save class indices
        with open(self.model_dir / 'health_classes.json', 'w') as f:
            json.dump(train_gen.class_indices, f, indent=2)
        
        # Plot training history
        self.plot_training_history(history, 'health_assessor')
        
        logger.info("Health assessor training completed!")
        return history
    
    def train_pest_detector(self, base_model: str = 'mobilenet'):
        """Train pest detection model"""
        logger.info("Training pest detector...")
        
        # Prepare data
        train_gen, val_gen = self.prepare_data('pests')
        
        # Create model
        model = self.create_transfer_learning_model(base_model, len(train_gen.class_indices))
        
        # Train model
        history = model.fit(
            train_gen,
            epochs=self.epochs,
            validation_data=val_gen,
            callbacks=self.callbacks,
            verbose=1
        )
        
        # Save model
        model.save(self.model_dir / 'pest_detector.h5')
        
        # Save class indices
        with open(self.model_dir / 'pest_classes.json', 'w') as f:
            json.dump(train_gen.class_indices, f, indent=2)
        
        # Plot training history
        self.plot_training_history(history, 'pest_detector')
        
        logger.info("Pest detector training completed!")
        return history
    
    def train_disease_detector(self, base_model: str = 'mobilenet'):
        """Train disease detection model"""
        logger.info("Training disease detector...")
        
        # Prepare data
        train_gen, val_gen = self.prepare_data('diseases')
        
        # Create model
        model = self.create_transfer_learning_model(base_model, len(train_gen.class_indices))
        
        # Train model
        history = model.fit(
            train_gen,
            epochs=self.epochs,
            validation_data=val_gen,
            callbacks=self.callbacks,
            verbose=1
        )
        
        # Save model
        model.save(self.model_dir / 'disease_detector.h5')
        
        # Save class indices
        with open(self.model_dir / 'disease_classes.json', 'w') as f:
            json.dump(train_gen.class_indices, f, indent=2)
        
        # Plot training history
        self.plot_training_history(history, 'disease_detector')
        
        logger.info("Disease detector training completed!")
        return history
    
    def plot_training_history(self, history, model_name: str):
        """Plot training history"""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))
        
        # Plot accuracy
        ax1.plot(history.history['accuracy'], label='Training Accuracy')
        ax1.plot(history.history['val_accuracy'], label='Validation Accuracy')
        ax1.set_title(f'{model_name} - Accuracy')
        ax1.set_xlabel('Epoch')
        ax1.set_ylabel('Accuracy')
        ax1.legend()
        ax1.grid(True)
        
        # Plot loss
        ax2.plot(history.history['loss'], label='Training Loss')
        ax2.plot(history.history['val_loss'], label='Validation Loss')
        ax2.set_title(f'{model_name} - Loss')
        ax2.set_xlabel('Epoch')
        ax2.set_ylabel('Loss')
        ax2.legend()
        ax2.grid(True)
        
        plt.tight_layout()
        plt.savefig(self.model_dir / f'{model_name}_training_history.png', dpi=300, bbox_inches='tight')
        plt.close()
    
    def evaluate_models(self):
        """Evaluate all trained models"""
        logger.info("Evaluating models...")
        
        results = {}
        
        # Load and evaluate each model
        for model_name in ['crop_classifier', 'health_assessor', 'pest_detector', 'disease_detector']:
            model_path = self.model_dir / f'{model_name}.h5'
            if model_path.exists():
                model = tf.keras.models.load_model(model_path)
                
                # Get validation data
                data_type_mapping = {
                    'crop_classifier': 'crops',
                    'health_assessor': 'health',
                    'pest_detector': 'pests',
                    'disease_detector': 'diseases'
                }
                data_type = data_type_mapping.get(model_name, 'crops')
                _, val_gen = self.prepare_data(data_type)
                
                # Evaluate
                evaluation = model.evaluate(val_gen, verbose=0)
                results[model_name] = {
                    'loss': evaluation[0],
                    'accuracy': evaluation[1]
                }
                
                logger.info(f"{model_name}: Loss={evaluation[0]:.4f}, Accuracy={evaluation[1]:.4f}")
        
        # Save results
        with open(self.model_dir / 'evaluation_results.json', 'w') as f:
            json.dump(results, f, indent=2)
        
        return results
    
    def create_sample_dataset_structure(self):
        """Create sample dataset structure for training"""
        logger.info("Creating sample dataset structure...")
        
        # Create directory structure
        datasets = ['crops', 'health', 'pests', 'diseases']
        
        for dataset in datasets:
            dataset_dir = self.data_dir / dataset
            dataset_dir.mkdir(parents=True, exist_ok=True)
            
            # Create sample subdirectories
            if dataset == 'crops':
                classes = ['Rice', 'Wheat', 'Maize', 'Tomato', 'Potato']
            elif dataset == 'health':
                classes = ['Healthy', 'Mild_Stress', 'Moderate_Stress', 'Severe_Stress', 'Diseased']
            elif dataset == 'pests':
                classes = ['Aphids', 'Whiteflies', 'Caterpillars', 'No_Pest']
            elif dataset == 'diseases':
                classes = ['Bacterial_Blight', 'Fungal_Leaf_Spot', 'Powdery_Mildew', 'No_Disease']
            
            for class_name in classes:
                class_dir = dataset_dir / class_name
                class_dir.mkdir(parents=True, exist_ok=True)
                
                # Create a sample image
                sample_image = np.random.randint(0, 255, (*self.img_size, 3), dtype=np.uint8)
                sample_path = class_dir / 'sample.jpg'
                cv2.imwrite(str(sample_path), cv2.cvtColor(sample_image, cv2.COLOR_RGB2BGR))
        
        logger.info(f"Sample dataset structure created at: {self.data_dir}")
        logger.info("Please replace sample images with real crop images for training")

def main():
    """Main training function"""
    parser = argparse.ArgumentParser(description='Train CropAI Vision Models')
    parser.add_argument('--data_dir', type=str, default='data/vision_training', 
                       help='Path to training data directory')
    parser.add_argument('--model_dir', type=str, default='models/crop_vision_models',
                       help='Path to save trained models')
    parser.add_argument('--base_model', type=str, default='mobilenet',
                       choices=['mobilenet', 'resnet', 'efficientnet'],
                       help='Base model for transfer learning')
    parser.add_argument('--epochs', type=int, default=100,
                       help='Number of training epochs')
    parser.add_argument('--batch_size', type=int, default=32,
                       help='Training batch size')
    parser.add_argument('--create_sample', action='store_true',
                       help='Create sample dataset structure')
    parser.add_argument('--train_all', action='store_true',
                       help='Train all models')
    parser.add_argument('--evaluate', action='store_true',
                       help='Evaluate trained models')
    
    args = parser.parse_args()
    
    # Create trainer
    trainer = VisionModelTrainer(args.data_dir, args.model_dir)
    trainer.epochs = args.epochs
    trainer.batch_size = args.batch_size
    
    if args.create_sample:
        trainer.create_sample_dataset_structure()
        return
    
    if args.train_all:
        logger.info("Training all vision models...")
        
        try:
            # Train all models
            trainer.train_crop_classifier(args.base_model)
            trainer.train_health_assessor(args.base_model)
            trainer.train_pest_detector(args.base_model)
            trainer.train_disease_detector(args.base_model)
            
            logger.info("All models trained successfully!")
            
        except Exception as e:
            logger.error(f"Training failed: {str(e)}")
            return
    
    if args.evaluate:
        trainer.evaluate_models()

if __name__ == "__main__":
    main()
