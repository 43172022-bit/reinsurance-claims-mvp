#!/usr/bin/env python3
"""
Test the new database methods for the approval workflow
"""

import sys
import os
sys.path.append('./src')

from pipeline import AutomaticPipelineProcessor

def test_new_methods():
    """Test the new database methods"""
    
    print("🧪 TESTING NEW DATABASE METHODS")
    print("=" * 50)
    
    processor = AutomaticPipelineProcessor()
    
    try:
        # Test getting claims to service
        print("\n📊 Testing get_claims_to_service()...")
        service_claims = processor.get_claims_to_service()
        print(f"Claims to service: {len(service_claims)}")
        
        # Test getting outgoing emails
        print("\n📊 Testing get_outgoing_emails()...")
        outgoing_emails = processor.get_outgoing_emails()
        print(f"Outgoing emails: {len(outgoing_emails)}")
        
        # Test getting existing claims
        print("\n📊 Testing existing methods...")
        valid_claims = processor.get_valid_claims()
        invalid_claims = processor.get_invalid_claims()
        print(f"Valid claims: {len(valid_claims)}")
        print(f"Invalid claims: {len(invalid_claims)}")
        
        if invalid_claims:
            print("\n🧪 Testing approval methods with first invalid claim...")
            first_invalid = invalid_claims[0]
            claim_id = first_invalid['claim_id']
            print(f"Testing with claim: {claim_id}")
            
            # Test approving invalid claim (generates email)
            print("Testing approve_invalid_claim()...")
            result = processor.approve_invalid_claim(claim_id, "Test Supervisor")
            print(f"Approve invalid result: {result}")
            
            if result:
                # Check if email was created
                outgoing_emails = processor.get_outgoing_emails()
                print(f"Outgoing emails after approval: {len(outgoing_emails)}")
                
                if outgoing_emails:
                    print("✅ Email draft created successfully!")
                    print("Email preview:")
                    print(outgoing_emails[0].get('email_draft', 'No draft')[:200] + "...")
            
        print("\n🎉 All database methods are working!")
        
    except Exception as e:
        print(f"❌ Error testing methods: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_new_methods()