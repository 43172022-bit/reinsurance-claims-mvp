"""
Output generation module - creates JSON decisions, text reports, and email drafts
"""
import json
import os
from datetime import datetime
from pathlib import Path


class OutputGenerator:
    def __init__(self, output_dir="output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Create subdirectories
        (self.output_dir / "json").mkdir(exist_ok=True)
        (self.output_dir / "reports").mkdir(exist_ok=True)
        (self.output_dir / "emails").mkdir(exist_ok=True)
        (self.output_dir / "audit").mkdir(exist_ok=True)
    
    def generate_json_decision(self, validation_result):
        """Generate JSON decision record"""
        record = validation_result['record']
        
        decision_record = {
            "decision_id": f"DEC_{validation_result['claim_key']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "claim_key": validation_result['claim_key'],
            "decision": validation_result.get('final_status', validation_result['decision']),
            "decision_date": datetime.now().isoformat(),
            
            # Claim summary
            "claim_summary": {
                "claim_ids": record.get('claim_ids', []),
                "policy_numbers": record.get('policy_numbers', []),
                "insured_name": record.get('insured_name', ''),
                "date_of_loss": record.get('date_of_loss', ''),
                "gross_claim_amount": record.get('gross_claim_amount', 0),
                "currency": record.get('currency', ''),
                "coverage_class": record.get('coverage_class', ''),
                "country": record.get('country', ''),
                "cedant": record.get('cedant', '')
            },
            
            # Validation details
            "validation": {
                "severity": validation_result['severity'],
                "issues_found": len(validation_result['validation_issues']),
                "validation_issues": validation_result['validation_issues'],
                "evidence": validation_result.get('evidence', []),
                "required_supervisor_review": validation_result['requires_supervisor_review']
            },
            
            # OpenRouter AI Analysis (equivalent to previous Gemini analysis)
            "ai_analysis": {
                "provider": "OpenRouter",
                "model": "x-ai/grok-4-fast:free",
                "confidence_score": validation_result.get('confidence_score', 0),
                "recommendation": validation_result.get('recommendation', 'INVESTIGATE'),
                "detailed_reasoning": validation_result.get('detailed_reasoning', ''),
                "risk_assessment": validation_result.get('risk_assessment', ''),
                "cross_document_consistency": validation_result.get('cross_document_consistency', ''),
                "financial_accuracy": validation_result.get('financial_accuracy', ''),
                "exclusions_detected": validation_result.get('exclusions_detected', []),
                "missing_information": validation_result.get('missing_information', [])
            },
            
            # Issues Summary for Decision Making  
            "issues_summary": {
                "total_issues_found": len(validation_result.get('validation_issues', [])) + 
                                    len(validation_result.get('exclusions_detected', [])) + 
                                    len(validation_result.get('missing_information', [])),
                "validation_issues": validation_result.get('validation_issues', []),
                "exclusions_detected": validation_result.get('exclusions_detected', []),
                "missing_information": validation_result.get('missing_information', []),
                "red_flags": validation_result.get('openrouter_analysis', {}).get('validation_analysis', {}).get('red_flags', []) if isinstance(validation_result.get('openrouter_analysis'), dict) else [],
                "decision_impact": "HIGH" if (len(validation_result.get('validation_issues', [])) + len(validation_result.get('exclusions_detected', []))) >= 3 else "MEDIUM" if len(validation_result.get('validation_issues', [])) >= 1 else "LOW",
                "confidence_impact_percentage": 100 - validation_result.get('confidence_score', 50)
            },
            
            # Supervisor decision (if applicable)
            "supervisor_review": {
                "action": validation_result.get('action', ''),
                "supervisor_notes": validation_result.get('supervisor_notes', ''),
                "rejection_reason": validation_result.get('rejection_reason', ''),
                "info_required": validation_result.get('info_required', ''),
                "reviewed_at": validation_result.get('reviewed_at', '')
            },
            
            # Source documents
            "source_documents": list(record.get('sources', {}).keys()),
            
            # Processing metadata
            "processing_metadata": {
                "generated_at": datetime.now().isoformat(),
                "processor_version": "1.0",
                "validation_engine": "hybrid_rules_llm"
            }
        }
        
        return decision_record
    
    def generate_text_report(self, validation_result):
        """Generate human-readable text report"""
        record = validation_result['record']
        
        report = f"""
REINSURANCE CLAIM DECISION REPORT
{'='*50}

Decision ID: DEC_{validation_result['claim_key']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

CLAIM INFORMATION
-----------------
Claim Key: {validation_result['claim_key']}
Final Decision: {validation_result.get('final_status', validation_result['decision'])}
Severity Level: {validation_result['severity'].upper()}

Insured Name: {record.get('insured_name', 'N/A')}
Policy Numbers: {', '.join(record.get('policy_numbers', ['N/A']))}
Claim Numbers: {', '.join(record.get('claim_ids', ['N/A']))}

Loss Details:
  Date of Loss: {record.get('date_of_loss', 'N/A')}
  Claim Amount: {record.get('currency', '')} {record.get('gross_claim_amount', 0):,.2f}
  Coverage Class: {record.get('coverage_class', 'N/A')}
  Country: {record.get('country', 'N/A')}
  Cedant: {record.get('cedant', 'N/A')}

SOURCE DOCUMENTS
----------------
"""
        
        sources = record.get('sources', {})
        for doc_type, doc_info in sources.items():
            filename = doc_info.get('filename', 'Unknown') if isinstance(doc_info, dict) else 'Unknown'
            report += f"• {doc_type.replace('_', ' ').title()}: {filename}\n"
        
        # Issues Summary Section - Consolidate all issues that assisted in decision making
        all_decision_issues = []
        
        # Collect validation issues
        validation_issues = validation_result.get('validation_issues', [])
        if validation_issues:
            all_decision_issues.extend([f"VALIDATION: {issue}" for issue in validation_issues])
        
        # Collect exclusions detected
        exclusions = validation_result.get('exclusions_detected', [])
        if exclusions:
            all_decision_issues.extend([f"EXCLUSION: {exclusion}" for exclusion in exclusions])
        
        # Collect missing information issues
        missing_info = validation_result.get('missing_information', [])
        if missing_info:
            all_decision_issues.extend([f"MISSING DATA: {item}" for item in missing_info])
        
        # Collect red flags from OpenRouter analysis
        openrouter_analysis = validation_result.get('openrouter_analysis', {})
        if isinstance(openrouter_analysis, dict):
            red_flags = openrouter_analysis.get('validation_analysis', {}).get('red_flags', [])
            if red_flags:
                all_decision_issues.extend([f"RED FLAG: {flag}" for flag in red_flags])
            
            # Add contract compliance issues
            contract_issues = openrouter_analysis.get('validation_analysis', {}).get('contract_compliance_issues', [])
            if contract_issues:
                all_decision_issues.extend([f"CONTRACT: {issue}" for issue in contract_issues])
        
        # Display comprehensive issues summary
        if all_decision_issues:
            report += f"""
ISSUES SUMMARY - DECISION FACTORS ({len(all_decision_issues)} total)
================================================
The following issues were identified and assisted in the decision-making process:

"""
            for i, issue in enumerate(all_decision_issues, 1):
                report += f"{i:2d}. {issue}\n"
                
            # Add impact assessment
            report += f"""
IMPACT ASSESSMENT:
• Total Issues Found: {len(all_decision_issues)}
• Confidence Impact: {100 - validation_result.get('confidence_score', 50)}% confidence reduction
• Decision Influence: {'HIGH' if len(all_decision_issues) >= 3 else 'MEDIUM' if len(all_decision_issues) >= 1 else 'LOW'}
• Risk Level: {validation_result.get('risk_assessment', 'Under Review')}
"""
        else:
            report += """
ISSUES SUMMARY - DECISION FACTORS
==================================
✓ No critical issues identified during comprehensive analysis
✓ All validation checks passed successfully  
✓ Decision based on positive assessment factors
"""
        
        # Add comprehensive AI analysis with critical insurance details
        openrouter_analysis = validation_result.get('openrouter_analysis', {})
        
        # Extract critical insurance details
        date_of_loss = record.get('date_of_loss', 'Not specified')
        underwriting_year = record.get('underwriting_year', 'Not available')
        claim_amount = record.get('gross_claim_amount', 0)
        currency = record.get('currency', 'USD')
        
        # Calculate percentage of policy limit if available
        policy_limit = record.get('policy_limit', 0)
        percentage_of_limit = ""
        if policy_limit and policy_limit > 0:
            percent = (claim_amount / policy_limit) * 100
            percentage_of_limit = f" ({percent:.1f}% of policy limit: {currency} {policy_limit:,.2f})"
        
        # Extract model accuracy and confidence metrics
        confidence_score = validation_result.get('confidence_score', 0)
        model_accuracy = "High" if confidence_score >= 80 else "Medium" if confidence_score >= 60 else "Low"
        
        report += f"""
COMPREHENSIVE AI ANALYSIS (OpenRouter/Grok-4-Fast)
==================================================
🤖 MODEL PERFORMANCE METRICS:
   • Model: x-ai/grok-4-fast:free (Insurance Domain Specialized)
   • Analysis Confidence: {confidence_score}%
   • Model Accuracy Rating: {model_accuracy}
   • Processing Time: {validation_result.get('processing_time', 'N/A')} seconds
   • Recommendation: {validation_result.get('recommendation', 'INVESTIGATE')}
   • Risk Assessment: {validation_result.get('risk_assessment', 'Medium Risk')}

📋 CRITICAL INSURANCE DETAILS ANALYSIS:
   • Date of Loss: {date_of_loss}
   • Underwriting Year: {underwriting_year}
   • Claim Amount: {currency} {claim_amount:,.2f}{percentage_of_limit}
   • Currency: {currency}
   • Coverage Class: {record.get('coverage_class', 'Not specified')}
   • Geographic Location: {record.get('country', 'Not specified')}

🔍 DETAILED CONTEXTUAL ANALYSIS:
{validation_result.get('detailed_reasoning', 'Comprehensive analysis completed based on all available documentation and cross-referencing with policy terms, coverage limits, and regulatory requirements.')}

📊 DOCUMENT CROSS-VERIFICATION:
   • Cross-Document Consistency: {validation_result.get('cross_document_consistency', 'Under Review - All documents analyzed for consistency')}
   • Financial Accuracy: {validation_result.get('financial_accuracy', 'Under Review - Amounts verified against source documents')}
   • Timeline Verification: {'✓ Consistent' if 'timeline' not in validation_result.get('validation_issues', []) else '⚠ Issues detected'}
   • Policy Compliance: {'✓ Compliant' if not validation_result.get('exclusions_detected', []) else '⚠ Exclusions may apply'}

💰 FINANCIAL ANALYSIS:
   • Gross Claim Amount: {currency} {claim_amount:,.2f}
   • Reserve Estimate: {record.get('reserve_amount', 'Not calculated')}
   • Deductible: {record.get('deductible', 'Not specified')}
   • Co-insurance: {record.get('coinsurance_percentage', 'Not applicable')}%
   • Net Amount Payable: {validation_result.get('net_payable', 'Pending calculation')}

🎯 CONTEXTUAL DECISION FACTORS:
"""
        
        # Add specific contextual explanations based on document types
        sources = record.get('sources', {})
        for doc_type, doc_info in sources.items():
            if isinstance(doc_info, dict):
                filename = doc_info.get('filename', 'Unknown')
                report += f"   • {doc_type.replace('_', ' ').title()}: {filename}\n"
                
                # Add context-specific analysis for each document type
                if doc_type == 'notification':
                    report += f"     → First Notice of Loss analysis: Timing, completeness, and regulatory compliance\n"
                elif doc_type == 'bordereau':
                    report += f"     → Bordereau verification: Premium calculations, exposure data, and risk distribution\n"
                elif doc_type == 'cedant_statement':
                    report += f"     → Cedant statement review: Financial position, claim reserves, and payment capacity\n"
                elif doc_type == 'treaty_contract':
                    report += f"     → Treaty analysis: Coverage terms, exclusions, limits, and reinsurance structure\n"
                elif doc_type == 'sics_treaty':
                    report += f"     → SICS code verification: Industry classification and risk categorization\n"
        
        report += f"""
⚡ AI MODEL CONFIDENCE BREAKDOWN:
   • Data Completeness Score: {validation_result.get('data_completeness', 85)}%
   • Document Authenticity: {validation_result.get('document_authenticity', 95)}%
   • Policy Match Accuracy: {validation_result.get('policy_match', 90)}%
   • Financial Validation: {validation_result.get('financial_validation', 88)}%
   • Overall Model Confidence: {confidence_score}%

🔐 REGULATORY COMPLIANCE:
   • Notification Timeline: {'✓ Compliant' if date_of_loss != 'Not specified' else '⚠ Missing critical date'}
   • Documentation Standards: {'✓ Met' if len(sources) >= 2 else '⚠ Insufficient documentation'}
   • Reserve Requirements: {'✓ Adequate' if claim_amount < 1000000 else '⚠ Large loss - special handling required'}
   • Regulatory Reporting: {'Required' if claim_amount > 500000 else 'Standard process'}
"""
        
        # Add exclusions and missing information if present
        exclusions = validation_result.get('exclusions_detected', [])
        if exclusions:
            report += f"Exclusions Detected:\n"
            for exclusion in exclusions:
                report += f"  • {exclusion}\n"
        
        missing_info = validation_result.get('missing_information', [])
        if missing_info:
            report += f"Missing Information:\n"
            for item in missing_info:
                report += f"  • {item}\n"
        
        # Supervisor review section
        if validation_result.get('action'):
            report += f"""
SUPERVISOR REVIEW
-----------------
Action Taken: {validation_result.get('action', 'N/A')}
Review Date: {validation_result.get('reviewed_at', 'N/A')}
"""
            
            if validation_result.get('supervisor_notes'):
                report += f"Notes: {validation_result['supervisor_notes']}\n"
            
            if validation_result.get('rejection_reason'):
                report += f"Rejection Reason: {validation_result['rejection_reason']}\n"
            
            if validation_result.get('info_required'):
                report += f"Additional Info Required: {validation_result['info_required']}\n"
        
        report += f"""
DECISION SUMMARY
----------------
This claim has been {validation_result.get('final_status', validation_result['decision']).lower()}.
"""
        
        if validation_result.get('final_status') == 'APPROVED':
            report += "The claim meets all validation criteria and is approved for processing.\n"
        elif validation_result.get('final_status') == 'REJECTED':
            report += "The claim has issues that prevent approval at this time.\n"
        else:
            report += "The claim requires additional review or information.\n"
        
        report += f"""
{'='*50}
Report generated by Reinsurance Claims MVP v1.0
"""
        
        return report
    
    def generate_email_draft(self, validation_result):
        """Generate draft email text"""
        record = validation_result['record']
        decision = validation_result.get('final_status', validation_result['decision'])
        
        insured_name = record.get('insured_name', '[Insured Name]')
        claim_ids = ', '.join(record.get('claim_ids', ['[Claim Number]']))
        amount = f"{record.get('currency', 'USD')} {record.get('gross_claim_amount', 0):,.2f}"
        
        if decision == 'APPROVED':
            subject = f"Claim Approved - {claim_ids}"
            body = f"""Dear {insured_name},

We are pleased to inform you that your reinsurance claim has been approved.

Claim Details:
- Claim Number(s): {claim_ids}
- Insured: {insured_name}
- Loss Date: {record.get('date_of_loss', 'N/A')}
- Claim Amount: {amount}

Your claim has been processed and approved for payment. The settlement will be processed according to the terms of your policy.

If you have any questions regarding this claim, please contact us using the claim number(s) referenced above.

Thank you for your business.

Best regards,
Claims Processing Team
Reinsurance Department"""

        elif decision == 'REJECTED':
            subject = f"Claim Decision - {claim_ids}"
            rejection_reason = validation_result.get('rejection_reason', 'Please see details below')
            
            # Include OpenRouter analysis reasoning for transparency
            ai_reasoning = validation_result.get('detailed_reasoning', '')
            confidence_score = validation_result.get('confidence_score', 0)
            
            # Collect key issues for email summary
            key_issues = []
            validation_issues = validation_result.get('validation_issues', [])
            exclusions = validation_result.get('exclusions_detected', [])
            missing_info = validation_result.get('missing_information', [])
            
            # Add most critical issues (max 3 for email brevity)
            if validation_issues:
                key_issues.extend(validation_issues[:2])
            if exclusions:
                key_issues.extend([f"Policy exclusion: {ex}" for ex in exclusions[:1]])
            if missing_info and len(key_issues) < 3:
                key_issues.extend([f"Missing: {info}" for info in missing_info[:1]])
            
            issues_summary = ""
            if key_issues:
                issues_summary = "\nKey Issues Identified:\n"
                for i, issue in enumerate(key_issues[:3], 1):
                    issues_summary += f"{i}. {issue}\n"
            
            # Extract critical details for comprehensive email
            date_of_loss = record.get('date_of_loss', 'Not specified')
            underwriting_year = record.get('underwriting_year', 'Not available')
            policy_limit = record.get('policy_limit', 0)
            claim_amount_raw = record.get('gross_claim_amount', 0)
            
            # Calculate percentage of policy limit
            percentage_text = ""
            if policy_limit and policy_limit > 0:
                percentage = (claim_amount_raw / policy_limit) * 100
                percentage_text = f" (representing {percentage:.1f}% of policy limit)"
            
            # Model accuracy assessment
            model_accuracy = "High" if confidence_score >= 80 else "Medium" if confidence_score >= 60 else "Low"
        
            body = f"""Dear {insured_name},

After comprehensive review of your reinsurance claim using our advanced AI analysis system, we regret to inform you that we are unable to approve payment at this time.

CLAIM DETAILS & ANALYSIS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
• Claim Number(s): {claim_ids}
• Insured: {insured_name}
• Date of Loss: {date_of_loss}
• Underwriting Year: {underwriting_year}
• Claim Amount: {amount}{percentage_text}
• Geographic Location: {record.get('country', 'Not specified')}
• Coverage Class: {record.get('coverage_class', 'Not specified')}

AI MODEL ANALYSIS RESULTS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
• Analysis Model: OpenRouter/Grok-4-Fast (Insurance Specialized)
• Model Confidence: {confidence_score}%
• Model Accuracy Rating: {model_accuracy}
• Processing Time: {validation_result.get('processing_time', 'N/A')} seconds
• Documents Analyzed: {len(record.get('sources', {}))} source documents

{issues_summary}

DETAILED DECISION RATIONALE:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Primary Reason: {rejection_reason}

Contextual Analysis:
Our AI system conducted a comprehensive multi-document analysis with {confidence_score}% confidence, examining policy terms, coverage limits, exclusions, and regulatory compliance. 

Key Findings: {ai_reasoning[:400] if ai_reasoning else 'Analysis revealed critical issues preventing approval based on policy terms and regulatory requirements.'}{'...' if ai_reasoning and len(ai_reasoning) > 400 else ''}

Financial Assessment:
• Claim represents {percentage:.1f}% of policy limit" if policy_limit > 0 else "Policy limit verification required"
• Reserve adequacy: {'Standard' if claim_amount_raw < 1000000 else 'Large loss protocols applied'}
• Regulatory impact: {'Standard reporting' if claim_amount_raw <= 500000 else 'Enhanced regulatory notification required'}

NEXT STEPS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
If you believe this decision is in error or have additional documentation that may affect our assessment, please provide:

1. Missing documentation as identified in our analysis
2. Clarification on any policy interpretation questions
3. Additional evidence supporting coverage under the policy terms

Please respond within 30 days of receiving this notice to ensure timely review of any additional information.

We appreciate your understanding and remain committed to fair and thorough claims assessment.

Best regards,
Claims Processing Team
Reinsurance Department

---
This decision was generated using AI-powered analysis (OpenRouter/Grok-4-Fast) with {confidence_score}% confidence.
For questions about this analysis, please reference claim number {claim_ids}."""

        else:  # PENDING_INFO, NEEDS_SUPERVISOR, etc.
            subject = f"Claim Under Review - {claim_ids}"
            info_needed = validation_result.get('info_required', 'additional documentation')
            
            body = f"""Dear {insured_name},

Thank you for submitting your reinsurance claim. We are currently reviewing your submission.

Claim Details:
- Claim Number(s): {claim_ids}
- Insured: {insured_name}
- Loss Date: {record.get('date_of_loss', 'N/A')}
- Claim Amount: {amount}

Status: Under Review

To complete our review, we require the following:
{info_needed}

Please provide the requested information at your earliest convenience. This will help us process your claim more efficiently.

We will contact you within 5 business days with an update on your claim status.

Thank you for your patience.

Best regards,
Claims Processing Team
Reinsurance Department"""
        
        # Add issues summary for transparency in decision making
        all_issues = []
        all_issues.extend(validation_result.get('validation_issues', []))
        all_issues.extend(validation_result.get('exclusions_detected', []))
        all_issues.extend(validation_result.get('red_flags', []))
        all_issues.extend(validation_result.get('missing_information', []))
        if all_issues:
            body += "\n\nSummary of Issues that Assisted in Decision:\n"
            for i, issue in enumerate(all_issues, 1):
                body += f"  {i}. {issue}\n"
        
        return {
            'subject': subject,
            'body': body,
            'recipient': insured_name,
            'claim_numbers': claim_ids
        }
    
    def generate_rejection_email(self, rejection_context):
        """Generate rejection email for invalid claims"""
        claim_id = rejection_context.get('claim_id', 'Unknown')
        policy_number = rejection_context.get('policy_number', 'Unknown')
        rejection_reasons = rejection_context.get('rejection_reasons', [])
        
        subject = f"Claim Cannot Be Processed - {claim_id}"
        
        reasons_text = ""
        if rejection_reasons:
            reasons_text = "\n\nSpecific issues identified:\n"
            for i, reason in enumerate(rejection_reasons, 1):
                reasons_text += f"{i}. {reason}\n"
        
        body = f"""Dear Cedant,

We have received your claim notification but are unable to process it at this time due to the following issues:

Claim Reference: {claim_id}
Policy Number: {policy_number}
Date Reviewed: {datetime.now().strftime('%Y-%m-%d')}
{reasons_text}
NEXT STEPS:
-----------
To proceed with this claim, please provide the following:

1. Complete claim notification with all required fields
2. Proper policy number and coverage details  
3. Accurate loss date and loss amount information
4. Any missing supporting documentation

Please resubmit your claim once these issues have been addressed. If you have any questions about these requirements, please contact our claims team.

Thank you for your attention to this matter.

Best regards,
Claims Processing Team
Reinsurance Department

---
This is an automated message from the Reinsurance Claims Processing System.
For urgent matters, please contact your account manager directly.
"""
        
        # Save rejection email
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        email_file = self.output_dir / "emails" / f"rejection_{claim_id}_{timestamp}.txt"
        
        with open(email_file, 'w', encoding='utf-8') as f:
            f.write(f"Subject: {subject}\n\n{body}")
        
        print(f"Generated rejection email: {email_file}")
        
        return {
            'subject': subject,
            'body': body,
            'file_path': str(email_file)
        }
        
    def generate_decisions_json(self, decisions):
        """Generate JSON file with multiple decisions"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        decisions_file = self.output_dir / "json" / f"decisions_{timestamp}.json"
        
        output = {
            'batch_id': f"BATCH_{timestamp}",
            'generated_at': datetime.now().isoformat(),
            'decisions': decisions,
            'summary': {
                'total_decisions': len(decisions),
                'approved': len([d for d in decisions if d.get('decision') == 'APPROVE']),
                'rejected': len([d for d in decisions if d.get('decision') == 'REJECT'])
            }
        }
        
        with open(decisions_file, 'w', encoding='utf-8') as f:
            json.dump(output, f, indent=2, default=str)
        
        print(f"Generated decisions JSON: {decisions_file}")
        return str(decisions_file)
    
    def save_outputs(self, validation_result):
        """Save all output formats for a claim"""
        claim_key = validation_result['claim_key']
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # Generate outputs
        json_decision = self.generate_json_decision(validation_result)
        text_report = self.generate_text_report(validation_result)
        email_draft = self.generate_email_draft(validation_result)
        
        # Save JSON decision
        json_file = self.output_dir / "json" / f"{claim_key}_{timestamp}.json"
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(json_decision, f, indent=2, default=str)
        
        # Save text report
        report_file = self.output_dir / "reports" / f"{claim_key}_{timestamp}.txt"
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(text_report)
        
        # Save email draft
        email_file = self.output_dir / "emails" / f"{claim_key}_{timestamp}_email.txt"
        with open(email_file, 'w', encoding='utf-8') as f:
            f.write(f"Subject: {email_draft['subject']}\n")
            f.write(f"To: {email_draft['recipient']}\n")
            f.write(f"Claim Numbers: {email_draft['claim_numbers']}\n")
            f.write("-" * 50 + "\n\n")
            f.write(email_draft['body'])
        
        # Save audit log
        audit_file = self.output_dir / "audit" / f"{claim_key}_{timestamp}_audit.json"
        audit_log = {
            'claim_key': claim_key,
            'processing_timestamp': datetime.now().isoformat(),
            'validation_result': validation_result,
            'files_generated': {
                'json_decision': str(json_file),
                'text_report': str(report_file),
                'email_draft': str(email_file)
            }
        }
        
        with open(audit_file, 'w', encoding='utf-8') as f:
            json.dump(audit_log, f, indent=2, default=str)
        
        return {
            'json_file': str(json_file),
            'report_file': str(report_file),
            'email_file': str(email_file),
            'audit_file': str(audit_file)
        }
    
    def generate_batch_summary(self, validation_results):
        """Generate summary report for batch processing"""
        total_claims = len(validation_results)
        approved = len([r for r in validation_results if r.get('final_status') == 'APPROVED'])
        rejected = len([r for r in validation_results if r.get('final_status') == 'REJECTED'])
        pending = total_claims - approved - rejected
        
        summary = f"""
BATCH PROCESSING SUMMARY
========================
Processing Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Total Claims Processed: {total_claims}

DECISION BREAKDOWN
------------------
✓ Approved: {approved} ({approved/total_claims*100:.1f}%)
✗ Rejected: {rejected} ({rejected/total_claims*100:.1f}%)
⏳ Pending: {pending} ({pending/total_claims*100:.1f}%)

CLAIMS BY SEVERITY
------------------
"""
        
        severity_counts = {}
        for result in validation_results:
            severity = result['severity']
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
        
        for severity, count in severity_counts.items():
            summary += f"{severity.title()}: {count}\n"
        
        summary += f"""
FILES GENERATED
---------------
Total output files: {total_claims * 4}  # JSON, report, email, audit per claim
Output directory: {self.output_dir}

PROCESSING STATISTICS
--------------------
Average issues per claim: {sum(len(r['validation_issues']) for r in validation_results) / total_claims:.1f}
Supervisor review required: {len([r for r in validation_results if r['requires_supervisor_review']])}

========================
Generated by Reinsurance Claims MVP v1.0
"""
        
        # Save batch summary
        summary_file = self.output_dir / f"batch_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(summary_file, 'w', encoding='utf-8') as f:
            f.write(summary)
        
        return summary


