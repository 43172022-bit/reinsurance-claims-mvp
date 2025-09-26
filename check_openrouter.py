"""
Check OpenRouter API models and capabilities
"""
import requests
import json

def check_openrouter_models():
    print("=== CHECKING OPENROUTER MODELS ===")
    
    # Fixed API key format
    api_key = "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"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    try:
        # Check available models
        models_response = requests.get("https://openrouter.ai/api/v1/models", headers=headers)
        
        if models_response.status_code == 200:
            models_data = models_response.json()
            models = models_data.get("data", [])
            
            print(f"✅ Found {len(models)} total models")
            
            # Find free models
            free_models = []
            for model in models:
                pricing = model.get("pricing", {})
                prompt_price = float(pricing.get("prompt", "1"))
                completion_price = float(pricing.get("completion", "1"))
                
                if prompt_price == 0 and completion_price == 0:
                    free_models.append({
                        "id": model["id"],
                        "name": model.get("name", ""),
                        "context_length": model.get("context_length", 0),
                        "description": model.get("description", "")[:100]
                    })
            
            print(f"\n📋 AVAILABLE FREE MODELS ({len(free_models)}):")
            for i, model in enumerate(free_models[:10]):  # Show top 10
                print(f"{i+1}. {model['id']}")
                print(f"   Context: {model['context_length']:,} tokens")
                print(f"   Description: {model['description']}")
                print()
            
            # Test a promising model
            if free_models:
                best_model = None
                for model in free_models:
                    model_id = model['id']
                    # Prioritize models good for analysis
                    if any(x in model_id.lower() for x in ['llama', 'phi', 'qwen', 'gemma']):
                        if model['context_length'] >= 4000:  # Need good context for documents
                            best_model = model
                            break
                
                if not best_model:
                    best_model = free_models[0]  # Fallback to first available
                
                print(f"🎯 SELECTED MODEL: {best_model['id']}")
                print(f"Context Length: {best_model['context_length']:,} tokens")
                
                # Test the selected model
                test_model(api_key, best_model['id'])
                
                return best_model['id']
        else:
            print(f"❌ API Error: {models_response.status_code}")
            print(models_response.text)
            
    except Exception as e:
        print(f"❌ Error checking models: {e}")
        return None

def test_model(api_key, model_id):
    print(f"\n🧪 TESTING MODEL: {model_id}")
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    test_prompt = """
    Analyze this insurance claim document and extract key information:
    
    CLAIM NOTIFICATION
    Insured: Test Manufacturing Ltd
    Policy Number: POL-2025-001
    Date of Loss: 2025-09-20
    Claim Amount: USD 75,000
    Description: Fire damage to warehouse equipment
    
    Extract the following in JSON format:
    {
        "insured_name": "company name",
        "policy_number": "policy number", 
        "date_of_loss": "loss date",
        "claim_amount": 75000,
        "currency": "USD",
        "loss_description": "description"
    }
    """
    
    try:
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            json={
                "model": model_id,
                "messages": [{"role": "user", "content": test_prompt}],
                "max_tokens": 1000,
                "temperature": 0.1
            },
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            content = result['choices'][0]['message']['content']
            print(f"✅ Model Response (first 300 chars):")
            print(content[:300] + "..." if len(content) > 300 else content)
            print(f"\n✅ Response time: ~{response.elapsed.total_seconds():.2f}s")
            return True
        else:
            print(f"❌ Test failed: {response.status_code}")
            print(response.text)
            return False
            
    except Exception as e:
        print(f"❌ Test error: {e}")
        return False

if __name__ == "__main__":
    selected_model = check_openrouter_models()
    if selected_model:
        print(f"\n🎯 RECOMMENDED MODEL: {selected_model}")
    else:
        print("\n❌ No suitable model found")
