from pydantic import BaseModel, Field
from typing import Dict, Any, Optional

class Product(BaseModel):
    """
    Represents a product in the catalog.
    """
    id: str = Field(..., description="Unique product identifier")
    name: str = Field(..., description="Name of the product")
    category_id: str = Field(..., description="Identifier of the category this product belongs to")
    brand: str = Field(..., description="Brand of the product")
    price: float = Field(..., description="Price of the product")
    rating: float = Field(..., description="Average rating of the product")
    description: str = Field(..., description="Detailed description of the product")
    image_url: str = Field(..., description="URL to the product image")
    product_url: str = Field(..., description="URL to the product page")
    specifications: Dict[str, Any] = Field(default_factory=dict, description="Dictionary of product specifications")
    quality_score: float = Field(..., description="Calculated quality score of the product")
