"""
Document ingestion module - handles PDF, CSV, JSON, DOCX, XLSX files
Uses free/open-source libraries only
"""
import json
import csv
import sqlite3
from pathlib import Path
import pandas as pd
from datetime import datetime
import PyPDF2
import docx
import re
import requests


class DocumentIngestor:
    def __init__(self, db_path="data/claims.db"):
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        """Initialize SQLite database"""
        Path(self.db_path).parent.mkdir(exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS raw_documents (
                id INTEGER PRIMARY KEY,
                filename TEXT,
                doc_type TEXT,
                content TEXT,
                extracted_data TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
        conn.close()
    
    def extract_pdf_text(self, file_path):
        """Extract text from PDF using PyPDF2"""
        try:
            with open(file_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                text = ""
                for page in reader.pages:
                    text += page.extract_text() + "\n"
                return text.strip()
        except Exception as e:
            return f"PDF extraction error: {str(e)}"
    
    def extract_docx_text(self, file_path):
        """Extract text from DOCX"""
        try:
            doc = docx.Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text.strip()
        except Exception as e:
            return f"DOCX extraction error: {str(e)}"
    
    def load_csv_data(self, file_path):
        """Load CSV data"""
        try:
            df = pd.read_csv(file_path)
            return df.to_dict('records')
        except Exception as e:
            return {"error": f"CSV load error: {str(e)}"}
    
    def load_excel_data(self, file_path):
        """Load Excel data"""
        try:
            df = pd.read_excel(file_path)
            return df.to_dict('records')
        except Exception as e:
            return {"error": f"Excel load error: {str(e)}"}
    
    def load_json_data(self, file_path):
        """Load JSON data"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            return {"error": f"JSON load error: {str(e)}"}
    
    def extract_email_content(self, file_path):
        """Extract text from email files (.eml, .msg) or email-like text"""
        try:
            # Try to read as text first (most email files are text-based)
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # Clean up email headers and extract body
            lines = content.split('\n')
            body_started = False
            email_body = []
            
            for line in lines:
                # Skip headers until we find body
                if not body_started:
                    if line.strip() == '' or line.startswith('Subject:') or line.startswith('Date:'):
                        body_started = True
                        if line.startswith('Subject:'):
                            email_body.append(line)  # Keep subject line
                    continue
                
                # Skip common email artifacts
                if any(skip in line for skip in ['Content-Type:', 'Content-Transfer-Encoding:', 'boundary=']):
                    continue
                    
                email_body.append(line)
            
            return '\n'.join(email_body).strip()
            
        except Exception as e:
            # Fallback: try to read as plain text
            try:
                with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                    return f.read()
            except:
                return f"Email extraction error: {str(e)}"
    
    def detect_document_type(self, filename, content):
        """Enhanced detection for 5 specific insurance document types"""
        filename_lower = filename.lower()
        content_lower = content.lower() if isinstance(content, str) else str(content).lower()
        
        # PRIORITY ORDER: Most specific first to avoid misclassification
        
        # 1. SICS Treaty Slips - HIGHEST PRIORITY for London Market documents
        sics_patterns = [
            'sics treaty', 'sics slip', 'sics contract', 'sics system',
            'london market', 'lloyds', 'syndicate', 'managing agent'
        ]
        if (any(term in filename_lower for term in ['sics', 'lloyds', 'syndicate', 'london']) or
            any(pattern in content_lower for pattern in sics_patterns) or
            ('syndicate' in content_lower and 'managing agent' in content_lower) or
            ('london market' in content_lower) or
            ('lloyds' in content_lower and ('slip' in content_lower or 'treaty' in content_lower))):
            return 'sics_treaty'
        
        # 2. Claims Bordereaux - Statistical/tabular data - SPECIFIC patterns first
        bordereau_patterns = [
            'bordereau', 'bordereaux', 'claims bordereau', 'loss bordereau',
            'premium bordereau', 'statistical report', 'claims summary',
            'loss summary', 'portfolio report'
        ]
        if (any(term in filename_lower for term in ['bordereau', 'border']) or
            any(pattern in content_lower for pattern in bordereau_patterns) or
            ('premium' in content_lower and 'total claims' in content_lower) or
            ('loss ratio' in content_lower and 'commission' in content_lower)):
            return 'bordereau'
        
        # 3. Claims Notification Documents
        notification_patterns = [
            'claim notification', 'loss notification', 'claim advice', 'notice of loss',
            'first notice', 'initial notice', 'claim report', 'incident report',
            'loss report', 'casualty report', 'accident report'
        ]
        if (any(term in filename_lower for term in ['notification', 'notice', 'claim', 'loss', 'incident']) or
            any(pattern in content_lower for pattern in notification_patterns) or
            any(term in content_lower for term in ['claim number', 'policy number', 'loss date', 'date of loss', 'incident date'])):
            return 'notification'
        
        # 4. Cedant/Insurer Statements - Financial/account statements
        cedant_patterns = [
            'cedant statement', 'insurer statement', 'account statement',
            'statement of account', 'financial statement', 'quarterly statement',
            'annual statement', 'balance statement', 'settlement statement'
        ]
        if (any(term in filename_lower for term in ['cedant', 'statement', 'account', 'settlement']) or
            any(pattern in content_lower for pattern in cedant_patterns) or
            any(term in content_lower for term in ['balance due', 'amount due', 'payment due', 'outstanding'])):
            return 'cedant_statement'
        
        # 5. Treaty Slips/Contracts - General treaty documents (LOWEST PRIORITY)
        treaty_patterns = [
            'treaty slip', 'treaty contract', 'reinsurance treaty', 'reinsurance contract',
            'surplus treaty', 'quota share', 'excess of loss', 'catastrophe cover',
            'proportional treaty', 'non-proportional', 'facultative'
        ]
        if (any(term in filename_lower for term in ['treaty', 'contract', 'slip', 'reinsurance']) or
            any(pattern in content_lower for pattern in treaty_patterns) or
            any(term in content_lower for term in ['retention', 'limit', 'surplus', 'quota share', 'excess'])):
            return 'treaty_contract'
        
        # Email-specific handling for all types
        if any(term in filename_lower for term in ['.eml', '.msg', 'email', 'mail']):
            if any(pattern in content_lower for pattern in notification_patterns):
                return 'notification'
            elif any(pattern in content_lower for pattern in bordereau_patterns):
                return 'bordereau'
            elif any(pattern in content_lower for pattern in cedant_patterns):
                return 'cedant_statement'
            elif any(pattern in content_lower for pattern in treaty_patterns):
                return 'treaty_contract'
            elif any(pattern in content_lower for pattern in sics_patterns):
                return 'sics_treaty'
            else:
                return 'email_notification'
        
        # Fallback to unknown if no patterns match
        return 'unknown'
    
    def extract_basic_fields(self, text, doc_type):
        """Extract basic fields using regex patterns"""
        fields = {}
        
        # Common patterns
        patterns = {
            'claim_number': r'claim\s*(?:no|number|#)?\s*:?\s*([A-Z0-9\-/]+)',
            'policy_number': r'policy\s*(?:no|number|#)?\s*:?\s*([A-Z0-9\-/]+)',
            'insured_name': r'insured\s*:?\s*([A-Za-z0-9\s&.,\-]+?)(?:\n|,|\||$)',
            'date_of_loss': r'(?:date\s*of\s*loss|loss\s*date)\s*:?\s*(\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4})',
            'amount': r'(?:amount|sum|claim)\s*:?\s*(?:USD|KES|GBP|EUR)?\s*([0-9,]+(?:\.\d{2})?)',
            'currency': r'(USD|KES|GBP|EUR|US\$|\$)',
            'cedant': r'cedant\s*:?\s*([A-Za-z0-9\s&.,\-]+?)(?:\n|,|\||$)'
        }
        
        for field, pattern in patterns.items():
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                fields[field] = match.group(1).strip()
        
        return fields
    
    def load_sources(self, input_dir):
        """Load all documents from input directory"""
        input_path = Path(input_dir)
        documents = []
        
        for file_path in input_path.glob("*"):
            if file_path.is_file():
                print(f"Processing: {file_path.name}")
                
                # Determine file type and extract content
                suffix = file_path.suffix.lower()
                
                if suffix == '.pdf':
                    content = self.extract_pdf_text(file_path)
                elif suffix == '.docx':
                    content = self.extract_docx_text(file_path)
                elif suffix == '.csv':
                    content = self.load_csv_data(file_path)
                elif suffix in ['.xlsx', '.xls']:
                    content = self.load_excel_data(file_path)
                elif suffix == '.json':
                    content = self.load_json_data(file_path)
                elif suffix == '.txt':
                    content = file_path.read_text(encoding='utf-8')
                elif suffix in ['.eml', '.msg']:
                    content = self.extract_email_content(file_path)
                else:
                    # Try to read as text for unknown types (including emails saved as .txt)
                    try:
                        content = file_path.read_text(encoding='utf-8')
                        print(f"Reading {suffix} as text file")
                    except:
                        print(f"Unsupported file type: {suffix}")
                        continue
                
                # Detect document type
                doc_type = self.detect_document_type(file_path.name, content)
                
                # Extract basic fields if text content
                extracted_fields = {}
                if isinstance(content, str):
                    extracted_fields = self.extract_basic_fields(content, doc_type)
                
                document = {
                    'filename': file_path.name,
                    'filepath': str(file_path),
                    'doc_type': doc_type,
                    'content': content,
                    'extracted_fields': extracted_fields,
                    'processed_at': datetime.now().isoformat()
                }
                
                documents.append(document)
                
                # Store in database
                self.store_document(document)
        
        print(f"Loaded {len(documents)} documents")
        return documents
    
    def store_document(self, document):
        """Store document in SQLite database"""
        conn = sqlite3.connect(self.db_path)
        conn.execute("""
            INSERT INTO raw_documents (filename, doc_type, content, extracted_data)
            VALUES (?, ?, ?, ?)
        """, (
            document['filename'],
            document['doc_type'],
            str(document['content'])[:10000],  # Limit content size
            json.dumps(document['extracted_fields'])
        ))
        conn.commit()
        conn.close()
    
    def ingest_document(self, file_path):
        """Ingest a single document file - compatibility method for pipeline"""
        file_path = Path(file_path)
        
        if not file_path.exists():
            print(f"File not found: {file_path}")
            return None
            
        print(f"Processing: {file_path.name}")
        
        # Determine file type and extract content
        suffix = file_path.suffix.lower()
        
        try:
            if suffix == '.pdf':
                content = self.extract_pdf_text(file_path)
            elif suffix == '.docx':
                content = self.extract_docx_text(file_path)
            elif suffix == '.csv':
                content = self.load_csv_data(file_path)
            elif suffix in ['.xlsx', '.xls']:
                content = self.load_excel_data(file_path)
            elif suffix == '.json':
                content = self.load_json_data(file_path)
            elif suffix == '.txt':
                content = file_path.read_text(encoding='utf-8')
            elif suffix in ['.eml', '.msg']:
                content = self.extract_email_content(file_path)
            else:
                # Try to read as text for unknown types
                try:
                    content = file_path.read_text(encoding='utf-8')
                    print(f"Reading {suffix} as text file")
                except:
                    print(f"Unsupported file type: {suffix}")
                    return None
            
            # Detect document type
            doc_type = self.detect_document_type(file_path.name, content)
            
            # Extract basic fields if text content
            extracted_fields = {}
            if isinstance(content, str):
                extracted_fields = self.extract_basic_fields(content, doc_type)
            
            document = {
                'filename': file_path.name,
                'filepath': str(file_path),
                'type': doc_type,  # Use 'type' for compatibility with pipeline
                'doc_type': doc_type,
                'content': content,
                'fields': extracted_fields,  # Use 'fields' for compatibility with pipeline
                'extracted_fields': extracted_fields,
                'processed_at': datetime.now().isoformat()
            }
            
            # Store in database
            self.store_document(document)
            
            return document
            
        except Exception as e:
            print(f"Error processing {file_path.name}: {str(e)}")
            return None


