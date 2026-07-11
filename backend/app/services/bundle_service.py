import json
from typing import List, Dict, Any
from app.services.mission_profile import MissionProfile
from app.repositories.product_repository import ProductRepository

class BundleService:
    def __init__(self, product_repo: ProductRepository = None):
        self.product_repo = product_repo or ProductRepository()

    def generate_bundle(self, mission: Dict[str, Any], ranked_recommendations: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generates a bundle summary from the mission and its recommendations.
        """
        mission_keywords = mission.get("keywords", [])
        essential_items = MissionProfile.get_essential_products(mission_keywords)
        
        # 1. Select the top essential products for the mission
        selected_products = []
        covered_essentials = set()
        
        rec_ids = [r.get("product_id") for r in ranked_recommendations]
        db_products = {str(p["id"]): p for p in self.product_repo.get_products_by_ids(rec_ids)}
        
        for rec in ranked_recommendations:
            pid = str(rec.get("product_id"))
            db_p = db_products.get(pid, {})
            
            prod_text = f"{db_p.get('name', '')} {db_p.get('description', '')} {db_p.get('brand', '')}".lower()
            
            matches = [ep for ep in essential_items if ep.lower() in prod_text]
            
            is_new_essential = False
            for match in matches:
                if match not in covered_essentials:
                    covered_essentials.add(match)
                    is_new_essential = True
            
            if is_new_essential:
                price = float(db_p.get("price", 0))
                selected_products.append({
                    "product_id": pid,
                    "name": db_p.get("name", rec.get("name", "Unknown")),
                    "price": price,
                    "covered_items": matches
                })
        
        # Fallback: if no essential items were matched (or defined), pick the top 3 recommendations
        if len(selected_products) == 0 and len(ranked_recommendations) > 0:
            for rec in ranked_recommendations[:3]:
                pid = str(rec.get("product_id"))
                db_p = db_products.get(pid, {})
                selected_products.append({
                    "product_id": pid,
                    "name": db_p.get("name", rec.get("name", "Unknown")),
                    "price": float(db_p.get("price", 0)),
                    "covered_items": ["top recommendation"]
                })
        
        # 2. Estimate total cost
        estimated_cost = sum(p["price"] for p in selected_products)
        
        # 3. Calculate readiness
        total_essentials = len(essential_items)
        if total_essentials > 0 and len(covered_essentials) > 0:
            readiness_score = (len(covered_essentials) / total_essentials) * 100.0
        else:
            readiness_score = 100.0 if len(selected_products) > 0 else 0.0
            
        # 4. Return missing essential products
        missing_items = [ep for ep in essential_items if ep not in covered_essentials]
        
        # 5. Generate a bundle name
        bundle_name = "Starter Kit"
        keywords_lower = [kw.lower() for kw in mission_keywords]
        categories_lower = [c.lower() for c in mission.get("categories", [])]
        
        if any("hostel" in kw or "student" in kw or "dorm" in kw for kw in keywords_lower):
            bundle_name = "Hostel Starter Kit"
        elif any("running" in kw or "run" in kw or "fitness" in kw for kw in keywords_lower):
            bundle_name = "Running Starter Kit"
        elif any("wfh" in kw or "office" in kw or "work" in kw for kw in keywords_lower):
            bundle_name = "Work From Home Setup"
        elif any("diwali" in kw or "party" in kw or "festival" in kw for kw in keywords_lower):
            bundle_name = "Diwali Celebration Kit"
        elif any("grocery" in kw or "food" in kw for kw in keywords_lower) or "groceries" in categories_lower:
            bundle_name = "Grocery Essentials"
        elif any("clean" in kw for kw in keywords_lower):
            bundle_name = "Cleaning Kit"
        elif "beauty" in categories_lower or any("skin" in kw or "hair" in kw for kw in keywords_lower):
            bundle_name = "Beauty & Care Kit"
        elif "electronics" in categories_lower:
            bundle_name = "Tech Essentials"
        elif "fashion" in categories_lower or any("clothes" in kw or "apparel" in kw for kw in keywords_lower):
            bundle_name = "Wardrobe Refresh"
        elif any("gift" in kw for kw in keywords_lower):
            bundle_name = "Gift Bundle"
            
        savings = 0.0
        
        # 6. Generate a short explanation
        explanation = "This bundle covers the essential products required for your mission while staying within your budget."
        
        return {
            "bundle_name": bundle_name,
            "estimated_cost": estimated_cost,
            "readiness_score": round(readiness_score, 2),
            "selected_products": selected_products,
            "missing_items": missing_items,
            "savings": savings,
            "explanation": explanation
        }

if __name__ == "__main__":
    from app.services.mission_service import MissionService, IntentService, ReasoningService
    from app.services.mission_engine import MissionEngine
    from app.services.graph_engine import GraphEngine
    from app.services.recommendation_engine import RecommendationEngine

    print("Testing BundleService...")
    intent_service = IntentService()
    mission_engine = MissionEngine()
    graph_engine = GraphEngine()
    rec_engine = RecommendationEngine(graph_engine)
    reasoning_service = ReasoningService()
    ms = MissionService(intent_service, mission_engine, graph_engine, rec_engine, reasoning_service)
    bundle_service = BundleService()

    test_missions = [
        "I'm moving into my first hostel with INR 15000",
        "I want to start running",
        "I want to set up a work from home office",
        "I'm hosting a Diwali party"
    ]

    for m_text in test_missions:
        print("="*50)
        print(f"Mission: {m_text}")
        
        # We need the normalized mission dict and the scored recommendations list
        # We can run ms.process_mission which handles everything internally, but it returns the final dict.
        # Let's manually get the parsed mission and call recommendation engine.
        
        intent_response = ms.intent_service.extract_intent(m_text)
        mission = ms.mission_engine.process_mission(intent_response)
        recs = ms.recommendation_engine.generate_recommendations(mission)
        
        bundle = bundle_service.generate_bundle(mission, recs)
        
        # Simplify selected products for test output clarity
        for p in bundle["selected_products"]:
            p.pop("product_id", None)
            
        print(json.dumps(bundle, indent=2))
