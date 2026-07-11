from typing import Dict, Any, List

from app.services.mission_engine import MissionEngine
from app.services.graph_engine import GraphEngine
from app.services.recommendation_engine import RecommendationEngine
from app.services.bundle_service import BundleService
from app.services.analytics_service import AnalyticsService
from app.services.semantic_reranker import SemanticReranker

import os
import json
import requests
from dotenv import load_dotenv

class IntentService:
    """
    Extracts structured intent from raw text using Gemini.
    Provides a heuristic fallback when the API is unavailable.
    """
    def __init__(self):
        load_dotenv()
        api_key = os.getenv("GEMINI_API_KEY")
        self.api_key = api_key.strip() if api_key else None
        self.api_url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash:generateContent"

    def _get_fallback_intent(self, raw_text: str) -> Dict[str, Any]:
        text_lower = raw_text.lower()
        keywords = []
        categories = []
        constraints = {}
        unsupported_keywords = ["motorcycle", "insurance", "real estate", "medical", "flight", "hotel", "investment", "loan", "vehicle", "car", "bike"]
        if any(kw in text_lower for kw in unsupported_keywords):
            return {
                "mission": raw_text,
                "budget": 0.0,
                "keywords": [],
                "categories": [],
                "constraints": {},
                "unsupported": True
            }
            
        if "running" in text_lower or "gym" in text_lower or "fitness" in text_lower or "sportswear" in text_lower:
            keywords.extend(["fitness", "sports", "running", "gym", "sportswear"])
            categories.extend(["Sports", "Fashion"])
        elif "diwali" in text_lower or "party" in text_lower:
            keywords.extend(["party", "festival", "diwali"])
            categories.extend(["Home", "Groceries", "Other"])
            constraints["theme"] = "festive"
        elif "apartment" in text_lower or "room" in text_lower or "home" in text_lower or "clean" in text_lower:
            keywords.extend(["moving", "apartment", "home", "clean", "room"])
            categories.extend(["Home"])
        elif "work from home" in text_lower or "office" in text_lower or "wfh" in text_lower:
            keywords.extend(["wfh", "office", "work", "desk"])
            categories.extend(["Office", "Electronics"])
        elif "study" in text_lower or "exam" in text_lower:
            keywords.extend(["study", "exam", "student", "desk", "books"])
            categories.extend(["Office", "Other"])
        elif "hostel" in text_lower:
            keywords.extend(["hostel", "student", "moving", "dorm"])
            categories.extend(["Home", "Other", "Electronics"])
            constraints["timeframe"] = "next week"
        elif "grocer" in text_lower:
            keywords.extend(["grocery", "food"])
            categories.extend(["Groceries"])
        elif "protein" in text_lower:
            keywords.extend(["protein", "health", "supplement"])
            categories.extend(["Health", "Sports"])
        elif "skin" in text_lower or "hair" in text_lower or "beauty" in text_lower:
            keywords.extend(["skincare", "hair", "beauty"])
            categories.extend(["Beauty"])
        elif "electronic" in text_lower or "gadget" in text_lower:
            keywords.extend(["electronics", "gadget"])
            categories.extend(["Electronics"])
        elif "clothes" in text_lower or "fashion" in text_lower or "apparel" in text_lower:
            keywords.extend(["clothes", "fashion", "apparel"])
            categories.extend(["Fashion"])
        else:
            words = [w for w in text_lower.split() if len(w) > 3]
            keywords.extend(words)
            categories.extend(["Other"])
            
        return {
            "mission": raw_text,
            "budget": 12000.0,
            "keywords": keywords,
            "categories": categories,
            "constraints": constraints,
            "unsupported": False
        }

    def extract_intent(self, raw_text: str) -> Dict[str, Any]:
        if not self.api_key:
            return self._get_fallback_intent(raw_text)
            
        prompt = f"""
        Extract the shopping mission intent from this text: "{raw_text}"
        If the mission relates to buying a motorcycle, car, vehicle, insurance, real estate, medical appointment, flight booking, hotel booking, investment, or loan, set "unsupported" to true.
        CRITICAL: Never set "unsupported" to true for beauty, skincare, makeup, haircare, fashion, or clothing. These are fully supported.
        Return ONLY valid JSON matching this schema:
        {{
            "mission": "The exact original mission string provided",
            "budget": 12000.0,
            "keywords": ["list", "of", "relevant", "keywords"],
            "categories": ["list", "of", "broad", "product", "categories"],
            "constraints": {{"any_key": "any constraint like timeframe or color"}},
            "unsupported": false
        }}
        Do not use markdown formatting.
        """
        
        headers = {"Content-Type": "application/json"}
        payload = {"contents": [{"parts": [{"text": prompt}]}]}
        
        try:
            response = requests.post(f"{self.api_url}?key={self.api_key}", headers=headers, json=payload, timeout=10)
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
        except Exception:
            # Fallback if Gemini is down or times out (e.g. 503)
            return self._get_fallback_intent(raw_text)

