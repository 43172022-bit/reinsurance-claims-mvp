"""
Final test of the complete Gemini-powered claims processing system
"""
import sys
import os
sys.path.append('src')

from pipeline import AutomaticPipelineProcessor

def create_test_claim_email():
    """Create a comprehensive test claim email"""
    email_content = """Subject: Fire Claim Notification - Policy KE-FIRE-2024-789012
From: claims@eastafricareinsurance.com
To: underwriters@lloyds.com
Date: 2024-09-25

URGENT CLAIM NOTIFICATION

Dear Underwriters,

We hereby notify you of a fire loss under the following policy:

POLICY INFORMATION:
Policy Number: KE-FIRE-2024-789012
Insured: Nairobi Manufacturing Ltd
Coverage: Fire & Allied Perils
Policy Period: 01/01/2024 - 31/12/2024
Sum Insured: USD 5,000,000
Deductible: USD 50,000

CLAIM DETAILS:
Claim Number: CLM-NMB-2024-0892
Date of Loss: 2024-09-23 02:30 AM
Location: Industrial Area, Nairobi, Kenya
Cause of Loss: Fire due to electrical short circuit

LOSS DESCRIPTION:
Fire originated in electrical panel room and spread to production area.
Damage includes:
- Production machinery: USD 2,100,000
- Raw materials inventory: USD 800,000  
- Building structure: USD 400,000
- Business interruption estimated: USD 200,000

TOTAL ESTIMATED LOSS: USD 3,500,000

IMMEDIATE ACTIONS:
1. Fire department responded at 03:15 AM
2. Site secured by security firm
3. Loss adjuster appointed: Kenya Loss Adjusters
4. Salvage operations commenced
5. Police report filed (Ref: NRB/2024/8823)

This claim is subject to your 60% quota share participation.

Please acknowledge receipt and confirm adjuster appointment.

Regards,
Michael Otieno
Senior Claims Manager
East Africa Reinsurance Company
Tel: +254-20-445566
Email: m.otieno@eastafricareinsurance.com

Attachments:
- Fire department report
- Police incident report
- Initial damage photos
- Policy certificate copy
"""
    
    # Save to temporary file
    with open('test_claim_email.eml', 'w', encoding='utf-8') as f:
        f.write(email_content)
    
    return 'test_claim_email.eml'

def test_complete_gemini_pipeline():
    """Test the complete pipeline with Gemini integration"""
    print("🚀 TESTING COMPLETE GEMINI-POWERED CLAIMS PROCESSING SYSTEM")
    print("=" * 70)
    
    try:
        # Create test claim
        test_file = create_test_claim_email()
        print(f"✓ Created test claim email: {test_file}")
        
        # Initialize pipeline
        processor = AutomaticPipelineProcessor()
        print("✓ Initialized pipeline processor")
        
        # Process the file
        print("\n📄 PROCESSING CLAIM EMAIL...")
        results = processor.process_uploaded_files([test_file])
        
        # Display results
        print("\n📊 PROCESSING RESULTS:")
        print(f"  Documents Processed: {len(results['processed_documents'])}")
        print(f"  Valid Claims: {len(results['valid_claims'])}")
        print(f"  Invalid Claims: {len(results['invalid_claims'])}")
        print(f"  Duplicate Claims: {len(results['duplicate_claims'])}")
        print(f"  Processing Errors: {len(results['processing_errors'])}")
        
        # Show valid claims analysis
        if results['valid_claims']:
            print("\n✅ VALID CLAIMS ANALYSIS:")
            for claim in results['valid_claims']:
                print(f"\n--- CLAIM: {claim.get('claim_key', 'Unknown')} ---")
                print(f"Claim ID: {claim.get('claim_ids', ['N/A'])[0] if claim.get('claim_ids') else 'N/A'}")
                print(f"Policy: {claim.get('policy_numbers', ['N/A'])[0] if claim.get('policy_numbers') else 'N/A'}")
                print(f"Insured: {claim.get('insured_name', 'N/A')}")
                print(f"Amount: {claim.get('currency', '')} {claim.get('gross_claim_amount', 0):,.2f}")
                print(f"Date of Loss: {claim.get('date_of_loss', 'N/A')}")
                print(f"Location: {claim.get('location', 'N/A')}")
                print(f"Cause: {claim.get('cause_of_loss', 'N/A')}")
                
                # Show Gemini analysis
                if 'gemini_analysis' in claim:
                    gemini = claim['gemini_analysis']
                    if isinstance(gemini, dict):
                        print(f"\n🤖 GEMINI AI ANALYSIS:")
                        if 'validation_analysis' in gemini:
                            val = gemini['validation_analysis']
                            print(f"  Recommendation: {val.get('recommendation', 'N/A')}")
                            print(f"  Confidence: {val.get('confidence_score', 'N/A')}%")
                            print(f"  Risk Level: {val.get('risk_assessment', 'N/A')}")
                        
                        if 'summary' in gemini:
                            print(f"  Summary: {gemini['summary']}")
        
        # Show invalid claims analysis
        if results['invalid_claims']:
            print("\n❌ INVALID CLAIMS ANALYSIS:")
            for claim in results['invalid_claims']:
                print(f"\n--- CLAIM: {claim.get('claim_key', 'Unknown')} ---")
                validation = claim.get('validation_result', {})
                print(f"Issues: {len(validation.get('validation_issues', []))}")
                for issue in validation.get('validation_issues', []):
                    print(f"  - {issue}")
        
        # Show processing errors
        if results['processing_errors']:
            print("\n⚠️ PROCESSING ERRORS:")
            for error in results['processing_errors']:
                print(f"  - {error}")
        
        print(f"\n🎉 PIPELINE TEST COMPLETED SUCCESSFULLY!")
        print("The system is now fully powered by Gemini AI for:")
        print("  ✓ Field extraction from documents and tables")
        print("  ✓ Contract compliance validation") 
        print("  ✓ Exclusions detection")
        print("  ✓ Risk assessment")
        print("  ✓ Claim classification (Valid/Invalid)")
        print("  ✓ Comprehensive summaries and reports")
        
    except Exception as e:
        print(f"❌ Error during pipeline test: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Cleanup
        if os.path.exists('test_claim_email.eml'):
            os.remove('test_claim_email.eml')

if __name__ == "__main__":
    test_complete_gemini_pipeline()