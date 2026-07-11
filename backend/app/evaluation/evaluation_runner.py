import time
import os
import sys

from app.services.mission_engine import MissionEngine
from app.services.graph_engine import GraphEngine
from app.services.recommendation_engine import RecommendationEngine
from app.services.bundle_service import BundleService
from app.services.analytics_service import AnalyticsService
from app.services.semantic_reranker import SemanticReranker
from app.services.mission_service import MissionService, IntentService, ReasoningService

from app.evaluation.mission_test_cases import MISSIONS
from app.evaluation.report_generator import generate_report

def run_evaluation():
    # Initialize Orchestrator
    try:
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
    except Exception as e:
        print(f"Failed to initialize MissionService: {e}")
        return

    results = []
    summary = {
        "total": len(MISSIONS),
        "total_time": 0,
        "total_readiness": 0,
        "total_confidence": 0,
        "zero_recs": 0,
        "success": 0
    }
    
    output_file = "evaluation_report.md"

    for mission_text in MISSIONS:
        start_time = time.time()
        
        try:
            response = mission_service.process_mission(mission_text)
            exec_time = time.time() - start_time
            
            mission_data = response.get("mission", {})
            recs = response.get("recommendations", [])
            bundle = response.get("bundle", {})
            analytics = response.get("analytics", {})
            
            num_recs = len(recs)
            readiness = bundle.get("readiness_score", 0.0)
            confidence = analytics.get("confidence_score", 0.0)
            
            if num_recs == 0:
                summary["zero_recs"] += 1
                
            summary["success"] += 1
            summary["total_time"] += exec_time
            summary["total_readiness"] += readiness
            summary["total_confidence"] += confidence
            
            res_obj = {
                "mission": mission_text,
                "categories": mission_data.get("categories", []),
                "keywords": mission_data.get("keywords", []),
                "num_recommendations": num_recs,
                "top_5": [r.get("name", "Unknown") for r in recs[:5]],
                "bundle_name": bundle.get("bundle_name", "N/A"),
                "readiness_score": readiness,
                "estimated_cost": bundle.get("estimated_cost", 0),
                "confidence_score": confidence,
                "inventory_health": analytics.get("inventory_health", "Unknown"),
                "execution_time": exec_time,
                "summary": response.get("summary", ""),
                "shopping_tips": response.get("shopping_tips", [])
            }
            results.append(res_obj)
            
        except Exception as e:
            # Handle failure for this mission
            exec_time = time.time() - start_time
            summary["total_time"] += exec_time
            
            res_obj = {
                "mission": mission_text,
                "categories": [],
                "keywords": [],
                "num_recommendations": 0,
                "top_5": [],
                "bundle_name": "Failed",
                "readiness_score": 0.0,
                "estimated_cost": 0,
                "confidence_score": 0.0,
                "inventory_health": "Failed",
                "execution_time": exec_time,
                "summary": f"Failed with error: {e}",
                "shopping_tips": []
            }
            results.append(res_obj)

    # Compute averages
    if summary["total"] > 0:
        summary["avg_time"] = summary["total_time"] / summary["total"]
        summary["avg_readiness"] = summary["total_readiness"] / summary["total"]
        summary["avg_confidence"] = summary["total_confidence"] / summary["total"]
    else:
        summary["avg_time"] = 0
        summary["avg_readiness"] = 0
        summary["avg_confidence"] = 0

    generate_report(results, summary, output_file)
    
    print("Evaluation Complete")
    print(f"Total Missions: {summary['total']}")
    print(f"Successful Missions: {summary['success']}")
    print(f"Failed Missions: {summary['total'] - summary['success']}")
    print(f"Average Response Time: {summary['avg_time']:.2f}s")
    print(f"Location of report: {os.path.abspath(output_file)}")

if __name__ == "__main__":
    run_evaluation()
