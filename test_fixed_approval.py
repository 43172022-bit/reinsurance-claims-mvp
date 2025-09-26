#!/usr/bin/env python3

import sys
sys.path.append('src')
from pipeline import AutomaticPipelineProcessor

# Test the fixed approval workflow
p = AutomaticPipelineProcessor()

print("=== TESTING FIXED APPROVAL WORKFLOW ===")

# Get current claims
invalid_claims = p.get_invalid_claims()
print(f"Invalid claims found: {len(invalid_claims)}")

if invalid_claims:
    # Test approving an invalid claim
    claim_id = invalid_claims[0]['claim_id']
    print(f"\nTesting approve invalid claim: {claim_id}")
    try:
        result = p.approve_invalid_claim(claim_id, 'System Test')
        print(f"✅ Approve result: {result}")
        
        # Check outgoing emails
        outgoing_emails = p.get_outgoing_emails()
        print(f"📧 Outgoing emails after approval: {len(outgoing_emails)}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

print("\n=== TEST COMPLETE ===")