#!/usr/bin/env python3
"""
Test the complete OpenRouter integration with a real claim processing
"""

import json
import time
from src.validate import ClaimValidator

def test_complete_openrouter_pipeline():
    """Test end-to-end OpenRouter claim processing"""
    
    print("🚀 TESTING COMPLETE OPENROUTER PIPELINE")
    print("=" * 50)
    
    # Create a test claim with proper structure
    test_claim = {
        "claim_key": "TEST-OR-001",
        "insured": "Test Insurance Co",
        "policy_number": "POL-TEST-001",
        "gross_claim_amount": 75000,
        "currency": "USD",
        "date_of_loss": "2024-09-15",
        "coverage_class": "Fire",
        "country": "Kenya",
        "sources": {
            "notification": {
                "content": "Fire damage at industrial facility. Estimated loss USD 75,000. Date of loss: September 15, 2024. Policy POL-TEST-001.",
                "extracted_fields": {
                    "claim_amount": 75000,
                    "currency": "USD",
                    "date_of_loss": "2024-09-15"
                }
            }
        }
    }
    
    print(f"📋 Testing claim: {test_claim['claim_key']}")
    print(f"💰 Amount: {test_claim['currency']} {test_claim['gross_claim_amount']:,}")
    
    # Initialize validator
    validator = ClaimValidator()
    
    # Start timing
    start_time = time.time()
    
    try:
        # Run validation with OpenRouter
        print("\\n🔍 Running OpenRouter validation...")
        result = validator.validate_claim(test_claim)
        
        # Calculate processing time
        processing_time = time.time() - start_time
        
        print(f"\\n✅ VALIDATION COMPLETE!")
        print(f"⚡ Processing time: {processing_time:.2f} seconds")
        print(f"📊 Is valid: {result.get('is_valid', False)}")
        print(f"🎯 Confidence: {result.get('confidence_score', 0)}")
        print(f"📝 Recommendation: {result.get('recommendation', 'N/A')}")
        print(f"❌ Issues found: {len(result.get('errors', []))}")
        
        # Check for OpenRouter analysis
        if 'openrouter_analysis' in result:
            analysis = result['openrouter_analysis']
            print(f"\\n🤖 OPENROUTER AI ANALYSIS:")
            print(f"   Recommendation: {analysis.get('recommendation', 'N/A')}")
            print(f"   Confidence: {analysis.get('confidence_score', 0)}%")
            print(f"   Summary: {analysis.get('summary', 'N/A')[:100]}...")
        else:
            print("\\n⚠️ OpenRouter analysis not found in result")
        
        # Show any validation issues
        if result.get('errors'):
            print(f"\\n📋 Validation Issues:")
            for i, error in enumerate(result['errors'][:3], 1):
                print(f"  {i}. {error}")
        
        if processing_time < 10:
            print(f"\\n🎉 SUCCESS: OpenRouter processing completed in {processing_time:.2f}s!")
            print("✅ Much faster than Gemini's 60+ second timeouts!")
        else:
            print(f"\\n⚠️ Processing took {processing_time:.2f}s - slower than expected")
            
    except Exception as e:
        processing_time = time.time() - start_time
        print(f"\\n❌ VALIDATION FAILED after {processing_time:.2f}s")
        print(f"Error: {str(e)}")
        return False
    
    print("\\n" + "=" * 50)
    print("🎯 OpenRouter integration test complete!")
    return True

if __name__ == "__main__":
    test_complete_openrouter_pipeline()