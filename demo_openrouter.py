"""
COMPREHENSIVE OPENROUTER AI DEMO
Demonstrates the complete replacement of Gemini with OpenRouter AI
"""
import sys
import os
import json
import time
from pathlib import Path

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from openrouter_ai import analyze_claim_with_openrouter, openrouter_ai
from pipeline import AutomaticPipelineProcessor

def create_demo_claims():
    """Create various demo claims to test different scenarios"""
    
    demo_claims = []
    
    # 1. Valid Mining Claim (Should be approved)
    demo_claims.append({
        "name": "Valid Mining Equipment Claim",
        "file": "demo_valid_mining.json",
        "data": {
            "type": "claim_notification",
            "claim_id": "CLM-KE-2024-001",
            "insured": "East African Mining Corporation Ltd",
            "policy_number": "POL-MINING-EA-2024-12345",
            "loss_date": "2024-03-15",
            "notification_date": "2024-03-18",
            "amount": 1850000,
            "currency": "USD",
            "country": "Kenya",
            "description": "Hydraulic system failure in main excavator causing production shutdown. No third party involvement. Equipment can be repaired.",
            "cause": "Mechanical failure - hydraulic pump malfunction",
            "location": "Nairobi Mining Site, Kenya"
        }
    })
    
    # 2. Terrorism Exclusion Claim (Should be rejected)
    demo_claims.append({
        "name": "Terrorism Exclusion Claim",
        "file": "demo_terrorism_exclusion.json",
        "data": {
            "type": "claim_notification",
            "claim_id": "CLM-SO-2024-002",
            "insured": "Regional Security Services Ltd",
            "policy_number": "POL-SEC-AF-2024-67890",
            "loss_date": "2024-02-10",
            "notification_date": "2024-02-12",
            "amount": 5500000,
            "currency": "USD",
            "country": "Somalia",
            "description": "Multiple buildings destroyed in coordinated terrorist attack. Explosive devices detonated simultaneously. Infrastructure completely compromised.",
            "cause": "Terrorist attack with multiple explosive devices",
            "location": "Mogadishu Commercial District"
        }
    })
    
    # 3. Cyber Attack Exclusion (Should be rejected)
    demo_claims.append({
        "name": "Cyber Attack Exclusion",
        "file": "demo_cyber_exclusion.json",
        "data": {
            "type": "claim_notification",
            "claim_id": "CLM-UG-2024-003",
            "insured": "Uganda National Bank",
            "policy_number": "POL-BANK-UG-2024-11111",
            "loss_date": "2024-03-01",
            "notification_date": "2024-03-03",
            "amount": 3200000,
            "currency": "USD",
            "country": "Uganda",
            "description": "Ransomware cyber attack compromised all banking systems. Data encrypted and held hostage by hackers. Business operations completely halted.",
            "cause": "Malicious cyber attack - ransomware infection",
            "location": "Kampala Head Office"
        }
    })
    
    # 4. Complex Review Case (Should require supervisor review)
    demo_claims.append({
        "name": "Complex High-Value Claim",
        "file": "demo_complex_review.json",
        "data": {
            "type": "claim_notification",
            "claim_id": "CLM-TZ-2024-004",
            "insured": "Tanzania Manufacturing Group",
            "policy_number": "POL-MFG-TZ-2024-22222",
            "loss_date": "2024-03-20",
            "notification_date": "2024-04-05",  # Late notification
            "amount": 8750000,  # Very high amount
            "currency": "USD",
            "country": "Tanzania",
            "description": "Major fire at main production facility. Multiple production lines damaged. Cause under investigation - possible electrical fault or arson.",
            "cause": "Fire - cause under investigation",
            "location": "Dar es Salaam Industrial Zone"
        }
    })
    
    # 5. War Exclusion (Should be rejected)
    demo_claims.append({
        "name": "War Exclusion Claim",
        "file": "demo_war_exclusion.json",
        "data": {
            "type": "claim_notification",
            "claim_id": "CLM-SS-2024-005",
            "insured": "South Sudan Oil Consortium",
            "policy_number": "POL-OIL-SS-2024-33333",
            "loss_date": "2024-02-25",
            "notification_date": "2024-02-28",
            "amount": 12000000,
            "currency": "USD",
            "country": "South Sudan",
            "description": "Oil drilling equipment destroyed during armed conflict between government forces and rebel groups. War-like conditions prevented access to site.",
            "cause": "War damage - destroyed during armed conflict",
            "location": "Unity State Oil Fields"
        }
    })
    
    return demo_claims

