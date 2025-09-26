"""
Test multiple OpenRouter models to find the best working one
"""
import requests
import json
import time

def test_multiple_models():
    print("=== TESTING MULTIPLE OPENROUTER MODELS ===")
    
    api_key = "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"
    
    # Priority models to test (free models good for analysis)
    models_to_test = [
        "x-ai/grok-4-fast:free",
        "nvidia/nemotron-nano-9b-v2:free", 
        "deepseek/deepseek-chat-v3.1:free",
        "openai/gpt-oss-20b:free",
        "z-ai/glm-4.5-air:free",
        "google/gemma-3n-e2b-it:free",
        "meta-llama/llama-3.2-3b-instruct:free"
    ]
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    test_prompt = """
    Analyze this insurance claim and return JSON:
    
    CLAIM: Fire damage at ABC Corp warehouse on 2025-09-20. Policy POL-001. Amount: $50,000.
    
    Return JSON:
    {
        "insured_name": "ABC Corp",
        "policy_number": "POL-001", 
        "date_of_loss": "2025-09-20",
        "claim_amount": 50000,
        "currency": "USD",
        "claim_valid": true,
        "confidence_score": 85
    }
    """
    
    working_models = []
    
    for model_id in models_to_test:
        print(f"\n🧪 Testing: {model_id}")
        
        try:
            start_time = time.time()
            response = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers=headers,
                json={
                    "model": model_id,
                    "messages": [{"role": "user", "content": test_prompt}],
                    "max_tokens": 500,
                    "temperature": 0.1
                },
                timeout=20
            )
            
            response_time = time.time() - start_time
            
            if response.status_code == 200:
                result = response.json()
                content = result['choices'][0]['message']['content']
                
                print(f"✅ SUCCESS - Response time: {response_time:.2f}s")
                print(f"Response preview: {content[:150]}...")
                
                working_models.append({
                    "model": model_id,
                    "response_time": response_time,
                    "content": content
                })
                
                # Test JSON parsing
                try:
                    # Try to extract JSON from response
                    if '{' in content and '}' in content:
                        json_start = content.find('{')
                        json_end = content.rfind('}') + 1
                        json_text = content[json_start:json_end]
                        parsed = json.loads(json_text)
                        print(f"✅ JSON parsing successful")
                        working_models[-1]["json_valid"] = True
                    else:
                        print(f"⚠️ No JSON structure found")
                        working_models[-1]["json_valid"] = False
                except:
                    print(f"⚠️ JSON parsing failed")
                    working_models[-1]["json_valid"] = False
                
            else:
                print(f"❌ FAILED - Status: {response.status_code}")
                if response.status_code == 429:
                    print("Rate limited - trying next model")
                else:
                    print(f"Error: {response.text[:200]}")
                    
        except Exception as e:
            print(f"❌ ERROR: {e}")
        
        time.sleep(1)  # Brief pause between tests
    
    # Select best model
    if working_models:
        print(f"\n🎯 WORKING MODELS FOUND: {len(working_models)}")
        
        # Prioritize models with JSON parsing and fast response
        best_model = None
        for model in working_models:
            if model.get("json_valid", False) and model["response_time"] < 10:
                best_model = model
                break
        
        if not best_model:
            best_model = min(working_models, key=lambda x: x["response_time"])
        
        print(f"\n🏆 SELECTED BEST MODEL: {best_model['model']}")
        print(f"Response Time: {best_model['response_time']:.2f}s")
        print(f"JSON Valid: {best_model.get('json_valid', False)}")
        
        return best_model['model']
    else:
        print("\n❌ No working models found")
        return None

if __name__ == "__main__":
    best_model = test_multiple_models()
    if best_model:
        print(f"\n🎯 USE THIS MODEL: {best_model}")
    else:
        print("\n❌ No suitable model available")