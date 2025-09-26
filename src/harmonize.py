"""
Harmonization module - converts extracted data to unified claim records
"""
import json
import hashlib
from datetime import datetime
from dateutil import parser
import re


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
    
    def normalize_date(self, date_str):
        """Normalize date strings to YYYY-MM-DD format"""
        if not date_str:
            return ""
        
        try:
            # Handle various date formats
            date_str = str(date_str).strip()
            if re.match(r'\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4}', date_str):
                parsed_date = parser.parse(date_str, dayfirst=True)
                return parsed_date.strftime("%Y-%m-%d")
            return date_str
        except:
            return date_str
    
    def normalize_amount(self, amount_str):
        """Normalize monetary amounts"""
        if not amount_str:
            return 0.0
        
        try:
            # Remove commas, currency symbols, whitespace
            amount_str = str(amount_str).replace(',', '').replace('$', '').replace('€', '').replace('£', '').strip()
            # Extract numeric value
            amount_match = re.search(r'([\d.]+)', amount_str)
            if amount_match:
                return float(amount_match.group(1))
            return 0.0
        except:
            return 0.0
    
    def normalize_currency(self, text):
        """Extract and normalize currency"""
        if not text:
            return "USD"
        
        text = str(text).upper()
        currencies = ['USD', 'KES', 'GBP', 'EUR']
        for curr in currencies:
            if curr in text:
                return curr
        
        # Check for symbols
        if '$' in text:
            return 'USD'
        elif '£' in text:
            return 'GBP'
        elif '€' in text:
            return 'EUR'
        
        return "USD"  # Default
    
    def normalize_name(self, name):
        """Normalize company/insured names"""
        if not name:
            return ""
        
        name = str(name).strip()
        # Remove extra whitespace, normalize case
        name = ' '.join(name.split())
        # Common abbreviations
        replacements = {
            ' Ltd': ' Limited',
            ' Plc': ' Public Limited Company',
            ' Inc': ' Incorporated',
            '&': 'and'
        }
        
        for old, new in replacements.items():
            name = name.replace(old, new)
        
        return name
    
    def generate_claim_key(self, record):
        """Generate unique claim key"""
        policy_numbers = record.get('policy_numbers', [])
        claim_ids = record.get('claim_ids', [])
        
        key_parts = [
            policy_numbers[0] if policy_numbers else '',
            claim_ids[0] if claim_ids else '',
            record.get('insured_name', ''),
            record.get('date_of_loss', '')
        ]
        
        key_string = '|'.join(str(part).upper() for part in key_parts)
        return hashlib.md5(key_string.encode()).hexdigest()[:12]
    
    def extract_from_notification(self, document):
        """Extract fields from notification document"""
        fields = document.get('extracted_fields', {})
        content = str(document.get('content', ''))
        
        return {
            'claim_ids': [fields.get('claim_number', '')],
            'policy_numbers': [fields.get('policy_number', '')],
            'insured_name': self.normalize_name(fields.get('insured_name', '')),
            'date_of_loss': self.normalize_date(fields.get('date_of_loss', '')),
            'notification_date': datetime.now().strftime("%Y-%m-%d"),
            'gross_claim_amount': self.normalize_amount(fields.get('amount', '0')),
            'currency': self.normalize_currency(content),
            'cedant': self.normalize_name(fields.get('cedant', ''))
        }
    
    def extract_from_bordereau(self, document):
        """Extract fields from bordereau document"""
        content = document.get('content', [])
        
        if isinstance(content, list) and content:
            # CSV/Excel format
            row = content[0] if content else {}
            return {
                'policy_numbers': [str(row.get('Policy_Number', row.get('policy_number', '')))],
                'insured_name': self.normalize_name(str(row.get('Insured', row.get('insured', '')))),
                'gross_claim_amount': self.normalize_amount(row.get('Amount', row.get('amount', 0))),
                'currency': self.normalize_currency(str(row.get('Currency', 'USD'))),
                'coverage_class': str(row.get('Class', row.get('coverage', '')))
            }
        else:
            # Text format
            fields = document.get('extracted_fields', {})
            return {
                'policy_numbers': [fields.get('policy_number', '')],
                'insured_name': self.normalize_name(fields.get('insured_name', '')),
                'gross_claim_amount': self.normalize_amount(fields.get('amount', '0')),
                'currency': self.normalize_currency(str(document.get('content', ''))),
            }
    
    def extract_from_cedant_statement(self, document):
        """Extract fields from cedant statement"""
        fields = document.get('extracted_fields', {})
        
        return {
            'cedant': self.normalize_name(fields.get('cedant', '')),
            'claim_ids': [fields.get('claim_number', '')],
            'gross_claim_amount': self.normalize_amount(fields.get('amount', '0')),
            'currency': self.normalize_currency(str(document.get('content', '')))
        }
    
    def extract_from_treaty(self, document):
        """Extract fields from treaty/contract"""
        fields = document.get('extracted_fields', {})
        content = str(document.get('content', ''))
        
        # Look for coverage class in content
        coverage_patterns = [
            r'marine\s+cargo', r'motor', r'property', r'liability',
            r'aviation', r'energy', r'engineering'
        ]
        
        coverage_class = ""
        for pattern in coverage_patterns:
            if re.search(pattern, content, re.IGNORECASE):
                coverage_class = pattern.replace(r'\s+', ' ').title()
                break
        
        return {
            'coverage_class': coverage_class,
            'country': self.extract_country(content),
            'policy_numbers': [fields.get('policy_number', '')]
        }
    
    def extract_from_json(self, document):
        """Extract fields from JSON document with nested structure support"""
        content = document.get('content', {})
        
        if not isinstance(content, dict):
            return {}
        
        # Flatten nested JSON structure to extract claim data
        def flatten_dict(d, prefix=''):
            items = []
            for k, v in d.items():
                new_key = f"{prefix}.{k}" if prefix else k
                if isinstance(v, dict):
                    items.extend(flatten_dict(v, new_key).items())
                else:
                    items.append((new_key, v))
            return dict(items)
        
        flat_data = flatten_dict(content)
        
        # Extract key insurance fields from flattened data
        extracted = {}
        
        # Look for claim IDs in various paths
        claim_id_keys = [k for k in flat_data.keys() if 'claim_id' in k.lower() or 'claim_number' in k.lower()]
        if claim_id_keys:
            extracted['claim_ids'] = [str(flat_data[claim_id_keys[0]])]
        
        # Look for policy numbers
        policy_keys = [k for k in flat_data.keys() if 'policy' in k.lower() and 'number' in k.lower()]
        if policy_keys:
            extracted['policy_numbers'] = [str(flat_data[policy_keys[0]])]
        
        # Look for insured name
        insured_keys = [k for k in flat_data.keys() if 'insured' in k.lower() and 'name' in k.lower()]
        if insured_keys:
            extracted['insured_name'] = self.normalize_name(str(flat_data[insured_keys[0]]))
        
        # Look for date of loss
        loss_date_keys = [k for k in flat_data.keys() if 'date' in k.lower() and 'loss' in k.lower()]
        if loss_date_keys:
            extracted['date_of_loss'] = self.normalize_date(str(flat_data[loss_date_keys[0]]))
        
        # Look for notification date
        notif_date_keys = [k for k in flat_data.keys() if 'notification' in k.lower() and 'date' in k.lower()]
        if notif_date_keys:
            extracted['notification_date'] = self.normalize_date(str(flat_data[notif_date_keys[0]]))
        
        # Look for claim amounts
        amount_keys = [k for k in flat_data.keys() if ('claim' in k.lower() or 'gross' in k.lower()) and 'amount' in k.lower()]
        if amount_keys:
            extracted['gross_claim_amount'] = self.normalize_amount(flat_data[amount_keys[0]])
        
        # Look for currency
        currency_keys = [k for k in flat_data.keys() if 'currency' in k.lower()]
        if currency_keys:
            extracted['currency'] = self.normalize_currency(str(flat_data[currency_keys[0]]))
        
        # Look for cedant
        cedant_keys = [k for k in flat_data.keys() if 'cedant' in k.lower()]
        if cedant_keys:
            extracted['cedant'] = self.normalize_name(str(flat_data[cedant_keys[0]]))
        
        # Look for coverage class
        coverage_keys = [k for k in flat_data.keys() if 'coverage' in k.lower() and 'class' in k.lower()]
        if coverage_keys:
            extracted['coverage_class'] = str(flat_data[coverage_keys[0]])
        
        # Look for country
        country_keys = [k for k in flat_data.keys() if 'country' in k.lower()]
        if country_keys:
            extracted['country'] = str(flat_data[country_keys[0]])
        
        # Look for policy limit for percentage calculations
        limit_keys = [k for k in flat_data.keys() if 'policy' in k.lower() and 'limit' in k.lower()]
        if limit_keys:
            extracted['policy_limit'] = self.normalize_amount(flat_data[limit_keys[0]])
        
        return extracted

    def extract_from_sics_treaty(self, document):
        """Extract fields from SICS treaty slip"""
        fields = document.get('extracted_fields', {})
        content = str(document.get('content', ''))
        
        # Extract London Market specific information
        syndicate_pattern = r'syndicate\s+(\d+)'
        managing_agent_pattern = r'managing\s+agent[:\s]+([^,\n]+)'
        
        syndicate_match = re.search(syndicate_pattern, content, re.IGNORECASE)
        agent_match = re.search(managing_agent_pattern, content, re.IGNORECASE)
        
        # Look for coverage class specific to London Market
        coverage_patterns = [
            r'marine\s+cargo', r'motor', r'property', r'liability',
            r'aviation', r'energy', r'engineering', r'casualty',
            r'professional\s+indemnity', r'directors\s+and\s+officers'
        ]
        
        coverage_class = ""
        for pattern in coverage_patterns:
            if re.search(pattern, content, re.IGNORECASE):
                coverage_class = pattern.replace(r'\s+', ' ').title()
                break
        
        extracted_data = {
            'coverage_class': coverage_class,
            'country': self.extract_country(content),
            'policy_numbers': [fields.get('policy_number', '')]
        }
        
        # Add SICS-specific fields to sources for reference
        sics_specific = {}
        if syndicate_match:
            sics_specific['syndicate'] = syndicate_match.group(1)
        if agent_match:
            sics_specific['managing_agent'] = agent_match.group(1).strip()
        
        if sics_specific:
            extracted_data['sics_details'] = sics_specific
        
        return extracted_data
    
    def extract_country(self, text):
        """Extract country from text"""
        countries = ['Kenya', 'Uganda', 'Tanzania', 'Rwanda', 'Burundi', 'Ethiopia', 'Sudan']
        text_upper = str(text).upper()
        
        for country in countries:
            if country.upper() in text_upper:
                return country
        
        return ""
    
    def extract_multiple_claims_from_document(self, document):
        """Extract multiple claims from a single document if present"""
        claims = []
        content = document.get('content', '')
        
        if not isinstance(content, str):
            return [document]  # Return original if not text content
        
        # Look for patterns that suggest multiple claims with better filtering
        claim_patterns = [
            r'claim\s*(?:no|number|#)?\s*:?\s*([A-Z0-9\-/]{3,})',  # At least 3 chars
            r'policy\s*(?:no|number|#)?\s*:?\s*([A-Z0-9\-/]{3,})',  # At least 3 chars
        ]
        
        # Find all claim identifiers
        claim_ids = []
        for pattern in claim_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            claim_ids.extend(matches)
        
        # Filter out common false positives and ensure meaningful IDs
        filtered_claim_ids = []
        false_positives = {'S', 'NO', 'No', 'YES', 'Yes', 'N/A', 'TBD', 'NULL'}
        
        for claim_id in claim_ids:
            # Must be at least 3 characters and not a common false positive
            if len(claim_id) >= 3 and claim_id not in false_positives:
                # Should contain numbers or be a meaningful code
                if re.search(r'\d', claim_id) or len(claim_id) >= 5:
                    filtered_claim_ids.append(claim_id)
        
        # Remove duplicates while preserving order
        unique_claim_ids = list(dict.fromkeys(filtered_claim_ids))
        
        if len(unique_claim_ids) <= 1:
            return [document]  # Single claim or no identifiable claims
        
        # For now, create separate records for each claim ID found
        # In a more sophisticated system, we'd split the document content
        for i, claim_id in enumerate(unique_claim_ids):
            claim_doc = document.copy()
            claim_doc['claim_id_hint'] = claim_id
            claim_doc['multi_claim_index'] = i
            claims.append(claim_doc)
        
        return claims if claims else [document]

    def to_unified_records(self, documents):
        """Convert documents to unified claim records, handling multiple claims per document"""
        unified_records = []
        
        # First, expand documents that might contain multiple claims
        expanded_documents = []
        for document in documents:
            expanded_docs = self.extract_multiple_claims_from_document(document)
            expanded_documents.extend(expanded_docs)
        
        # Group documents that might belong to the same claim
        claim_groups = self.group_related_documents(expanded_documents)
        
        for group in claim_groups:
            unified_record = self.unified_schema.copy()
            
            # Merge data from all documents in the group
            for document in group:
                doc_type = document.get('doc_type', 'unknown')
                
                # Check if this is a JSON document first
                if isinstance(document.get('content'), dict):
                    data = self.extract_from_json(document)
                    unified_record['status'] = 'JSON Notification Received'
                elif doc_type == 'notification':
                    data = self.extract_from_notification(document)
                    unified_record['status'] = 'First Notice Received'
                elif doc_type == 'bordereau':
                    data = self.extract_from_bordereau(document)
                    unified_record['status'] = 'Statistical Review'
                elif doc_type == 'cedant_statement':
                    data = self.extract_from_cedant_statement(document)
                    unified_record['status'] = 'Financial Review'
                elif doc_type == 'treaty_contract':
                    data = self.extract_from_treaty(document)
                    unified_record['status'] = 'Contract Review'
                elif doc_type == 'sics_treaty':
                    data = self.extract_from_sics_treaty(document)
                    unified_record['status'] = 'London Market Review'
                else:
                    # Generic extraction for unknown document types
                    fields = document.get('extracted_fields', {})
                    data = {
                        'claim_ids': [fields.get('claim_number', '')],
                        'policy_numbers': [fields.get('policy_number', '')],
                        'insured_name': self.normalize_name(fields.get('insured_name', '')),
                        'gross_claim_amount': self.normalize_amount(fields.get('gross_claim_amount', '0')),
                        'currency': self.normalize_currency(fields.get('currency', 'USD'))
                    }
                    unified_record['status'] = 'Pending Classification'
                
                # Merge extracted data
                for key, value in data.items():
                    if value:  # Only update if value is not empty
                        if key in ['claim_ids', 'policy_numbers'] and isinstance(value, list):
                            unified_record[key].extend(value)
                        elif key == 'sics_details':
                            # Handle special SICS-specific data
                            if 'sics_details' not in unified_record:
                                unified_record['sics_details'] = {}
                            unified_record['sics_details'].update(value)
                        elif key in unified_record and not unified_record[key]:  # Only update if current value is empty and key exists
                            unified_record[key] = value
                
                # Store source document info with full content
                unified_record['sources'][doc_type] = {
                    'filename': document['filename'],
                    'extracted_fields': document.get('extracted_fields', {}),
                    'content': document.get('content', ''),  # Store full document content
                    'raw_text': document.get('raw_text', '')  # Store raw extracted text
                }
            
            # Remove duplicates from lists
            unified_record['claim_ids'] = list(set(filter(None, unified_record['claim_ids'])))
            unified_record['policy_numbers'] = list(set(filter(None, unified_record['policy_numbers'])))
            
            # Generate claim key
            unified_record['claim_key'] = self.generate_claim_key(unified_record)
            
            unified_records.append(unified_record)
        
        return unified_records
    
    def group_related_documents(self, documents):
        """Group documents that might belong to the same claim"""
        groups = []
        ungrouped = documents.copy()
        
        while ungrouped:
            current_doc = ungrouped.pop(0)
            current_group = [current_doc]
            
            # Find related documents
            current_fields = current_doc.get('extracted_fields', {})
            current_claim = current_fields.get('claim_number', '')
            current_policy = current_fields.get('policy_number', '')
            current_insured = current_fields.get('insured_name', '')
            
            to_remove = []
            for other_doc in ungrouped:
                other_fields = other_doc.get('extracted_fields', {})
                
                # Check if documents are related
                if (current_claim and current_claim == other_fields.get('claim_number')) or \
                   (current_policy and current_policy == other_fields.get('policy_number')) or \
                   (current_insured and current_insured == other_fields.get('insured_name')):
                    current_group.append(other_doc)
                    to_remove.append(other_doc)
            
            # Remove grouped documents from ungrouped
            for doc in to_remove:
                ungrouped.remove(doc)
            
            groups.append(current_group)
        
        return groups


