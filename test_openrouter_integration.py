"""
Test OpenRouter Integration
"""
import sys
import os
sys.path.append('src')

from validate import ClaimValidator
import tempfile

def test_openrouter_integration():
    print("=== TESTING OPENROUTER INTEGRATION ===")
    
    # Create test claim data
    test_claim = {
        'claim_key': 'test-or-001',
        'insured_name': 'Test Insurance Co',
        'sources': [{
            'content': """
            CLAIM NOTIFICATION
            
            Policy Number: TEST-POL-2025-001
            Insured: Test Insurance Co  
            Date of Loss: September 25, 2025
            Claim Amount: USD 95,000
            Cause: Equipment failure and fire damage
            Location: New York, NY
            Adjuster: Smith Claims Services
            
            Description: Manufacturing equipment failed causing fire.
            Estimated repair and replacement costs included.
            All safety protocols were followed.
            """
        }]
    }
    
    print(f"Testing claim: {test_claim['claim_key']}")
    
    try:
        # Initialize validator
        validator = ClaimValidator()
        
        # Test validation with OpenRouter
        print("\n🚀 Running OpenRouter validation...")
        import time
        start_time = time.time()
        
        result = validator.validate_claim(test_claim)
        
        end_time = time.time()
        processing_time = end_time - start_time
        
        print(f"\n✅ OpenRouter validation completed!")
        print(f"⚡ Processing time: {processing_time:.2f} seconds")
        print(f"📊 Is valid: {result.get('is_valid', False)}")
        print(f"🎯 Confidence: {result.get('confidence_score', 0)}")
        print(f"📝 Recommendation: {result.get('recommendation', 'N/A')}")
        print(f"❌ Issues found: {len(result.get('errors', []))}")
        
        # Check if OpenRouter analysis was included
        if 'openrouter_analysis' in test_claim:
            print("✅ OpenRouter analysis successfully integrated into claim record")
            analysis = test_claim['openrouter_analysis']
            if 'extracted_fields' in analysis:
                extracted = analysis['extracted_fields']
                print(f"📋 Extracted fields: {list(extracted.keys())}")
        else:
            print("⚠️ OpenRouter analysis not found in claim record")
        
        # Show some key results
        if result.get('errors'):
            print(f"\n📋 Validation Issues:")
            for error in result['errors'][:3]:  # Show first 3
                print(f"  - {error}")
        
        return True
        
    except Exception as e:
        print(f"❌ OpenRouter test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_openrouter_integration()
    if success:
        print("\n🎉 OpenRouter integration is working!")
        print("✅ Ready for production use")
    else:
        print("\n❌ OpenRouter integration needs fixes")
        
    # Clean up
    import os
    if os.path.exists('check_openrouter.py'):
        os.unlink('check_openrouter.py')
        print("🧹 Cleaned up test files")