import openai
from django.conf import settings
import logging
import json
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)


class OpenRouterClient:
    def __init__(self):
        self.client = openai.OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=settings.OPENROUTER_API_KEY,
        )

        # Use different models for different tasks
        self.models = {
            'analysis': "microsoft/phi-3-mini-128k-instruct:free",
            'extraction': "microsoft/phi-3-mini-128k-instruct:free",
            'reasoning': "microsoft/phi-3-mini-128k-instruct:free",
            'classification': "microsoft/phi-3-mini-128k-instruct:free"
        }

    def analyze_document_type(self, prompt: str) -> str:
        """Identify document type and structure"""
        return self._make_llm_call(prompt, 'classification',
                                   system_msg="You are an expert document classifier specializing in insurance and legal documents. Always return valid JSON.")

    def extract_structured_data(self, prompt: str) -> str:
        """Extract structured data from documents"""
        return self._make_llm_call(prompt, 'extraction',
                                   system_msg="You are a data extraction specialist. Extract ALL available information and return it in the requested JSON format. Be thorough and precise.")

    def perform_comprehensive_analysis(self, prompt: str) -> str:
        """Perform deep analysis of extracted data"""
        return self._make_llm_call(prompt, 'analysis',
                                   system_msg="You are an expert insurance analyst with 20+ years experience. Perform thorough analysis and provide actionable insights. Always return valid JSON.")

    def extract_entities(self, prompt: str) -> str:
        """Extract all entities from content"""
        return self._make_llm_call(prompt, 'extraction',
                                   system_msg="You are a Named Entity Recognition specialist. Extract ALL entities mentioned in the content with high precision. Return valid JSON array.")

    def generate_summary(self, prompt: str) -> str:
        """Generate intelligent summary"""
        return self._make_llm_call(prompt, 'reasoning',
                                   system_msg="You are an executive assistant creating summaries for senior management. Be clear, concise, and highlight key decision points.")

    def validate_claim_against_policy(self, claim_data: Dict, policy_data: Dict) -> str:
        """Validate claim against policy terms"""
        prompt = f"""
        Perform detailed validation of this claim against the policy terms:

        CLAIM DATA:
        {json.dumps(claim_data, indent=2)}

        POLICY DATA:
        {json.dumps(policy_data, indent=2)}

        Provide comprehensive validation in JSON format:
        {{
            "validation_result": "valid/invalid/requires_review",
            "coverage_analysis": {{
                "is_covered": true/false,
                "coverage_type": "type of coverage that applies",
                "coverage_limits": {{
                    "applicable_limit": 50000.00,
                    "remaining_limit": 45000.00,
                    "previous_claims": 5000.00
                }},
                "deductibles": {{
                    "applicable_deductible": 500.00,
                    "deductible_type": "per_incident"
                }}
            }},
            "policy_compliance": {{
                "notification_timeline": "compliant/non_compliant",
                "required_documentation": ["list of required docs"],
                "provided_documentation": ["list of provided docs"],
                "missing_documentation": ["list of missing docs"]
            }},
            "exclusions_check": [
                {{
                    "exclusion": "pre-existing condition",
                    "applies": false,
                    "reasoning": "incident occurred after policy effective date"
                }}
            ],
            "amount_validation": {{
                "claimed_amount": 15000.00,
                "justified_amount": 12000.00,
                "adjustment_reason": "depreciation applied",
                "calculation_breakdown": {{}}
            }},
            "recommendations": [
                "approve for $12,000",
                "verify repair estimates",
                "obtain additional photos"
            ],
            "confidence_score": 0.88,
            "risk_flags": ["none/list of concerns"]
        }}
        """

        return self._make_llm_call(prompt, 'analysis',
                                   system_msg="You are a senior claims adjuster with expertise in policy interpretation. Provide thorough, accurate validation.")

    # def detect_fraud_indicators(self, claim_data: Dict, historical_data: Optional[Dict] = None) -> str:
    #     """Advanced fraud detection analysis"""
    #     prompt = f"""
    #     Analyze this claim for fraud indicators using advanced pattern recognition:
    #
    #     CURRENT CLAIM:
    #     {json.dumps(claim_data, indent=2)}
    #
    #     HISTORICAL DATA:
    #     {json.dumps(historical_data or {},