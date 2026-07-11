import os
import pandas as pd
from typing import List, Dict, Any, Optional

class KnowledgeService:
    """
    Singleton service that loads CSV datasets into memory for fast querying.
    Provides methods to enrich product and mission data that isn't fully exposed via Neo4j.
    """
    _instance = None
    _initialized = False

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(KnowledgeService, cls).__new__(cls, *args, **kwargs)
        return cls._instance

    def __init__(self, root_dir: str = "."):
        if self._initialized:
            return
            
        # Determine paths. We assume root_dir is cin-backend
        # If running from uvicorn inside cin-backend, current dir is cin-backend
        base_path = root_dir if os.path.exists(os.path.join(root_dir, "inventory.csv")) else ".."
        
        self.inventory_path = os.path.join(base_path, "inventory.csv")
        self.similar_path = os.path.join(base_path, "similar_products.csv")
        self.mission_rel_path = os.path.join(base_path, "mission_relationships.csv")
        self.master_products_path = os.path.join(base_path, "master_products.csv")
        
        self._load_datasets()
        self._initialized = True

    def _load_datasets(self):
        try:
            self.inventory_df = pd.read_csv(self.inventory_path) if os.path.exists(self.inventory_path) else pd.DataFrame()
            self.similar_df = pd.read_csv(self.similar_path) if os.path.exists(self.similar_path) else pd.DataFrame()
            self.mission_rel_df = pd.read_csv(self.mission_rel_path) if os.path.exists(self.mission_rel_path) else pd.DataFrame()
            
            # Ensure proper types for fast lookup
            if not self.inventory_df.empty:
                self.inventory_df.set_index('product_id', inplace=True)
                
        except Exception as e:
            print(f"Warning: Failed to load KnowledgeService datasets: {e}")
            self.inventory_df = pd.DataFrame()
            self.similar_df = pd.DataFrame()
            self.mission_rel_df = pd.DataFrame()

    def get_inventory_status(self, product_id: str) -> Dict[str, Any]:
        """Returns stock count and status for a product."""
        if self.inventory_df.empty or product_id not in self.inventory_df.index:
            return {"stock_count": 0, "status": "UNKNOWN"}
        
        row = self.inventory_df.loc[product_id]
        # In case of duplicate index, take the first
        if isinstance(row, pd.DataFrame):
            row = row.iloc[0]
            
        return {
            "stock_count": int(row.get("stock_count", 0)),
            "status": str(row.get("status", "UNKNOWN"))
        }

    def get_similar_products(self, product_id: str, limit: int = 3) -> List[Dict[str, Any]]:
        """Returns similar product IDs and similarity scores."""
        if self.similar_df.empty:
            return []
            
        similar = self.similar_df[self.similar_df['product_id'] == product_id]
        if similar.empty:
            return []
            
        similar = similar.sort_values(by='similarity_score', ascending=False).head(limit)
        return [
            {
                "product_id": str(row['similar_product_id']),
                "similarity_score": float(row['similarity_score'])
            }
            for _, row in similar.iterrows()
        ]

    def get_related_missions(self, mission_name: str) -> List[Dict[str, Any]]:
        """Returns related missions based on mission_relationships.csv"""
        if self.mission_rel_df.empty:
            return []
            
        related = self.mission_rel_df[
            (self.mission_rel_df['Mission A'] == mission_name) | 
            (self.mission_rel_df['Mission B'] == mission_name)
        ]
        
        res = []
        for _, row in related.iterrows():
            other = row['Mission B'] if row['Mission A'] == mission_name else row['Mission A']
            res.append({
                "mission": str(other),
                "relationship_type": str(row['Relationship']),
                "score": float(row['Relationship Score']),
                "reason": str(row['Reason'])
            })
        return res
