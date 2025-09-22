"""
Vision API Module
API endpoints for crop image analysis and computer vision features
"""

from flask import Blueprint, request, jsonify, current_app
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

# Initialize limiter
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["1000 per hour", "100 per minute"]
)
import base64
import cv2
import numpy as np
import logging
from datetime import datetime
import os
from werkzeug.utils import secure_filename
from PIL import Image
import io

from .crop_vision_analyzer import CropVisionAnalyzer, ImageProcessor

# Create Blueprint
vision_bp = Blueprint('vision', __name__, url_prefix='/api/vision')

# Initialize vision analyzer
vision_analyzer = CropVisionAnalyzer()

# Configure file upload
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'tiff'}
UPLOAD_FOLDER = 'uploads/images'
MAX_FILE_SIZE = 16 * 1024 * 1024  # 16MB

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def validate_image_size(image_data):
    """Validate image size and dimensions"""
    try:
        # Decode image to check dimensions
        image = Image.open(io.BytesIO(image_data))
        width, height = image.size
        
        # Check dimensions
        if width < 100 or height < 100:
            return False, "Image too small (minimum 100x100 pixels)"
        
        if width > 4000 or height > 4000:
            return False, "Image too large (maximum 4000x4000 pixels)"
        
        # Check file size
        if len(image_data) > MAX_FILE_SIZE:
            return False, "File too large (maximum 16MB)"
        
        return True, "Valid"
        
    except Exception as e:
        return False, f"Invalid image format: {str(e)}"

@vision_bp.route('/analyze', methods=['POST'])
@limiter.limit("5 per minute")
def analyze_crop_image():
    """Analyze crop image for identification and health assessment"""
    try:
        # Check if image is provided
        if 'image' not in request.files and ('image_data' not in request.json if request.is_json else True):
            return jsonify({
                'success': False,
                'error': 'No image provided. Please provide image file or base64 data.'
            }), 400
        
        image = None
        
        # Handle file upload
        if 'image' in request.files:
            file = request.files['image']
            if file.filename == '':
                return jsonify({
                    'success': False,
                    'error': 'No file selected'
                }), 400
            
            if not allowed_file(file.filename):
                return jsonify({
                    'success': False,
                    'error': 'Invalid file type. Allowed: PNG, JPG, JPEG, GIF, BMP, TIFF'
                }), 400
            
            # Read image data
            image_data = file.read()
            is_valid, message = validate_image_size(image_data)
            
            if not is_valid:
                return jsonify({
                    'success': False,
                    'error': message
                }), 400
            
            # Convert to numpy array
            image = cv2.imdecode(np.frombuffer(image_data, np.uint8), cv2.IMREAD_COLOR)
        
        # Handle base64 data
        elif request.is_json and 'image_data' in request.json:
            base64_data = request.json['image_data']
            image = ImageProcessor.decode_base64_image(base64_data)
            
            if image is None:
                return jsonify({
                    'success': False,
                    'error': 'Invalid base64 image data'
                }), 400
        
        if image is None:
            return jsonify({
                'success': False,
                'error': 'Could not process image'
            }), 400
        
        # Get additional parameters
        enhance_image = request.json.get('enhance_image', True) if request.is_json else True
        analyze_regions = request.json.get('analyze_regions', False) if request.is_json else False
        
        # Enhance image if requested
        if enhance_image:
            image = ImageProcessor.enhance_image(image)
        
        # Analyze image
        analysis_result = vision_analyzer.analyze_crop_image(image)
        
        # Add region analysis if requested
        if analyze_regions:
            regions = ImageProcessor.detect_plant_regions(image)
            analysis_result['detected_regions'] = len(regions)
            analysis_result['region_analysis'] = []
            
            # Analyze each region
            for i, (x, y, w, h) in enumerate(regions[:5]):  # Limit to 5 regions
                region_image = image[y:y+h, x:x+w]
                region_analysis = vision_analyzer.analyze_crop_image(region_image)
                analysis_result['region_analysis'].append({
                    'region_id': i,
                    'coordinates': {'x': x, 'y': y, 'width': w, 'height': h},
                    'analysis': region_analysis
                })
        
        # Add metadata
        analysis_result['metadata'] = {
            'image_dimensions': {'width': image.shape[1], 'height': image.shape[0]},
            'analysis_timestamp': datetime.now().isoformat(),
            'enhanced': enhance_image,
            'regions_analyzed': analyze_regions
        }
        
        return jsonify({
            'success': True,
            'analysis': analysis_result
        })
        
    except Exception as e:
        logging.error(f"Error in image analysis: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Internal server error during image analysis',
            'details': str(e)
        }), 500

