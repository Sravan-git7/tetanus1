from pydantic import BaseModel
from typing import Dict, Any, List, Optional

class DashboardOverview(BaseModel):
    total_products: int
    total_categories: int
    total_brands: int
    total_missions: int
    inventory_health: Dict[str, int]
    average_rating: float
    average_quality_score: float
    graph_nodes: int
    graph_relationships: int
    top_categories: List[Dict[str, Any]]
    top_brands: List[Dict[str, Any]]
