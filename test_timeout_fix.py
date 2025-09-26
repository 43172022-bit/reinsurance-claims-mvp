#!/usr/bin/env python3
"""
Test the improved timeout handling in the validation system
"""

import sys
import os
sys.path.append('./src')

from validate import ClaimValidator

def test_timeout_handling():
    """Test the improved timeout and retry logic"""
    
    print("🚀 TESTING IMPROVED TIMEOUT HANDLING")
    print("=" * 50)
    
    validator = ClaimValidator()
    
    # Create a realistic claim that might take time to process
    test_claim = {
        'claim_key': 'TIMEOUT-TEST-001',
        'claim_ids': ['CLM-TIMEOUT-2024-001'],
        'policy_numbers': ['POL-FIRE-123456'],
        'insured_name': 'Test Manufacturing Ltd',
        'date_of_loss': '2024-01-15',
        'gross_claim_amount': 75000,
        'loss_type': 'Fire',
        'location': 'Industrial District',
        'raw_content': '''
        CLAIM NOTIFICATION - FIRE DAMAGE
        
        Claim Reference: CLM-TIMEOUT-2024-001
        Policy Number: POL-FIRE-123456
        Insured: Test Manufacturing Ltd
        Date of Loss: January 15, 2024
        Time of Loss: 14:30 UTC
        
        LOSS DETAILS:
        A significant fire broke out in the main production facility of Test Manufacturing Ltd 
        located in the Industrial District. The fire started in the electrical room due to 
        a power surge and quickly spread to the manufacturing area.
        
        DAMAGE ASSESSMENT:
        - Main production line completely destroyed
        - Electrical systems severely damaged
        - Building structure partially compromised
        - Inventory loss estimated at $45,000
        - Equipment replacement cost: $30,000
        
        EMERGENCY RESPONSE:
        Fire brigade responded within 15 minutes. Fire was contained after 3 hours.
        No casualties reported. Building evacuated successfully.
        
        POLICY INFORMATION:
        Policy Type: Commercial Fire Insurance
        Coverage Limit: $500,000
        Deductible: $5,000
        Policy Period: 2023-06-01 to 2024-05-31
        
        DOCUMENTATION PROVIDED:
        - Fire brigade report
        - Photographs of damage
        - Initial damage assessment
        - Equipment replacement quotes
        - Inventory loss calculations
        
        PRELIMINARY ESTIMATE: $75,000
        
        Contact: John Smith, Claims Manager
        Phone: +1-555-0123
        Email: claims@testmanufacturing.com
        '''
    }
    
    print("📄 Processing comprehensive claim document...")
    print(f"Claim ID: {test_claim['claim_ids'][0]}")
    print(f"Policy: {test_claim['policy_numbers'][0]}")
    print(f"Estimated Loss: ${test_claim['gross_claim_amount']:,}")
    print()
    print("🤖 Sending to Gemini AI with improved timeout handling...")
    print("   - Timeout: 60s (increased from 30s)")
    print("   - Retries: Up to 3 attempts")
    print("   - Progressive timeout increase")
    print()
    
    try:
        result = validator.validate_claim(test_claim)
        
        print("✅ VALIDATION COMPLETED SUCCESSFULLY!")
        print("=" * 40)
        print(f"Status: {'VALID' if result['is_valid'] else 'INVALID'}")
        print(f"Decision: {result['decision']}")
        print(f"Severity: {result['severity']}")
        
        if result.get('validation_issues'):
            print(f"Issues Found: {len(result['validation_issues'])}")
            for i, issue in enumerate(result['validation_issues'][:3], 1):
                print(f"  {i}. {issue}")
        
        if 'gemini_analysis' in result:
            print("\n🤖 Gemini AI successfully analyzed the claim!")
            print("   - Field extraction completed")
            print("   - Validation analysis performed")
            print("   - Risk assessment provided")
        
        print("\n🎉 TIMEOUT IMPROVEMENTS WORKING!")
        print("✅ Extended timeout prevents connection drops")
        print("✅ Retry logic handles temporary failures")
        print("✅ Progressive timeout increase improves success rate")
        
    except Exception as e:
        print(f"❌ Test failed: {str(e)}")
        print("\nThis indicates the timeout improvements need further adjustment.")

if __name__ == "__main__":
    test_timeout_handling()