"""
Test OpenRouter API and check available free models
"""
import requests
import json

def test_openrouter_models():
    """Test OpenRouter API and get available models"""
    api_key = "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"
    
    # Get available models
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }
    
    print("Testing OpenRouter API...")
    
    try:
        # Get models
        response = requests.get(
            "https://openrouter.ai/api/v1/models",
            headers=headers,
            timeout=30
        )
        
        if response.status_code == 200:
            models = response.json()
            print(f"✅ API connection successful! Found {len(models.get('data', []))} models")
            
            # Filter free models
            free_models = []
            for model in models.get('data', []):
                pricing = model.get('pricing', {})
                if (pricing.get('prompt') == '0' or 
                    pricing.get('completion') == '0' or
                    'free' in model.get('id', '').lower()):
                    free_models.append(model)
            
            print(f"\n🆓 Found {len(free_models)} free models:")
            
            # Analyze free models for our use case
            best_models = []
            for model in free_models:
                model_id = model.get('id', '')
                name = model.get('name', '')
                context_length = model.get('context_length', 0)
                
                print(f"\n📋 Model: {model_id}")
                print(f"   Name: {name}")
                print(f"   Context: {context_length} tokens")
                print(f"   Pricing: {model.get('pricing', {})}")
                
                # Rate models for our claims processing use case
                score = 0
                reasons = []
                
                # Prefer models good for analysis and reasoning
                if any(term in model_id.lower() for term in ['gpt', 'claude', 'gemini', 'llama']):
                    score += 3
                    reasons.append("Strong reasoning model")
                
                # Good context length for document analysis
                if context_length >= 32000:
                    score += 2
                    reasons.append("Large context window")
                elif context_length >= 8000:
                    score += 1
                    reasons.append("Good context window")
                
                # Prefer newer/better models
                if any(term in model_id.lower() for term in ['3.5', '4', 'pro', 'ultra']):
                    score += 2
                    reasons.append("Advanced model version")
                
                if score >= 3:
                    best_models.append({
                        'id': model_id,
                        'name': name,
                        'context': context_length,
                        'score': score,
                        'reasons': reasons
                    })
            
            # Sort by score
            best_models.sort(key=lambda x: x['score'], reverse=True)
            
            print(f"\n🏆 TOP MODELS FOR CLAIMS PROCESSING:")
            for i, model in enumerate(best_models[:5]):
                print(f"{i+1}. {model['id']}")
                print(f"   Score: {model['score']}/7")
                print(f"   Context: {model['context']} tokens")
                print(f"   Reasons: {', '.join(model['reasons'])}")
                print()
            
            return best_models[:3] if best_models else free_models[:3]
            
        else:
            print(f"❌ API Error: {response.status_code}")
            print(response.text)
            return []
            
    except Exception as e:
        print(f"❌ Connection error: {e}")
        return []

def test_model_performance(models):
    """Test model performance with a sample claims validation prompt"""
    api_key = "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"
    
    test_prompt = """
Analyze this insurance claim for potential issues:

Claim ID: CLM-2024-001
Insured: East African Mining Corp
Policy: POL-EA-2024-12345
Date of Loss: 2024-03-15
Notification Date: 2024-03-20
Amount: $2,500,000 USD
Country: Kenya
Coverage: Property Damage
Cause: Equipment failure in mining operations

Check for:
1. Exclusions (war, nuclear, terrorism, cyber attacks, etc.)
2. Consistency issues
3. Unusual patterns
4. Missing information

Respond in JSON format:
{"issues": ["list of issues"], "severity": "low/medium/high", "recommendation": "approve/reject/review", "confidence_score": 85}
"""

    print("\n🧪 TESTING MODEL PERFORMANCE:")
    
    for model in models:
        model_id = model['id'] if isinstance(model, dict) else model.get('id')
        if not model_id:
            continue
            
        print(f"\n🔍 Testing {model_id}...")
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }
        
        data = {
            "model": model_id,
            "messages": [{"role": "user", "content": test_prompt}],
            "max_tokens": 500,
            "temperature": 0.1
        }
        
        try:
            import time
            start_time = time.time()
            
            response = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                json=data,
                headers=headers,
                timeout=30
            )
            
            response_time = time.time() - start_time
            
            if response.status_code == 200:
                result = response.json()
                content = result.get('choices', [{}])[0].get('message', {}).get('content', '')
                
                print(f"✅ Response time: {response_time:.2f}s")
                print(f"📝 Response length: {len(content)} chars")
                print(f"🎯 Content preview: {content[:200]}...")
                
                # Try to parse as JSON
                try:
                    json_response = json.loads(content)
                    print("✅ Valid JSON response")
                    print(f"🔍 Issues found: {len(json_response.get('issues', []))}")
                    print(f"⚖️ Severity: {json_response.get('severity', 'unknown')}")
                    print(f"🎯 Recommendation: {json_response.get('recommendation', 'unknown')}")
                except:
                    print("⚠️ Non-JSON response (may need parsing)")
                
            else:
                print(f"❌ Error: {response.status_code}")
                print(response.text[:200])
                
        except Exception as e:
            print(f"❌ Test failed: {e}")

if __name__ == "__main__":
    models = test_openrouter_models()
    if models:
        test_model_performance(models)