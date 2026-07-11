from typing import Dict, Any, List

class AnalyticsService:
    """
    Generates a complete Mission Analytics report using deterministic logic.
    Provides actionable insights, readiness score, inventory health, and shopping strategy.
    """
    def __init__(self):
        pass

    def generate_report(self, mission: Dict[str, Any], bundle: Dict[str, Any], recommendations: List[Dict[str, Any]]) -> Dict[str, Any]:
        mission_name = mission.get("mission", "Unknown Mission")
        bundle_name = bundle.get("bundle_name", "Starter Kit")
        readiness_score = bundle.get("readiness_score", 0.0)
        
        estimated_budget = float(mission.get("budget", 0.0))
        estimated_cost = bundle.get("estimated_cost", 0.0)
        budget_remaining = max(0.0, estimated_budget - estimated_cost)
        
        selected_products = bundle.get("selected_products", [])
        missing_items = bundle.get("missing_items", [])
        
        essential_items_found = len(selected_products)
        essential_items_total = essential_items_found + len(missing_items)
        
        # Calculate confidence score
        if recommendations:
            avg_mission = sum(r["scores"].get("mission", 0) for r in recommendations) / len(recommendations)
            avg_inv = sum(r["scores"].get("inventory", 0) for r in recommendations) / len(recommendations)
            avg_qual = sum(r["scores"].get("quality", 0) for r in recommendations) / len(recommendations)
            avg_rat = sum(r["scores"].get("rating", 0) for r in recommendations) / len(recommendations)
            
            confidence_score = (avg_mission + avg_inv + avg_qual + avg_rat + readiness_score) / 5.0
        else:
            confidence_score = readiness_score
            
        confidence_score = round(confidence_score, 2)
            
        # Calculate inventory health
        low_stock_count = 0
        for r in recommendations:
            inv_score = r["scores"].get("inventory", 100.0)
            if inv_score < 100.0:
                low_stock_count += 1
                
        inventory_health = "Excellent"
        if recommendations:
            low_stock_ratio = low_stock_count / len(recommendations)
            if low_stock_ratio > 0.3:
                inventory_health = "Limited"
            elif low_stock_ratio > 0.0:
                inventory_health = "Good"
                
        # Get top categories
        categories = mission.get("categories", [])
        
        # Generate shopping strategy
        shopping_strategy = []
        if selected_products:
            first_product = selected_products[0]
            covered_items = first_product.get("covered_items", [])
            primary_item = covered_items[0] if covered_items else "this item"
            shopping_strategy.append(f"Buy {primary_item} first because it is the highest priority.")
            
        if "Electronics" in categories or "electronics" in [c.lower() for c in categories]:
            shopping_strategy.append("Purchase electronics later after securing your main essentials.")
        else:
            shopping_strategy.append("Secure your top-ranked essential products before looking at accessories.")
            
        if missing_items:
            missing_str = ", ".join(missing_items[:3])
            if len(missing_items) > 3:
                missing_str += " and more"
            shopping_strategy.append(f"You still need: {missing_str}.")
            
        return {
            "mission_name": mission_name,
            "bundle_name": bundle_name,
            "readiness_score": readiness_score,
            "estimated_budget": estimated_budget,
            "estimated_cost": estimated_cost,
            "budget_remaining": budget_remaining,
            "essential_items_found": essential_items_found,
            "essential_items_total": essential_items_total,
            "confidence_score": confidence_score,
            "inventory_health": inventory_health,
            "top_categories": categories,
            "shopping_strategy": shopping_strategy
        }

if __name__ == "__main__":
    import json
    from app.services.mission_service import MissionService, IntentService, ReasoningService
    from app.services.mission_engine import MissionEngine
    from app.services.graph_engine import GraphEngine
    from app.services.recommendation_engine import RecommendationEngine
    from app.services.bundle_service import BundleService

    print("Testing AnalyticsService...")
    intent_service = IntentService()
    mission_engine = MissionEngine()
    graph_engine = GraphEngine()
    rec_engine = RecommendationEngine(graph_engine)
    reasoning_service = ReasoningService()
    ms = MissionService(intent_service, mission_engine, graph_engine, rec_engine, reasoning_service)
    
    bundle_service = BundleService()
    analytics_service = AnalyticsService()

    test_missions = [
        "I'm moving into my first hostel with INR 15000",
        "I want to start running",
        "I want to set up a work from home office",
        "I'm hosting a Diwali party"
    ]

    for m_text in test_missions:
        print("="*50)
        print(f"Mission: {m_text}")
        
        intent_response = ms.intent_service.extract_intent(m_text)
        mission = ms.mission_engine.process_mission(intent_response)
        recs = ms.recommendation_engine.generate_recommendations(mission)
        bundle = bundle_service.generate_bundle(mission, recs)
        
        analytics = analytics_service.generate_report(mission, bundle, recs)
        print(json.dumps(analytics, indent=2))
