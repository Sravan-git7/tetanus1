# Backend Architecture

This document describes the final backend architecture for the application, reflecting the real pipeline built on top of Supabase (PostgreSQL).

## Overall Architecture
The backend is a robust, modular, service-oriented architecture designed to orchestrate complex user missions into actionable product recommendations, complete with analytical insights and dynamic bundles. It follows strict separation of concerns, utilizing independent intelligent services glued together by a central orchestrator.

## Complete Pipeline
The entire orchestration flow is encapsulated within `MissionService`, proceeding through the following steps:

1. **User Query** 
2. **Gemini Intent Extraction**: Uses LLM to extract structured intent, or safely falls back to deterministic extraction.
3. **Mission Engine**: Processes and normalizes extracted parameters into structured JSON.
4. **Mission Category Mapping**: Resolves raw text into existing production categories.
5. **Candidate Product Retrieval**: Fetches category-matched products. *(Currently via PostgreSQL repositories; to be replaced by Neo4j relationships).*
6. **Recommendation Engine**: Scores and ranks candidate products using deterministic logic (Mission Relevance, Essential Match, Budget, Inventory, Quality).
7. **Semantic Reranker (AI)**: Evaluates the Top 30 products using Gemini to intelligently select and order the Top 10 based on semantic relevance, gracefully falling back to deterministic order if unavailable.
8. **Bundle Service**: Composes cohesive starter kits (bundles) based on top essential items from recommendations.
9. **Analytics Service**: Computes metrics like readiness scores, confidence, inventory health, and dynamic shopping strategies.
10. **Reasoning Engine**: Uses Gemini to digest analytics and bundles to synthesize a natural language explanation and shopping tips.
11. **API Response**: Returns the fully assembled JSON object.

## Current Implementation Status
- **Supabase PostgreSQL**: Fully integrated.
- **Repository Layer**: Complete and live.
- **RecommendationEngine**: Complete and fully functional.
- **Semantic Reranker**: Complete and fully functional.
- **BundleService**: Complete and fully functional.
- **AnalyticsService**: Complete and fully functional.
- **MissionEngine**: Complete and fully functional.
- **ReasoningEngine**: Complete and fully functional.
- **GraphBuilder / GraphEngine**: Complete, builds `graph.json` cache from Supabase.
- **Neo4j Integration**: Currently being implemented by another teammate.
- **Frontend**: Currently under development.

## Dataset Summary
- **Original merged dataset**: ~26,900 products
- **After deduplication**: ~14,700 unique products
- **Current Production Catalog (MVP)**: 150 curated products

*Note: These 150 products are the ONLY production dataset for the hackathon.*

## Category Summary
The production database currently supports the following exact categories:

- **Fashion**: 25 products
- **Electronics**: 25 products
- **Beauty**: 21 products
- **Other**: 19 products
- **Home**: 15 products
- **Groceries**: 15 products
- **Health**: 10 products
- **Sports**: 10 products
- **Office**: 5 products
- **Automotive**: 5 products
- **Home & Kitchen**: 0 products *(Note: Currently empty and should not be relied upon until populated).*

## Repository Layer
Handles all direct database interactions via Supabase PostgreSQL. Acts as the sole source of truth for products, inventory, and categories.

## Recommendation Layer
Scores and ranks products based on:
1. **Essential Product Match**
2. **Mission Relevance**
3. **Knowledge Graph relevance (or category relevance until Neo4j integration is complete)**
4. **Budget Match**
5. **Inventory**
6. **Quality Score**
7. **Rating**
8. **Availability**

*Note: The SemanticReranker applies a final AI-based sort to the top candidates without mutating these base scores.*

## Bundle Layer
After recommendation ranking, the `BundleService` generates:
- Bundle name
- Selected products
- Estimated cost
- Readiness score
- Missing essentials
- Savings (future)

## Analytics Layer
The `AnalyticsService` computes operational insights:
- Confidence score
- Inventory health
- Budget remaining
- Shopping strategy
- Readiness summary
- Essential coverage
*Note: Analytics NEVER changes recommendations. It only evaluates them.*

## Reasoning Layer
Every recommendation should eventually expose why it was selected. The `ReasoningEngine` generates explainability narratives. 
Future explainability fields (Documentation Only):
- Mission Match
- Essential Match
- Budget Fit
- Inventory Status
- Quality Score
- Knowledge Graph Relationship

## Neo4j Future Integration
**Current**: RecommendationEngine retrieves candidate products using PostgreSQL category mappings.

**Future**: Neo4j becomes the relationship engine mapping:
`Mission -> Category -> Product -> Brand -> Inventory -> Similar Products -> Bundles`

Neo4j will enhance retrieval capabilities to be graph-aware. However, `RecommendationEngine` will remain strictly responsible for scoring.

## Scalability
The architecture was originally built processing **26,900 products**, cleaned to **14,700 products**, and then down-sampled to **150 production products** for the MVP. It is designed to scale back to 14,700 products (or significantly larger datasets) without requiring any changes to the backend architecture.

## Current Limitations (MVP)
- Current catalog contains exactly 150 curated products.
- Recommendation quality fundamentally depends on available catalog coverage.
- The `Home & Kitchen` category currently has zero products.
- Some missions may have limited product diversity simply due to the constraints of the MVP dataset size.
- *These are dataset limitations rather than architecture limitations.*

## Mission Architecture Principles
Mission definitions are stored independently from products. Products are associated with missions strictly through mission-category mappings (and future Neo4j relationships). If explicit explicit mappings are unavailable, the `RecommendationEngine` naturally falls back to category-based retrieval.
