#!/usr/bin/env python3
import google.generativeai as genai

def test_gemini_api():
    """Quick test of Gemini API functionality"""
    
    # Configure Gemini
    genai.configure(api_key="AIzaSyAd83qZMS3wU3O7vfNeDZ6BqkmYdlVGw6Q")
    model = genai.GenerativeModel('gemini-2.0-flash-exp')
    
    # Test basic functionality
    test_prompt = """
    Analyze this sample insurance claim:
    
    Claim ID: TEST-001
    Policy Number: POL-123456
    Loss Type: Fire
    Loss Amount: $50,000
    Date of Loss: 2024-01-15
    
    Extract the following information:
    1. All field values
    2. Determine if this appears to be a valid claim
    3. Provide a brief assessment
    """
    
    try:
        print("🚀 Testing Gemini API...")
        response = model.generate_content(test_prompt)
        print("✅ API Response:")
        print(response.text)
        print("\n🎉 Gemini API is working correctly!")
        return True
    except Exception as e:
        print(f"❌ API Error: {e}")
        return False

if __name__ == "__main__":
    test_gemini_api()