@vision_bp.route('/crop-identification', methods=['POST'])
@limiter.limit("10 per minute")
def identify_crop():
    """Identify crop type from image"""
    try:
        # Get image data
        if 'image' not in request.files and ('image_data' not in request.json if request.is_json else True):
            return jsonify({
                'success': False,
                'error': 'No image provided'
            }), 400
        
        image = None
        
        if 'image' in request.files:
            file = request.files['image']
            image_data = file.read()
            image = cv2.imdecode(np.frombuffer(image_data, np.uint8), cv2.IMREAD_COLOR)
        elif request.is_json and 'image_data' in request.json:
            base64_data = request.json['image_data']
            image = ImageProcessor.decode_base64_image(base64_data)
        
        if image is None:
            return jsonify({
                'success': False,
                'error': 'Could not process image'
            }), 400
        
        # Preprocess image
        processed_image = vision_analyzer.preprocess_image(image)
        
        # Get crop prediction
        crop_prediction = vision_analyzer._predict_crop(processed_image)
        
        return jsonify({
            'success': True,
            'crop_identification': crop_prediction
        })
        
    except Exception as e:
        logging.error(f"Error in crop identification: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Internal server error during crop identification'
        }), 500

@vision_bp.route('/health-assessment', methods=['POST'])
@limiter.limit("10 per minute")
def assess_health():
    """Assess crop health from image"""
    try:
        # Get image data
        if 'image' not in request.files and ('image_data' not in request.json if request.is_json else True):
            return jsonify({
                'success': False,
                'error': 'No image provided'
            }), 400
        
        image = None
        
        if 'image' in request.files:
            file = request.files['image']
            image_data = file.read()
            image = cv2.imdecode(np.frombuffer(image_data, np.uint8), cv2.IMREAD_COLOR)
        elif request.is_json and 'image_data' in request.json:
            base64_data = request.json['image_data']
            image = ImageProcessor.decode_base64_image(base64_data)
        
        if image is None:
            return jsonify({
                'success': False,
                'error': 'Could not process image'
            }), 400
        
        # Preprocess image
        processed_image = vision_analyzer.preprocess_image(image)
        
        # Get health prediction
        health_prediction = vision_analyzer._predict_health(processed_image)
        
        return jsonify({
            'success': True,
            'health_assessment': health_prediction
        })
        
    except Exception as e:
        logging.error(f"Error in health assessment: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Internal server error during health assessment'
        }), 500

@vision_bp.route('/pest-detection', methods=['POST'])
@limiter.limit("10 per minute")
def detect_pests():
    """Detect pests in crop image"""
    try:
        # Get image data
        if 'image' not in request.files and ('image_data' not in request.json if request.is_json else True):
            return jsonify({
                'success': False,
                'error': 'No image provided'
            }), 400
        
        image = None
        
        if 'image' in request.files:
            file = request.files['image']
            image_data = file.read()
            image = cv2.imdecode(np.frombuffer(image_data, np.uint8), cv2.IMREAD_COLOR)
        elif request.is_json and 'image_data' in request.json:
            base64_data = request.json['image_data']
            image = ImageProcessor.decode_base64_image(base64_data)
        
        if image is None:
            return jsonify({
                'success': False,
                'error': 'Could not process image'
            }), 400
        
        # Preprocess image
        processed_image = vision_analyzer.preprocess_image(image)
        
        # Get pest prediction
        pest_prediction = vision_analyzer._predict_pests(processed_image)
        
        return jsonify({
            'success': True,
            'pest_detection': pest_prediction
        })
        
    except Exception as e:
        logging.error(f"Error in pest detection: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Internal server error during pest detection'
        }), 500

@vision_bp.route('/disease-detection', methods=['POST'])
@limiter.limit("10 per minute")
def detect_diseases():
    """Detect diseases in crop image"""
    try:
        # Get image data
        if 'image' not in request.files and ('image_data' not in request.json if request.is_json else True):
            return jsonify({
                'success': False,
                'error': 'No image provided'
            }), 400
        
        image = None
        
        if 'image' in request.files:
            file = request.files['image']
            image_data = file.read()
            image = cv2.imdecode(np.frombuffer(image_data, np.uint8), cv2.IMREAD_COLOR)
        elif request.is_json and 'image_data' in request.json:
            base64_data = request.json['image_data']
            image = ImageProcessor.decode_base64_image(base64_data)
        
        if image is None:
            return jsonify({
                'success': False,
                'error': 'Could not process image'
            }), 400
        
        # Preprocess image
        processed_image = vision_analyzer.preprocess_image(image)
        
        # Get disease prediction
        disease_prediction = vision_analyzer._predict_diseases(processed_image)
        
        return jsonify({
            'success': True,
            'disease_detection': disease_prediction
        })
        
    except Exception as e:
        logging.error(f"Error in disease detection: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Internal server error during disease detection'
        }), 500

