from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import Dict, Any, List

from app.services.mission_service import (
    MissionService,
    IntentService,
    ReasoningService
)
from app.services.mission_engine import MissionEngine
from app.services.graph_engine import GraphEngine
from app.services.recommendation_engine import RecommendationEngine
from app.services.bundle_service import BundleService
from app.services.analytics_service import AnalyticsService
from app.services.semantic_reranker import SemanticReranker

router = APIRouter()

# --- Pydantic Models ---

class MissionRequest(BaseModel):
    mission: str = Field(..., description="The raw mission string from the user.")

class MissionResponse(BaseModel):
    mission: Dict[str, Any]
    recommendations: List[Dict[str, Any]]
    bundle: Dict[str, Any] = {}
    analytics: Dict[str, Any] = {}
    summary: str
    shopping_tips: List[str]

# --- Dependency Injection ---

def get_mission_service() -> MissionService:
    """
    Dependency injector for MissionService.
    Instantiates and wires together all required engines and services.
    """
    try:
        intent_service = IntentService()
        mission_engine = MissionEngine()
        graph_engine = GraphEngine()
        
        # Inject mock data into graph_engine so recommendations actually populate if empty
        if not graph_engine.nodes_by_id:
            graph_engine.nodes_by_id = {
                "c1": {"id": "c1", "type": "Category", "label": "Furniture", "properties": {}},
                "p1": {"id": "p1", "type": "Product", "label": "Study Desk", "properties": {
                    "id": "p1", "name": "Study Desk", "price": 100, "inventory_status": "IN_STOCK", "rating": 4.5, "review_count": 120, "quality_score": 85, "category_id": "Furniture", "description": "Good for student living"
                }}
            }
            graph_engine.nodes_by_name = {
                "Furniture": graph_engine.nodes_by_id["c1"],
                "Study Desk": graph_engine.nodes_by_id["p1"]
            }
            graph_engine.out_edges = {
                "c1": {"HAS_PRODUCT": ["p1"]}
            }
            
        recommendation_engine = RecommendationEngine(graph_engine)
        reasoning_service = ReasoningService()
        bundle_service = BundleService()
        analytics_service = AnalyticsService()
        semantic_reranker = SemanticReranker()
        
        return MissionService(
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
        raise HTTPException(status_code=500, detail=f"Service Initialization Failed: {e}")

# --- Routes ---

@router.get("/")
def health_check():
    """
    Health check endpoint.
    Returns status, service name, and version.
    """
    return {
        "status": "healthy",
        "service": "Commerce Intelligence Network API",
        "version": "1.0"
    }

@router.post("/mission", response_model=MissionResponse)
def process_mission(request: MissionRequest, service: MissionService = Depends(get_mission_service)):
    """
    Processes a raw mission string and returns orchestrated recommendations.
    Contains no business logic; solely delegates to MissionService.
    """
    try:
        if not request.mission.strip():
            raise HTTPException(status_code=400, detail="Mission string cannot be empty.")
            
        response = service.process_mission(request.mission)
        return response
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
