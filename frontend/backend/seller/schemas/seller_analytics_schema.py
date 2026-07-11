from pydantic import BaseModel
from typing import Dict, Any, List, Optional

class AnalyticsOverview(BaseModel):
    products_per_category: List[Dict[str, Any]]
    inventory_distribution: List[Dict[str, Any]]
    top_brands: List[Dict[str, Any]]
    top_categories: List[Dict[str, Any]]
    average_ratings: List[Dict[str, Any]]
    average_quality: List[Dict[str, Any]]
    mission_distribution: List[Dict[str, Any]]
