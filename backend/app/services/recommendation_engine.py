from typing import List, Dict, Any
from app.services.graph_engine import GraphEngine
from app.services.mission_profile import MissionProfile

class RecommendationEngine:
    """
    Intelligent product recommendation service.
    Combines Normalized Mission, Graph relationships, Product Data,
    Inventory, and Product Quality to return ranked products.
    """

    # Scoring Weights
    WEIGHT_ESSENTIAL = 0.30
    WEIGHT_MISSION = 0.25
    WEIGHT_BUDGET = 0.15
    WEIGHT_INVENTORY = 0.10
    WEIGHT_RATING = 0.10
    WEIGHT_QUALITY = 0.10

    def __init__(self, graph_engine: GraphEngine = None, product_repo=None):
        if graph_engine is None:
            self.graph = GraphEngine()
        else:
            self.graph = graph_engine
            
        if product_repo is None:
            from app.repositories.product_repository import ProductRepository
            self.product_repo = ProductRepository()
        else:
            self.product_repo = product_repo

    def calculate_essential_product_match_score(self, product: Dict[str, Any], essential_products: List[str]) -> float:
        if not essential_products:
            product["_essential_details"] = {"matched_products": [], "score": 0.0}
            return 0.0
            
        prod_text = f"{product.get('name', '')} {product.get('description', '')} {product.get('brand', '')}".lower()
        
        matches = [ep for ep in essential_products if ep.lower() in prod_text]
        score = 100.0 if matches else 0.0
        
        product["_essential_details"] = {
            "matched_products": matches,
            "score": score
        }
        
        return score

    def calculate_mission_relevance_score(self, mission: dict, product: dict) -> float:
        """
        Calculates category and mission relevance score (0-100).
        """
        product_cat = ""
        cat_id = str(product.get("category_id", ""))
        if cat_id:
            cat_node = self.graph.get_node(cat_id)
            if cat_node:
                product_cat = cat_node.get("label", "").lower()
                
        mission_cats = [c.lower() for c in mission.get("categories", [])]
        
        # 1. Category Match
        cat_match = 0.0
        if product_cat and product_cat in mission_cats:
            cat_match = 100.0
        elif product_cat and any(product_cat in c or c in product_cat for c in mission_cats):
            cat_match = 50.0
            
        # 2. Keyword Match
        prod_text = f"{product.get('name', '')} {product.get('description', '')} {product.get('brand', '')}".lower()
        mission_keywords = [kw.lower() for kw in mission.get("keywords", [])]
        
        keyword_match = 0.0
        matches = sum(1 for kw in mission_keywords if kw in prod_text)
        if len(mission_keywords) > 0:
            keyword_match = min(100.0, (matches / len(mission_keywords)) * 100.0)
            
        # 3. Mission Intent Bonus
        intent_bonus = 0.0
        is_hostel = any("hostel" in kw or "student" in kw or "dorm" in kw for kw in mission_keywords)
        is_running = any("running" in kw or "run" in kw or "fitness" in kw for kw in mission_keywords)
        is_wfh = any("wfh" in kw or "office" in kw or "work" in kw for kw in mission_keywords)
        is_diwali = any("diwali" in kw or "party" in kw or "festival" in kw for kw in mission_keywords)
        
        if is_hostel:
            prioritized = ["mattress", "pillow", "bucket", "bedsheet", "mug", "water bottle", "study lamp", "chair", "lamp"]
            if any(p in prod_text for p in prioritized):
                intent_bonus += 20.0
        if is_running:
            prioritized = ["shoes", "socks", "sports bottle", "fitness tracker", "running"]
            if any(p in prod_text for p in prioritized):
                intent_bonus += 20.0
        if is_wfh:
            prioritized = ["office chair", "monitor", "desk", "keyboard", "webcam"]
            if any(p in prod_text for p in prioritized):
                intent_bonus += 20.0
        if is_diwali:
            prioritized = ["lights", "decorations", "diyas", "candles", "decor"]
            if any(p in prod_text for p in prioritized):
                intent_bonus += 20.0
                
        # Total Score
        score = (cat_match * 0.5) + (keyword_match * 0.3) + intent_bonus
        final_score = min(100.0, score)
        
        product["_mission_details"] = {
            "category_match": cat_match,
            "keyword_match": keyword_match,
            "intent_bonus": intent_bonus,
            "total": final_score
        }
        
        return final_score

    def calculate_budget_score(self, product: Dict[str, Any], mission: Dict[str, Any]) -> float:
        """
        Calculates if the product fits the mission budget (0-100).
        """
        budget = mission.get("budget")
        if budget is None or budget <= 0:
            return 100.0 # No budget constraint
            
        price = float(product.get("price", 0))
        if price <= budget:
            return 100.0
            
        # Penalize if it exceeds budget
        excess = price - budget
        penalty = (excess / budget) * 100.0
        return max(0.0, 100.0 - penalty)

    def calculate_inventory_score(self, product: Dict[str, Any]) -> float:
        """
        Calculates inventory score (0-100).
        Since inventory_status column doesn't exist, we return a neutral 50.0 to prevent inflating scores.
        """
        return 50.0

    def calculate_rating_score(self, product: Dict[str, Any]) -> float:
        """
        Calculates rating score combining rating and review count (0-100).
        """
        rating = float(product.get("rating", 0.0) or 0.0)
        review_count = int(product.get("review_count", 0) or 0)
        
        base_score = (rating / 5.0) * 80.0
        confidence = min(20.0, (review_count / 100.0) * 20.0)
        
        return min(100.0, base_score + confidence)

    def calculate_quality_score(self, product: Dict[str, Any]) -> float:
        """
        Calculates quality score (0-100) using the quality_score field.
        """
        return float(product.get("quality_score", 50.0) or 50.0)

    def calculate_final_score(self, scores: Dict[str, float]) -> float:
        """
        Calculates the weighted average final score.
        """
        return (
            (scores.get("essential", 0.0) * self.WEIGHT_ESSENTIAL) +
            (scores["mission"] * self.WEIGHT_MISSION) +
            (scores["budget"] * self.WEIGHT_BUDGET) +
            (scores["inventory"] * self.WEIGHT_INVENTORY) +
            (scores["rating"] * self.WEIGHT_RATING) +
            (scores["quality"] * self.WEIGHT_QUALITY)
        )

    def _normalize_and_match_category(self, target_cat: str) -> List[str]:
        """
        Fuzzy matches a target category string (e.g. 'kitchen') against actual Graph categories
        (e.g. 'Home & Kitchen'). Uses lowercase, stripping, and substring matching.
        """
        matched = []
        target_clean = "".join(c for c in target_cat.lower() if c.isalnum() or c.isspace()).strip()
        
        graph_categories = self.graph.get_nodes_by_type("Category")
        for gcat in graph_categories:
            glabel = gcat.get("label", "")
            glabel_clean = "".join(c for c in glabel.lower() if c.isalnum() or c.isspace()).strip()
            
            # Simple substring matching
            if target_clean in glabel_clean or glabel_clean in target_clean:
                matched.append(glabel)
                
        return matched

    def generate_recommendations(self, mission: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Generates and ranks product recommendations for a normalized mission.
        """
        mission_name = mission.get("mission", "")
        categories = mission.get("categories", [])
        essential_products = MissionProfile.get_essential_products(mission.get("keywords", []))
        
        # 2 & 3. Get related categories and products using GraphEngine
        related_products = self.graph.get_related_products_for_mission(mission_name)
        
        matched_graph_cats = set()
        
        # Fallback to categories array if mission node not found
        if not related_products:
            for cat in categories:
                matches = self._normalize_and_match_category(cat)
                for m in matches:
                    matched_graph_cats.add(m)
                    prods = self.graph.get_products_for_category(m)
                    related_products.extend(prods)
                    
        # 4. Remove duplicate product IDs
        unique_product_ids = set()
        for p in related_products:
            pid = p.get("id")
            if pid:
                unique_product_ids.add(pid)
                
        # 4.b Exclusively fetch full product records from ProductRepository
        db_products = self.product_repo.get_products_by_ids(list(unique_product_ids))
        
        # 4.c Filter candidates by mission categories and keywords BEFORE scoring
        mission_cats_lower = set(c.lower() for c in categories)
        mission_keywords_lower = set(kw.lower() for kw in mission.get("keywords", []))
        
        filtered_products = []
        for product in db_products:
            prod_text = f"{product.get('name', '')} {product.get('description', '')} {product.get('brand', '')}".lower()
            
            # Fetch product's category name from GraphEngine
            product_cat = ""
            cat_id = str(product.get("category_id", ""))
            if cat_id:
                cat_node = self.graph.get_node(cat_id)
                if cat_node:
                    product_cat = cat_node.get("label", "").lower()
                    
            # A product is kept if its category matches any mission category, 
            # OR if a mission keyword is found in the product text.
            cat_match = product_cat in mission_cats_lower or any(product_cat in c or c in product_cat for c in mission_cats_lower if product_cat)
            keyword_match = any(kw in prod_text for kw in mission_keywords_lower)
            
            if cat_match or keyword_match:
                filtered_products.append(product)
                
        db_products = filtered_products
                
        # 5. Calculate every score
        scored_products = []
        for product in db_products:
            pid = str(product.get("id"))
            scores = {
                "essential": self.calculate_essential_product_match_score(product, essential_products),
                "mission": self.calculate_mission_relevance_score(mission, product),
                "budget": self.calculate_budget_score(product, mission),
                "inventory": self.calculate_inventory_score(product),
                "rating": self.calculate_rating_score(product),
                "quality": self.calculate_quality_score(product),
            }
            scores["final"] = self.calculate_final_score(scores)
            
            # RELEVANCE GATE: Discard if product has extremely low mission relevance and is not an essential match
            if scores["mission"] < 15.0 and scores["essential"] == 0.0:
                continue
            
            scored_products.append({
                "product_id": pid,
                "name": product.get("name", "Unknown"),
                "scores": scores,
                "_mission_details": product.get("_mission_details", {}),
                "_essential_details": product.get("_essential_details", {})
            })
            
        # 6. Sort descending
        scored_products.sort(key=lambda x: x["scores"]["final"], reverse=True)
        
        # 7. Assign rank
        for i, sp in enumerate(scored_products):
            sp["rank"] = i + 1
            
            # Remove the diagnostic dictionary so it doesn't leak into the final JSON output
            sp.pop("_mission_details", None)
            sp.pop("_essential_details", None)
            
        # 8. Return top recommendations
        return scored_products

    def get_recommendations(self, user_id: str):
        """
        Legacy endpoint for FastAPI routes.
        Returns a stub RecommendationResponse to avoid breaking existing imports.
        """
        from app.models.recommendation import RecommendationResponse
        return RecommendationResponse(
            user_id=user_id,
            recommended_products=[],
            recommended_missions=[],
            reasoning="Legacy endpoint"
        )

if __name__ == "__main__":
    import json
    
    # 1. Load GraphEngine (it will automatically load graph.json generated from Supabase)
    graph = GraphEngine()
    
    engine = RecommendationEngine(graph)
    
    # 2. Sample Mission
    sample_mission = {
        "mission": "Hostel Setup",
        "budget": 500.0,
        "keywords": ["student", "dorm", "living", "room"],
        "categories": ["Home", "Office"],
        "constraints": {}
    }
    
    # 3. Run Recommendation Engine
    recommendations = engine.generate_recommendations(sample_mission)
    
    # 4. Print output
    print("--- RECOMMENDATION RESULTS ---")
    print(f"Products found: {len(recommendations)}\n")
    print(json.dumps(recommendations, indent=2))
