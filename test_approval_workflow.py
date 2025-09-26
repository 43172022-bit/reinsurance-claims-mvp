#!/usr/bin/env python3
"""
Test script to demonstrate the new approval workflow features
"""

import sys
import os
sys.path.append('./src')

from pipeline import AutomaticPipelineProcessor
import tempfile
import json

def create_test_claims():
    """Create test claims to demonstrate the approval workflow"""
    
    print("🚀 CREATING TEST CLAIMS FOR APPROVAL WORKFLOW DEMO")
    print("=" * 60)
    
    processor = AutomaticPipelineProcessor()
    
    # Create sample claim files
    valid_claim = {
        "notification_type": "claim",
        "claim_details": {
            "claim_id": "CLM-VALID-2024-001",
            "policy_number": "POL-12345-AUTO",
            "cedant": "ABC Insurance Ltd",
            "loss_type": "Motor",
            "date_of_loss": "2024-09-20",
            "location": "New York",
            "estimated_loss": 15000,
            "currency": "USD",
            "description": "Vehicle collision on highway. Driver not at fault. Police report available.",
            "contact": {
                "name": "Sarah Johnson",
                "email": "claims@abcinsurance.com",
                "phone": "+1-555-0199"
            }
        },
        "policy_details": {
            "effective_date": "2024-01-01",
            "expiry_date": "2024-12-31",
            "sum_insured": 100000,
            "deductible": 1000,
            "coverage_type": "Comprehensive Auto"
        }
    }
    
    invalid_claim = {
        "notification_type": "claim",
        "claim_details": {
            "claim_id": "CLM-INVALID-2024-002",
            "policy_number": "POL-EXPIRED-999",
            "cedant": "XYZ Insurance Ltd",
            "loss_type": "Fire",
            "date_of_loss": "2024-09-25",
            "location": "Unknown Location",
            "estimated_loss": 250000,
            "currency": "USD",
            "description": "Large fire claim with insufficient documentation and suspicious circumstances.",
            "contact": {
                "name": "Unknown Contact",
                "email": "noreply@email.com"
            }
        },
        "policy_details": {
            "effective_date": "2020-01-01",
            "expiry_date": "2023-12-31",  # Expired policy
            "sum_insured": 50000,  # Amount exceeds coverage
            "deductible": 2500,
            "coverage_type": "Fire Only"
        }
    }
    
    # Create temporary files
    temp_files = []
    
    # Create valid claim file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(valid_claim, f, indent=2)
        temp_files.append(f.name)
        print(f"✅ Created valid claim file: {f.name}")
    
    # Create invalid claim file  
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(invalid_claim, f, indent=2)
        temp_files.append(f.name)
        print(f"❌ Created invalid claim file: {f.name}")
    
    print("\n🔄 PROCESSING CLAIMS THROUGH PIPELINE...")
    
    try:
        # Process the claims
        results = processor.process_uploaded_files(temp_files)
        
        print("\n📊 PROCESSING RESULTS:")
        print(f"Documents Processed: {len(results)}")
        
        # Check results
        valid_claims = processor.get_valid_claims()
        invalid_claims = processor.get_invalid_claims()
        
        print(f"✅ Valid Claims: {len(valid_claims)}")
        print(f"❌ Invalid Claims: {len(invalid_claims)}")
        
        if valid_claims:
            print("\n✅ VALID CLAIMS READY FOR APPROVAL:")
            for claim in valid_claims:
                print(f"  • {claim['claim_id']} - {claim['insured_name']}")
        
        if invalid_claims:
            print("\n❌ INVALID CLAIMS READY FOR REVIEW:")
            for claim in invalid_claims:
                print(f"  • {claim['claim_id']} - {claim['insured_name']}")
                print(f"    Issues: {claim.get('validation_issues', 'Various issues')}")
        
        print("\n🎯 NEXT STEPS:")
        print("1. Go to the dashboard at http://localhost:8504")
        print("2. Navigate to 'Valid Claims' to approve valid claims for service")
        print("3. Navigate to 'Invalid Claims' to approve rejection emails")
        print("4. Use supervisor buttons to reclassify claims if needed")
        print("5. Check 'Claims to be Serviced' for approved valid claims")
        print("6. Check 'Outgoing Emails' for rejection email drafts")
        
        print("\n🎉 TEST CLAIMS CREATED SUCCESSFULLY!")
        print("Your approval workflow is ready for demonstration!")
        
    except Exception as e:
        print(f"❌ Error processing claims: {str(e)}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Cleanup temp files
        for temp_file in temp_files:
            try:
                os.unlink(temp_file)
            except:
                pass

if __name__ == "__main__":
    create_test_claims()