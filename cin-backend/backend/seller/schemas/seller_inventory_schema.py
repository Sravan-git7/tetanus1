from pydantic import BaseModel
from typing import Dict, Any, List, Optional

class InventoryOverview(BaseModel):
    total_inventory: int
    in_stock: int
    low_stock: int
    out_of_stock: int
    inventory_by_category: List[Dict[str, Any]]
    inventory_by_brand: List[Dict[str, Any]]
