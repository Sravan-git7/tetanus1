from pydantic import BaseModel, Field

class Recommendation(BaseModel):
    """
    Represents a product recommendation for a specific mission.
    """
    id: str = Field(..., description="Unique recommendation identifier")
    mission_id: str = Field(..., description="Identifier of the associated mission")
    product_id: str = Field(..., description="Identifier of the recommended product")
    recommendation_score: float = Field(..., description="Score indicating the strength of the recommendation")
    rank: int = Field(..., description="Rank of the recommendation in the list")
    reason: str = Field(..., description="Reasoning or explanation for the recommendation")
