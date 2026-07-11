import json
from typing import List, Dict, Any, Optional

class MissionEngine:
    """
    Mission Intelligence Layer.
    Receives structured Mission JSON and transforms it into normalized mission data.
    This layer contains NO AI and uses pure deterministic backend logic.
    """

    # Configurable Category Mappings (mapped to actual production Graph categories)
    # Production Categories: Fashion, Electronics, Beauty, Home, Groceries, Health, Sports, Office, Automotive, Other
    CATEGORY_MAPPING = {
        "furniture": ["Home", "Office"],
        "bedroom": ["Home"],
        "kitchen": ["Home", "Groceries"],
        "study": ["Office", "Electronics"],
        "apparel": ["Fashion"],
        "shoes": ["Fashion", "Sports"],
        "decor": ["Home"],
        "lighting": ["Home", "Electronics"],
        "protein": ["Health", "Sports"],
        "hair care": ["Beauty"],
        "cleaning": ["Home"],
        "groceries": ["Groceries"],
        "electronics": ["Electronics"],
        "sportswear": ["Sports", "Fashion"],
        "room organization": ["Home"],
        "health": ["Health"],
        "beauty": ["Beauty"],
        "sports": ["Sports"],
        "office": ["Office"],
        "automotive": ["Automotive"],
        "other": ["Other"],
        "home": ["Home"],
        "fashion": ["Fashion"],
        "gift": ["Home", "Electronics", "Beauty", "Fashion", "Sports", "Other"]
    }

    # Keyword Expansion Dictionary
    KEYWORD_EXPANSION = {
        "hostel": ["student", "college", "room", "dorm", "living"],
        "gym": ["fitness", "workout", "training", "exercise", "sports"]
    }

    def __init__(self):
        pass

    def validate_mission(self, mission_data: Dict[str, Any]) -> None:
        """
        Validates that all essential required fields are present in the JSON.
        'budget' is omitted from strict presence check here, as it defaults to null if missing.
        """
        required_fields = ["mission", "keywords", "categories", "constraints"]
        for field in required_fields:
            if field not in mission_data:
                raise ValueError(f"Missing required field: {field}")

    def validate_budget(self, budget: Any) -> Optional[float]:
        """
        Validates the budget field.
        Defaults to None (null) if missing.
        Raises ValueError if negative.
        """
        if budget is None:
            return None
        
        try:
            budget_val = float(budget)
        except (ValueError, TypeError):
            return None
            
        if budget_val < 0:
            raise ValueError("Budget cannot be negative.")
            
        return budget_val

    def normalize_categories(self, categories: List[str]) -> List[str]:
        """
        Normalizes and expands categories based on predefined mappings.
        Removes duplicates by utilizing a set and returns properly capitalized categories.
        """
        normalized = set()
        for cat in categories:
            cat_lower = cat.lower()
            if cat_lower in self.CATEGORY_MAPPING:
                for c in self.CATEGORY_MAPPING[cat_lower]:
                    normalized.add(c)
            else:
                normalized.add(cat.title())
                
        return list(normalized)

    def expand_keywords(self, keywords: List[str]) -> List[str]:
        """
        Expands keywords based on predefined keyword associations.
        Removes duplicates by utilizing a set.
        """
        expanded = []
        for kw in keywords:
            kw_lower = kw.lower()
            expanded.append(kw_lower)
            if kw_lower in self.KEYWORD_EXPANSION:
                expanded.extend(self.KEYWORD_EXPANSION[kw_lower])
                
        # Remove duplicate keywords
        return list(set(expanded))

    def process_mission(self, mission_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Processes a raw structured Mission JSON and returns a normalized version.
        
        Returns:
            Dict containing normalized mission, budget, keywords, categories, and constraints.
        """
        # 1. Validate required fields
        self.validate_mission(mission_data)

        # 4. Budget validation
        budget = self.validate_budget(mission_data.get("budget"))

        # 2 & 5. Normalize and deduplicate categories
        raw_categories = mission_data.get("categories", [])
        if not isinstance(raw_categories, list):
            raw_categories = [raw_categories]
        normalized_categories = self.normalize_categories(raw_categories)

        # 3 & 6. Expand and deduplicate keywords
        raw_keywords = mission_data.get("keywords", [])
        if not isinstance(raw_keywords, list):
            raw_keywords = [raw_keywords]
        expanded_keywords = self.expand_keywords(raw_keywords)

        # 7. Return normalized Mission object
        return {
            "mission": mission_data.get("mission"),
            "budget": budget,
            "keywords": expanded_keywords,
            "categories": normalized_categories,
            "constraints": mission_data.get("constraints", {})
        }

if __name__ == "__main__":
    # Test case
    raw_mission = {
        "mission": "I'm moving into a hostel next week",
        "budget": 200,
        "keywords": ["hostel", "moving"],
        "categories": ["Home"],
        "constraints": {"timeframe": "1 week"}
    }
    
    engine = MissionEngine()
    print("--- RAW MISSION JSON ---")
    print(json.dumps(raw_mission, indent=2))
    
    try:
        normalized = engine.process_mission(raw_mission)
        print("\n--- NORMALIZED MISSION JSON ---")
        print(json.dumps(normalized, indent=2))
        print("\nSUCCESS: Mission processed and normalized without errors.")
    except Exception as e:
        print(f"\nERROR: {e}")
