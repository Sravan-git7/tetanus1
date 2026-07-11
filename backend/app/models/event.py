from pydantic import BaseModel, Field
from datetime import datetime

class Event(BaseModel):
    """
    Represents an event or interaction in the system.
    """
    id: str = Field(..., description="Unique event identifier")
    event_type: str = Field(..., description="Type of the event (e.g., click, purchase, view)")
    product_id: str = Field(..., description="Identifier of the product associated with the event")
    event_value: float = Field(..., description="Value associated with the event")
    triggered_at: datetime = Field(default_factory=datetime.utcnow, description="Timestamp when the event occurred")
