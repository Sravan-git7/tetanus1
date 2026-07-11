"""
CIN Event Store — In-Memory Persistence Layer

Captures every successful /recommend response so that the Seller OS
can aggregate and display live data without a database.

Thread-safe singleton. Data persists for the lifetime of the server process.
"""

import threading
import os
import logging
import json
import pandas as pd
from datetime import datetime
from typing import List, Dict, Any, Optional
from collections import defaultdict

logger = logging.getLogger("CIN.EventStore")


class EventStore:
    """
    Thread-safe singleton that stores recommendation events in memory.
    The Seller API reads from this store to power dashboards.
    """
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._events: List[Dict[str, Any]] = []
        self._event_lock = threading.Lock()
        self._initialized = True
        self._load_historical_data()
        logger.info("EventStore initialized.")

    def _load_historical_data(self):
        """
        Pre-load events.csv and recommendation_seed.csv so the dashboard
        isn't empty before the first consumer search.
        """
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))

        # Load events.csv
        events_path = os.path.join(base_dir, "events.csv")
        if os.path.exists(events_path):
            try:
                df = pd.read_csv(events_path)
                for _, row in df.iterrows():
                    payload = {}
                    try:
                        payload = json.loads(row.get("payload", "{}"))
                    except Exception:
                        pass
                    self._events.append({
                        "_type": "product_event",
                        "event_id": str(row.get("event_id", "")),
                        "product_id": str(row.get("product_id", "")),
                        "event_type": str(row.get("event_type", "")),
                        "payload": payload,
                        "timestamp": str(row.get("created_at", datetime.now().isoformat())),
                    })
                logger.info(f"Loaded {len(df)} historical product events from events.csv")
            except Exception as e:
                logger.warning(f"Failed to load events.csv: {e}")

        # Load recommendation_seed.csv as historical interaction events
        seed_path = os.path.join(base_dir, "recommendation_seed.csv")
        if os.path.exists(seed_path):
            try:
                df = pd.read_csv(seed_path)
                for _, row in df.iterrows():
                    self._events.append({
                        "_type": "interaction",
                        "user_id": str(row.get("user_id", "")),
                        "mission": str(row.get("mission", "")),
                        "product_id": str(row.get("product_id", "")),
                        "interaction_type": str(row.get("interaction_type", "")),
                        "timestamp": str(row.get("timestamp", datetime.now().isoformat())),
                    })
                logger.info(f"Loaded {len(df)} historical interactions from recommendation_seed.csv")
            except Exception as e:
                logger.warning(f"Failed to load recommendation_seed.csv: {e}")

    def record_recommendation(self, response: Dict[str, Any]):
        """
        Record a recommendation response from /api/v1/recommend.
        Called immediately after the consumer receives their response.
        """
        event = {
            "_type": "recommendation",
            "timestamp": datetime.now().isoformat(),
            "query": response.get("query", ""),
            "mission": response.get("mission", ""),
            "status": response.get("status", ""),
            "explanation": response.get("explanation", ""),
            "products": response.get("products", []),
            "bundles": response.get("bundles", []),
            "pipeline_stats": response.get("pipeline_stats", {}),
            "extracted_intent": response.get("extracted_intent", {}),
            "curated_bundle": response.get("curated_bundle", {}),
            "bundle_price": response.get("bundle_price", 0.0),
            "remaining_budget": response.get("remaining_budget", 0.0),
            "completion_score": response.get("completion_score", 0.0),
            "missing_categories": response.get("missing_categories", []),
            "warehouse_information": response.get("warehouse_information", []),
            "supplier_information": response.get("supplier_information", []),
            "inventory_summary": response.get("inventory_summary", {}),
            "fulfillment_plan": response.get("fulfillment_plan", {}),
            "delivery_estimate": response.get("delivery_estimate", ""),
            "commerce_network": response.get("commerce_network", {}),
            "ai_reasoning_steps": response.get("ai_reasoning_steps", []),
            "decision_timeline": response.get("decision_timeline", []),
            "confidence_score": response.get("confidence_score", 0.0),
        }

        with self._event_lock:
            self._events.append(event)

        logger.info(
            f"Recorded recommendation event: mission={event['mission']}, "
            f"products={len(event['products'])}, bundles={len(event['bundles'])}"
        )

    # ── Query Methods ───────────────────────────────────────────────

    def get_recommendations(self) -> List[Dict[str, Any]]:
        """All recommendation events (newest first)."""
        with self._event_lock:
            return [
                e for e in reversed(self._events)
                if e.get("_type") == "recommendation"
            ]

    def get_all_bundles(self) -> List[Dict[str, Any]]:
        """Extract all bundles from all recommendation events."""
        bundles = []
        with self._event_lock:
            for e in reversed(self._events):
                if e.get("_type") != "recommendation":
                    continue
                for b in e.get("bundles", []):
                    bundles.append({
                        **b,
                        "mission": e.get("mission", ""),
                        "query": e.get("query", ""),
                        "timestamp": e.get("timestamp", ""),
                    })
        return bundles

    def get_all_products_recommended(self) -> List[Dict[str, Any]]:
        """Extract all products that were ever recommended."""
        products = []
        seen_ids = set()
        with self._event_lock:
            for e in reversed(self._events):
                if e.get("_type") != "recommendation":
                    continue
                for p in e.get("products", []):
                    pid = p.get("product_id")
                    if pid and pid not in seen_ids:
                        products.append({
                            **p,
                            "mission": e.get("mission", ""),
                            "recommended_at": e.get("timestamp", ""),
                        })
                        seen_ids.add(pid)
        return products

    def get_unique_missions(self) -> List[Dict[str, Any]]:
        """Get unique missions from recommendations."""
        missions = {}
        with self._event_lock:
            for e in self._events:
                if e.get("_type") == "recommendation":
                    m = e.get("mission", "")
                    if m and m != "unknown":
                        if m not in missions:
                            missions[m] = {"mission": m, "count": 0, "first_seen": e.get("timestamp", ""), "last_seen": e.get("timestamp", "")}
                        missions[m]["count"] += 1
                        missions[m]["last_seen"] = e.get("timestamp", "")
                elif e.get("_type") == "interaction":
                    m = e.get("mission", "")
                    if m and m not in missions:
                        missions[m] = {"mission": m, "count": 0, "first_seen": e.get("timestamp", ""), "last_seen": e.get("timestamp", "")}
                    if m:
                        missions[m]["count"] += 1
        return list(missions.values())

    def get_unique_customers(self) -> List[Dict[str, Any]]:
        """Get unique customer sessions from interactions and recommendations."""
        customers = {}
        with self._event_lock:
            for e in self._events:
                if e.get("_type") == "interaction":
                    uid = e.get("user_id", "")
                    if uid:
                        if uid not in customers:
                            customers[uid] = {
                                "user_id": uid,
                                "missions": set(),
                                "interactions": 0,
                                "last_active": e.get("timestamp", ""),
                            }
                        customers[uid]["missions"].add(e.get("mission", ""))
                        customers[uid]["interactions"] += 1
                        customers[uid]["last_active"] = e.get("timestamp", "")
                elif e.get("_type") == "recommendation":
                    # Each recommendation is a customer session
                    session_id = f"session-{e.get('timestamp', '')}"
                    if session_id not in customers:
                        customers[session_id] = {
                            "user_id": session_id,
                            "missions": set(),
                            "interactions": 0,
                            "last_active": e.get("timestamp", ""),
                        }
                    customers[session_id]["missions"].add(e.get("mission", ""))
                    customers[session_id]["interactions"] += 1

        # Convert sets to lists for JSON serialization
        result = []
        for c in customers.values():
            result.append({
                **c,
                "missions": list(c["missions"]),
            })
        return result

    def get_commerce_networks(self) -> List[Dict[str, Any]]:
        """Get all commerce network graphs from recommendations."""
        networks = []
        with self._event_lock:
            for e in reversed(self._events):
                if e.get("_type") == "recommendation" and e.get("commerce_network"):
                    networks.append({
                        "mission": e.get("mission", ""),
                        "timestamp": e.get("timestamp", ""),
                        "network": e.get("commerce_network", {}),
                    })
        return networks

    def get_warehouse_data(self) -> List[Dict[str, Any]]:
        """Get all warehouse information from recommendations."""
        warehouses = {}
        with self._event_lock:
            for e in self._events:
                if e.get("_type") != "recommendation":
                    continue
                for wh in e.get("warehouse_information", []):
                    wh_id = wh.get("id", "")
                    if wh_id:
                        if wh_id not in warehouses:
                            warehouses[wh_id] = {
                                **wh,
                                "missions_served": 0,
                                "products_stocked": 0,
                            }
                        warehouses[wh_id]["missions_served"] += 1
                        warehouses[wh_id]["products_stocked"] += len(e.get("products", []))
        return list(warehouses.values())

    def get_product_events(self) -> List[Dict[str, Any]]:
        """Get all product-level events (from events.csv)."""
        with self._event_lock:
            return [
                e for e in self._events
                if e.get("_type") == "product_event"
            ]

    def get_analytics_summary(self) -> Dict[str, Any]:
        """Aggregate analytics across all events."""
        with self._event_lock:
            recommendations = [e for e in self._events if e.get("_type") == "recommendation"]
            interactions = [e for e in self._events if e.get("_type") == "interaction"]
            product_events = [e for e in self._events if e.get("_type") == "product_event"]

        total_recommendations = len(recommendations)
        total_bundles = sum(len(r.get("bundles", [])) for r in recommendations)
        total_products_recommended = sum(len(r.get("products", [])) for r in recommendations)

        # Revenue from bundle prices
        total_bundle_revenue = sum(r.get("bundle_price", 0.0) for r in recommendations)

        # Product revenue from individual product prices
        total_product_revenue = 0.0
        for r in recommendations:
            for p in r.get("products", []):
                total_product_revenue += p.get("price", 0.0)

        # Mission distribution
        mission_counts = defaultdict(int)
        for r in recommendations:
            m = r.get("mission", "unknown")
            mission_counts[m] += 1
        for i in interactions:
            m = i.get("mission", "unknown")
            mission_counts[m] += 1

        # Interaction type distribution
        interaction_types = defaultdict(int)
        for i in interactions:
            it = i.get("interaction_type", "UNKNOWN")
            interaction_types[it] += 1

        # Event type distribution
        event_type_counts = defaultdict(int)
        for pe in product_events:
            et = pe.get("event_type", "UNKNOWN")
            event_type_counts[et] += 1

        # Average confidence
        confidence_scores = [r.get("confidence_score", 0) for r in recommendations if r.get("confidence_score")]
        avg_confidence = sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0.0

        # Time series (by hour)
        time_series = defaultdict(lambda: {"recommendations": 0, "revenue": 0.0})
        for r in recommendations:
            ts = r.get("timestamp", "")
            if ts:
                try:
                    hour_key = ts[:13]  # YYYY-MM-DDTHH
                    time_series[hour_key]["recommendations"] += 1
                    time_series[hour_key]["revenue"] += r.get("bundle_price", 0.0)
                except Exception:
                    pass

        return {
            "total_recommendations": total_recommendations,
            "total_bundles": total_bundles,
            "total_products_recommended": total_products_recommended,
            "total_bundle_revenue": round(total_bundle_revenue, 2),
            "total_product_revenue": round(total_product_revenue, 2),
            "total_interactions": len(interactions),
            "total_product_events": len(product_events),
            "avg_confidence": round(avg_confidence, 2),
            "mission_distribution": dict(mission_counts),
            "interaction_types": dict(interaction_types),
            "event_types": dict(event_type_counts),
            "time_series": [
                {"period": k, **v}
                for k, v in sorted(time_series.items())
            ],
            "unique_missions": len(mission_counts),
            "unique_customers": len(set(
                i.get("user_id", "") for i in interactions if i.get("user_id")
            )),
        }


# Module-level singleton accessor
_store: Optional[EventStore] = None


def get_event_store() -> EventStore:
    global _store
    if _store is None:
        _store = EventStore()
    return _store
