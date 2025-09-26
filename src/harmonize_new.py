"""
Simplified harmonization module - prepares data for Gemini AI processing
"""
import json
import hashlib
from datetime import datetime


class ClaimHarmonizer:
    def __init__(self):
        self.unified_schema = {
            "claim_key": "",
            "claim_ids": [],
            "policy_numbers": [],
            "insured_name": "",
            "cedant": "",
            "date_of_loss": "",
            "notification_date": "",
            "gross_claim_amount": 0.0,
            "currency": "",
            "coverage_class": "",
            "country": "",
            "parent_id": "",
            "sources": {},
            "status": "Pending Validation"
        }
    
    def to_unified_records(self, documents):
        """Convert documents to unified claim records - simplified for Gemini processing"""
        unified_records = []
        
        for doc in documents:
            # Create a base record structure for Gemini to populate
            record = self.unified_schema.copy()
            
            # Generate unique claim key
            content_hash = hashlib.sha256(str(doc.get('content', '')).encode()).hexdigest()[:12]
            record['claim_key'] = content_hash
            
            # Store the source document for Gemini analysis
            record['sources'] = {
                doc['type']: {
                    'filename': doc['filename'],
                    'content': doc['content'],
                    'extracted_fields': doc.get('extracted_fields', {}),
                    'ingestion_date': datetime.now().isoformat()
                }
            }
            
            # Set basic metadata
            record['notification_date'] = datetime.now().strftime("%Y-%m-%d")
            record['status'] = "Pending Validation"
            
            # For bordereau documents with tabular data, create multiple records
            if doc['type'] == 'bordereau' and isinstance(doc['content'], list):
                # Create one record per row in bordereau if it's structured data
                for i, row in enumerate(doc['content']):
                    if isinstance(row, dict) and any(row.values()):  # Skip empty rows
                        row_record = record.copy()
                        row_record['claim_key'] = f"{content_hash}_{i}"
                        row_record['sources'] = {
                            doc['type']: {
                                'filename': doc['filename'],
                                'content': row,  # Individual row data for Gemini
                                'extracted_fields': doc.get('extracted_fields', {}),
                                'ingestion_date': datetime.now().isoformat()
                            }
                        }
                        unified_records.append(row_record)
            else:
                # Single record for other document types (emails, PDFs, etc.)
                unified_records.append(record)
        
        print(f"Converted {len(documents)} documents to {len(unified_records)} records for Gemini analysis")
        return unified_records