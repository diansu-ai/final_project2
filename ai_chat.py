import os
import requests
import json

OPENROUTER_API_KEY = "your_api_key_here"  # Dapat diganti dengan input user

def get_ai_response(prompt, model="deepseek/deepseek-r1-0528-qwen3-8b:free", api_key=None):
    if not api_key:
        return "Error: API key tidak tersedia. Silakan masukkan API key OpenRouter."
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.7,
        "max_tokens": 1000
    }
    
    try:
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            json=payload,
            timeout=30
        )
        response.raise_for_status()
        return response.json()['choices'][0]['message']['content']
    except Exception as e:
        return f"Maaf, terjadi kesalahan: {str(e)}"