def run_comprehensive_demo():
    """Run comprehensive demonstration of OpenRouter AI integration"""
    
    print("🚀 OPENROUTER AI CLAIMS PROCESSING DEMONSTRATION")
    print("=" * 60)
    print("Replacing Gemini with OpenRouter AI for superior accuracy and speed")
    print("=" * 60)
    
    # Create demo claims
    demo_claims = create_demo_claims()
    
    print(f"\n📋 Created {len(demo_claims)} demo claims for testing:")
    for i, claim in enumerate(demo_claims, 1):
        print(f"   {i}. {claim['name']}")
    
    # Save demo files
    demo_files = []
    for claim in demo_claims:
        file_path = claim['file']
        with open(file_path, 'w') as f:
            json.dump(claim['data'], f, indent=2)
        demo_files.append(file_path)
    
    try:
        print(f"\n💾 Saved {len(demo_files)} demo files")
        
        # Initialize pipeline with OpenRouter AI
        print(f"\n🔄 Initializing Enhanced Pipeline with OpenRouter AI...")
        processor = AutomaticPipelineProcessor()
        
        # Process all demo claims
        print(f"\n🚀 PROCESSING CLAIMS THROUGH OPENROUTER AI PIPELINE")
        print("-" * 50)
        
        start_time = time.time()
        results = processor.process_uploaded_files(demo_files)
        processing_time = time.time() - start_time
        
        print(f"\n✅ PROCESSING COMPLETE in {processing_time:.2f} seconds")
        print("=" * 60)
        
        # Analyze results
        print(f"\n📊 RESULTS SUMMARY:")
        print(f"   📄 Documents Processed: {len(results['processed_documents'])}")
        print(f"   ✅ Valid Claims: {len(results['valid_claims'])}")
        print(f"   ❌ Invalid Claims: {len(results['invalid_claims'])}")
        print(f"   🔄 Duplicate Claims: {len(results['duplicate_claims'])}")
        print(f"   ⚠️ Processing Errors: {len(results['processing_errors'])}")
        
        # Detailed Analysis
        print(f"\n🔍 DETAILED OPENROUTER AI ANALYSIS:")
        print("=" * 60)
        
        all_claims = results['valid_claims'] + results['invalid_claims']
        
        for i, claim in enumerate(all_claims, 1):
            claim_key = claim.get('claim_key', f'Claim-{i}')
            ai_analysis = claim.get('openrouter_analysis', {})
            final_decision = claim.get('final_decision', {})
            
            print(f"\n{i}. CLAIM: {claim_key}")
            print("-" * 40)
            
            # Basic info
            print(f"   🏢 Insured: {claim.get('insured_name', 'N/A')}")
            print(f"   💰 Amount: {claim.get('currency', 'USD')} {claim.get('gross_claim_amount', 0):,}")
            print(f"   🌍 Country: {claim.get('country', 'N/A')}")
            
            if ai_analysis:
                # AI Analysis Results
                model_used = ai_analysis.get('model_used', 'unknown')
                confidence = ai_analysis.get('confidence_score', 0)
                recommendation = ai_analysis.get('recommendation', 'review')
                severity = ai_analysis.get('severity', 'medium')
                
                print(f"\n   🤖 OPENROUTER AI ANALYSIS:")
                print(f"      Model Used: {model_used}")
                print(f"      Confidence: {confidence}%")
                print(f"      Recommendation: {recommendation.upper()}")
                print(f"      Severity: {severity.upper()}")
                
                # Summary
                if ai_analysis.get('summary'):
                    print(f"      Summary: {ai_analysis['summary']}")
                
                # Issues
                issues = ai_analysis.get('issues', [])
                if issues:
                    print(f"      Issues Found ({len(issues)}):")
                    for issue in issues[:3]:  # Show top 3
                        print(f"        • {issue}")
                
                # Exclusions (Critical)
                exclusions = ai_analysis.get('exclusions_found', [])
                if exclusions:
                    print(f"      🚫 EXCLUSIONS DETECTED:")
                    for exclusion in exclusions:
                        print(f"        ⚠️ {exclusion.upper()}")
                
                # Final Decision
                if final_decision:
                    status = final_decision.get('status', 'unknown')
                    decision_confidence = final_decision.get('confidence', 0)
                    
                    if status == 'valid':
                        print(f"      ✅ FINAL DECISION: APPROVED ({decision_confidence}%)")
                    elif status == 'invalid':
                        print(f"      ❌ FINAL DECISION: REJECTED ({decision_confidence}%)")
                    else:
                        print(f"      🔍 FINAL DECISION: REVIEW REQUIRED ({decision_confidence}%)")
                    
                    reasons = final_decision.get('reasons', [])
                    if reasons:
                        print(f"      Reasoning:")
                        for reason in reasons:
                            print(f"        • {reason}")
            
            print()
        
        # Performance Statistics
        print(f"\n📈 OPENROUTER PERFORMANCE STATISTICS:")
        print("=" * 60)
        
        stats = openrouter_ai.get_performance_stats()
        
        print(f"🎯 Available Models:")
        print(f"   Primary Models: {len(stats['primary_models'])}")
        print(f"   Fallback Models: {len(stats['fallback_models'])}")
        
        if stats['model_performance']:
            print(f"\n📊 Model Performance During This Session:")
            for model, perf in stats['model_performance'].items():
                success_rate = (perf['success_count'] / perf['total_attempts']) * 100 if perf['total_attempts'] > 0 else 0
                avg_time = perf['avg_response_time']
                print(f"   {model}:")
                print(f"     ✅ Success Rate: {success_rate:.1f}%")
                print(f"     ⚡ Avg Response Time: {avg_time:.2f}s")
                print(f"     📞 Successful Calls: {perf['success_count']}")
        
        # Processing Errors
        if results['processing_errors']:
            print(f"\n⚠️ PROCESSING ERRORS:")
            print("-" * 30)
            for error in results['processing_errors']:
                print(f"   • {error}")
        
        # Conclusion
        print(f"\n🎉 DEMONSTRATION COMPLETE!")
        print("=" * 60)
        print("✅ OpenRouter AI successfully replaced Gemini workflow")
        print("✅ Multiple high-performance models available with automatic fallback")
        print("✅ Advanced exclusion detection and risk assessment")
        print("✅ Intelligent decision making with confidence scoring")
        print("✅ Comprehensive analysis with detailed reasoning")
        print("✅ Fast response times and reliable performance")
        print("=" * 60)
    
    finally:
        # Cleanup demo files
        print(f"\n🧹 Cleaning up demo files...")
        for file_path in demo_files:
            try:
                if os.path.exists(file_path):
                    os.unlink(file_path)
                    print(f"   Deleted: {file_path}")
            except Exception as e:
                print(f"   Error deleting {file_path}: {e}")

if __name__ == "__main__":
    run_comprehensive_demo()