"""
Supervisor review module - console-based UI for claim review and approval
"""
import json
from datetime import datetime


class SupervisorConsole:
    def __init__(self):
        self.approved_claims = []
        self.rejected_claims = []
        self.pending_claims = []
    
    def display_claim_summary(self, validation_result):
        """Display formatted claim summary"""
        record = validation_result['record']
        
        print(f"\nCLAIM REVIEW - {validation_result['claim_key']}")
        print(f"Status: {validation_result['decision']}")
        print(f"Severity: {validation_result['severity'].upper()}")
        print(f"Issues: {len(validation_result['validation_issues'])}")
        
        print(f"Insured: {record.get('insured_name', 'N/A')}")
        print(f"Amount: {record.get('currency', '')} {record.get('gross_claim_amount', 0):,.2f}")
        print(f"Date of Loss: {record.get('date_of_loss', 'N/A')}")
        
        if validation_result['validation_issues']:
            print("Issues:")
            for i, issue in enumerate(validation_result['validation_issues'][:5], 1):
                print(f"  {i}. {issue}")
    
    def get_supervisor_decision(self, validation_result):
        """Get supervisor decision via console input"""
        self.display_claim_summary(validation_result)
        
        while True:
            print("\nSupervisor Actions:")
            print("1. APPROVE - Accept and process claim")
            print("2. REJECT - Reject claim with reason")
            print("3. REQUEST_INFO - Request additional information")
            print("4. ESCALATE - Escalate to senior review")
            print("5. VIEW_DETAILS - Show detailed information")
            
            choice = input("Enter your choice (1-5): ").strip()
            
            if choice == '1':
                notes = input("Approval notes (optional): ").strip()
                return {
                    'action': 'APPROVED',
                    'final_status': 'APPROVED',
                    'supervisor_notes': notes or 'Approved by supervisor',
                    'supervisor_timestamp': datetime.now().isoformat(),
                    'supervisor_id': 'CONSOLE_USER'
                }
            
            elif choice == '2':
                reason = input("Rejection reason (required): ").strip()
                if not reason:
                    print("Rejection reason is required.")
                    continue
                return {
                    'action': 'REJECTED',
                    'final_status': 'REJECTED',
                    'supervisor_notes': reason,
                    'supervisor_timestamp': datetime.now().isoformat(),
                    'supervisor_id': 'CONSOLE_USER'
                }
            
            elif choice == '3':
                info_needed = input("Information needed: ").strip()
                return {
                    'action': 'REQUEST_INFO',
                    'final_status': 'PENDING_INFO',
                    'supervisor_notes': f'Information requested: {info_needed}',
                    'supervisor_timestamp': datetime.now().isoformat(),
                    'supervisor_id': 'CONSOLE_USER'
                }
            
            elif choice == '4':
                escalation_reason = input("Escalation reason: ").strip()
                return {
                    'action': 'ESCALATED',
                    'final_status': 'ESCALATED',
                    'supervisor_notes': f'Escalated: {escalation_reason}',
                    'supervisor_timestamp': datetime.now().isoformat(),
                    'supervisor_id': 'CONSOLE_USER'
                }
            
            elif choice == '5':
                self.display_detailed_view(validation_result)
                continue
            
            else:
                print("Invalid choice. Please select 1-5.")
    
    def display_detailed_view(self, validation_result):
        """Display detailed claim information"""
        record = validation_result['record']
        
        print("\n" + "="*80)
        print("DETAILED CLAIM VIEW")
        print("="*80)
        
        print(f"Claim Key: {validation_result['claim_key']}")
        print(f"Policy Numbers: {', '.join(record.get('policy_numbers', ['N/A']))}")
        print(f"Claim IDs: {', '.join(record.get('claim_ids', ['N/A']))}")
        print(f"Coverage Class: {record.get('coverage_class', 'N/A')}")
        print(f"Country: {record.get('country', 'N/A')}")
        print(f"Cedant: {record.get('cedant', 'N/A')}")
        
        print("\nSource Documents:")
        sources = record.get('sources', {})
        for doc_type, doc_info in sources.items():
            filename = doc_info.get('filename', 'Unknown') if isinstance(doc_info, dict) else 'Unknown'
            print(f"  • {doc_type.replace('_', ' ').title()}: {filename}")
        
        print("\nValidation Issues:")
        for i, issue in enumerate(validation_result['validation_issues'], 1):
            print(f"  {i}. {issue}")
        
        print("\n" + "="*80)
    
    def review_and_commit(self, validation_results):
        """Review claims requiring supervisor attention"""
        print(f"\nSUPERVISOR REVIEW SESSION")
        print(f"Claims to review: {len([r for r in validation_results if r['requires_supervisor_review']])}")
        
        for result in validation_results:
            if result['requires_supervisor_review']:
                decision = self.get_supervisor_decision(result)
                result.update(decision)
                
                if decision['action'] == 'APPROVED':
                    self.approved_claims.append(result)
                elif decision['action'] == 'REJECTED':
                    self.rejected_claims.append(result)
                else:
                    self.pending_claims.append(result)
        
        print(f"\nReview Session Complete:")
        print(f"Approved: {len(self.approved_claims)}")
        print(f"Rejected: {len(self.rejected_claims)}")
        print(f"Pending: {len(self.pending_claims)}")
        
        return validation_results
    
    def generate_supervisor_report(self, validation_results):
        """Generate supervisor session report"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        report = {
            'session_id': f'SUP_{timestamp}',
            'session_timestamp': datetime.now().isoformat(),
            'total_claims_reviewed': len([r for r in validation_results if r.get('supervisor_timestamp')]),
            'approved_count': len(self.approved_claims),
            'rejected_count': len(self.rejected_claims),
            'pending_count': len(self.pending_claims),
            'decisions': []
        }
        
        for result in validation_results:
            if result.get('supervisor_timestamp'):
                decision_record = {
                    'claim_key': result['claim_key'],
                    'action': result.get('action'),
                    'final_status': result.get('final_status'),
                    'supervisor_notes': result.get('supervisor_notes'),
                    'timestamp': result.get('supervisor_timestamp'),
                    'original_issues': len(result['validation_issues'])
                }
                report['decisions'].append(decision_record)
        
        return report