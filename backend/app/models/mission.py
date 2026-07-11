from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class Mission(BaseModel):
    """
    Represents a customer mission or goal.
    """
    id: str = Field(..., description="Unique mission identifier")
    user_id: str = Field(..., description="Identifier of the user who owns the mission")
    raw_text: str = Field(..., description="Original raw text describing the mission")
    mission_name: str = Field(..., description="Name of the mission")
    decomposed_summary: str = Field(..., description="Summary of the decomposed mission requirements")
    budget_estimate: float = Field(..., description="Estimated budget for the mission")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Timestamp when the mission was created")
