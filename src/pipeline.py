"""
Automatic Pipeline Processor - orchestrates the complete claims processing workflow
Handles automatic processing, validation, approval queues, and supervisor interactions
"""
import json
import sqlite3
from datetime import datetime
from pathlib import Path
import tempfile
import os

from ingest import DocumentIngestor
from harmonize import ClaimHarmonizer  
from dedupe import ClaimDeduplicator
from validate import ClaimValidator
from output import OutputGenerator


class AutomaticPipelineProcessor:
    def __init__(self, db_path="data/claims_processing.db"):
        self.db_path = db_path
        self.ingestor = DocumentIngestor()
        self.harmonizer = ClaimHarmonizer()
        self.deduplicator = ClaimDeduplicator()
        self.validator = ClaimValidator()  
        self.output_generator = OutputGenerator()
        
        self._init_approval_database()
    
    def _init_approval_database(self):
        """Initialize comprehensive claims database"""
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        
        # Enhanced approval queue table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS approval_queue (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                claim_id TEXT UNIQUE,
                claim_data TEXT,
                validation_results TEXT,
                status TEXT DEFAULT 'pending',
                queue_type TEXT,
                processed_date TEXT,
                supervisor_notes TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Claims to be serviced table (approved valid claims)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS claims_to_service (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                claim_id TEXT UNIQUE,
                claim_data TEXT,
                approved_by TEXT,
                approved_date TEXT DEFAULT CURRENT_TIMESTAMP,
                service_status TEXT DEFAULT 'pending',
                service_notes TEXT
            )
        """)
        
        # Outgoing emails table (approved invalid claims)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS outgoing_emails (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                claim_id TEXT UNIQUE,
                claim_data TEXT,
                email_draft TEXT,
                rejection_reasons TEXT,
                approved_by TEXT,
                approved_date TEXT DEFAULT CURRENT_TIMESTAMP,
                email_status TEXT DEFAULT 'draft',
                sent_date TEXT
            )
        """)
        
        # All processed claims table for reporting
        conn.execute("""
            CREATE TABLE IF NOT EXISTS processed_claims (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                claim_id TEXT UNIQUE,
                claim_key TEXT,
                insured_name TEXT,
                policy_numbers TEXT,
                claim_amount REAL,
                currency TEXT,
                date_of_loss TEXT,
                coverage_class TEXT,
                country TEXT,
                validation_status TEXT,
                recommendation TEXT,
                confidence_score INTEGER,
                openrouter_analysis TEXT,
                issues_count INTEGER,
                severity TEXT,
                document_sources TEXT,
                full_claim_data TEXT,
                processed_date TEXT DEFAULT CURRENT_TIMESTAMP,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Processing sessions table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS processing_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT UNIQUE,
                documents_uploaded INTEGER,
                claims_processed INTEGER,
                valid_claims INTEGER,
                invalid_claims INTEGER,
                duplicate_claims INTEGER,
                session_start TEXT,
                session_end TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        conn.execute("""
            CREATE TABLE IF NOT EXISTS processing_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                claim_id TEXT,
                action TEXT,
                previous_status TEXT,
                new_status TEXT,
                supervisor_id TEXT,
                notes TEXT,
                timestamp TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        conn.execute("CREATE INDEX IF NOT EXISTS idx_approval_status ON approval_queue(status)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_approval_queue_type ON approval_queue(queue_type)")
        
        conn.commit()
        conn.close()

    def process_uploaded_files(self, file_paths):
        """Automatically process uploaded files through complete pipeline"""
        results = {
            'processed_documents': [],
            'valid_claims': [],
            'invalid_claims': [],
            'duplicate_claims': [],
            'processing_errors': []
        }
        
        try:
            print("=== STARTING AUTOMATIC PIPELINE PROCESSING ===")
            
            # Step 1: Document Ingestion
            print("\n1. DOCUMENT INGESTION")
            documents = []
            for file_path in file_paths:
                try:
                    doc = self.ingestor.ingest_document(file_path)
                    if doc:
                        documents.append(doc)
                        results['processed_documents'].append({
                            'filename': doc['filename'],
                            'type': doc['type'],
                            'status': 'ingested'
                        })
                        print(f"✓ Ingested: {doc['filename']} ({doc['type']})")
                    else:
                        results['processing_errors'].append(f"Failed to ingest: {os.path.basename(file_path)}")
                except Exception as e:
                    results['processing_errors'].append(f"Ingestion error for {os.path.basename(file_path)}: {str(e)}")
            
            if not documents:
                return results
            
            # Step 2: Harmonization
            print("\n2. HARMONIZATION")
            unified_records = self.harmonizer.to_unified_records(documents)
            print(f"✓ Created {len(unified_records)} unified claim records")
            
            # Step 3: Deduplication (including historical checking)
            print("\n3. DEDUPLICATION & HISTORICAL CHECKING")
            canonical_records = self.deduplicator.group_and_canonicalize(unified_records)
            
            # Separate duplicates from new claims
            new_claims = []
            for record in canonical_records:
                if record.get('status') == 'Historical Duplicate - Rejected':
                    results['duplicate_claims'].append({
                        'claim_id': record.get('claim_key', 'Unknown'),
                        'reason': 'Historical duplicate detected',
                        'details': record.get('historical_duplicates', [])
                    })
                    print(f"✗ DUPLICATE: {record.get('claim_key', 'Unknown')}")
                else:
                    new_claims.append(record)
            
            print(f"✓ Found {len(new_claims)} new claims, {len(results['duplicate_claims'])} duplicates")
            
            # Step 4: Validation
            print("\n4. VALIDATION")
            for claim in new_claims:
                try:
                    validation_result = self.validator.validate_claim(claim)
                    claim['validation_result'] = validation_result
                    
                    # Include OpenRouter analysis in the claim if available from validation
                    if 'openrouter_analysis' in validation_result:
                        claim['openrouter_analysis'] = validation_result['openrouter_analysis']
                        print(f"✅ OpenRouter analysis transferred to claim record")
                    
                    if validation_result['is_valid']:
                        results['valid_claims'].append(claim)
                        self._add_to_approval_queue(claim, 'valid_pending')
                        self._store_processed_claim(claim)  # Store in database
                        print(f"✓ VALID: {claim.get('claim_key', 'Unknown')}")
                    else:
                        results['invalid_claims'].append(claim)
                        self._add_to_approval_queue(claim, 'invalid_pending')
                        self._store_processed_claim(claim)  # Store in database
                        print(f"✗ INVALID: {claim.get('claim_key', 'Unknown')} - {len(validation_result['errors'])} errors")
                        
                except Exception as e:
                    results['processing_errors'].append(f"Validation error for claim: {str(e)}")
            
            print(f"\n=== PIPELINE COMPLETE ===")
            print(f"Valid claims awaiting approval: {len(results['valid_claims'])}")
            print(f"Invalid claims awaiting review: {len(results['invalid_claims'])}")
            print(f"Duplicates rejected: {len(results['duplicate_claims'])}")
            
            return results
            
        except Exception as e:
            results['processing_errors'].append(f"Pipeline error: {str(e)}")
            return results

    def _add_to_approval_queue(self, claim, queue_type):
        """Add claim to approval queue"""
        conn = sqlite3.connect(self.db_path)
        
        try:
            # Create a safe copy of claim data without circular references
            safe_claim = {}
            for key, value in claim.items():
                if key not in ['sources', 'validation_result']:  # Skip complex objects
                    try:
                        json.dumps(value)  # Test if value is JSON serializable
                        safe_claim[key] = value
                    except (TypeError, ValueError):
                        safe_claim[key] = str(value)  # Convert to string if not serializable
            
            # Safe validation results
            validation_result = claim.get('validation_result', {})
            safe_validation = {}
            for key, value in validation_result.items():
                try:
                    json.dumps(value)
                    safe_validation[key] = value
                except (TypeError, ValueError):
                    safe_validation[key] = str(value)
            
            conn.execute("""
                INSERT OR REPLACE INTO approval_queue 
                (claim_id, claim_data, validation_results, queue_type, processed_date)
                VALUES (?, ?, ?, ?, ?)
            """, (
                claim.get('claim_key', 'unknown'),
                json.dumps(safe_claim),
                json.dumps(safe_validation),
                queue_type,
                datetime.now().isoformat()
            ))
            conn.commit()
        except Exception as e:
            print(f"Error adding to approval queue: {e}")
        finally:
            conn.close()
    
    def _store_processed_claim(self, claim):
        """Store all processed claims for reporting"""
        conn = sqlite3.connect(self.db_path)
        
        try:
            validation_result = claim.get('validation_result', {})
            openrouter_analysis = claim.get('openrouter_analysis', {})
            
            # Extract key information
            policy_numbers = ', '.join(claim.get('policy_numbers', []))
            document_sources = ', '.join(claim.get('sources', {}).keys())
            
            # Create safe claim data for JSON storage (avoid circular references)
            safe_claim_data = {
                'claim_key': claim.get('claim_key', 'unknown'),
                'insured_name': claim.get('insured_name', ''),
                'gross_claim_amount': claim.get('gross_claim_amount', 0),
                'currency': claim.get('currency', 'USD'),
                'date_of_loss': claim.get('date_of_loss', ''),
                'coverage_class': claim.get('coverage_class', ''),
                'country': claim.get('country', ''),
                'policy_numbers': claim.get('policy_numbers', []),
                'validation_errors': validation_result.get('errors', []),
                'validation_warnings': validation_result.get('warnings', []),
                'openrouter_summary': openrouter_analysis.get('summary', ''),
                'document_count': len(claim.get('sources', {}))
            }
            
            conn.execute("""
                INSERT OR REPLACE INTO processed_claims (
                    claim_id, claim_key, insured_name, policy_numbers, claim_amount, 
                    currency, date_of_loss, coverage_class, country, validation_status,
                    recommendation, confidence_score, openrouter_analysis, issues_count,
                    severity, document_sources, full_claim_data, processed_date
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                claim.get('claim_key', 'unknown'),
                claim.get('claim_key', 'unknown'),
                claim.get('insured_name', ''),
                policy_numbers,
                claim.get('gross_claim_amount', 0),
                claim.get('currency', 'USD'),
                claim.get('date_of_loss', ''),
                claim.get('coverage_class', ''),
                claim.get('country', ''),
                'valid' if validation_result.get('is_valid', False) else 'invalid',
                openrouter_analysis.get('recommendation', 'INVESTIGATE'),
                openrouter_analysis.get('confidence_score', 0),
                json.dumps(openrouter_analysis, default=str),
                len(validation_result.get('errors', [])),
                openrouter_analysis.get('severity', 'medium'),
                document_sources,
                json.dumps(safe_claim_data, default=str),
                datetime.now().isoformat()
            ))
            conn.commit()
            print(f"✅ Stored processed claim: {claim.get('claim_key', 'unknown')}")
        except Exception as e:
            print(f"❌ Error storing processed claim: {e}")
            import traceback
            traceback.print_exc()
        finally:
            conn.close()

    def get_approval_queue(self, queue_type=None):
        """Get claims in approval queue"""
        conn = sqlite3.connect(self.db_path)
        
        if queue_type:
            cursor = conn.execute("""
                SELECT * FROM approval_queue 
                WHERE queue_type = ? AND status = 'pending'
                ORDER BY created_at ASC
            """, (queue_type,))
        else:
            cursor = conn.execute("""
                SELECT * FROM approval_queue 
                WHERE status = 'pending'
                ORDER BY queue_type, created_at ASC
            """)
        
        rows = cursor.fetchall()
        conn.close()
        
        claims = []
        for row in rows:
            claims.append({
                'id': row[0],
                'claim_id': row[1],
                'claim_data': json.loads(row[2]) if row[2] else {},
                'validation_results': json.loads(row[3]) if row[3] else {},
                'status': row[4],
                'queue_type': row[5],
                'processed_date': row[6],
                'supervisor_notes': row[7],
                'created_at': row[8],
                'updated_at': row[9]
            })
        
        return claims

    def supervisor_approve_claim(self, claim_id, supervisor_id, action, notes=""):
        """Supervisor approves or rejects a claim"""
        conn = sqlite3.connect(self.db_path)
        
        try:
            # Get current claim
            cursor = conn.execute("SELECT * FROM approval_queue WHERE claim_id = ?", (claim_id,))
            row = cursor.fetchone()
            
            if not row:
                return {'success': False, 'message': 'Claim not found'}
            
            old_status = row[4]
            old_queue_type = row[5]
            claim_data = json.loads(row[2]) if row[2] else {}
            
            # Determine new status based on action
            if action == 'approve':
                if old_queue_type == 'valid_pending':
                    new_status = 'approved'
                    new_queue_type = 'approved'
                    # Generate final outputs and add to historical database
                    self._finalize_approved_claim(claim_data)
                elif old_queue_type == 'invalid_pending':
                    new_status = 'approved_as_valid'
                    new_queue_type = 'approved'
                    # Move from invalid to valid and finalize
                    self._finalize_approved_claim(claim_data)
                else:
                    new_status = 'approved'
                    new_queue_type = 'approved'
                    
            elif action == 'reject':
                if old_queue_type == 'valid_pending':
                    new_status = 'rejected_as_invalid'
                    new_queue_type = 'rejected'
                    # Generate rejection email
                    self._generate_rejection_email(claim_data)
                else:
                    new_status = 'rejected'
                    new_queue_type = 'rejected'
                    # Generate rejection email
                    self._generate_rejection_email(claim_data)
            
            elif action == 'move_to_valid':
                new_status = 'pending'
                new_queue_type = 'valid_pending'
                
            elif action == 'move_to_invalid':
                new_status = 'pending'
                new_queue_type = 'invalid_pending'
            
            else:
                return {'success': False, 'message': 'Invalid action'}
            
            # Update approval queue
            conn.execute("""
                UPDATE approval_queue 
                SET status = ?, queue_type = ?, supervisor_notes = ?, updated_at = ?
                WHERE claim_id = ?
            """, (new_status, new_queue_type, notes, datetime.now().isoformat(), claim_id))
            
            # Add to history
            conn.execute("""
                INSERT INTO processing_history 
                (claim_id, action, previous_status, new_status, supervisor_id, notes)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (claim_id, action, f"{old_status}({old_queue_type})", f"{new_status}({new_queue_type})", supervisor_id, notes))
            
            conn.commit()
            
            return {
                'success': True,
                'message': f'Claim {claim_id} {action} successfully',
                'new_status': new_status,
                'new_queue_type': new_queue_type
            }
            
        except Exception as e:
            conn.rollback()
            return {'success': False, 'message': f'Error processing action: {str(e)}'}
        finally:
            conn.close()

    def _finalize_approved_claim(self, claim_data):
        """Finalize approved claim - generate outputs and add to historical database"""
        try:
            # Generate final decision output
            decisions = [{
                'claim_id': claim_data.get('claim_key'),
                'decision': 'APPROVE',
                'amount': claim_data.get('amount'),
                'reasons': ['Supervisor approved'],
                'timestamp': datetime.now().isoformat()
            }]
            
            self.output_generator.generate_decisions_json(decisions)
            
            # Add to historical database to prevent future duplicates
            self.deduplicator.add_to_historical_database(claim_data, 'approved')
            
            print(f"✓ Finalized approved claim: {claim_data.get('claim_key')}")
            
        except Exception as e:
            print(f"Error finalizing approved claim: {e}")

    def _generate_rejection_email(self, claim_data):
        """Generate rejection email for invalid claim"""
        try:
            validation_result = claim_data.get('validation_result', {})
            errors = validation_result.get('errors', [])
            
            # Generate rejection email
            rejection_context = {
                'claim_id': claim_data.get('claim_key'),
                'policy_number': claim_data.get('policy_numbers', ['Unknown'])[0],
                'rejection_reasons': errors,
                'timestamp': datetime.now().isoformat()
            }
            
            self.output_generator.generate_rejection_email(rejection_context)
            
            print(f"✓ Generated rejection email for: {claim_data.get('claim_key')}")
            
        except Exception as e:
            print(f"Error generating rejection email: {e}")

    def get_processing_statistics(self):
        """Get processing statistics"""
        conn = sqlite3.connect(self.db_path)
        
        stats = {}
        
        # Approval queue counts
        cursor = conn.execute("SELECT queue_type, status, COUNT(*) FROM approval_queue GROUP BY queue_type, status")
        queue_stats = {}
        for row in cursor.fetchall():
            queue_type = row[0] or 'unknown'
            status = row[1] or 'unknown'
            count = row[2]
            if queue_type not in queue_stats:
                queue_stats[queue_type] = {}
            queue_stats[queue_type][status] = count
        
        stats['approval_queue'] = queue_stats
        
        # Processing history
        cursor = conn.execute("SELECT action, COUNT(*) FROM processing_history GROUP BY action")
        history_stats = {}
        for row in cursor.fetchall():
            history_stats[row[0]] = row[1]
        
        stats['processing_history'] = history_stats
        
        conn.close()
        return stats
    
    def get_valid_claims(self, limit=100):
        """Get all valid claims from database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.execute("""
            SELECT * FROM processed_claims 
            WHERE validation_status = 'valid'
            ORDER BY processed_date DESC
            LIMIT ?
        """, (limit,))
        
        columns = [description[0] for description in cursor.description]
        results = []
        
        for row in cursor.fetchall():
            claim = dict(zip(columns, row))
            # Parse JSON fields
            try:
                claim['openrouter_analysis'] = json.loads(claim['openrouter_analysis']) if claim['openrouter_analysis'] else {}
                claim['full_claim_data'] = json.loads(claim['full_claim_data']) if claim['full_claim_data'] else {}
            except:
                pass
            results.append(claim)
        
        conn.close()
        return results
    
    def get_invalid_claims(self, limit=100):
        """Get all invalid claims from database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.execute("""
            SELECT * FROM processed_claims 
            WHERE validation_status = 'invalid'
            ORDER BY processed_date DESC
            LIMIT ?
        """, (limit,))
        
        columns = [description[0] for description in cursor.description]
        results = []
        
        for row in cursor.fetchall():
            claim = dict(zip(columns, row))
            # Parse JSON fields
            try:
                claim['openrouter_analysis'] = json.loads(claim['openrouter_analysis']) if claim['openrouter_analysis'] else {}
                claim['full_claim_data'] = json.loads(claim['full_claim_data']) if claim['full_claim_data'] else {}
            except:
                pass
            results.append(claim)
        
        conn.close()
        return results
    
    def approve_valid_claim(self, claim_id, approved_by="Supervisor"):
        """Approve a valid claim and move it to claims_to_service"""
        conn = sqlite3.connect(self.db_path)
        
        # Get claim data
        cursor = conn.execute("""
            SELECT full_claim_data FROM processed_claims WHERE claim_id = ? AND validation_status = 'valid'
        """, (claim_id,))
        row = cursor.fetchone()
        
        if row:
            # Insert into claims_to_service
            conn.execute("""
                INSERT OR REPLACE INTO claims_to_service (claim_id, claim_data, approved_by)
                VALUES (?, ?, ?)
            """, (claim_id, row[0], approved_by))
            
            # Update validation status in processed_claims
            conn.execute("""
                UPDATE processed_claims SET validation_status = 'approved_for_service'
                WHERE claim_id = ?
            """, (claim_id,))
            
            conn.commit()
            conn.close()
            return True
        
        conn.close()
        return False
    
    def approve_invalid_claim(self, claim_id, approved_by="Supervisor"):
        """Approve an invalid claim and generate email draft for outgoing_emails"""
        conn = sqlite3.connect(self.db_path)
        
        # Get claim data and validation results
        cursor = conn.execute("""
            SELECT full_claim_data, openrouter_analysis FROM processed_claims 
            WHERE claim_id = ? AND validation_status = 'invalid'
        """, (claim_id,))
        row = cursor.fetchone()
        
        if row:
            claim_data = json.loads(row[0]) if row[0] else {}
            validation_issues = row[1] if row[1] else "Various validation issues"
            
            # Generate email draft
            email_draft = self._generate_rejection_email(claim_data, validation_issues)
            
            # Insert into outgoing_emails
            conn.execute("""
                INSERT OR REPLACE INTO outgoing_emails 
                (claim_id, claim_data, email_draft, rejection_reasons, approved_by)
                VALUES (?, ?, ?, ?, ?)
            """, (claim_id, row[0], email_draft, validation_issues, approved_by))
            
            # Update validation status in processed_claims  
            conn.execute("""
                UPDATE processed_claims SET validation_status = 'approved_for_rejection'
                WHERE claim_id = ?
            """, (claim_id,))
            
            conn.commit()
            conn.close()
            return True
        
        conn.close()
        return False
    
    def reclassify_claim(self, claim_id, new_classification, supervisor_notes=""):
        """Allow supervisor to reclassify a claim between valid/invalid"""
        conn = sqlite3.connect(self.db_path)
        
        # Update the claim classification
        is_valid = 1 if new_classification == 'valid' else 0
        new_status = 'reclassified_valid' if new_classification == 'valid' else 'reclassified_invalid'
        
        conn.execute("""
            UPDATE processed_claims 
            SET is_valid = ?, status = ?, supervisor_notes = ?, updated_at = CURRENT_TIMESTAMP
            WHERE claim_id = ?
        """, (is_valid, new_status, supervisor_notes, claim_id))
        
        # Remove from service/email tables if it was previously approved
        conn.execute("DELETE FROM claims_to_service WHERE claim_id = ?", (claim_id,))
        conn.execute("DELETE FROM outgoing_emails WHERE claim_id = ?", (claim_id,))
        
        conn.commit()
        conn.close()
        return True
    
    def get_claims_to_service(self):
        """Get all approved valid claims awaiting service"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.execute("""
            SELECT c.*, p.insured_name, p.claim_amount, p.currency, p.date_of_loss
            FROM claims_to_service c
            JOIN processed_claims p ON c.claim_id = p.claim_id
            ORDER BY c.approved_date DESC
        """)
        
        results = []
        for row in cursor.fetchall():
            claim = dict(zip([d[0] for d in cursor.description], row))
            try:
                claim['claim_data'] = json.loads(claim['claim_data']) if claim['claim_data'] else {}
            except:
                pass
            results.append(claim)
        
        conn.close()
        return results
    
    def get_outgoing_emails(self):
        """Get all approved invalid claims with email drafts"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.execute("""
            SELECT o.*, p.insured_name, p.claim_amount, p.currency
            FROM outgoing_emails o
            JOIN processed_claims p ON o.claim_id = p.claim_id
            ORDER BY o.approved_date DESC
        """)
        
        results = []
        for row in cursor.fetchall():
            email = dict(zip([d[0] for d in cursor.description], row))
            try:
                email['claim_data'] = json.loads(email['claim_data']) if email['claim_data'] else {}
            except:
                pass
            results.append(email)
        
        conn.close()
        return results
    
    def _generate_rejection_email(self, claim_data, validation_issues):
        """Generate professional rejection email draft"""
        insured_name = claim_data.get('insured_name', 'Valued Client')
        claim_ids = ', '.join(claim_data.get('claim_ids', ['N/A']))
        policy_numbers = ', '.join(claim_data.get('policy_numbers', ['N/A']))
        
        email_template = f"""Subject: Claim Review Required - {claim_ids}

Dear {insured_name},

Thank you for submitting your recent claim notification. After careful review by our claims processing team, we have identified some areas that require clarification before we can proceed with the assessment.

CLAIM DETAILS:
- Claim Reference(s): {claim_ids}
- Policy Number(s): {policy_numbers}
- Submitted Date: {datetime.now().strftime('%Y-%m-%d')}

CLARIFICATION REQUIRED:
{validation_issues}

NEXT STEPS:
To ensure prompt processing of your claim, please provide the following:
1. Additional documentation as specified above
2. Clarification on any inconsistencies noted
3. Any missing information required for proper assessment

Please submit the requested information at your earliest convenience. Once received, we will promptly continue with the claim evaluation process.

If you have any questions or need assistance, please contact our claims department at:
- Email: claims@reinsurance.com
- Phone: +1-555-CLAIMS
- Reference: {claim_ids}

We appreciate your prompt attention to this matter and look forward to resolving your claim efficiently.

Best regards,

Claims Review Team
Reinsurance Claims Department

---
This is an automated communication. Please do not reply directly to this email.
"""
        return email_template
    
    def get_claim_details(self, claim_id):
        """Get full details of a specific claim"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.execute("""
            SELECT * FROM processed_claims WHERE claim_id = ?
        """, (claim_id,))
        
        row = cursor.fetchone()
        if row:
            columns = [description[0] for description in cursor.description]
            claim = dict(zip(columns, row))
            # Parse JSON fields
            try:
                claim['openrouter_analysis'] = json.loads(claim['openrouter_analysis']) if claim['openrouter_analysis'] else {}
                claim['full_claim_data'] = json.loads(claim['full_claim_data']) if claim['full_claim_data'] else {}
            except:
                pass
            conn.close()
            return claim
        
        conn.close()
        return None


if __name__ == "__main__":
    # Test automatic pipeline
    processor = AutomaticPipelineProcessor()
    
    # Test with sample files
    sample_files = [
        "sample_inputs/notification_claim_001.json",
        "sample_inputs/duplicate_notification.json"
    ]
    
    results = processor.process_uploaded_files(sample_files)
    print("\nProcessing Results:")
    print(json.dumps(results, indent=2, default=str))