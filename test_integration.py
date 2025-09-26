"""
Test OpenRouter Integration with Claims Processing Pipeline
"""
import sys
import os
import json
from pathlib import Path

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from openrouter_ai import analyze_claim_with_openrouter, openrouter_ai
from pipeline import AutomaticPipelineProcessor
from ingest import DocumentIngestor
from harmonize import ClaimHarmonizer
from dedupe import ClaimDeduplicator

def test_openrouter_integration():
    """Test the complete OpenRouter integration"""
    
    print("🚀 TESTING OPENROUTER INTEGRATION")
    print("=" * 50)
    
    # Test 1: Basic AI Analysis
    print("\n1. TESTING BASIC AI ANALYSIS")
    test_claim = {
        "claim_key": "TEST-OR-001",
        "insured_name": "East African Mining Corporation",
        "policy_numbers": ["POL-EA-2024-12345"],
        "claim_ids": ["CLM-001", "CLM-002"],
        "date_of_loss": "2024-03-15",
        "notification_date": "2024-03-20",
        "gross_claim_amount": 2500000,
        "currency": "USD",
        "country": "Kenya",
        "coverage_class": "Property Damage",
        "sources": {
            "notification": {
                "text": "Major equipment failure in mining operations. Multiple excavators damaged due to hydraulic system failure. Estimated damage $2.5M USD. No injuries reported."
            },
            "email": {
                "subject": "URGENT: Mining Equipment Failure - Kenya Site",
                "body": "Please be advised of significant equipment damage at our Kenya mining site. Initial assessment shows hydraulic system failure affecting 3 major excavators."
            }
        }
    }
    
    # Quick validation test
    print("🔄 Running quick validation...")
    quick_result = analyze_claim_with_openrouter(test_claim, mode="quick")
    print(f"✅ Quick analysis completed using: {quick_result.get('model_used', 'unknown')}")
    print(f"📊 Issues found: {len(quick_result.get('issues', []))}")
    print(f"⚖️ Severity: {quick_result.get('severity', 'unknown')}")
    print(f"🎯 Recommendation: {quick_result.get('recommendation', 'unknown')}")
    
    # Advanced analysis test
    print("\n🔄 Running advanced analysis...")
    advanced_result = analyze_claim_with_openrouter(test_claim, mode="advanced")
    print(f"✅ Advanced analysis completed using: {advanced_result.get('model_used', 'unknown')}")
    print(f"📊 Confidence: {advanced_result.get('confidence_score', 0)}%")
    print(f"📝 Summary: {advanced_result.get('summary', 'N/A')}")
    print(f"🔍 Issues: {len(advanced_result.get('issues', []))}")
    
    if advanced_result.get('issues'):
        print("   Issues found:")
        for issue in advanced_result.get('issues', [])[:3]:
            print(f"   • {issue}")
    
    # Test 2: Problem Claim with Exclusions
    print("\n2. TESTING EXCLUSION DETECTION")
    exclusion_claim = {
        "claim_key": "TEST-OR-002-EXCLUSION",
        "insured_name": "Regional Security Services",
        "gross_claim_amount": 5000000,
        "date_of_loss": "2024-02-10",
        "country": "Somalia",
        "sources": {
            "incident_report": {
                "text": "Significant property damage due to terrorist attack on facility. Multiple buildings destroyed by explosive devices. War-like conditions in the area contributed to security breach."
            }
        }
    }
    
    print("🔄 Testing exclusion detection...")
    exclusion_result = analyze_claim_with_openrouter(exclusion_claim, mode="advanced")
    print(f"✅ Exclusion test completed using: {exclusion_result.get('model_used', 'unknown')}")
    print(f"🚫 Exclusions found: {exclusion_result.get('exclusions_found', [])}")
    print(f"⚖️ Severity: {exclusion_result.get('severity', 'unknown')}")
    print(f"🎯 Recommendation: {exclusion_result.get('recommendation', 'unknown')}")
    
    # Test 3: Complete Pipeline Integration
    print("\n3. TESTING COMPLETE PIPELINE INTEGRATION")
    
    # Create test document
    test_doc_path = "test_claim_document.json"
    test_document = {
        "type": "claim_notification",
        "claim_id": "TEST-PIPELINE-001",
        "insured": "Test Insurance Company Ltd",
        "policy_number": "TEST-POL-2024-001",
        "loss_date": "2024-03-10",
        "amount": 1250000,
        "currency": "USD",
        "description": "Equipment malfunction causing production line shutdown"
    }
    
    # Save test document
    with open(test_doc_path, 'w') as f:
        json.dump(test_document, f, indent=2)
    
    try:
        # Test pipeline processing
        print("🔄 Testing complete pipeline with OpenRouter AI...")
        processor = AutomaticPipelineProcessor()
        
        results = processor.process_uploaded_files([test_doc_path])
        
        print(f"✅ Pipeline processing completed")
        print(f"📄 Documents processed: {len(results['processed_documents'])}")
        print(f"✅ Valid claims: {len(results['valid_claims'])}")
        print(f"❌ Invalid claims: {len(results['invalid_claims'])}")
        print(f"⚠️ Errors: {len(results['processing_errors'])}")
        
        # Show AI analysis results
        all_claims = results['valid_claims'] + results['invalid_claims']
        for claim in all_claims:
            ai_analysis = claim.get('openrouter_analysis', {})
            final_decision = claim.get('final_decision', {})
            
            if ai_analysis:
                print(f"\n🤖 AI Analysis for {claim.get('claim_key', 'Unknown')}:")
                print(f"   Model: {ai_analysis.get('model_used', 'unknown')}")
                print(f"   Confidence: {ai_analysis.get('confidence_score', 0)}%")
                print(f"   Recommendation: {ai_analysis.get('recommendation', 'unknown')}")
                print(f"   Final Status: {final_decision.get('status', 'unknown')}")
        
        if results['processing_errors']:
            print("\n❌ Processing Errors:")
            for error in results['processing_errors']:
                print(f"   • {error}")
    
    finally:
        # Cleanup
        if os.path.exists(test_doc_path):
            os.unlink(test_doc_path)
    
    # Test 4: Performance Statistics
    print("\n4. OPENROUTER PERFORMANCE STATISTICS")
    stats = openrouter_ai.get_performance_stats()
    
    print(f"🎯 Primary Models: {len(stats['primary_models'])}")
    print(f"🔄 Fallback Models: {len(stats['fallback_models'])}")
    
    if stats['model_performance']:
        print("\n📊 Model Performance:")
        for model, perf in stats['model_performance'].items():
            success_rate = (perf['success_count'] / perf['total_attempts']) * 100 if perf['total_attempts'] > 0 else 0
            avg_time = perf['avg_response_time']
            print(f"   {model}:")
            print(f"     Success Rate: {success_rate:.1f}%")
            print(f"     Avg Response Time: {avg_time:.2f}s")
            print(f"     Successful Calls: {perf['success_count']}")
    
    print("\n✅ OPENROUTER INTEGRATION TEST COMPLETED")
    print("=" * 50)

if __name__ == "__main__":
    test_openrouter_integration()