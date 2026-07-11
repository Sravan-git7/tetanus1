import os
import json
import requests
import hashlib
from typing import Dict, Any, List
from dotenv import load_dotenv

class SemanticReranker:
    """
    Evaluates top candidate products using Gemini to find the most semantically relevant items.
    Acts as an AI-powered final ranking layer on top of deterministic scoring.
    Caches responses during runtime to avoid repeated API calls.
    """
    def __init__(self):
        load_dotenv()
        api_key = os.getenv("GEMINI_API_KEY")
        self.api_key = api_key.strip() if api_key else None
        self.api_url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash:generateContent"
        self._cache = {}

    def _generate_cache_key(self, mission: Dict[str, Any], candidates: List[Dict[str, Any]]) -> str:
        mission_text = mission.get("mission", "")
        product_ids = ",".join(sorted(str(p.get("product_id", "")) for p in candidates))
        raw_key = f"{mission_text}|{product_ids}"
        return hashlib.md5(raw_key.encode('utf-8')).hexdigest()

    def _call_gemini(self, prompt: str) -> Dict[str, Any]:
        if not self.api_key or self.api_key == "your-api-key-here" or self.api_key.startswith("#"):
            raise ValueError("Invalid or missing GEMINI_API_KEY")
            
        headers = {"Content-Type": "application/json"}
        payload = {"contents": [{"parts": [{"text": prompt}]}]}
        
        response = requests.post(f"{self.api_url}?key={self.api_key}", headers=headers, json=payload, timeout=15)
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

    def rerank(self, mission: Dict[str, Any], recommendations: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Takes the top 30 deterministic recommendations and asks Gemini to pick the top 10 best semantic matches.
        """
        if not recommendations:
            return []
            
        top_candidates = recommendations[:30]
        cache_key = self._generate_cache_key(mission, top_candidates)
        
        if cache_key in self._cache:
            return self._cache[cache_key]
            
        mission_text = mission.get("mission", "")
        
        products_json = []
        for p in top_candidates:
            # We provide enough context for Gemini to understand the product
            products_json.append({
                "product_id": p.get("product_id"),
                "name": p.get("name")
            })
            
        prompt = f"""
        You are an AI semantic re-ranker for a shopping assistant.
        The user has this mission: "{mission_text}"
        
        Here are the top candidate products from our deterministic engine:
        {json.dumps(products_json, indent=2)}
        
        Evaluate which of these products best satisfy the user's exact mission context. 
        Semantically correct products should rank higher than keyword-only matches.
        Select the top 10 most relevant products from the list above.
        
        Return ONLY valid JSON in this exact schema:
        {{
            "ranked_products": [
                {{
                    "product_id": "the original product_id",
                    "relevance_score": 95,
                    "reason": "One sentence explaining why it fits the mission."
                }}
            ]
        }}
        """
        
        try:
            result = self._call_gemini(prompt)
            ranked_items = result.get("ranked_products", [])
            
            final_list = []
            for item in ranked_items:
                pid = item.get("product_id")
                # find original
                orig = next((p for p in top_candidates if p.get("product_id") == pid), None)
                if orig:
                    orig_copy = dict(orig)
                    orig_copy["semantic_relevance"] = item.get("relevance_score", 0)
                    orig_copy["semantic_reason"] = item.get("reason", "")
                    final_list.append(orig_copy)
                    
            if not final_list:
                raise ValueError("Empty or invalid ranking returned by Gemini")
                
            # Truncate to top 10 just in case Gemini returned more
            final_list = final_list[:10]
            self._cache[cache_key] = final_list
            return final_list
            
        except Exception as e:
            print(f"Warning: SemanticReranker failed ({e}). Falling back to deterministic top 10.")
            fallback = top_candidates[:10]
            self._cache[cache_key] = fallback
            return fallback

if __name__ == "__main__":
    # Standalone test
    reranker = SemanticReranker()
    mission = {"mission": "I need some lighting"}
    cands = [
        {"product_id": "1", "name": "Desk Lamp"},
        {"product_id": "2", "name": "Gaming Keyboard"},
        {"product_id": "3", "name": "Ceiling Light"}
    ]
    res = reranker.rerank(mission, cands)
    print(json.dumps(res, indent=2))