@vision_bp.route('/batch-analyze', methods=['POST'])
@limiter.limit("2 per minute")
def batch_analyze():
    """Analyze multiple images in batch"""
    try:
        if 'images' not in request.files:
            return jsonify({
                'success': False,
                'error': 'No images provided'
            }), 400
        
        files = request.files.getlist('images')
        
        if len(files) > 10:  # Limit batch size
            return jsonify({
                'success': False,
                'error': 'Too many images. Maximum 10 images per batch.'
            }), 400
        
        results = []
        
        for i, file in enumerate(files):
            if file.filename == '':
                continue
            
            if not allowed_file(file.filename):
                results.append({
                    'image_id': i,
                    'success': False,
                    'error': 'Invalid file type'
                })
                continue
            
            try:
                # Read and process image
                image_data = file.read()
                is_valid, message = validate_image_size(image_data)
                
                if not is_valid:
                    results.append({
                        'image_id': i,
                        'success': False,
                        'error': message
                    })
                    continue
                
                image = cv2.imdecode(np.frombuffer(image_data, np.uint8), cv2.IMREAD_COLOR)
                analysis = vision_analyzer.analyze_crop_image(image)
                
                results.append({
                    'image_id': i,
                    'filename': file.filename,
                    'success': True,
                    'analysis': analysis
                })
                
            except Exception as e:
                results.append({
                    'image_id': i,
                    'filename': file.filename,
                    'success': False,
                    'error': str(e)
                })
        
        return jsonify({
            'success': True,
            'batch_results': results,
            'total_images': len(files),
            'successful_analyses': len([r for r in results if r.get('success', False)])
        })
        
    except Exception as e:
        logging.error(f"Error in batch analysis: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Internal server error during batch analysis'
        }), 500

@vision_bp.route('/supported-crops', methods=['GET'])
def get_supported_crops():
    """Get list of supported crop types"""
    return jsonify({
        'success': True,
        'supported_crops': vision_analyzer.crop_classes,
        'total_crops': len(vision_analyzer.crop_classes)
    })

@vision_bp.route('/health-classes', methods=['GET'])
def get_health_classes():
    """Get list of health status classes"""
    return jsonify({
        'success': True,
        'health_classes': vision_analyzer.health_classes,
        'total_classes': len(vision_analyzer.health_classes)
    })

@vision_bp.route('/pest-classes', methods=['GET'])
def get_pest_classes():
    """Get list of pest classes"""
    return jsonify({
        'success': True,
        'pest_classes': vision_analyzer.pest_classes,
        'total_classes': len(vision_analyzer.pest_classes)
    })

@vision_bp.route('/disease-classes', methods=['GET'])
def get_disease_classes():
    """Get list of disease classes"""
    return jsonify({
        'success': True,
        'disease_classes': vision_analyzer.disease_classes,
        'total_classes': len(vision_analyzer.disease_classes)
    })

@vision_bp.route('/model-info', methods=['GET'])
def get_model_info():
    """Get information about loaded models"""
    model_info = {
        'crop_classifier': vision_analyzer.crop_classifier is not None,
        'health_assessor': vision_analyzer.health_assessor is not None,
        'pest_detector': vision_analyzer.pest_detector is not None,
        'disease_detector': vision_analyzer.disease_detector is not None,
        'model_path': vision_analyzer.model_path
    }
    
    return jsonify({
        'success': True,
        'model_info': model_info
    })

# Error handlers
@vision_bp.errorhandler(413)
def too_large(e):
    """Handle file too large error"""
    return jsonify({
        'success': False,
        'error': 'File too large. Maximum size is 16MB.'
    }), 413

@vision_bp.errorhandler(415)
def unsupported_media_type(e):
    """Handle unsupported media type error"""
    return jsonify({
        'success': False,
        'error': 'Unsupported media type. Allowed: PNG, JPG, JPEG, GIF, BMP, TIFF'
    }), 415
