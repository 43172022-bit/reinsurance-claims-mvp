#!/usr/bin/env python3
"""
Test script for enhanced insurance document processing with 5 specific document types
"""

import os
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from ingest import DocumentIngestor
from harmonize import ClaimHarmonizer
from validate import ClaimValidator
import json

def test_document_type_detection():
    """Test enhanced document type detection for 5 insurance document types"""
    print("=== TESTING DOCUMENT TYPE DETECTION ===")
    
    ingestor = DocumentIngestor()
    
    test_cases = [
        # Claims Notification Documents
        {
            'filename': 'claim_notification_001.json',
            'content': 'Claim notification for policy ABC123. Loss date: 2024-01-15. Claim number: CLM001. Initial reserve estimate: $50,000.',
            'expected': 'notification'
        },
        {
            'filename': 'first_notice_loss.txt',
            'content': 'First notice of loss. Policy number: POL456. Date of loss: 2024-02-01. Incident: Vehicle collision.',
            'expected': 'notification'
        },
        
        # Claims Bordereaux
        {
            'filename': 'claims_bordereau_q1.csv',
            'content': 'Claims bordereau for Q1 2024. Premium: $100,000. Total claims: $75,000. Loss ratio: 75%. Commission: 15%.',
            'expected': 'bordereau'
        },
        {
            'filename': 'statistical_report.xlsx',
            'content': 'Statistical report showing premium income and claims summary for the quarter.',
            'expected': 'bordereau'
        },
        
        # Cedant/Insurer Statements
        {
            'filename': 'cedant_statement_jan2024.txt',
            'content': 'Cedant statement for January 2024. Balance due: $25,000. Payment due date: 2024-02-15.',
            'expected': 'cedant_statement'
        },
        {
            'filename': 'account_statement.pdf',
            'content': 'Statement of account showing outstanding balance and recent settlements.',
            'expected': 'cedant_statement'
        },
        
        # Treaty Slips/Contracts
        {
            'filename': 'treaty_eastafrica_2024.txt',
            'content': 'Reinsurance treaty contract. Surplus treaty with 90% retention. Excess of loss coverage. Quota share arrangement.',
            'expected': 'treaty_contract'
        },
        {
            'filename': 'reinsurance_contract.docx',
            'content': 'Treaty slip for proportional reinsurance. Coverage limit: $1M. Surplus lines arrangement.',
            'expected': 'treaty_contract'
        },
        
        # SICS Treaty Slips
        {
            'filename': 'sics_extract_q1_2024.json',
            'content': 'SICS treaty slip for London Market. Syndicate 123. Managing agent: ABC Underwriters. Lloyds market coverage.',
            'expected': 'sics_treaty'
        },
        {
            'filename': 'london_market_slip.txt',
            'content': 'London market treaty. Lead underwriter: XYZ Ltd. Following market participation. SICS system reference.',
            'expected': 'sics_treaty'
        }
    ]
    
    results = []
    for test_case in test_cases:
        detected = ingestor.detect_document_type(test_case['filename'], test_case['content'])
        success = detected == test_case['expected']
        
        print(f"File: {test_case['filename']}")
        print(f"Expected: {test_case['expected']}, Detected: {detected} {'✓' if success else '✗'}")
        print(f"Content sample: {test_case['content'][:100]}...")
        print()
        
        results.append({
            'filename': test_case['filename'],
            'expected': test_case['expected'],
            'detected': detected,
            'success': success
        })
    
    success_rate = sum(1 for r in results if r['success']) / len(results) * 100
    print(f"Document Type Detection Success Rate: {success_rate:.1f}%")
    return results

