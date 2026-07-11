import os
import pandas as pd
from typing import List, Dict, Any

from backend.ai.recommendation.retrieval.repository import GraphRepositoryInterface
from backend.ai.recommendation.models import CandidateProduct
from backend.ai.recommendation.exceptions import RetrievalError, RepositoryError

class CSVGraphRepository(GraphRepositoryInterface):
    """
    Fallback graph repository using Pandas to load master_products.csv 
    because Neo4j Aura is unreachable.
    """
    def __init__(self, file_path: str = "master_products.csv"):
        # The script is usually run from cin-backend directory or backend
        if not os.path.exists(file_path):
            file_path = os.path.join(os.path.dirname(__file__), "../../../../master_products.csv")
            if not os.path.exists(file_path):
                # Try relative to cwd
                file_path = os.path.abspath(os.path.join(os.getcwd(), "master_products.csv"))
        
        try:
            self.df = pd.read_csv(file_path)
            # Ensure price and quality_score are numeric
            self.df["price"] = pd.to_numeric(self.df["price"], errors="coerce").fillna(0.0)
            if "quality_score" in self.df.columns:
                self.df["quality_score"] = pd.to_numeric(self.df["quality_score"], errors="coerce").fillna(0.0)
            else:
                self.df["quality_score"] = 0.0
            
            if "mrp" in self.df.columns:
                self.df["mrp"] = pd.to_numeric(self.df["mrp"], errors="coerce")
            
            if "rating" in self.df.columns:
                self.df["rating"] = pd.to_numeric(self.df["rating"], errors="coerce")

        except Exception as e:
            raise RepositoryError(f"Failed to load CSV repository: {e}")

    def connect(self):
        pass

    def close(self):
        pass

    def execute_query(self, query: str, parameters: Dict[str, Any] = None) -> Any:
        return []

    def health_check(self) -> Dict[str, Any]:
        return {
            "connected": True,
            "database": "CSV_FALLBACK",
            "latency_ms": 1.0,
            "node_counts": {
                "products": len(self.df),
                "categories": self.df["category"].nunique() if "category" in self.df.columns else 0,
                "brands": self.df["brand"].nunique() if "brand" in self.df.columns else 0
            }
        }

    def _map_row_to_candidate(self, row: pd.Series) -> CandidateProduct:
        return CandidateProduct(
            product_id=str(row.get("product_id")),
            name=str(row.get("name", "Unknown")),
            brand=str(row.get("brand")) if pd.notna(row.get("brand")) else None,
            category=str(row.get("category")) if pd.notna(row.get("category")) else None,
            price=float(row.get("price", 0.0)),
            mrp=float(row.get("mrp")) if pd.notna(row.get("mrp")) else None,
            rating=float(row.get("rating")) if pd.notna(row.get("rating")) else None,
            review_count=int(row.get("review_count")) if pd.notna(row.get("review_count")) else None,
            description=str(row.get("description")) if pd.notna(row.get("description")) else None,
            image_url=str(row.get("image_url")) if pd.notna(row.get("image_url")) else None,
            product_url=str(row.get("product_url")) if pd.notna(row.get("product_url")) else None,
            quality_score=float(row.get("quality_score", 0.0))
        )

    def get_product_by_id(self, product_id: str) -> CandidateProduct:
        match = self.df[self.df["product_id"] == product_id]
        if match.empty:
            raise RetrievalError(f"Product not found: {product_id}")
        return self._map_row_to_candidate(match.iloc[0])

    def get_products_by_categories(self, categories: List[str], limit: int = 100) -> List[CandidateProduct]:
        if not categories:
            return []
        match = self.df[self.df["category"].isin(categories)]
        return [self._map_row_to_candidate(row) for _, row in match.head(limit).iterrows()]

    def get_products_by_brands(self, brands: List[str], limit: int = 100) -> List[CandidateProduct]:
        if not brands:
            return []
        match = self.df[self.df["brand"].isin(brands)]
        return [self._map_row_to_candidate(row) for _, row in match.head(limit).iterrows()]

    def get_products(self, categories: List[str] = None, brands: List[str] = None) -> List[CandidateProduct]:
        mask = pd.Series(True, index=self.df.index)
        if categories:
            mask = mask & self.df["category"].isin(categories)
        if brands:
            mask = mask & self.df["brand"].isin(brands)
        match = self.df[mask]
        return [self._map_row_to_candidate(row) for _, row in match.head(100).iterrows()]

    def search_products(self, keyword: str) -> List[CandidateProduct]:
        if not keyword:
            return []
        # Case insensitive search in name and description
        kw = keyword.lower()
        mask = self.df["name"].str.lower().str.contains(kw, na=False) | self.df["description"].str.lower().str.contains(kw, na=False)
        match = self.df[mask]
        return [self._map_row_to_candidate(row) for _, row in match.head(50).iterrows()]

    def get_product_context(self, product_id: str) -> CandidateProduct:
        return self.get_product_by_id(product_id)

    def get_similar_products(self, product_id: str) -> List[CandidateProduct]:
        return []

    def get_bundle_products(self, bundle_id: str) -> List[CandidateProduct]:
        return []
