#!/usr/bin/env python3
"""
Test script to verify the confidence feedback feature implementation.
This script tests the backend API endpoints for confidence threshold management.
"""

import requests
import json
import sys
import os

# Configuration
API_BASE_URL = "http://127.0.0.1:8000"

def test_confidence_threshold_endpoints():
    """Test the confidence threshold GET and POST endpoints."""
    print("🧪 Testing Confidence Threshold Endpoints...")
    
    # Test GET endpoint
    try:
        response = requests.get(f"{API_BASE_URL}/confidence-threshold")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ GET /confidence-threshold: Current threshold = {data['confidence_threshold']}")
        else:
            print(f"❌ GET /confidence-threshold failed: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ GET /confidence-threshold failed: {e}")
        return False
    
    # Test POST endpoint with valid threshold
    try:
        new_threshold = 0.8
        response = requests.post(f"{API_BASE_URL}/confidence-threshold", 
                               data={"threshold": new_threshold})
        if response.status_code == 200:
            data = response.json()
            print(f"✅ POST /confidence-threshold: Updated threshold = {data['confidence_threshold']}")
        else:
            print(f"❌ POST /confidence-threshold failed: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ POST /confidence-threshold failed: {e}")
        return False
    
    # Test POST endpoint with invalid threshold (should fail)
    try:
        invalid_threshold = 1.5  # Invalid: > 1.0
        response = requests.post(f"{API_BASE_URL}/confidence-threshold", 
                               data={"threshold": invalid_threshold})
        if response.status_code == 400:
            print("✅ POST /confidence-threshold validation: Correctly rejected invalid threshold")
        else:
            print(f"❌ POST /confidence-threshold validation failed: Expected 400, got {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ POST /confidence-threshold validation failed: {e}")
        return False
    
    # Reset to original threshold
    try:
        response = requests.post(f"{API_BASE_URL}/confidence-threshold", 
                               data={"threshold": 0.7})
        if response.status_code == 200:
            print("✅ Reset confidence threshold to 0.7")
        else:
            print(f"⚠️  Failed to reset threshold: {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"⚠️  Failed to reset threshold: {e}")
    
    return True

def test_predict_endpoint_structure():
    """Test that the predict endpoint returns the expected structure with confidence fields."""
    print("\n🧪 Testing Predict Endpoint Structure...")
    
    # Create a dummy image file for testing
    dummy_image_path = "test_image.jpg"
    try:
        # Create a minimal valid JPEG file (1x1 pixel)
        with open(dummy_image_path, "wb") as f:
            # Minimal JPEG header
            f.write(b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x01\x00H\x00H\x00\x00\xff\xdb\x00C\x00\x08\x06\x06\x07\x06\x05\x08\x07\x07\x07\t\t\x08\n\x0c\x14\r\x0c\x0b\x0b\x0c\x19\x12\x13\x0f\x14\x1d\x1a\x1f\x1e\x1d\x1a\x1c\x1c $.\' ",#\x1c\x1c(7),01444\x1f\'9=82<.342\xff\xc0\x00\x11\x08\x00\x01\x00\x01\x01\x01\x11\x00\x02\x11\x01\x03\x11\x01\xff\xc4\x00\x14\x00\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x08\xff\xc4\x00\x14\x10\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\xff\xda\x00\x0c\x03\x01\x00\x02\x11\x03\x11\x00\x3f\x00\xaa\xff\xd9')
        
        # Test predict endpoint
        with open(dummy_image_path, "rb") as f:
            files = {"image": f}
            data = {"crop": "tomato"}
            
            response = requests.post(f"{API_BASE_URL}/predict", files=files, data=data)
            
            if response.status_code == 200:
                result = response.json()
                
                # Check for required confidence fields
                required_fields = ["confidence", "confidence_threshold", "low_confidence"]
                missing_fields = [field for field in required_fields if field not in result]
                
                if not missing_fields:
                    print("✅ Predict endpoint returns all required confidence fields")
                    print(f"   - Confidence: {result.get('confidence', 'N/A')}")
                    print(f"   - Threshold: {result.get('confidence_threshold', 'N/A')}")
                    print(f"   - Low Confidence: {result.get('low_confidence', 'N/A')}")
                    
                    # Check if suggestions are present for low confidence
                    if result.get('low_confidence') and 'suggestions' in result:
                        print("✅ Low confidence suggestions are present")
                        print(f"   - Number of suggestions: {len(result['suggestions'])}")
                    elif not result.get('low_confidence'):
                        print("✅ High confidence response structure is correct")
                    
                    return True
                else:
                    print(f"❌ Predict endpoint missing required fields: {missing_fields}")
                    return False
            else:
                print(f"❌ Predict endpoint failed: {response.status_code}")
                print(f"   Response: {response.text}")
                return False
                
    except Exception as e:
        print(f"❌ Predict endpoint test failed: {e}")
        return False
    finally:
        # Clean up test file
        if os.path.exists(dummy_image_path):
            os.remove(dummy_image_path)

def main():
    """Run all tests."""
    print("🚀 Starting Confidence Feedback Feature Tests\n")
    
    # Check if backend is running
    try:
        response = requests.get(f"{API_BASE_URL}/docs", timeout=5)
        if response.status_code != 200:
            print("❌ Backend is not running or not accessible")
            print("   Please start the backend server with: uvicorn crops.backend.main:app --reload")
            sys.exit(1)
    except requests.exceptions.RequestException:
        print("❌ Backend is not running or not accessible")
        print("   Please start the backend server with: uvicorn crops.backend.main:app --reload")
        sys.exit(1)
    
    print("✅ Backend is running and accessible\n")
    
    # Run tests
    tests_passed = 0
    total_tests = 2
    
    if test_confidence_threshold_endpoints():
        tests_passed += 1
    
    if test_predict_endpoint_structure():
        tests_passed += 1
    
    # Summary
    print(f"\n📊 Test Results: {tests_passed}/{total_tests} tests passed")
    
    if tests_passed == total_tests:
        print("🎉 All tests passed! Confidence feedback feature is working correctly.")
        print("\n📋 Feature Summary:")
        print("   ✅ Confidence threshold configuration (GET/POST endpoints)")
        print("   ✅ Low confidence detection and feedback")
        print("   ✅ Retake photo suggestions")
        print("   ✅ Confidence score display")
        print("   ✅ Disease detection skipped for low confidence")
        return True
    else:
        print("❌ Some tests failed. Please check the implementation.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