from app.services.reasoning_engine import ReasoningEngine

class ReasoningService:
    """
    ReasoningService adapter.
    Delegates explanation generation to the Gemini-backed ReasoningEngine.
    """
    def __init__(self):
        self.engine = ReasoningEngine()

    def generate_summary(self, mission: Dict[str, Any], recommendations: List[Dict[str, Any]], bundle: Dict[str, Any] = None, analytics: Dict[str, Any] = None) -> Dict[str, Any]:
        return self.engine.generate_explanation(mission, recommendations, bundle, analytics)

class MissionService:
    """
    MissionService orchestrator.
    Coordinates existing services to process a raw mission into recommendations.
    Contains no business or recommendation logic itself.
    """
    def __init__(
        self,
        intent_service: IntentService,
        mission_engine: MissionEngine,
        graph_engine: GraphEngine,
        recommendation_engine: RecommendationEngine,
        reasoning_service: ReasoningService,
        bundle_service: BundleService,
        analytics_service: AnalyticsService,
        semantic_reranker: SemanticReranker
    ):
        self.intent_service = intent_service
        self.mission_engine = mission_engine
        self.graph_engine = graph_engine
        self.recommendation_engine = recommendation_engine
        self.reasoning_service = reasoning_service
        self.bundle_service = bundle_service
        self.analytics_service = analytics_service
        self.semantic_reranker = semantic_reranker

    def process_mission(self, raw_text: str) -> Dict[str, Any]:
        """
        Orchestrates the complete recommendation pipeline.
        
        Args:
            raw_text (str): The raw mission string.
            
        Returns:
            Dict[str, Any]: Final response object containing normalized mission,
                            recommendations, summary, and shopping tips.
        """
        # 1 & 2. Extract structured mission from raw text
        structured_mission = self.intent_service.extract_intent(raw_text)
        
        # 3. Normalize mission
        normalized_mission = self.mission_engine.process_mission(structured_mission)
        
        # Check if unsupported
        if structured_mission.get("unsupported") or not normalized_mission.get("categories"):
            return {
                "mission": normalized_mission,
                "recommendations": [],
                "bundle": {},
                "analytics": {},
                "summary": "This mission is currently unsupported. We do not have relevant products for this request.",
                "shopping_tips": []
            }
        
        # 4 & 5. Pass normalized mission to GraphEngine & RecommendationEngine
        # Our RecommendationEngine internally uses the GraphEngine to fetch graph results.
        recommendations = self.recommendation_engine.generate_recommendations(normalized_mission)
        
        # 5.5 Semantic Reranking (top 30 -> top 10)
        recommendations = self.semantic_reranker.rerank(normalized_mission, recommendations)
        
        # 6. Generate Bundle
        bundle = self.bundle_service.generate_bundle(normalized_mission, recommendations)
        
        # 7. Generate Analytics
        analytics = self.analytics_service.generate_report(normalized_mission, bundle, recommendations)
        
        # 8. Pass everything to ReasoningService
        reasoning = self.reasoning_service.generate_summary(normalized_mission, recommendations, bundle, analytics)
        
        # 9. Return one final response object
        return {
            "mission": normalized_mission,
            "recommendations": recommendations,
            "bundle": bundle,
            "analytics": analytics,
            "summary": reasoning.get("summary", ""),
            "shopping_tips": reasoning.get("shopping_tips", [])
        }

if __name__ == "__main__":
    import json
    
    # 1. Initialize engines and services
    intent_service = IntentService()
    mission_engine = MissionEngine()
    graph_engine = GraphEngine()
    
    # Let GraphEngine load its real data automatically
    
    recommendation_engine = RecommendationEngine(graph_engine)
    reasoning_service = ReasoningService()
    bundle_service = BundleService()
    analytics_service = AnalyticsService()
    semantic_reranker = SemanticReranker()
    
    # 2. Construct orchestrator via dependency injection
    mission_service = MissionService(
        intent_service=intent_service,
        mission_engine=mission_engine,
        graph_engine=graph_engine,
        recommendation_engine=recommendation_engine,
        reasoning_service=reasoning_service,
        bundle_service=bundle_service,
        analytics_service=analytics_service,
        semantic_reranker=semantic_reranker
    )
    
    test_missions = [
        "I'm moving into my first hostel with INR 15000",
        "I want to start running",
        "I want to set up a work from home office",
        "I'm hosting a Diwali party"
    ]
    
    for m_text in test_missions:
        print(f"\nProcessing Mission: {m_text}\n")
        final_response = mission_service.process_mission(m_text)
        print("--- FINAL ORCHESTRATION RESPONSE ---")
        print(json.dumps(final_response, indent=2))
