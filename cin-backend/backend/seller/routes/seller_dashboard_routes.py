import logging
from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Query, Path, Body, HTTPException

from backend.seller.services.seller_dashboard_service import SellerDashboardService
from backend.seller.services.seller_inventory_service import SellerInventoryService
from backend.seller.services.seller_mission_service import SellerMissionService
from backend.seller.services.seller_bundle_service import SellerBundleService
from backend.seller.services.seller_graph_service import SellerGraphService
from backend.seller.services.seller_analytics_service import SellerAnalyticsService
from backend.seller.services.seller_events_service import SellerEventsService
from backend.seller.schemas.seller_bundle_schema import GenerateBundleInput

logger = logging.getLogger("CIN.SellerRoutes")

router = APIRouter(prefix="/seller")

# Lazy-initialized singletons
_dashboard_service: Optional[SellerDashboardService] = None
_inventory_service: Optional[SellerInventoryService] = None
_mission_service: Optional[SellerMissionService] = None
_bundle_service: Optional[SellerBundleService] = None
_graph_service: Optional[SellerGraphService] = None
_analytics_service: Optional[SellerAnalyticsService] = None
_events_service: Optional[SellerEventsService] = None

def get_services():
    global _dashboard_service, _inventory_service, _mission_service, _bundle_service, _graph_service, _analytics_service, _events_service
    if _dashboard_service is None:
        _dashboard_service = SellerDashboardService()
        _inventory_service = SellerInventoryService()
        _mission_service = SellerMissionService()
        _bundle_service = SellerBundleService()
        _graph_service = SellerGraphService()
        _analytics_service = SellerAnalyticsService()
        _events_service = SellerEventsService()
    return (_dashboard_service, _inventory_service, _mission_service, _bundle_service,
            _graph_service, _analytics_service, _events_service)


