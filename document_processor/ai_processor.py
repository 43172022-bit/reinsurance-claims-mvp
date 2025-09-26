import json
import logging
from typing import Dict, List, Any, Optional
from services.openrouter_client import OpenRouterClient
from .models import Document, DocumentType, DynamicEntity
from PIL import Image
import PyPDF2
import docx
import pandas as pd

logger = logging.getLogger(__name__)


class UniversalDocumentProcessor:
    def __init__(self):
        self.ai_client = OpenRouterClient()

    def process_document(self, document: Document) -> Dict[str, Any]:
        """Process any document type dynamically"""
        try:
            # Update status
            document.processing_status = 'processing'
            document.save()

            # Extract raw text/data from document
            raw_content = self._extract_raw_content(document)

            # Step 1: Identify document type using LLM
            doc_type_analysis = self._identify_document_type(raw_content, document.original_filename)

            # Step 2: Extract structured data based on identified type
            structured_data = self._extract_structured_data(raw_content, doc_type_analysis)

            # Step 3: Perform comprehensive analysis
            comprehensive_analysis = self._perform_comprehensive_analysis(structured_data, raw_content)

            # Step 4: Extract entities
            entities = self._extract_entities(raw_content, structured_data)

            # Step 5: Generate document summary
            summary = self._generate_summary(structured_data, comprehensive_analysis)

            # Update document with extracted data
            document.extracted_data = structured_data
            document.llm_analysis = comprehensive_analysis
            document.key_entities = entities
            document.document_summary = summary
            document.confidence_score = comprehensive_analysis.get('confidence_score', 0.0)
            document.risk_indicators = comprehensive_analysis.get('risk_indicators', [])
            document.processing_status = 'extracted'
            document.save()

            # Create/update document type if new pattern discovered
            self._update_document_type_schema(doc_type_analysis, structured_data)

            # Store discovered entities
            self._store_entities(entities, document)

            return {
                'success': True,
                'document_id': str(document.id),
                'extracted_data': structured_data,
                'analysis': comprehensive_analysis,
                'entities': entities
            }

        except Exception as e:
            logger.error(f"Document processing failed: {str(e)}")
            document.processing_status = 'failed'
            document.save()
            return {'success': False, 'error': str(e)}

    def _extract_raw_content(self, document: Document) -> str:
        """Extract text from any file type"""
        file_path = document.file_path.path

        try:
            if document.mime_type.startswith('text/'):
                with open(file_path, 'r', encoding='utf-8') as f:
                    return f.read()

            elif document.mime_type == 'application/pdf':
                with open(file_path, 'rb') as f:
                    reader = PyPDF2.PdfReader(f)
                    text = ""
                    for page in reader.pages:
                        text += page.extract_text()
                    return text

            elif document.mime_type == 'application/vnd.openxmlformats-officedocument.wordprocessingml.document':
                doc = docx.Document(file_path)
                return '\n'.join([paragraph.text for paragraph in doc.paragraphs])

            elif document.mime_type.startswith('image/'):
                # Use OCR via LLM for image processing
                return self._process_image_with_llm(file_path)

            elif 'spreadsheet' in document.mime_type or 'excel' in document.mime_type:
                df = pd.read_excel(file_path) if 'excel' in document.mime_type else pd.read_csv(file_path)
                return df.to_string()

            else:
                # Try as plain text
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    return f.read()

        except Exception as e:
            logger.error(f"Content extraction failed: {str(e)}")
            return ""

    def _identify_document_type(self, content: str, filename: str) -> Dict[str, Any]:
        """Use LLM to identify document type and create processing schema"""
        prompt = f"""
        Analyze this document and identify its type, structure, and key data fields.

        Filename: {filename}
        Content: {content[:3000]}...

        Please provide a comprehensive analysis in JSON format with:
        {{
            "document_type": "specific type (e.g., 'auto_insurance_policy', 'medical_claim', 'property_damage_report')",
            "confidence": 0.95,
            "primary_purpose": "main purpose of document",
            "key_sections": ["list of main sections found"],
            "data_schema": {{
                "required_fields": ["field1", "field2"],
                "optional_fields": ["field3", "field4"],
                "field_types": {{"field1": "date", "field2": "currency", "field3": "text"}}
            }},
            "extraction_instructions": "specific instructions for extracting data from this type",
            "risk_factors": ["potential risk indicators to look for"],
            "validation_rules": ["rules to validate extracted data"]
        }}
        """

        response = self.ai_client.analyze_document_type(prompt)
        try:
            return json.loads(response) if response else {}
        except:
            return {'document_type': 'unknown', 'confidence': 0.0}

    def _extract_structured_data(self, content: str, doc_type: Dict[str, Any]) -> Dict[str, Any]:
        """Extract structured data based on document type analysis"""

        extraction_prompt = f"""
        Extract structured data from this document based on the identified type and schema.

        Document Type: {doc_type.get('document_type', 'unknown')}
        Schema: {json.dumps(doc_type.get('data_schema', {}), indent=2)}

        Content: {content}

        Extract all relevant data and return in structured JSON format:
        {{
            "document_metadata": {{
                "document_date": "YYYY-MM-DD or null",
                "document_number": "document identifier",
                "version": "document version if applicable",
                "issuer": "who issued this document",
                "recipient": "who received this document"
            }},
            "parties": [
                {{
                    "name": "party name",
                    "role": "policyholder/claimant/witness/etc",
                    "contact_info": {{}},
                    "identification": {{}}
                }}
            ],
            "financial_data": {{
                "amounts": [
                    {{
                        "type": "premium/claim/deductible/limit",
                        "value": 0.00,
                        "currency": "USD",
                        "description": "what this amount represents"
                    }}
                ],
                "totals": {{}},
                "payment_terms": {{}}
            }},
            "dates_and_periods": {{
                "effective_dates": {{}},
                "incident_dates": {{}},
                "deadlines": {{}},
                "policy_periods": {{}}
            }},
            "coverage_details": {{}},
            "terms_and_conditions": {{}},
            "incident_information": {{}},
            "supporting_details": {{}},
            "extracted_fields": {{
                // All other specific fields found
            }}
        }}

        Be thorough and extract ALL available information, even if it doesn't fit the standard categories.
        """

        response = self.ai_client.extract_structured_data(extraction_prompt)
        try:
            return json.loads(response) if response else {}
        except:
            return {}

    def _perform_comprehensive_analysis(self, structured_data: Dict, raw_content: str) -> Dict[str, Any]:
        """Perform deep analysis of the extracted data"""

        analysis_prompt = f"""
        Perform comprehensive analysis of this document data:

        Structured Data: {json.dumps(structured_data, indent=2)}

        Provide analysis in JSON format:
        {{
            "completeness_score": 0.95,
            "data_quality_score": 0.88,
            "confidence_score": 0.92,
            "anomaly_detection": [
                {{
                    "type": "unusual_amount",
                    "description": "Claim amount significantly higher than average",
                    "severity": "medium",
                    "confidence": 0.75
                }}
            ],
            "risk_indicators": [
                {{
                    "type": "fraud_risk",
                    "indicator": "Multiple claims in short period",
                    "risk_level": "high",
                    "confidence": 0.80
                }}
            ],
            "compliance_check": {{
                "regulatory_compliance": true,
                "policy_compliance": true,
                "data_completeness": false,
                "issues": ["Missing required field: witness_statement"]
            }},
            "cross_references": [
                {{
                    "type": "policy_reference",
                    "reference": "POL-123456",
                    "confidence": 0.95
                }}
            ],
            "recommendations": [
                "Verify incident location",
                "Request additional documentation",
                "Cross-check with similar claims"
            ],
            "processing_notes": "Additional context or important observations"
        }}
        """

        response = self.ai_client.perform_comprehensive_analysis(analysis_prompt)
        try:
            return json.loads(response) if response else {}
        except:
            return {}

    def _extract_entities(self, content: str, structured_data: Dict) -> List[Dict[str, Any]]:
        """Extract all entities using LLM"""

        entity_prompt = f"""
        Extract all entities from this document content and structured data:

        Content: {content[:2000]}...
        Structured Data: {json.dumps(structured_data, indent=2)}

        Find and extract ALL entities including:
        - People (names, roles, relationships)
        - Organizations (companies, agencies, institutions)
        - Locations (addresses, places, coordinates)
        - Vehicles (make, model, VIN, license plates)
        - Properties (addresses, descriptions, values)
        - Dates and times
        - Financial amounts
        - Policy/claim numbers
        - Legal references
        - Medical terms/conditions
        - Any other significant entities

        Return as JSON array:
        [
            {{
                "entity_type": "person",
                "entity_name": "John Smith",
                "attributes": {{
                    "role": "policyholder",
                    "age": 35,
                    "contact": {{}},
                    "identification": {{}}
                }},
                "confidence": 0.95,
                "context": "where this entity appeared in the document"
            }}
        ]
        """

        response = self.ai_client.extract_entities(entity_prompt)
        try:
            return json.loads(response) if response else []
        except:
            return []

    def _generate_summary(self, structured_data: Dict, analysis: Dict) -> str:
        """Generate intelligent summary using LLM"""

        summary_prompt = f"""
        Generate a comprehensive summary of this document:

        Structured Data: {json.dumps(structured_data, indent=2)}
        Analysis: {json.dumps(analysis, indent=2)}

        Create a clear, professional summary that includes:
        1. Document type and purpose
        2. Key parties involved
        3. Important dates and amounts
        4. Main terms or conditions
        5. Any risk factors or anomalies
        6. Recommendations for processing

        Make it suitable for executive review and decision-making.
        """

        return self.ai_client.generate_summary(summary_prompt) or "Summary generation failed"