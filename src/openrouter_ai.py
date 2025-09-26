"""
OpenRouter AI Integration for Claims Processing
Replaces Gemini with OpenRouter's best free models for optimal accuracy and speed
"""
import json
import requests
import time
from typing import Dict, List, Optional, Tuple
import logging

class OpenRouterAI:
    """
    OpenRouter AI client with intelligent model selection and robust error handling
    """
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or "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"
        self.base_url = "https://openrouter.ai/api/v1"
        
        # Prioritized model list based on performance testing
        self.primary_models = [
            "meta-llama/llama-4-maverick:free",     # Best overall performance
            "meta-llama/llama-4-scout:free",        # Fast and reliable
            "google/gemini-2.0-flash-exp:free",     # Huge context window
            "deepseek/deepseek-chat-v3.1:free",     # Strong reasoning
            "meta-llama/llama-3.3-70b-instruct:free"  # Powerful fallback
        ]
        
        # Secondary fallback models
        self.fallback_models = [
            "mistralai/mistral-small-3.2-24b-instruct:free",
            "qwen/qwen-2.5-72b-instruct:free",
            "meta-llama/llama-3.3-8b-instruct:free",
            "mistralai/mistral-nemo:free"
        ]
        
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        self.request_timeout = 30
        self.max_retries = 3
        
        # Performance tracking
        self.model_performance = {}
        
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
    
    def _make_request(self, model: str, messages: List[Dict], **kwargs) -> Optional[Dict]:
        """Make API request with error handling and retries"""
        
        data = {
            "model": model,
            "messages": messages,
            "max_tokens": kwargs.get("max_tokens", 1000),
            "temperature": kwargs.get("temperature", 0.1),
            "stream": False
        }
        
        for attempt in range(self.max_retries):
            try:
                start_time = time.time()
                
                response = requests.post(
                    f"{self.base_url}/chat/completions",
                    json=data,
                    headers=self.headers,
                    timeout=self.request_timeout
                )
                
                response_time = time.time() - start_time
                
                if response.status_code == 200:
                    result = response.json()
                    
                    # Track performance
                    if model not in self.model_performance:
                        self.model_performance[model] = {
                            "success_count": 0,
                            "total_attempts": 0,
                            "avg_response_time": 0
                        }
                    
                    perf = self.model_performance[model]
                    perf["success_count"] += 1
                    perf["total_attempts"] += 1
                    perf["avg_response_time"] = (
                        (perf["avg_response_time"] * (perf["success_count"] - 1) + response_time) 
                        / perf["success_count"]
                    )
                    
                    self.logger.info(f"✅ {model} responded in {response_time:.2f}s")
                    return result
                
                else:
                    self.logger.warning(f"⚠️ {model} returned {response.status_code}: {response.text[:200]}")
                    
                    # Track failed attempts
                    if model not in self.model_performance:
                        self.model_performance[model] = {
                            "success_count": 0,
                            "total_attempts": 0,
                            "avg_response_time": 0
                        }
                    self.model_performance[model]["total_attempts"] += 1
                    
            except requests.exceptions.Timeout:
                self.logger.warning(f"⏱️ {model} timed out (attempt {attempt + 1})")
            except Exception as e:
                self.logger.error(f"❌ {model} error: {str(e)}")
            
            # Wait before retry
            if attempt < self.max_retries - 1:
                time.sleep(1 * (attempt + 1))
        
        return None
    
    def _try_models(self, messages: List[Dict], models: List[str], **kwargs) -> Tuple[Optional[str], Optional[str]]:
        """Try multiple models until one succeeds"""
        
        for model in models:
            self.logger.info(f"🔄 Trying model: {model}")
            
            result = self._make_request(model, messages, **kwargs)
            
            if result and result.get("choices"):
                content = result["choices"][0].get("message", {}).get("content", "")
                if content.strip():
                    return content, model
        
        return None, None
    
    def generate_completion(self, prompt: str, **kwargs) -> Tuple[Optional[str], Optional[str]]:
        """Generate completion with automatic model fallback"""
        
        messages = [{"role": "user", "content": prompt}]
        
        # Try primary models first
        content, model = self._try_models(messages, self.primary_models, **kwargs)
        
        if content:
            return content, model
        
        # Fallback to secondary models
        self.logger.warning("🔄 Primary models failed, trying fallbacks...")
        content, model = self._try_models(messages, self.fallback_models, **kwargs)
        
        if content:
            return content, model
        
        self.logger.error("❌ All models failed!")
        return None, None
    
    def analyze_claim_advanced(self, claim_data: Dict) -> Dict:
        """
        Advanced claims analysis with specialized prompts for insurance validation
        """
        
        # Extract key information
        claim_id = claim_data.get('claim_key', 'Unknown')
        sources = claim_data.get('sources', {})
        
        # Build comprehensive context
        context_parts = []
        context_parts.append(f"Claim ID: {claim_id}")
        
        # Add source document information
        if sources:
            context_parts.append("\\nSource Documents:")
            for source_type, source_info in sources.items():
                context_parts.append(f"- {source_type}: {json.dumps(source_info, indent=2)}")
        
        # Add extracted fields
        key_fields = [
            'insured_name', 'policy_numbers', 'date_of_loss', 'notification_date',
            'gross_claim_amount', 'country', 'coverage_class'
        ]
        
        context_parts.append("\\nExtracted Claim Fields:")
        for field in key_fields:
            value = claim_data.get(field, 'Not provided')
            context_parts.append(f"- {field}: {value}")
        
        claim_context = "\\n".join(context_parts)
        
        # Specialized insurance claims analysis prompt
        prompt = f"""You are an expert insurance claims analyst specializing in reinsurance validation.

CLAIM ANALYSIS REQUEST:
{claim_context}

ANALYSIS REQUIREMENTS:
Perform a comprehensive analysis focusing on:

1. EXCLUSIONS CHECK:
   - War, terrorism, nuclear incidents
   - Cyber attacks, data breaches
   - Natural catastrophes (earthquakes, floods)
   - Riots, strikes, civil commotion
   - Sonic booms, radioactive contamination
   - Asbestos-related claims

2. VALIDATION CHECKS:
   - Required field completeness
   - Date logic consistency (loss date vs notification date)
   - Amount reasonableness and format
   - Geographic coverage validation
   - Policy period alignment

3. CONSISTENCY ANALYSIS:
   - Cross-document information alignment
   - Suspicious patterns or anomalies
   - Missing critical information
   - Data entry errors or inconsistencies

4. RISK ASSESSMENT:
   - Claim complexity evaluation
   - Potential fraud indicators
   - Documentation completeness
   - Processing priority recommendation

RESPONSE FORMAT (JSON ONLY):
{{
    "issues": ["specific issue 1", "specific issue 2", ...],
    "severity": "low|medium|high|critical",
    "recommendation": "approve|reject|review|investigate",
    "confidence_score": 85,
    "summary": "Brief summary of key findings",
    "detailed_analysis": "Comprehensive analysis explanation",
    "exclusions_found": ["exclusion1", "exclusion2"],
    "consistency_issues": ["consistency issue 1", "consistency issue 2"],
    "missing_information": ["missing field 1", "missing field 2"],
    "requires_supervisor_review": true,
    "processing_priority": "high|medium|low",
    "estimated_processing_time": "2-4 hours"
}}

Provide only the JSON response - no additional text or formatting."""

        # Generate analysis
        response, model_used = self.generate_completion(
            prompt,
            max_tokens=1500,
            temperature=0.1
        )
        
        if not response:
            return {
                "error": "AI analysis failed - all models unavailable",
                "issues": ["AI analysis system unavailable"],
                "severity": "medium",
                "recommendation": "review",
                "confidence_score": 0,
                "model_used": None
            }
        
        # Parse JSON response
        try:
            analysis = json.loads(response)
            analysis["model_used"] = model_used
            analysis["response_raw"] = response
            
            self.logger.info(f"✅ Claim {claim_id} analyzed successfully with {model_used}")
            return analysis
            
        except json.JSONDecodeError:
            # Fallback parsing for non-JSON responses
            self.logger.warning(f"⚠️ Non-JSON response from {model_used}, attempting extraction...")
            
            fallback_analysis = {
                "issues": [],
                "severity": "medium",
                "recommendation": "review",
                "confidence_score": 50,
                "summary": "AI analysis completed but response format needs review",
                "detailed_analysis": response,
                "model_used": model_used,
                "parsing_note": "Response required manual parsing"
            }
            
            # Extract key information using text parsing
            response_lower = response.lower()
            
            # Check for exclusions
            exclusion_keywords = ['war', 'nuclear', 'terrorism', 'cyber', 'earthquake', 'flood']
            found_exclusions = [kw for kw in exclusion_keywords if kw in response_lower]
            if found_exclusions:
                fallback_analysis["exclusions_found"] = found_exclusions
                fallback_analysis["issues"].append(f"Potential exclusions: {', '.join(found_exclusions)}")
                fallback_analysis["severity"] = "high"
                fallback_analysis["recommendation"] = "investigate"
            
            # Check for severity indicators
            if any(term in response_lower for term in ['critical', 'severe', 'major issue']):
                fallback_analysis["severity"] = "high"
                fallback_analysis["recommendation"] = "investigate"
            elif any(term in response_lower for term in ['reject', 'deny', 'invalid']):
                fallback_analysis["recommendation"] = "reject"
            elif any(term in response_lower for term in ['approve', 'valid', 'acceptable']):
                fallback_analysis["recommendation"] = "approve"
            
            return fallback_analysis
    
    def quick_validation(self, claim_data: Dict) -> Dict:
        """
        Quick validation for real-time processing
        """
        
        prompt = f"""Quick insurance claim validation:

Claim: {claim_data.get('claim_key', 'Unknown')}
Amount: {claim_data.get('gross_claim_amount', 'Unknown')}
Country: {claim_data.get('country', 'Unknown')}
Loss Date: {claim_data.get('date_of_loss', 'Unknown')}

Check for immediate red flags:
1. Exclusions (war, nuclear, terrorism, cyber)
2. Invalid amounts or dates
3. Geographic issues

JSON response:
{{"issues": [], "severity": "low|medium|high", "recommendation": "approve|reject|review"}}"""

        response, model_used = self.generate_completion(
            prompt,
            max_tokens=300,
            temperature=0.0
        )
        
        if response:
            try:
                result = json.loads(response)
                result["model_used"] = model_used
                return result
            except:
                return {
                    "issues": ["Quick validation completed"],
                    "severity": "medium",
                    "recommendation": "review",
                    "model_used": model_used
                }
        
        return {
            "issues": ["Quick validation failed"],
            "severity": "medium", 
            "recommendation": "review",
            "model_used": None
        }
    
    def get_performance_stats(self) -> Dict:
        """Get performance statistics for all models"""
        return {
            "model_performance": self.model_performance,
            "primary_models": self.primary_models,
            "fallback_models": self.fallback_models
        }

# Singleton instance for global use
openrouter_ai = OpenRouterAI()

def analyze_claim_with_openrouter(claim_data: Dict, mode: str = "advanced") -> Dict:
    """
    Main function to analyze claims using OpenRouter AI
    
    Args:
        claim_data: Claim data dictionary
        mode: "advanced" for full analysis, "quick" for fast validation
    
    Returns:
        Analysis results dictionary
    """
    
    if mode == "quick":
        return openrouter_ai.quick_validation(claim_data)
    else:
        return openrouter_ai.analyze_claim_advanced(claim_data)

if __name__ == "__main__":
    # Test the integration
    test_claim = {
        "claim_key": "TEST-001",
        "insured_name": "Test Mining Company",
        "gross_claim_amount": 1500000,
        "date_of_loss": "2024-03-15",
        "country": "Kenya",
        "sources": {
            "notification": {
                "text": "Equipment failure in mining operations, significant property damage"
            }
        }
    }
    
    print("🧪 Testing OpenRouter integration...")
    result = analyze_claim_with_openrouter(test_claim)
    print(f"✅ Analysis complete: {json.dumps(result, indent=2)}")