# ── 1. Dashboard Overview ────────────────────────────────────────────────────
@router.get("/dashboard", tags=["Seller Dashboard"])
async def get_dashboard():
    """
    Get aggregated counts and performance metrics for the seller home page.
    """
    dashboard_service, _, _, _, _, _, _ = get_services()
    try:
        data, metadata = dashboard_service.get_dashboard_overview()
        return {
            "success": True,
            "message": "Dashboard loaded successfully.",
            "data": data,
            "metadata": metadata
        }
    except Exception as e:
        logger.error(f"Failed to load dashboard overview: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ── 2. Product Catalog ────────────────────────────────────────────────────────
@router.get("/products", tags=["Seller Products"])
async def get_products(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(20, ge=1, le=100, description="Items per page"),
    search: Optional[str] = Query(None, description="Search products by name or description"),
    category: Optional[str] = Query(None, description="Filter by category name"),
    brand: Optional[str] = Query(None, description="Filter by brand name"),
    min_price: Optional[float] = Query(None, description="Minimum price filter"),
    max_price: Optional[float] = Query(None, description="Maximum price filter"),
    inventory_status: Optional[str] = Query(None, description="Filter by status: in_stock|low_stock|out_of_stock")
):
    """
    Query, search, filter, and page the products catalog.
    """
    dashboard_service, _, _, _, _, _, _ = get_services()
    try:
        products, total_count, metadata = dashboard_service.get_products(
            page=page, limit=limit, search=search, category=category, brand=brand,
            min_price=min_price, max_price=max_price, inventory_status=inventory_status
        )
        return {
            "success": True,
            "message": "Products catalog fetched successfully.",
            "data": {
                "items": products,
                "total_count": total_count
            },
            "metadata": metadata
        }
    except Exception as e:
        logger.error(f"Failed to fetch products: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ── 3. Product Details ────────────────────────────────────────────────────────
@router.get("/products/{product_id}", tags=["Seller Products"])
async def get_product_details(
    product_id: str = Path(..., description="The unique UUID of the product")
):
    """
    Get detailed product parameters plus similar, complement, and mission node mappings from the graph.
    """
    dashboard_service, _, _, _, _, _, _ = get_services()
    try:
        data, metadata = dashboard_service.get_product_details(product_id)
        return {
            "success": True,
            "message": "Product details fetched successfully.",
            "data": data,
            "metadata": metadata
        }
    except HTTPException as he:
        raise he
    except Exception as e:
        logger.error(f"Failed to fetch product details: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ── 4. Inventory Dashboard ────────────────────────────────────────────────────
@router.get("/inventory", tags=["Seller Inventory"])
async def get_inventory():
    """
    Get inventory aggregates, out-of-stock counts, and stock level distributions by category and brand.
    """
    _, inventory_service, _, _, _, _, _ = get_services()
    try:
        data, metadata = inventory_service.get_inventory_dashboard()
        return {
            "success": True,
            "message": "Inventory details fetched successfully.",
            "data": data,
            "metadata": metadata
        }
    except Exception as e:
        logger.error(f"Failed to fetch inventory dashboard: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ── 5. Mission Intelligence ───────────────────────────────────────────────────
@router.get("/missions", tags=["Seller Missions"])
async def get_missions():
    """
    Analyze standard lifestyle/shopping missions, check category priority mappings, and see coverage.
    """
    _, _, mission_service, _, _, _, _ = get_services()
    try:
        data, metadata = mission_service.get_missions()
        return {
            "success": True,
            "message": "Missions intelligence loaded successfully.",
            "data": data,
            "metadata": metadata
        }
    except Exception as e:
        logger.error(f"Failed to fetch missions: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ── 6. Bundle Intelligence ────────────────────────────────────────────────────
@router.get("/bundles", tags=["Seller Bundles"])
async def get_bundles():
    """
    Fetch pre-defined companion kits linked via graph complement relationships.
    """
    _, _, _, bundle_service, _, _, _ = get_services()
    try:
        data, metadata = bundle_service.get_bundles()
        return {
            "success": True,
            "message": "Bundle intelligence loaded successfully.",
            "data": data,
            "metadata": metadata
        }
    except Exception as e:
        logger.error(f"Failed to fetch bundles: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ── 7. Generate Bundle ────────────────────────────────────────────────────────
@router.post("/generate-bundle", tags=["Seller Bundles"])
async def generate_bundle(
    request: GenerateBundleInput = Body(..., description="Mission details and target budget limit")
):
    """
    Dynamically generate a balanced product bundle matching a target mission and budget limit.
    """
    _, _, _, bundle_service, _, _, _ = get_services()
    try:
        data, metadata = bundle_service.generate_dynamic_bundle(
            mission_name=request.mission,
            budget=request.budget
        )
        return {
            "success": True,
            "message": "Dynamic bundle generated successfully.",
            "data": data,
            "metadata": metadata
        }
    except HTTPException as he:
        raise he
    except Exception as e:
        logger.error(f"Failed to generate bundle: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ── 8. Analytics ──────────────────────────────────────────────────────────────
@router.get("/analytics", tags=["Seller Analytics"])
async def get_analytics():
    """
    Run Postgres aggregations on catalog distributions, quality metrics, ratings, and budgets.
    """
    _, _, _, _, _, analytics_service, _ = get_services()
    try:
        data, metadata = analytics_service.get_analytics()
        return {
            "success": True,
            "message": "Business analytics loaded successfully.",
            "data": data,
            "metadata": metadata
        }
    except Exception as e:
        logger.error(f"Failed to fetch business analytics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ── 9. Network Statistics ─────────────────────────────────────────────────────
@router.get("/network", tags=["Seller Graph"])
async def get_network():
    """
    Query the Neo4j active nodes, edges, labels, and relationship counts.
    """
    _, _, _, _, graph_service, _, _ = get_services()
    try:
        data, metadata = graph_service.get_network_statistics()
        return {
            "success": True,
            "message": "Graph network statistics loaded successfully.",
            "data": data,
            "metadata": metadata
        }
    except HTTPException as he:
        raise he
    except Exception as e:
        logger.error(f"Failed to fetch network statistics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ── 10. Live Events ───────────────────────────────────────────────────────────
@router.get("/events", tags=["Seller Events"])
async def get_events():
    """
    Fetch the latest system events list from PostgreSQL tracking recent operations.
    """
    _, _, _, _, _, _, events_service = get_services()
    try:
        data, metadata = events_service.get_recent_events()
        return {
            "success": True,
            "message": "Recent live events loaded successfully.",
            "data": data,
            "metadata": metadata
        }
    except Exception as e:
        logger.error(f"Failed to fetch live events feed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
