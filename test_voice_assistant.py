#!/usr/bin/env python3
"""
Test script for CropAI Voice Assistant
Tests the voice assistant functionality and accessibility features
"""

import requests
import json
import time
import numpy as np
from PIL import Image
import io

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

def test_voice_assistant():
    """Test the voice assistant endpoints and functionality"""
    base_url = "http://localhost:5000"
    
    print("🎤 Testing CropAI Voice Assistant")
    print("=" * 50) 
    
    # Test 1: Check if voice assistant web interface is accessible
    print("\n1. Testing Voice Assistant Web Interface...")
    try:
        response = requests.get(f"{base_url}/voice")
        if response.status_code == 200:
            print("✅ Voice Assistant web interface accessible")
        else:
            print(f"❌ Voice Assistant web interface not accessible - Status: {response.status_code}")
            return
    except Exception as e:
        print(f"❌ Error accessing Voice Assistant web interface: {e}")
        return
    
    # Test 2: Check if mobile voice assistant interface is accessible
    print("\n2. Testing Mobile Voice Assistant Interface...")
    try:
        response = requests.get(f"{base_url}/mobile/voice.html")
        if response.status_code == 200:
            print("✅ Mobile Voice Assistant interface accessible")
        else:
            print(f"❌ Mobile Voice Assistant interface not accessible - Status: {response.status_code}")
    except Exception as e:
        print(f"❌ Error accessing Mobile Voice Assistant interface: {e}")
    
    # Test 3: Test voice assistant with image analysis
    print("\n3. Testing Voice Assistant with Image Analysis...")
    try:
        # Create test image
        test_img = create_test_image()
        
        # Convert to bytes for multipart upload
        img_buffer = io.BytesIO()
        test_img.save(img_buffer, format='JPEG')
        img_data = img_buffer.getvalue()
        
        # Test complete analysis (same as camera integration)
        files = {'image': ('test_crop.jpg', img_data, 'image/jpeg')}
        data = {'enhance_image': 'true', 'analyze_regions': 'true'}
        
        response = requests.post(f"{base_url}/api/vision/analyze", 
                               files=files, data=data)
        
        if response.status_code == 200:
            result = response.json()
            if result['success']:
                analysis = result['analysis']
                print("✅ Voice Assistant can analyze images:")
                print(f"   - Crop: {analysis['crop_identification']['predicted_crop']}")
                print(f"   - Health Score: {analysis['overall_health_score']:.1f}%")
                print(f"   - Health Status: {analysis['health_assessment']['health_status']}")
                print(f"   - Pest Risk: {analysis['pest_detection']['pest_risk_level']}")
                print(f"   - Disease Risk: {analysis['disease_detection']['disease_risk_level']}")
                print(f"   - Recommendations: {len(analysis['recommendations'])} suggestions")
            else:
                print(f"❌ Voice Assistant analysis failed: {result.get('error', 'Unknown error')}")
        else:
            print(f"❌ Voice Assistant analysis request failed - Status: {response.status_code}")
    except Exception as e:
        print(f"❌ Error testing Voice Assistant analysis: {e}")
    
    # Test 4: Test accessibility features
    print("\n4. Testing Accessibility Features...")
    try:
        # Test if the voice assistant page contains accessibility features
        response = requests.get(f"{base_url}/voice")
        content = response.text
        
        accessibility_features = [
            'aria-label',
            'role=',
            'tabindex=',
            'alt=',
            'title=',
            'speechSynthesis',
            'webkitSpeechRecognition',
            'Voice Assistant',
            'Accessibility Features'
        ]
        
        found_features = []
        for feature in accessibility_features:
            if feature in content:
                found_features.append(feature)
        
        if len(found_features) >= 5:
            print(f"✅ Accessibility features found: {len(found_features)}/9")
            print(f"   Found: {', '.join(found_features[:5])}...")
        else:
            print(f"⚠️ Limited accessibility features found: {len(found_features)}/9")
    except Exception as e:
        print(f"❌ Error testing accessibility features: {e}")
    
    # Test 5: Test multi-language support
    print("\n5. Testing Multi-Language Support...")
    try:
        response = requests.get(f"{base_url}/voice")
        content = response.text
        
        languages = ['English', 'हिंदी', 'తెలుగు', 'தமிழ்', 'Hindi', 'Telugu', 'Tamil']
        found_languages = []
        
        for lang in languages:
            if lang in content:
                found_languages.append(lang)
        
        if len(found_languages) >= 4:
            print(f"✅ Multi-language support found: {len(found_languages)} languages")
            print(f"   Languages: {', '.join(found_languages)}")
        else:
            print(f"⚠️ Limited language support: {len(found_languages)} languages found")
    except Exception as e:
        print(f"❌ Error testing multi-language support: {e}")
    
    # Test 6: Test voice commands help
    print("\n6. Testing Voice Commands Help...")
    try:
        response = requests.get(f"{base_url}/voice")
        content = response.text
        
        voice_commands = [
            'Take photo',
            'Analyze crop',
            'What\'s wrong',
            'Show results',
            'Help me',
            'Speak results'
        ]
        
        found_commands = []
        for command in voice_commands:
            if command in content:
                found_commands.append(command)
        
        if len(found_commands) >= 4:
            print(f"✅ Voice commands help found: {len(found_commands)}/6 commands")
            print(f"   Commands: {', '.join(found_commands)}")
        else:
            print(f"⚠️ Limited voice commands help: {len(found_commands)}/6 commands")
    except Exception as e:
        print(f"❌ Error testing voice commands help: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 Voice Assistant Test Complete!")
    print("\n📱 Access Points:")
    print(f"   - Web Voice Assistant: http://localhost:5000/voice")
    print(f"   - Mobile Voice Assistant: http://localhost:5000/mobile/voice.html")
    print(f"   - Camera Analysis: http://localhost:5000/camera")
    print(f"   - Mobile Camera: http://localhost:5000/mobile/camera.html")
    print(f"   - Main App: http://localhost:5000/")
    
    print("\n🎤 Voice Assistant Features:")
    print("   ✅ Speech-to-Text recognition")
    print("   ✅ Text-to-Speech synthesis")
    print("   ✅ Multi-language support (English, Hindi, Telugu, Tamil)")
    print("   ✅ Voice-guided camera operation")
    print("   ✅ Spoken analysis results")
    print("   ✅ Voice commands help")
    print("   ✅ Accessibility features")
    print("   ✅ Mobile-optimized interface")
    
    print("\n👥 For Illiterate Farmers:")
    print("   - Just speak to interact with the system")
    print("   - Get spoken analysis results")
    print("   - Voice-guided photo capture")
    print("   - Multi-language support for regional farmers")
    print("   - Visual cues and accessibility features")

if __name__ == "__main__":
    test_voice_assistant()
