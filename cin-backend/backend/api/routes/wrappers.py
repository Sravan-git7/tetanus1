import logging
from typing import Dict, Any, List
from fastapi import APIRouter
from pydantic import BaseModel

logger = logging.getLogger("CIN.API.Wrappers")

router = APIRouter()

class SellerQueryRequest(BaseModel):
    query: str

@router.get("/products/nearby")
async def get_nearby_products():
    """
    Thin wrapper to return nearby products.
    Currently returns a safe fallback since geolocation and local inventory are not part of the Neo4j MVP.
    """
    from backend.ai.recommendation.retrieval.graph_repository import Neo4jGraphRepository
    try:
        repo = Neo4jGraphRepository()
        repo.connect()
        # Use raw query to just fetch 5 random products from Neo4j
        records = repo.execute_query("MATCH (p:Product) RETURN p.product_id as product_id, p.name as name, p.price as price, p.image_url as image_url LIMIT 5")
        
        products = []
        for r in records:
            products.append({
                "id": r.get("product_id", "1"),
                "name": r.get("name", "Local Product"),
                "price": f"₹{r.get('price', 0)}",
                "image_url": r.get("image_url", "")
            })
            
        repo.close()
        return {"products": products}
    except Exception as e:
        logger.error(f"Failed to fetch nearby products: {e}")
        # Fallback to avoid breaking frontend
        return {"products": []}


@router.post("/seller-query")
async def seller_query(request: SellerQueryRequest):
    """
    Thin wrapper for seller dashboard queries.
    Returns graceful degradation message as analytics are out of MVP scope.
    """
    return {
        "answer": "Seller insights and analytics are currently unavailable in the MVP. Please check back later.",
        "chartType": None,
        "chartData": None,
        "chartConfig": None
    }


@router.get("/intelligence-loop")
async def intelligence_loop():
    """
    Thin wrapper for automated restock loop.
    Returns safe default state.
    """
    return {
        "searchesCount": 0,
        "stockLeft": 30,
        "productName": "System Default",
        "searchQuery": "general products",
        "suggestedReorder": 0
    }
