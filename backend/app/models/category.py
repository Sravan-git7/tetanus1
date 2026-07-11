from pydantic import BaseModel, Field
from typing import Optional

class Category(BaseModel):
    """
    Represents a product category.
    """
    id: str = Field(..., description="Unique category identifier")
    name: str = Field(..., description="Name of the category")
    parent_category_id: Optional[str] = Field(None, description="Identifier of the parent category, if any")
    description: Optional[str] = Field(None, description="Detailed description of the category")
