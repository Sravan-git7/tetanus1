import requests
import json
import time

EXPECTED_MAPPINGS = {
    "I'm moving into my first hostel": ["home", "electronics", "personal care", "grocery"],
    "I'm moving into a hostel next week": ["home", "electronics", "personal care", "grocery"],
    "I'm shifting to a college hostel": ["home", "electronics", "personal care", "grocery"],
    "I'm moving into my first apartment": ["home", "electronics", "grocery", "cleaning"],
    "I need essentials for my new home": ["home", "electronics", "grocery", "cleaning"],
    "I want to set up a work from home office": ["electronics", "office", "home"],
    "I need a home office setup": ["electronics", "office", "home"],
    "I need study essentials": ["office", "electronics", "stationery"],
    "I'm preparing for engineering exams": ["office", "stationery", "electronics"],
    "Weekly grocery shopping": ["grocery"],
    "Monthly grocery shopping": ["grocery"],
    "I want to start running": ["sports", "clothing", "fashion", "shoes"],
    "I want to start going to the gym": ["sports", "clothing", "health", "fashion"],
    "I need protein supplements": ["health", "grocery", "sports"],
    "I want to improve my fitness": ["sports", "health"],
    "I need skincare essentials": ["personal care", "beauty"],
    "I need hair care products": ["personal care", "beauty"],
    "I need clothes for college": ["fashion", "clothing"],
    "I need sportswear": ["sports", "fashion", "clothing"],
    "I want to organize my room": ["home", "cleaning"],
    "I need cleaning essentials": ["cleaning", "home"],
    "I need electronics for my home": ["electronics"],
    "I want to buy gadgets": ["electronics"],
    "I need a birthday gift": ["gifts", "toys", "other", "fashion", "electronics"],
    "I want to buy a motorcycle": [] # unsupported
}

MISSIONS = list(EXPECTED_MAPPINGS.keys())

from app.services.mission_service import MissionService, IntentService, ReasoningService
from app.services.mission_engine import MissionEngine
from app.services.graph_engine import GraphEngine
from app.services.recommendation_engine import RecommendationEngine
from app.services.bundle_service import BundleService
from app.services.analytics_service import AnalyticsService
from app.services.semantic_reranker import SemanticReranker

