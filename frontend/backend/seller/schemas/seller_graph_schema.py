from pydantic import BaseModel
from typing import Dict, Any, List, Optional

class NetworkStatistics(BaseModel):
    node_count: int
    relationship_count: int
    node_labels: List[str]
    relationship_types: List[str]
    products_count: int
    brands_count: int
    categories_count: int
    missions_count: int
