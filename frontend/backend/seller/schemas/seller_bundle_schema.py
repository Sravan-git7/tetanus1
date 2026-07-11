from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional

class BundleItem(BaseModel):
    bundle_name: str
    products: List[Dict[str, Any]]
    coverage: float
    readiness: float
    estimated_cost: float

class GenerateBundleInput(BaseModel):
    mission: str = Field(..., description="Mission name (e.g. 'Hostel Setup')", example="Hostel Setup")
    budget: float = Field(..., description="Target budget limit in INR", example=5000.0)

class GeneratedBundleResponse(BaseModel):
    bundle_name: str
    products: List[Dict[str, Any]]
    total_cost: float
    coverage: float
    readiness: float
