from pydantic import BaseModel, Field
from datetime import datetime

class Inventory(BaseModel):
    """
    Represents the inventory status of a product.
    """
    id: str = Field(..., description="Unique inventory record identifier")
    product_id: str = Field(..., description="Identifier of the product")
    stock_count: int = Field(..., description="Number of items currently in stock")
    status: str = Field(..., description="Current status of the inventory (e.g., in_stock, out_of_stock)")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Timestamp when the inventory was last updated")