def test_openrouter_integration():
    """Test OpenRouter API integration with insurance-specific prompts"""
    print("\n=== TESTING OPENROUTER INTEGRATION ===")
    
    validator = ClaimValidator()
    
    # Test with a sample notification document
    test_document = {
        'filename': 'test_claim_notification.json',
        'content': '''
        {
            "claim_number": "CLM001234",
            "policy_number": "POL789456",
            "insured_name": "East Africa Manufacturing Ltd",
            "date_of_loss": "2024-01-15",
            "loss_description": "Fire damage to warehouse facility",
            "estimated_amount": "$125,000",
            "location": "Nairobi, Kenya",
            "cause_of_loss": "Electrical fire",
            "adjuster": "Kenya Loss Adjusters Ltd"
        }
        ''',
        'doc_type': 'notification'
    }
    
    try:
        print("Testing OpenRouter API call with notification document...")
        
        # Create a test record that matches the expected format
        test_record = {
            'claim_key': 'test_claim',
            'sources': {
                'notification': {
                    'filename': test_document['filename'],
                    'content': test_document['content']
                }
            }
        }
        
        analysis = validator._call_openrouter_api(test_record, test_document['content'])
        
        if analysis:
            print("✓ OpenRouter API call successful")
            print(f"Analysis type: {type(analysis)}")
            
            if isinstance(analysis, dict):
                print(f"Keys found: {list(analysis.keys())}")
                
                # Check for required fields
                required_fields = ['extracted_fields', 'validation_analysis', 'detailed_reasoning']
                missing_fields = [field for field in required_fields if field not in analysis]
                
                if not missing_fields:
                    print("✓ All required analysis fields present")
                    
                    # Check validation decision
                    validation = analysis.get('validation_analysis', {})
                    decision = validation.get('final_decision', 'Unknown')
                    confidence = validation.get('confidence_score', 0)
                    
                    print(f"Validation Decision: {decision}")
                    print(f"Confidence Score: {confidence}")
                    print(f"Document Type Detected: {analysis.get('document_type_detected', 'Unknown')}")
                    
                else:
                    print(f"✗ Missing required fields: {missing_fields}")
            else:
                print(f"✗ Unexpected analysis format: {type(analysis)}")
        else:
            print("✗ OpenRouter API call failed - no response")
            
    except Exception as e:
        print(f"✗ OpenRouter API test failed: {str(e)}")

def test_harmonization_enhancements():
    """Test enhanced harmonization for insurance document types"""
    print("\n=== TESTING HARMONIZATION ENHANCEMENTS ===")
    
    harmonizer = ClaimHarmonizer()
    
    # Test documents representing all 5 types
    test_documents = [
        {
            'filename': 'notification.json',
            'doc_type': 'notification',
            'extracted_fields': {
                'claim_number': 'CLM001',
                'policy_number': 'POL123',
                'insured_name': 'Test Company Ltd',
                'date_of_loss': '2024-01-15',
                'gross_claim_amount': 50000,
                'currency': 'USD'
            },
            'content': 'Notification content'
        },
        {
            'filename': 'bordereau.csv',
            'doc_type': 'bordereau',
            'extracted_fields': {
                'premium': 100000,
                'total_claims': 75000,
                'loss_ratio': 0.75
            },
            'content': 'Bordereau statistical data'
        },
        {
            'filename': 'cedant_statement.txt',
            'doc_type': 'cedant_statement',
            'extracted_fields': {
                'cedant': 'Reinsurance Company Ltd',
                'amount': 25000,
                'balance_due': 25000
            },
            'content': 'Cedant statement content'
        },
        {
            'filename': 'treaty_contract.pdf',
            'doc_type': 'treaty_contract',
            'extracted_fields': {
                'coverage_type': 'Surplus Treaty',
                'retention': '90%',
                'limit': 1000000
            },
            'content': 'Treaty contract surplus lines arrangement'
        },
        {
            'filename': 'sics_treaty.txt',
            'doc_type': 'sics_treaty',
            'extracted_fields': {
                'syndicate': '123',
                'managing_agent': 'London Underwriters Ltd'
            },
            'content': 'SICS treaty syndicate 123 managing agent London Underwriters'
        }
    ]
    
    print("Processing documents through harmonization...")
    unified_records = harmonizer.to_unified_records(test_documents)
    
    print(f"✓ Processed {len(test_documents)} documents into {len(unified_records)} unified records")
    
    for i, record in enumerate(unified_records):
        print(f"\nRecord {i+1}:")
        print(f"  Claim Key: {record['claim_key']}")
        print(f"  Status: {record['status']}")
        print(f"  Document Types: {list(record['sources'].keys())}")
        print(f"  Insured: {record['insured_name']}")
        print(f"  Amount: {record['currency']} {record['gross_claim_amount']:,}")

def main():
    """Run all insurance document processing tests"""
    print("ENHANCED INSURANCE DOCUMENT PROCESSING TEST SUITE")
    print("=" * 60)
    
    try:
        # Test 1: Document type detection
        detection_results = test_document_type_detection()
        
        # Test 2: OpenRouter integration
        test_openrouter_integration()
        
        # Test 3: Harmonization enhancements
        test_harmonization_enhancements()
        
        print("\n" + "=" * 60)
        print("TEST SUITE COMPLETED")
        
        # Summary
        detection_success = sum(1 for r in detection_results if r['success']) / len(detection_results) * 100
        print(f"Overall Document Detection Success: {detection_success:.1f}%")
        print("OpenRouter Integration: Enhanced for insurance analysis")
        print("Harmonization: Updated for 5 insurance document types")
        
    except Exception as e:
        print(f"Test suite failed: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()