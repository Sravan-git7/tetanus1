from pydantic import BaseModel, Field
from typing import Dict, Any

class User(BaseModel):
    """
    Represents a user in the Commerce Intelligence Network.
    """
    id: str = Field(..., description="Unique user identifier")
    name: str = Field(..., description="Name of the user")
    preferences: Dict[str, Any] = Field(default_factory=dict, description="Dictionary of user preferences")
