import os
import json
import requests
from typing import Dict, List, Any

class ReasoningEngine:
    """
    Explanation Intelligence Layer.
    Generates natural language explanations for recommended products based on the user's mission.
    Never modifies product rankings or decides which products to recommend.
    """

    def __init__(self):
        # Ensure dotenv is loaded to access GEMINI_API_KEY
        from dotenv import load_dotenv
        load_dotenv()
        
        api_key = os.getenv("GEMINI_API_KEY")
        self.api_key = api_key.strip() if api_key else None
        self.api_url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash:generateContent"

    def _build_prompt(self, mission: Dict[str, Any], recommendations: List[Dict[str, Any]], bundle: Dict[str, Any] = None, analytics: Dict[str, Any] = None) -> str:
        """
        Constructs the natural language prompt for the Gemini model.
        """
        mission_text = mission.get("mission", "No mission specified")
        budget = mission.get("budget", "No budget")
        
        # Summarize recommendations for the prompt context
        recs_summary = ""
        for rec in recommendations:
            name = rec.get("name", "Unknown Product")
            final_score = rec.get("scores", {}).get("final", 0)
            recs_summary += f"- {name} (Score: {final_score:.1f})\n"
            
        bundle_info = ""
        if bundle:
            missing = bundle.get("missing_items", [])
            bundle_info = f"\nBundle Readiness: {bundle.get('readiness_score', 0)}%\nMissing Items: {', '.join(missing) if missing else 'None'}"
            
        analytics_info = ""
        if analytics:
            health = analytics.get("inventory_health", "Unknown")
            strat = analytics.get("shopping_strategy", [])
            analytics_info = f"\nInventory Health: {health}\nShopping Strategy Hints: {', '.join(strat)}"

        prompt = f"""
        You are an intelligent shopping assistant for the Commerce Intelligence Network.
        The user has a mission: "{mission_text}"
        Their budget is: {budget}
        
        Here are the top products recommended for them:
        {recs_summary}
        {bundle_info}
        {analytics_info}
        
        Please provide:
        1. A brief summary explaining why these products fit their mission, mentioning their budget, highly rated items, and inventory availability. Emphasize that alternatives will be suggested if these become unavailable. Keep it concise and use simple, user-friendly language.
        2. Exactly 3 shopping tips related to their mission.
        
        Format your response strictly as valid JSON matching this schema:
        {{
            "summary": "Your explanation here...",
            "shopping_tips": ["tip 1", "tip 2", "tip 3"]
        }}
        
        Return ONLY plain valid JSON text. Do not include markdown code blocks.
        """
        return prompt

    def _call_gemini(self, prompt: str) -> Dict[str, Any]:
        """
        Isolates the API call to Gemini.
        Returns the parsed JSON response or raises an Exception on failure.
        """
        if not self.api_key or self.api_key == "your-api-key-here" or self.api_key.startswith("#"):
            raise ValueError("Invalid or missing GEMINI_API_KEY in environment variables.")
            
        headers = {"Content-Type": "application/json"}
        payload = {
            "contents": [{"parts": [{"text": prompt}]}]
        }
        
        response = requests.post(f"{self.api_url}?key={self.api_key}", headers=headers, json=payload, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        try:
            text_response = data["candidates"][0]["content"]["parts"][0]["text"]
        except (KeyError, IndexError):
            raise ValueError("Malformed response from Gemini API.")
        
        # Strip potential markdown formatting if Gemini included it despite instructions
        text_response = text_response.strip()
        if text_response.startswith("```json"):
            text_response = text_response[7:]
        if text_response.startswith("```"):
            text_response = text_response[3:]
        if text_response.endswith("```"):
            text_response = text_response[:-3]
            
        return json.loads(text_response.strip())

    def _get_fallback_explanation(self, mission: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Provides a deterministic fallback response when Gemini fails or is unavailable.
        """
        mission_dict = mission or {}
        categories = [c.lower() for c in mission_dict.get("categories", [])]
        keywords = [k.lower() for k in mission_dict.get("keywords", [])]
        
        summary = "These products were carefully selected to match your mission and budget constraints. They are highly rated and currently in stock."
        
        if "hostel" in keywords or "dorm" in keywords:
            summary = "You are moving into a hostel, so these products focus on everyday living, study, and room setup to make your transition smooth."
        elif "grocery" in keywords or "groceries" in categories:
            summary = "These recommendations prioritize commonly purchased grocery essentials within your budget to keep your pantry stocked."
        elif "clean" in keywords or "cleaning" in keywords:
            summary = "These products help maintain your room and improve cleanliness, selected based on quality and availability."
        elif "wfh" in keywords or "office" in categories:
            summary = "These products are selected to help you build a comfortable and productive workspace at home."
        elif "running" in keywords or "sports" in categories:
            summary = "We selected these activewear and sports items to support your fitness journey and keep you moving."
        elif "beauty" in categories or "skin" in keywords:
            summary = "These personal care and beauty essentials are highly rated to help you look and feel your best."
        elif "gift" in keywords:
            summary = "These items are popular and highly rated, making them excellent choices for a thoughtful gift."
            
        return {
            "summary": summary,
            "shopping_tips": [
                "Always double-check product details and sizes before purchasing to ensure a perfect fit.",
                "Review the warranty or return policy for more expensive items.",
                "Compare delivery timelines to ensure the products arrive exactly when you need them."
            ]
        }

    def generate_explanation(self, mission: Dict[str, Any], recommendations: List[Dict[str, Any]], bundle: Dict[str, Any] = None, analytics: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Generates natural language explanations for the recommendations.
        Never modifies product rankings or decides which products to recommend.
        """
        if not recommendations:
            return {
                "summary": "We couldn't find any products matching your exact mission criteria.",
                "shopping_tips": ["Try expanding your budget.", "Consider removing some constraints."]
            }
            
        prompt = self._build_prompt(mission, recommendations, bundle, analytics)
        
        try:
            explanation = self._call_gemini(prompt)
            # Validate response schema
            if "summary" not in explanation or "shopping_tips" not in explanation:
                raise ValueError("Incomplete response format from Gemini.")
            return explanation
        except Exception as e:
            print(f"Warning: Gemini API call failed ({e}). Using fallback explanation.")
            return self._get_fallback_explanation(mission)

if __name__ == "__main__":
    engine = ReasoningEngine()
    
    # 1. Sample Mission
    sample_mission = {
        "mission": "I'm moving into a hostel next week",
        "budget": 500.0,
        "categories": ["Home"],
        "keywords": ["student", "dorm"],
        "constraints": {}
    }
    
    # 2. Sample Ranked Recommendations
    sample_recommendations = [
        {
            "product_id": "p1",
            "name": "Study Desk",
            "scores": {
                "mission": 85,
                "budget": 100,
                "inventory": 100,
                "rating": 92,
                "quality": 85,
                "final": 91.65
            }
        },
        {
            "product_id": "p3",
            "name": "Desk Lamp",
            "scores": {
                "mission": 75,
                "budget": 100,
                "inventory": 100,
                "rating": 88,
                "quality": 80,
                "final": 85.0
            }
        }
    ]
    
    # 3. Call the Reasoning Engine
    print("Generating Explanation...\n")
    explanation = engine.generate_explanation(sample_mission, sample_recommendations)
    
    # 4. Print Outputs
    print("--- SUMMARY ---")
    print(explanation.get("summary"))
    
    print("\n--- SHOPPING TIPS ---")
    for tip in explanation.get("shopping_tips", []):
        print(f"- {tip}")