def main():
    bugs = []
    results = []
    category_errors = []
    recommendation_errors = []
    bundle_problems = []
    
    # Hit POST /mission for all missions
    total_score = 0

    print("Initializing services...")
    intent_service = IntentService()
    mission_engine = MissionEngine()
    graph_engine = GraphEngine()
    recommendation_engine = RecommendationEngine(graph_engine)
    reasoning_service = ReasoningService()
    bundle_service = BundleService()
    analytics_service = AnalyticsService()
    semantic_reranker = SemanticReranker()
    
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

    print("Running 25 missions with semantic evaluation...")
    
    for mission in MISSIONS:
        print(f"Testing: {mission}")
        
        try:
            data = mission_service.process_mission(mission)
            mission_obj = data.get("mission", {})
            recs = data.get("recommendations", [])
            bundle = data.get("bundle", {})
            analytics = data.get("analytics", {})
            summary = data.get("summary", "")
            
            extracted_categories = mission_obj.get("categories", [])
            expected_cats = EXPECTED_MAPPINGS[mission]
            is_unsupported = len(expected_cats) == 0

            # 1. Mission Understanding (10)
            u_score = 0
            if is_unsupported:
                # Expecting 'other' or empty categories
                if "other" in [c.lower() for c in extracted_categories] or not extracted_categories:
                    u_score = 10
                else:
                    u_score = 5
            else:
                if not extracted_categories:
                    u_score = 2
                    category_errors.append(f"{mission}: No categories extracted.")
                else:
                    overlap = [c for c in extracted_categories if any(ec in c.lower() for ec in expected_cats) or any(c.lower() in ec for ec in expected_cats)]
                    if overlap:
                        u_score = 10
                    else:
                        u_score = 5
                        category_errors.append(f"{mission}: Expected {expected_cats}, got {extracted_categories}")

            # 2. Recommendation Quality (10)
            r_score = 0
            if is_unsupported:
                if len(recs) == 0:
                    r_score = 8
                else:
                    r_score = 4
                    recommendation_errors.append(f"{mission}: Unsupported mission returned recommendations.")
            else:
                if len(recs) == 0:
                    r_score = 4
                    recommendation_errors.append(f"{mission}: Expected recommendations, got none.")
                else:
                    # simplistic check: did we respect budget? 
                    total_price = sum([r.get("price", 0) for r in recs])
                    if total_price > 12000:
                        r_score = 6
                        recommendation_errors.append(f"{mission}: Recommendations exceeded budget.")
                    else:
                        r_score = 10

            # 3. Bundle Quality (10)
            b_score = 0
            readiness = bundle.get("readiness_score", 0)
            if is_unsupported:
                b_score = 10 if readiness == 0 else 5
            else:
                if bundle.get("bundle_name") and "missing_items" in bundle:
                    if readiness < 30:
                        b_score = 5
                        bundle_problems.append(f"{mission}: Readiness is too low ({readiness}%).")
                    else:
                        b_score = 10
                else:
                    b_score = 2

            # 4. Analytics (10)
            a_score = 0
            if "confidence_score" in analytics and "budget_remaining" in analytics:
                a_score = 10
            else:
                a_score = 4

            # 5. Reasoning (10)
            s_score = 0
            if is_unsupported:
                if summary: 
                    s_score = 10
                else:
                    s_score = 5
            else:
                if summary and len(data.get("shopping_tips", [])) > 0:
                    s_score = 10
                else:
                    s_score = 5

            score = u_score + r_score + b_score + a_score + s_score
            total_score += score
                
            results.append({
                "mission": mission,
                "u_score": u_score,
                "r_score": r_score,
                "b_score": b_score,
                "a_score": a_score,
                "s_score": s_score,
                "total": score
            })

        except Exception as e:
            bugs.append({"mission": mission, "problem": str(e)})

    # Sort results
    results.sort(key=lambda x: x["total"], reverse=True)
    best_missions = results[:5]
    weakest_missions = results[-5:]
    weakest_missions.reverse()
    
    # Write VALIDATION_REPORT.md
    avg_score = total_score / len(MISSIONS) if len(MISSIONS) > 0 else 0
    with open("VALIDATION_REPORT.md", "w") as f:
        f.write("# Commerce Intelligence Network - Final Semantic Validation Report\n\n")
        
        f.write("## 1. Mission Results\n")
        f.write("| Mission | Understanding | Recommendations | Bundle | Analytics | Reasoning | Total (/50) |\n")
        f.write("|---|---|---|---|---|---|---|\n")
        # Print originally ordered or sorted? Let's print sorted
        for r in results:
            f.write(f"| {r['mission']} | {r['u_score']} | {r['r_score']} | {r['b_score']} | {r['a_score']} | {r['s_score']} | {r['total']} |\n")
        f.write("\n")
        
        f.write(f"## 2. Average Score\n")
        f.write(f"**{avg_score:.1f} / 50**\n\n")
        
        f.write(f"## 3. Top 5 Best Missions\n")
        for r in best_missions:
            f.write(f"- {r['mission']} (Score: {r['total']}/50)\n")
        f.write("\n")
        
        f.write(f"## 4. Top 5 Weakest Missions\n")
        for r in weakest_missions:
            f.write(f"- {r['mission']} (Score: {r['total']}/50)\n")
        f.write("\n")
        
        f.write("## 5. Top Recommendation Errors\n")
        if recommendation_errors:
            for e in set(recommendation_errors):
                f.write(f"- {e}\n")
        else:
            f.write("- None\n")
        f.write("\n")

        f.write("## 6. Top Category Mapping Errors\n")
        if category_errors:
            for e in set(category_errors):
                f.write(f"- {e}\n")
        else:
            f.write("- None\n")
        f.write("\n")

        f.write("## 7. Top Bundle Problems\n")
        if bundle_problems:
            for e in set(bundle_problems):
                f.write(f"- {e}\n")
        else:
            f.write("- None\n")
        f.write("\n")

if __name__ == "__main__":
    main()
