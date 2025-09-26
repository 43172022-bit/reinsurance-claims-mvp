#!/usr/bin/env python3
"""
Test script to generate a rejected claim and verify issues summary in outputs
"""
import sys
import os
sys.path.append('src')

from validate import ClaimValidator
from output import OutputGenerator
import uuid

def test_rejected_claim_output():
    """Test that rejected claims show issues summary in both text report and email"""
    
    print("🚀 TESTING REJECTED CLAIM OUTPUT WITH ISSUES SUMMARY")
    print("=" * 60)
    
    # Create a claim with multiple issues that should result in rejection
    test_claim = {
        'claim_key': f'TEST_REJECT_{uuid.uuid4().hex[:8]}',
        'insured_name': '',  # Missing - should trigger validation issue
        'policy_numbers': ['POL-INVALID-001'],
        'claim_ids': ['CLM-REJECT-001'],
        'date_of_loss': '',  # Missing - should trigger validation issue
        'gross_claim_amount': 1000000,  # Suspiciously round amount
        'currency': 'USD',
        'coverage_class': 'Property',
        'country': 'Unknown',  # Should trigger issue
        'cedant': 'Test Cedant',
        'sources': {
            'notification': {'filename': 'test_problematic_notification.json'}
        }
    }
    
    # Create validator and force some validation issues
    validator = ClaimValidator()
    
    # Manual validation result with multiple issues (simulating real validation)
    validation_result = {
        'claim_key': test_claim['claim_key'],
        'decision': 'REJECTED',
        'final_status': 'REJECTED',
        'severity': 'high',
        'confidence_score': 15,  # Very low confidence
        'recommendation': 'REJECT',
        'detailed_reasoning': 'Critical validation failures detected: missing insured information, invalid location data, and suspicious amount patterns indicate potential fraud or data integrity issues.',
        'risk_assessment': 'HIGH RISK',
        'cross_document_consistency': 'FAILED - Multiple inconsistencies detected',
        'financial_accuracy': 'QUESTIONABLE - Round number pattern detected',
        'validation_issues': [
            'Missing required field: insured_name',
            'Missing required field: date_of_loss', 
            'Invalid country specification',
            'Suspiciously round amount - potential fraud indicator'
        ],
        'exclusions_detected': [
            'War risk exclusion may apply based on location',
            'Flood damage exclusion triggered'
        ],
        'missing_information': [
            'Proof of loss documentation',
            'Independent adjuster report',
            'Police report for suspected arson'
        ],
        'record': test_claim,
        'requires_supervisor_review': True,
        'action': 'REJECTED',
        'supervisor_notes': 'Multiple red flags identified - recommend immediate rejection',
        'rejection_reason': 'Critical validation failures and potential fraud indicators',
        'reviewed_at': '2025-09-26T09:30:00'
    }
    
    # Add some red flags from OpenRouter analysis simulation
    validation_result['openrouter_analysis'] = {
        'validation_analysis': {
            'red_flags': [
                'Incomplete documentation pattern',
                'Unusual claim timing indicators'
            ],
            'contract_compliance_issues': [
                'Notification timeline violation',
                'Required documentation missing'
            ]
        }
    }
    
    print(f"📋 Processing claim: {test_claim['claim_key']}")
    print(f"💰 Amount: {test_claim['currency']} {test_claim['gross_claim_amount']:,}")
    print(f"🎯 Expected Decision: {validation_result['final_status']}")
    print(f"❌ Total Issues: {len(validation_result['validation_issues']) + len(validation_result['exclusions_detected']) + len(validation_result['missing_information'])}")
    
    # Generate outputs
    output_gen = OutputGenerator()
    
    print("\n🔍 Generating text report...")
    text_report = output_gen.generate_text_report(validation_result)
    
    print("📧 Generating email draft...")
    email_draft = output_gen.generate_email_draft(validation_result)
    
    print("📄 Generating JSON decision...")
    json_decision = output_gen.generate_json_decision(validation_result)
    
    # Save outputs to files
    timestamp = validation_result['reviewed_at'].replace(':', '').replace('-', '').replace('T', '_')
    
    # Save text report
    report_file = f"output/reports/{validation_result['claim_key']}_{timestamp}.txt"
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(text_report)
    
    # Save email
    email_file = f"output/emails/{validation_result['claim_key']}_{timestamp}_email.txt"
    with open(email_file, 'w', encoding='utf-8') as f:
        f.write(f"Subject: {email_draft['subject']}\n")
        f.write(f"To: {email_draft['recipient']}\n")
        f.write(f"Claim Numbers: {email_draft['claim_numbers']}\n")
        f.write("-" * 50 + "\n\n")
        f.write(email_draft['body'])
    
    # Save JSON
    import json
    json_file = f"output/json/{validation_result['claim_key']}_{timestamp}.json"
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(json_decision, f, indent=2)
    
    print(f"\n✅ OUTPUT FILES GENERATED:")
    print(f"📄 Text Report: {report_file}")
    print(f"📧 Email Draft: {email_file}")
    print(f"📋 JSON Decision: {json_file}")
    
    # Verify issues summary is present in outputs
    print("\n🔍 VERIFYING ISSUES SUMMARY IN OUTPUTS:")
    
    # Check text report
    if "ISSUES SUMMARY - DECISION FACTORS" in text_report:
        print("✅ Text report contains comprehensive issues summary")
        # Count issues in summary
        lines = text_report.split('\n')
        issues_count = 0
        in_summary = False
        for line in lines:
            if "ISSUES SUMMARY - DECISION FACTORS" in line:
                in_summary = True
            elif in_summary and line.strip() and (line.strip()[0].isdigit() or 'VALIDATION:' in line or 'EXCLUSION:' in line):
                issues_count += 1
            elif in_summary and line.startswith('IMPACT ASSESSMENT'):
                break
        print(f"   → {issues_count} issues listed in text report summary")
    else:
        print("❌ Text report missing issues summary")
    
    # Check email
    if "Summary of Issues that Assisted in Decision:" in email_draft['body']:
        print("✅ Email contains issues summary section")
        email_lines = email_draft['body'].split('\n')
        email_issues_count = 0
        in_email_summary = False
        for line in email_lines:
            if "Summary of Issues that Assisted in Decision:" in line:
                in_email_summary = True
            elif in_email_summary and line.strip() and line.strip()[0].isdigit():
                email_issues_count += 1
        print(f"   → {email_issues_count} issues listed in email summary")
    else:
        print("❌ Email missing issues summary")
    
    # Check JSON
    if "issues_summary" in json_decision:
        print("✅ JSON decision contains issues_summary section")
        total_json_issues = json_decision['issues_summary']['total_issues_found']
        print(f"   → {total_json_issues} total issues in JSON summary")
    else:
        print("❌ JSON decision missing issues_summary")
    
    print("\n" + "=" * 60)
    print("🎯 REJECTED CLAIM ISSUES SUMMARY TEST COMPLETE!")
    
    return True

if __name__ == "__main__":
    test_rejected_claim_output()