import os
import json
import requests
from dotenv import load_dotenv

def test_gemini_intent(raw_text):
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    api_key = api_key.strip() if api_key else None
    api_url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash:generateContent"

    prompt = f"""
    Extract the shopping mission intent from this text: "{raw_text}"
    Return ONLY valid JSON matching this schema:
    {{
        "mission": "The original or summarized mission string",
        "budget": null or a number if specified,
        "keywords": ["list", "of", "relevant", "keywords"],
        "categories": ["list", "of", "broad", "product", "categories"],
        "constraints": {{"any_key": "any constraint like timeframe or color"}}
    }}
    Do not use markdown blocks.
    """
    
    headers = {"Content-Type": "application/json"}
    payload = {"contents": [{"parts": [{"text": prompt}]}]}
    
    response = requests.post(f"{api_url}?key={api_key}", headers=headers, json=payload, timeout=10)
    response.raise_for_status()
    
    data = response.json()
    text_response = data["candidates"][0]["content"]["parts"][0]["text"].strip()
    
    if text_response.startswith("```json"):
        text_response = text_response[7:]
    if text_response.startswith("```"):
        text_response = text_response[3:]
    if text_response.endswith("```"):
        text_response = text_response[:-3]
        
    return json.loads(text_response.strip())

if __name__ == "__main__":
    missions = [
        "I'm moving into my first hostel",
        "I want to start running",
        "I'm hosting a Diwali party",
        "I'm moving into my first apartment",
        "I want to set up a work from home office"
    ]
    for m in missions:
        print(f"--- {m} ---")
        try:
            print(json.dumps(test_gemini_intent(m), indent=2))
        except Exception as e:
            print(e)
