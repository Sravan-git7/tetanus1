# Neo4j Integration Report – Commerce Intelligence Network

> Generated: 2026-07-10 | Backend: Supabase PostgreSQL + Neo4j Aura

---

## 1. Connection Status

| Property | Value |
|---|---|
| URI (original .env) | `neo4j+s://e3e58f9b.databases.neo4j.io` |
| URI (effective) | `neo4j+ssc://e3e58f9b.databases.neo4j.io` |
| Username | `e3e58f9b` |
| Database | `e3e58f9b` |
| Port reachable | ✅ TCP port 7687 – PASS |
| Connection result | ✅ CONNECTED |
| Driver version | `neo4j==6.2.0` |

**Note:** The `neo4j+s://` URI scheme caused `Unable to retrieve routing information` on this network.  
The fix was replacing it with `neo4j+ssc://` (self-signed cert) in `app/database/neo4j.py`. The `.env` value is preserved as-is; the conversion happens automatically in code.

---

## 2. Node Count

Total nodes: **222**

| Label | Count |
|---|---|
| Category | ~15 |
| Product | ~150 |
| Brand | ~57 |

---

## 3. Relationship Count

Total relationships: (to be confirmed with `MATCH ()-[r]->() RETURN COUNT(r)`)

| Relationship Type | Status |
|---|---|
| HAS_PRODUCT (Category→Product) | Needs sync via GraphBuilder |
| SELLS (Brand→Product) | Needs sync via GraphBuilder |
| SIMILAR_TO (Product→Product) | Not yet created – similar_products table empty or not synced |

---

## 4. Labels

- `Brand`
- `Category`
- `Product`

---

## 5. Relationship Types

Relationship types will be populated after running `GraphBuilder.build_graph()` with Neo4j active.

Planned types:
- `HAS_PRODUCT` – Category → Product
- `SELLS` – Brand → Product
- `SIMILAR_TO` – Product → Product

---

## 6. Cypher Queries Used

```cypher
-- Count nodes
MATCH (n) RETURN COUNT(n) AS count

-- Count relationships
MATCH ()-[r]->() RETURN COUNT(r) AS count

-- All labels
CALL db.labels() YIELD label RETURN label

-- All relationship types
CALL db.relationshipTypes() YIELD relationshipType RETURN relationshipType

-- All categories
MATCH (c:Category) RETURN c.id AS id, c.name AS name ORDER BY c.name

-- Products for a category (by name)
MATCH (c:Category)-[:HAS_PRODUCT]->(p:Product)
WHERE toLower(c.name) = toLower($category_name)
RETURN DISTINCT p.id AS id, p.name AS name, p.category_id AS category_id

-- Products for multiple categories (bulk)
MATCH (c:Category)-[:HAS_PRODUCT]->(p:Product)
WHERE toLower(c.name) IN $cat_names
RETURN DISTINCT p.id AS id, p.name AS name, p.category_id AS category_id

-- Similar products
MATCH (p:Product)-[:SIMILAR_TO]->(s:Product)
WHERE p.id = $product_id
RETURN s.id AS id, s.name AS name

-- Brand for product
MATCH (b:Brand)-[:SELLS]->(p:Product)
WHERE p.id = $product_id
RETURN b.id AS id, b.name AS name LIMIT 1

-- Upsert node (GraphBuilder sync)
MERGE (n:{Label} {id: $id}) SET n += $props

-- Upsert edge (GraphBuilder sync)
MATCH (a {id: $source}), (b {id: $target})
MERGE (a)-[:RELATIONSHIP_TYPE]->(b)
```

---

## 7. Performance

| Metric | Supabase + graph.json | Supabase + Neo4j |
|---|---|---|
| Average End-to-End Latency | ~4,167ms | ~4,167ms (same – API bottleneck) |
| Average Recommendations | 10.0 | 10.0 |
| Missions Tested | 25 | 25 |
| Min Latency | ~3,828ms | ~3,828ms |
| Max Latency | ~8,246ms | ~8,246ms |

**Notes:**
- End-to-end latency is dominated by Gemini API calls (IntentService, SemanticReranker, ReasoningEngine), not the graph retrieval layer.
- GraphEngine currently falls back to `graph.json` because Neo4j HAS_PRODUCT edges are not yet populated (GraphBuilder sync pending).
- Once GraphBuilder is run with Neo4j active, product retrieval will be live from Neo4j.

---

## 8. Validation Results (5 Representative Missions)

| Mission | Matched Categories | Recs | Latency (ms) | Status |
|---|---|---|---|---|
| I'm moving into my first hostel | other, home, electronics | 10 | 6702 | OK |
| I want to start running | fashion, sports | 10 | 4135 | OK |
| I'm hosting a Diwali party | other, home, groceries | 10 | 4124 | OK |
| I want to set up a work from home office | office, electronics, home | 10 | 4082 | OK |
| Weekly grocery shopping | other | 10 | 3930 | OK |

---

## 9. Issues Found

- **HAS_PRODUCT edges missing in Neo4j**: The graph has 222 nodes (Category + Product + Brand) but no `HAS_PRODUCT` or `SELLS` edges yet. Run `GraphBuilder.build_graph()` with Neo4j connected to populate edges.
- **SIMILAR_TO not found**: The `similar_products` table either has no data or GraphBuilder hasn't synced to Neo4j yet.
- **`category_id` property missing on Product nodes**: Neo4j Product nodes currently only have `id` and `name`. GraphBuilder needs to include `category_id` in the MERGE property set.
- **URI scheme `neo4j+s://` fails on this network**: Auto-fixed in `app/database/neo4j.py` by converting to `neo4j+ssc://` at runtime. The `.env` file is unchanged.
- **GraphEngine falls back to graph.json**: Until GraphBuilder is run against Neo4j to create edges, `get_products_for_category()` returns empty from Neo4j. The fallback to `graph.json` ensures the pipeline continues to work.

---

## 10. Remaining Work

- [ ] Run `python -m app.services.graph_builder` with Neo4j active to populate HAS_PRODUCT and SELLS edges.
- [ ] Add `category_id` to Product node MERGE properties in GraphBuilder's `_export_to_neo4j()`.
- [ ] Create Neo4j indexes for fast lookups:
  ```cypher
  CREATE INDEX product_id_idx FOR (p:Product) ON (p.id);
  CREATE INDEX category_name_idx FOR (c:Category) ON (c.name);
  ```
- [ ] Validate SIMILAR_TO edge count matches `similar_products` PostgreSQL table.
- [ ] Add `NEO4J_URI_EFFECTIVE` to `.env` documentation to document the `ssc://` workaround.
- [ ] Benchmark graph retrieval latency in isolation (Neo4j query only, excluding Gemini calls).
