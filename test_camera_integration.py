#!/usr/bin/env python3
"""
Test script for CropAI Camera Integration
Tests the camera analysis functionality
"""

import requests
import json
import numpy as np
from PIL import Image
import io
import base64

def create_test_image():
    """Create a test image for analysis"""
    # Create a simple test image (green rectangle representing a crop)
    img = Image.new('RGB', (224, 224), color='green')
    
    # Add some texture to make it look more like a crop
    pixels = np.array(img)
    for i in range(224):
        for j in range(224):
            # Add some variation to make it look more realistic
            if (i + j) % 10 == 0:
                pixels[i, j] = [0, 100, 0]  # Darker green
            elif (i + j) % 15 == 0:
                pixels[i, j] = [0, 150, 0]  # Lighter green
    
    return Image.fromarray(pixels)

def test_vision_api():
    """Test the vision API endpoints"""
    base_url = "http://localhost:5000"
    
    print("🌾 Testing CropAI Camera Integration")
    print("=" * 50)
    
    # Test 1: Check if vision API is accessible
    print("\n1. Testing Vision API Accessibility...")
    try:
        response = requests.get(f"{base_url}/api/vision/supported-crops")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Vision API accessible - {len(data['supported_crops'])} crops supported")
        else:
            print(f"❌ Vision API not accessible - Status: {response.status_code}")
            return
    except Exception as e:
        print(f"❌ Error accessing Vision API: {e}")
        return
    
    # Test 2: Test crop identification
    print("\n2. Testing Crop Identification...")
    try:
        # Create test image
        test_img = create_test_image()
        
        # Convert to base64
        img_buffer = io.BytesIO()
        test_img.save(img_buffer, format='JPEG')
        img_base64 = base64.b64encode(img_buffer.getvalue()).decode()
        
        # Test crop identification
        response = requests.post(f"{base_url}/api/vision/crop-identification", 
                               json={'image_data': img_base64})
        
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                crop_info = data['crop_identification']
                print(f"✅ Crop Identification: {crop_info['predicted_crop']} (Confidence: {crop_info['confidence']:.2f})")
            else:
                print(f"❌ Crop identification failed: {data.get('error', 'Unknown error')}")
        else:
            print(f"❌ Crop identification request failed - Status: {response.status_code}")
    except Exception as e:
        print(f"❌ Error testing crop identification: {e}")
    
    # Test 3: Test health assessment
    print("\n3. Testing Health Assessment...")
    try:
        response = requests.post(f"{base_url}/api/vision/health-assessment", 
                               json={'image_data': img_base64})
        
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                health_info = data['health_assessment']
                print(f"✅ Health Assessment: {health_info['health_status']} (Score: {health_info.get('health_score', 'N/A')})")
            else:
                print(f"❌ Health assessment failed: {data.get('error', 'Unknown error')}")
        else:
            print(f"❌ Health assessment request failed - Status: {response.status_code}")
    except Exception as e:
        print(f"❌ Error testing health assessment: {e}")
    
    # Test 4: Test complete analysis
    print("\n4. Testing Complete Analysis...")
    try:
        # Convert image to bytes for multipart upload
        img_buffer = io.BytesIO()
        test_img.save(img_buffer, format='JPEG')
        img_data = img_buffer.getvalue()
        
        # Test complete analysis
        files = {'image': ('test_crop.jpg', img_data, 'image/jpeg')}
        data = {'enhance_image': 'true', 'analyze_regions': 'false'}
        
        response = requests.post(f"{base_url}/api/vision/analyze", 
                               files=files, data=data)
        
        if response.status_code == 200:
            result = response.json()
            if result['success']:
                analysis = result['analysis']
                print(f"✅ Complete Analysis Successful:")
                print(f"   - Crop: {analysis['crop_identification']['predicted_crop']}")
                print(f"   - Health Score: {analysis['overall_health_score']:.1f}%")
                print(f"   - Health Status: {analysis['health_assessment']['health_status']}")
                print(f"   - Pest Risk: {analysis['pest_detection']['pest_risk_level']}")
                print(f"   - Disease Risk: {analysis['disease_detection']['disease_risk_level']}")
                print(f"   - Recommendations: {len(analysis['recommendations'])} suggestions")
            else:
                print(f"❌ Complete analysis failed: {result.get('error', 'Unknown error')}")
        else:
            print(f"❌ Complete analysis request failed - Status: {response.status_code}")
    except Exception as e:
        print(f"❌ Error testing complete analysis: {e}")
    
    # Test 5: Test web interface accessibility
    print("\n5. Testing Web Interface...")
    try:
        response = requests.get(f"{base_url}/camera")
        if response.status_code == 200:
            print("✅ Camera web interface accessible")
        else:
            print(f"❌ Camera web interface not accessible - Status: {response.status_code}")
    except Exception as e:
        print(f"❌ Error accessing camera interface: {e}")
    
    # Test 6: Test mobile interface accessibility
    print("\n6. Testing Mobile Interface...")
    try:
        response = requests.get(f"{base_url}/mobile/camera.html")
        if response.status_code == 200:
            print("✅ Mobile camera interface accessible")
        else:
            print(f"❌ Mobile camera interface not accessible - Status: {response.status_code}")
    except Exception as e:
        print(f"❌ Error accessing mobile interface: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 Camera Integration Test Complete!")
    print("\n📱 Access Points:")
    print(f"   - Web Interface: http://localhost:5000/camera")
    print(f"   - Mobile Interface: http://localhost:5000/mobile/camera.html")
    print(f"   - API Documentation: http://localhost:5000/api/docs/")
    print(f"   - Health Check: http://localhost:5000/health")

if __name__ == "__main__":
    test_vision_api()
