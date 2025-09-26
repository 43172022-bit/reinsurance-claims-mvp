"""
Quick test to verify OpenRouter integration is working
"""
import sys
import os

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

def test_openrouter():
    print("🧪 Testing OpenRouter Integration...")
    
    try:
        from openrouter_ai import analyze_claim_with_openrouter
        
        test_claim = {
            "claim_key": "TEST-QUICK-001",
            "insured_name": "Test Company",
            "gross_claim_amount": 100000,
            "date_of_loss": "2024-03-15",
            "country": "Kenya",
            "sources": {
                "notification": {
                    "text": "Minor equipment malfunction requiring repair"
                }
            }
        }
        
        print("🔄 Running quick analysis...")
        result = analyze_claim_with_openrouter(test_claim, mode="quick")
        
        print(f"✅ Analysis completed successfully!")
        print(f"   Model Used: {result.get('model_used', 'unknown')}")
        print(f"   Recommendation: {result.get('recommendation', 'unknown')}")
        print(f"   Issues: {len(result.get('issues', []))}")
        
        return True
        
    except Exception as e:
        print(f"❌ OpenRouter test failed: {e}")
        return False

def test_dashboard_import():
    print("\n🧪 Testing Dashboard Import...")
    
    try:
        from dashboard import display_processing_results
        print("✅ Dashboard import successful!")
        return True
    except Exception as e:
        print(f"❌ Dashboard import failed: {e}")
        return False

if __name__ == "__main__":
    print("🚀 QUICK SYSTEM TEST")
    print("=" * 30)
    
    openrouter_ok = test_openrouter()
    dashboard_ok = test_dashboard_import()
    
    print("\n📊 TEST RESULTS:")
    print(f"   OpenRouter AI: {'✅ PASS' if openrouter_ok else '❌ FAIL'}")
    print(f"   Dashboard: {'✅ PASS' if dashboard_ok else '❌ FAIL'}")
    
    if openrouter_ok and dashboard_ok:
        print("\n🎉 ALL TESTS PASSED - System is ready!")
        print("💡 To run the dashboard: streamlit run src/dashboard.py")
    else:
        print("\n⚠️ Some tests failed - check the issues above")