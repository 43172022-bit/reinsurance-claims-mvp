#!/usr/bin/env python3
"""
Test comprehensive context-aware OpenRouter validation with rich data
"""

import json
import time
from src.validate import ClaimValidator

def test_context_aware_validation():
    """Test OpenRouter with comprehensive context data"""
    
    print("🚀 TESTING CONTEXT-AWARE OPENROUTER VALIDATION")
    print("=" * 60)
    
    # Create a comprehensive test claim with multiple data sources
    test_claim = {
        "claim_key": "CONTEXT-TEST-001",
        "claim_ids": ["CLM-2024-5567", "FIRE-001-2024"],
        "policy_numbers": ["POL-FIRE-12345", "REI-KE-2024-001"],
        "insured": "Nairobi Manufacturing Ltd",
        "insured_name": "Nairobi Manufacturing Ltd",
        "gross_claim_amount": 150000,
        "currency": "USD",
        "date_of_loss": "2024-09-15",
        "location": "Nairobi Industrial Area, Kenya",
        "coverage_class": "Fire and Allied Perils",
        "country": "Kenya",
        "sources": {
            "notification": {
                "filename": "fire_claim_notification.pdf",
                "content": '''CLAIM NOTIFICATION
                
Date: September 16, 2024
Claim Number: CLM-2024-5567
Policy Number: POL-FIRE-12345
Insured: Nairobi Manufacturing Ltd
Date of Loss: September 15, 2024
Location: Plot 47, Nairobi Industrial Area
Cause of Loss: Fire damage due to electrical fault

Description: Fire started in the electrical panel room at approximately 2:30 AM. Fire brigade responded within 15 minutes. Main production building sustained significant damage. Initial estimate USD 150,000.

Adjuster: John Kiprotich, Kenya Loss Adjusters
Contact: j.kiprotich@kla.co.ke

Documents attached:
- Fire brigade report
- Initial damage assessment photos
- Electrical inspection certificate (expired)
''',
                "extracted_fields": {
                    "claim_number": "CLM-2024-5567",
                    "policy_number": "POL-FIRE-12345",
                    "insured_name": "Nairobi Manufacturing Ltd",
                    "date_of_loss": "2024-09-15",
                    "amount": 150000,
                    "currency": "USD",
                    "cause": "Fire - electrical fault"
                }
            },
            "bordereau": {
                "filename": "quarterly_bordereau_q3_2024.csv",
                "content": '''Policy_Number,Insured,Sum_Insured,Premium,Class,Territory,Inception_Date,Expiry_Date
POL-FIRE-12345,Nairobi Manufacturing Ltd,500000,25000,Fire,Kenya,2024-01-01,2024-12-31
POL-FIRE-12346,Mombasa Textiles Ltd,300000,15000,Fire,Kenya,2024-02-01,2025-01-31''',
                "extracted_fields": {
                    "policy_number": "POL-FIRE-12345",
                    "insured": "Nairobi Manufacturing Ltd",
                    "sum_insured": 500000,
                    "coverage": "Fire",
                    "territory": "Kenya"
                }
            },
            "adjuster_report": {
                "filename": "loss_assessment_report.pdf",
                "content": '''LOSS ADJUSTMENT REPORT
                
Claim: CLM-2024-5567
Date of Inspection: September 18, 2024
Adjuster: John Kiprotich, Certified Loss Adjuster

FINDINGS:
1. Fire originated in electrical panel room due to overloaded circuit
2. Electrical certificate expired 6 months ago (March 2024)
3. Fire suppression system was not operational
4. Building damage: 60% of main production hall
5. Equipment damage: 3 production lines totally destroyed

RECOMMENDED SETTLEMENT: USD 145,000
- Building repair: USD 85,000
- Equipment replacement: USD 60,000

EXCLUSIONS CONSIDERED:
- No war, terrorism, or nuclear risks involved
- No cyber or flood damage
- Electrical fault covered under policy terms

COMPLIANCE ISSUES:
- Expired electrical certificate may affect coverage
- Fire suppression system maintenance overdue
''',
                "extracted_fields": {
                    "settlement_amount": 145000,
                    "adjuster_name": "John Kiprotich",
                    "exclusions": "None applicable",
                    "compliance_issues": ["Expired electrical certificate", "Fire suppression maintenance"]
                }
            }
        }
    }
    
    print(f"📋 Testing comprehensive claim: {test_claim['claim_key']}")
    print(f"💰 Amount: {test_claim['currency']} {test_claim['gross_claim_amount']:,}")
    print(f"🏢 Insured: {test_claim['insured_name']}")
    print(f"📍 Location: {test_claim['location']}")
    print(f"📅 Date of Loss: {test_claim['date_of_loss']}")
    print(f"📄 Sources: {len(test_claim['sources'])} documents")
    
    # Initialize validator
    validator = ClaimValidator()
    
    # Start timing
    start_time = time.time()
    
    try:
        # Run validation with comprehensive context
        print("\\n🔍 Running context-aware OpenRouter validation...")
        result = validator.validate_claim(test_claim)
        
        # Calculate processing time
        processing_time = time.time() - start_time
        
        print(f"\\n✅ CONTEXT-AWARE VALIDATION COMPLETE!")
        print(f"⚡ Processing time: {processing_time:.2f} seconds")
        print(f"📊 Is valid: {result.get('is_valid', False)}")
        print(f"🎯 Confidence: {result.get('confidence_score', 0)}")
        print(f"📝 Recommendation: {result.get('recommendation', 'N/A')}")
        print(f"❌ Issues found: {len(result.get('errors', []))}")
        
        # Check for OpenRouter analysis
        if 'openrouter_analysis' in result:
            analysis = result['openrouter_analysis']
            print(f"\\n🤖 CONTEXT-AWARE OPENROUTER ANALYSIS:")
            print(f"   Recommendation: {analysis.get('recommendation', 'N/A')}")
            print(f"   Confidence: {analysis.get('confidence_score', 0)}%")
            
            if analysis.get('validation_analysis'):
                val = analysis['validation_analysis']
                print(f"   Risk Assessment: {val.get('risk_assessment', 'N/A')}")
                print(f"   Contract Compliance: {val.get('contract_compliance', 'N/A')}")
                
                if val.get('exclusions_detected'):
                    print(f"   Exclusions: {val['exclusions_detected']}")
                
                if val.get('missing_information'):
                    print(f"   Missing Info: {val['missing_information']}")
            
            if analysis.get('summary'):
                print(f"\\n📋 AI Summary:")
                print(f"   {analysis['summary']}")
        
        # Show validation issues with context
        if result.get('errors'):
            print(f"\\n📋 Detailed Validation Issues:")
            for i, error in enumerate(result['errors'], 1):
                print(f"  {i}. {error}")
        
        print(f"\\n🎯 CONTEXT QUALITY ASSESSMENT:")
        if 'expired electrical certificate' in str(result).lower():
            print("   ✅ Identified compliance issues from adjuster report")
        if 'fire suppression' in str(result).lower():
            print("   ✅ Recognized maintenance issues")
        if 'overloaded circuit' in str(result).lower():
            print("   ✅ Understood root cause from detailed content")
        if '145000' in str(result) or '150000' in str(result):
            print("   ✅ Cross-referenced amounts from multiple sources")
            
    except Exception as e:
        processing_time = time.time() - start_time
        print(f"\\n❌ VALIDATION FAILED after {processing_time:.2f}s")
        print(f"Error: {str(e)}")
        return False
    
    print("\\n" + "=" * 60)
    print("🎯 Context-aware OpenRouter validation test complete!")
    return True

if __name__ == "__main__":
    test_context_aware_validation()