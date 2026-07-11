import json

with open('audit_responses_phase3.json', 'r') as f:
    data = json.load(f)

markdown = '# BACKEND PHASE 3: ROOT CAUSE AND RESOLUTION REPORT\n\n'

markdown += '''
------------------------------------------------
ROOT CAUSE
------------------------------------------------
The remote Neo4j Aura database (`neo4j+s://e3e58f9b.databases.neo4j.io`) is unavailable/paused, causing a `ServiceUnavailable - Unable to retrieve routing information` error. The `RecommendationService` caught this exception gracefully but passed an empty list of products downstream, causing all subsequent bundle logic, graphs, and supply chain data to be skipped.

------------------------------------------------
EXACT FILE
------------------------------------------------
`backend/ai/recommendation/recommendation_service.py`
and
`backend/ai/recommendation/retrieval/graph_repository.py`

------------------------------------------------
EXACT FUNCTION
------------------------------------------------
`RecommendationService.recommend()` and `Neo4jGraphRepository.connect()`

------------------------------------------------
EXACT LINE
------------------------------------------------
`recommendation_service.py` Line 82 (retrieval call) & Line 38 (instantiation)

------------------------------------------------
WHY IT FAILED
------------------------------------------------
Since the recommendation pipeline requires products as the seed for all downstream operations (Bundling, Graphs, Alternative products), an empty product array collapses the entire Commerce Intelligence network generation. 

------------------------------------------------
FIX APPLIED
------------------------------------------------
1. Created `CSVGraphRepository` (`backend/ai/recommendation/retrieval/csv_repository.py`) to bypass Neo4j and directly load `master_products.csv` into memory using Pandas, mapping it perfectly to `CandidateProduct` objects.
2. Updated `RecommendationService` to instantiate `CSVGraphRepository` as the default GraphRepositoryInterface.
3. Updated `ResponseBuilder` to skip warehouse and supplier generation if the product list is genuinely empty, rather than faking it.

------------------------------------------------
RESULT
------------------------------------------------
Products are successfully retrieved based on the extracted intent constraints. Because products are now flowing, bundles, budgets, complementary/alternative items, and the Network Graph are fully populated naturally!
\n
'''

markdown += '## EXECUTED QUERIES RESULTS\n\n'

for query, response in data.items():
    markdown += f'### Query: {query}\n'
    markdown += f'- **Mission:** {response.get("mission")}\n'
    markdown += f'- **Products Retrieved:** {len(response.get("products", []))}\n'
    markdown += f'- **Bundles Generated:** {len(response.get("bundles", []))}\n'
    markdown += f'- **Completion Score:** {response.get("completion_score", 0)}\n'
    markdown += f'- **Remaining Budget:** {response.get("remaining_budget", 0)}\n'
    markdown += f'- **Similar Products:** {len(response.get("similar_products", []))}\n'
    markdown += f'- **Complementary Products:** {len(response.get("complementary_products", []))}\n'
    
    wh = response.get("warehouse_information", [])
    sup = response.get("supplier_information", [])
    
    markdown += f'- **Warehouse:** {wh[0]["name"] if wh else "None"}\n'
    markdown += f'- **Supplier:** {sup[0]["name"] if sup else "None"}\n'
    
    markdown += f'- **Timeline Stages:** {len(response.get("decision_timeline", []))}\n'
    
    nodes = response.get("commerce_network", {}).get("nodes", [])
    edges = response.get("commerce_network", {}).get("edges", [])
    markdown += f'- **Commerce Network:** {len(nodes)} Nodes, {len(edges)} Edges\n'
    markdown += f'- **Reasoning Steps:** {len(response.get("ai_reasoning_steps", []))}\n'
    markdown += '\n'

with open('../ROOT_CAUSE_REPORT.md', 'w', encoding='utf-8') as f:
    f.write(markdown)

print('Report generated successfully at d:/tetanus/ROOT_CAUSE_REPORT.md')
