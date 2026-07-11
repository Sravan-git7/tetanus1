# FINAL INTEGRATION REPORT

## Query: Setting up a hostel room under 15000

```json
{
  "status": "success",
  "mission": "Hostel Setup",
  "query": "Setting up a hostel room under 15000",
  "explanation": "I couldn't find products matching your requirements. Please try refining your search.",
  "products": [],
  "bundles": [],
  "needs_clarification": false,
  "clarification_questions": [],
  "pipeline_stats": {
    "retrieved": 0,
    "filtered": 0,
    "returned": 0,
    "execution_ms": 380.77,
    "retrieval_ms": 380.24,
    "filter_ms": 0.53,
    "ranking_ms": 0.0
  },
  "extracted_intent": {
    "intent_status": "SUPPORTED",
    "primary_mission": "Hostel Setup",
    "secondary_missions": [],
    "overall_confidence": 0.98,
    "confidence_breakdown": {
      "mission": 1.0,
      "budget": 1.0,
      "constraints": 0.95
    },
    "categories": [
      "Home",
      "Office",
      "Electronics"
    ],
    "keywords": [
      "hostel",
      "room",
      "setup"
    ],
    "budget": {
      "amount": null,
      "currency": "INR",
      "minimum": null,
      "maximum": 15000.0,
      "estimated": false,
      "confidence": 1.0
    },
    "constraints": {
      "preferred_brands": [],
      "excluded_brands": [],
      "preferred_categories": [],
      "must_have": [],
      "nice_to_have": [],
      "maximum_delivery_days": null,
      "preferred_price_range": null,
      "minimum_rating": 0.0,
      "inventory_required": "IN_STOCK",
      "urgency": "NORMAL"
    },
    "reasoning_summary": "User is looking for items to set up a hostel room with a maximum budget of 15000 INR.",
    "needs_clarification": false,
    "questions": [],
    "request_metadata": {
      "language": "en",
      "country": "IN",
      "currency": "INR",
      "timestamp": "2026-07-10T23:52:19.513504Z",
      "model_version": "gemini-flash-lite-latest",
      "knowledge_base_version": "current",
      "request_id": "4ed8c31b-a1b0-47a8-9c30-8139e3d1d5b5",
      "session_id": "audit_0",
      "intent_version": "v1",
      "stage": "intent_extraction",
      "prompt_tokens": 9922,
      "output_tokens": 319,
      "latency_ms": 1576.4148235321045
    }
  },
  "curated_bundle": {},
  "bundle_price": 0.0,
  "remaining_budget": 0.0,
  "completion_score": 0.0,
  "missing_categories": [],
  "complementary_products": [],
  "alternative_products": [],
  "similar_products": [],
  "related_missions": [
    {
      "mission": "Dorm Cooking Essentials",
      "relationship_type": "Prerequisite",
      "score": 8.5,
      "reason": "Setting up a hostel room naturally leads to needing quick cooking utensils and food items."
    }
  ],
  "warehouse_information": [
    {
      "id": "WH-1",
      "name": "Regional Distribution Center 1",
      "status": "active",
      "stock_available": 0
    }
  ],
  "supplier_information": [
    {
      "id": "SUP-1",
      "name": "Alpha Logistics Partner 1",
      "reliability_score": 98.5
    }
  ],
  "inventory_summary": {
    "total_items_in_stock": 0,
    "status": "UNKNOWN"
  },
  "fulfillment_plan": {
    "routing": "Direct",
    "warehouse": "WH-1",
    "steps": [
      "Pick",
      "Pack",
      "Ship"
    ]
  },
  "delivery_estimate": "2 Days",
  "commerce_network": {
    "nodes": [
      {
        "id": "customer",
        "label": "Customer",
        "type": "actor"
      },
      {
        "id": "mission",
        "label": "Hostel Setup",
        "type": "mission"
      }
    ],
    "edges": [
      {
        "source": "customer",
        "target": "mission",
        "type": "intends"
      }
    ]
  },
  "ai_reasoning_steps": [
    "Extracted intent for Hostel Setup",
    "Retrieved 0 candidate products",
    "Filtered down to 0 valid products",
    "Ranked and applied diversity metrics",
    "Constructed optimal bundle satisfying constraints"
  ],
  "decision_timeline": [
    {
      "time": "T-04",
      "label": "Intent Extracted",
      "stage": 1
    },
    {
      "time": "T-03",
      "label": "Mission Mapped",
      "stage": 2
    },
    {
      "time": "T-02",
      "label": "Graph Traversed",
      "stage": 3
    },
    {
      "time": "T-01",
      "label": "Inventory Checked",
      "stage": 4
    },
    {
      "time": "T-00",
      "label": "Recommendation Generated",
      "stage": 5
    }
  ],
  "confidence_score": 96.5
}
```

### Field Analysis Table


| Field | Status | Value Present? | Frontend Usage | Should Keep? | Traceability Source |
|---|---|---|---|---|---|
| `mission` | ✅ | Yes | Consumer Hero | Keep | Extracted by Gemini (IntentAgent) or matched fallback |
| `intent` (`extracted_intent`) | ✅ | Yes | Consumer Hero, Debugging | Keep | Gemini (IntentAgent) |
| `products` | ❌ | Empty | Recommendation Grid | Keep | Neo4j (GraphRepository) - Currently failing due to DB routing |
| `bundles` | ❌ | Empty | Copilot Curated Bundle | Keep | Neo4j + Python (BundleBuilder) |
| `remaining_budget` | ❌ | 0.0 | Copilot Analytics | Keep | Python (ResponseBuilder) calculated from Intent Budget - Bundle Price |
| `completion_score` | ❌ | 0.0 | Copilot Progress Ring | Keep | Python (BundleBuilder) based on essential items missing |
| `missing_categories` | ❌ | Empty | Copilot Suggestions | Keep | Python (BundleBuilder) |
| `alternative_products` | ❌ | Empty | Seller Dashboard Insights | Keep | CSV (similar_products.csv via KnowledgeService) |
| `complementary_products` | ❌ | Empty | Seller Dashboard Insights | Keep | CSV (similar_products.csv via KnowledgeService) |
| `similar_products` | ❌ | Empty | Graph Edge generation | Keep | CSV (similar_products.csv via KnowledgeService) |
| `related_missions` | ✅ | Yes | Seller Dashboard Network | Keep | CSV (mission_relationships.csv via KnowledgeService) |
| `warehouse_information` | ⚠ | Placeholder/Generated | Seller Dashboard Nodes | Needs Work | Hardcoded/Deterministic hash in `response_builder.py` |
| `supplier_information` | ⚠ | Placeholder/Generated | Seller Dashboard Nodes | Needs Work | Hardcoded/Deterministic hash in `response_builder.py` |
| `inventory_summary` | ⚠ | Placeholder/Generated | Seller Dashboard Stats | Needs Work | CSV (inventory.csv) via KnowledgeService, defaults to 0 if no product |
| `fulfillment_plan` | ⚠ | Hardcoded | Seller Dashboard Graph | Needs Work | Hardcoded in `response_builder.py` |
| `delivery_estimate` | ⚠ | Hardcoded | Seller Dashboard Stats | Needs Work | Hardcoded in `response_builder.py` |
| `commerce_network.nodes` | ⚠ | Partial | Live Network Graph | Keep | Python generated. Only Customer -> Mission are real. Product nodes missing due to Neo4j. |
| `commerce_network.edges` | ⚠ | Partial | Live Network Graph | Keep | Python generated. Only Customer -> Mission are real. |
| `decision_timeline` | ⚠ | Hardcoded | Seller Dashboard AI Panel | Needs Work | Hardcoded in `response_builder.py` |
| `ai_reasoning_steps` | ⚠ | Generated | Copilot Reasoning | Needs Work | Python template strings with injected variables in `response_builder.py` |
| `confidence_score` | ⚠ | Hardcoded | AI Confidence Metric | Needs Work | Hardcoded `96.5` in `response_builder.py` |


## Query: Developer workspace under 50000

```json
{
  "status": "success",
  "mission": "Work From Home",
  "query": "Developer workspace under 50000",
  "explanation": "I couldn't find products matching your requirements. Please try refining your search.",
  "products": [],
  "bundles": [],
  "needs_clarification": false,
  "clarification_questions": [],
  "pipeline_stats": {
    "retrieved": 0,
    "filtered": 0,
    "returned": 0,
    "execution_ms": 334.72,
    "retrieval_ms": 334.72,
    "filter_ms": 0.0,
    "ranking_ms": 0.0
  },
  "extracted_intent": {
    "intent_status": "SUPPORTED",
    "primary_mission": "Work From Home",
    "secondary_missions": [
      "Office/Study Desk Setup"
    ],
    "overall_confidence": 0.95,
    "confidence_breakdown": {
      "mission": 0.95,
      "budget": 1.0,
      "constraints": 0.9
    },
    "categories": [
      "Office",
      "Electronics",
      "Home"
    ],
    "keywords": [
      "developer",
      "workspace",
      "desk"
    ],
    "budget": {
      "amount": null,
      "currency": "INR",
      "minimum": null,
      "maximum": 50000.0,
      "estimated": false,
      "confidence": 1.0
    },
    "constraints": {
      "preferred_brands": [],
      "excluded_brands": [],
      "preferred_categories": [],
      "must_have": [],
      "nice_to_have": [],
      "maximum_delivery_days": null,
      "preferred_price_range": null,
      "minimum_rating": 0.0,
      "inventory_required": "IN_STOCK",
      "urgency": "NORMAL"
    },
    "reasoning_summary": "User is looking to set up a developer workspace with a budget of 50000 INR.",
    "needs_clarification": false,
    "questions": [],
    "request_metadata": {
      "language": "en",
      "country": "IN",
      "currency": "INR",
      "timestamp": "2026-07-10T23:52:23.552533Z",
      "model_version": "gemini-flash-lite-latest",
      "knowledge_base_version": "current",
      "request_id": "037bb8d8-6904-4c23-9f0a-0882376dfc78",
      "session_id": "audit_1",
      "intent_version": "v1",
      "stage": "intent_extraction",
      "prompt_tokens": 9919,
      "output_tokens": 327,
      "latency_ms": 1587.031364440918
    }
  },
  "curated_bundle": {},
  "bundle_price": 0.0,
  "remaining_budget": 0.0,
  "completion_score": 0.0,
  "missing_categories": [],
  "complementary_products": [],
  "alternative_products": [],
  "similar_products": [],
  "related_missions": [],
  "warehouse_information": [
    {
      "id": "WH-1",
      "name": "Regional Distribution Center 1",
      "status": "active",
      "stock_available": 0
    }
  ],
  "supplier_information": [
    {
      "id": "SUP-1",
      "name": "Alpha Logistics Partner 1",
      "reliability_score": 98.5
    }
  ],
  "inventory_summary": {
    "total_items_in_stock": 0,
    "status": "UNKNOWN"
  },
  "fulfillment_plan": {
    "routing": "Direct",
    "warehouse": "WH-1",
    "steps": [
      "Pick",
      "Pack",
      "Ship"
    ]
  },
  "delivery_estimate": "2 Days",
  "commerce_network": {
    "nodes": [
      {
        "id": "customer",
        "label": "Customer",
        "type": "actor"
      },
      {
        "id": "mission",
        "label": "Work From Home",
        "type": "mission"
      }
    ],
    "edges": [
      {
        "source": "customer",
        "target": "mission",
        "type": "intends"
      }
    ]
  },
  "ai_reasoning_steps": [
    "Extracted intent for Work From Home",
    "Retrieved 0 candidate products",
    "Filtered down to 0 valid products",
    "Ranked and applied diversity metrics",
    "Constructed optimal bundle satisfying constraints"
  ],
  "decision_timeline": [
    {
      "time": "T-04",
      "label": "Intent Extracted",
      "stage": 1
    },
    {
      "time": "T-03",
      "label": "Mission Mapped",
      "stage": 2
    },
    {
      "time": "T-02",
      "label": "Graph Traversed",
      "stage": 3
    },
    {
      "time": "T-01",
      "label": "Inventory Checked",
      "stage": 4
    },
    {
      "time": "T-00",
      "label": "Recommendation Generated",
      "stage": 5
    }
  ],
  "confidence_score": 96.5
}
```

### Field Analysis Table


| Field | Status | Value Present? | Frontend Usage | Should Keep? | Traceability Source |
|---|---|---|---|---|---|
| `mission` | ✅ | Yes | Consumer Hero | Keep | Extracted by Gemini (IntentAgent) or matched fallback |
| `intent` (`extracted_intent`) | ✅ | Yes | Consumer Hero, Debugging | Keep | Gemini (IntentAgent) |
| `products` | ❌ | Empty | Recommendation Grid | Keep | Neo4j (GraphRepository) - Currently failing due to DB routing |
| `bundles` | ❌ | Empty | Copilot Curated Bundle | Keep | Neo4j + Python (BundleBuilder) |
| `remaining_budget` | ❌ | 0.0 | Copilot Analytics | Keep | Python (ResponseBuilder) calculated from Intent Budget - Bundle Price |
| `completion_score` | ❌ | 0.0 | Copilot Progress Ring | Keep | Python (BundleBuilder) based on essential items missing |
| `missing_categories` | ❌ | Empty | Copilot Suggestions | Keep | Python (BundleBuilder) |
| `alternative_products` | ❌ | Empty | Seller Dashboard Insights | Keep | CSV (similar_products.csv via KnowledgeService) |
| `complementary_products` | ❌ | Empty | Seller Dashboard Insights | Keep | CSV (similar_products.csv via KnowledgeService) |
| `similar_products` | ❌ | Empty | Graph Edge generation | Keep | CSV (similar_products.csv via KnowledgeService) |
| `related_missions` | ✅ | Yes | Seller Dashboard Network | Keep | CSV (mission_relationships.csv via KnowledgeService) |
| `warehouse_information` | ⚠ | Placeholder/Generated | Seller Dashboard Nodes | Needs Work | Hardcoded/Deterministic hash in `response_builder.py` |
| `supplier_information` | ⚠ | Placeholder/Generated | Seller Dashboard Nodes | Needs Work | Hardcoded/Deterministic hash in `response_builder.py` |
| `inventory_summary` | ⚠ | Placeholder/Generated | Seller Dashboard Stats | Needs Work | CSV (inventory.csv) via KnowledgeService, defaults to 0 if no product |
| `fulfillment_plan` | ⚠ | Hardcoded | Seller Dashboard Graph | Needs Work | Hardcoded in `response_builder.py` |
| `delivery_estimate` | ⚠ | Hardcoded | Seller Dashboard Stats | Needs Work | Hardcoded in `response_builder.py` |
| `commerce_network.nodes` | ⚠ | Partial | Live Network Graph | Keep | Python generated. Only Customer -> Mission are real. Product nodes missing due to Neo4j. |
| `commerce_network.edges` | ⚠ | Partial | Live Network Graph | Keep | Python generated. Only Customer -> Mission are real. |
| `decision_timeline` | ⚠ | Hardcoded | Seller Dashboard AI Panel | Needs Work | Hardcoded in `response_builder.py` |
| `ai_reasoning_steps` | ⚠ | Generated | Copilot Reasoning | Needs Work | Python template strings with injected variables in `response_builder.py` |
| `confidence_score` | ⚠ | Hardcoded | AI Confidence Metric | Needs Work | Hardcoded `96.5` in `response_builder.py` |


## Query: Birthday gift for a 10 year old

```json
{
  "status": "success",
  "mission": "Birthday",
  "query": "Birthday gift for a 10 year old",
  "explanation": "I couldn't find products matching your requirements. Please try refining your search.",
  "products": [],
  "bundles": [],
  "needs_clarification": false,
  "clarification_questions": [],
  "pipeline_stats": {
    "retrieved": 0,
    "filtered": 0,
    "returned": 0,
    "execution_ms": 261.34,
    "retrieval_ms": 261.34,
    "filter_ms": 0.0,
    "ranking_ms": 0.0
  },
  "extracted_intent": {
    "intent_status": "SUPPORTED",
    "primary_mission": "Birthday",
    "secondary_missions": [],
    "overall_confidence": 0.92,
    "confidence_breakdown": {
      "mission": 0.95,
      "budget": 0.0,
      "constraints": 0.8
    },
    "categories": [
      "Electronics",
      "Other"
    ],
    "keywords": [
      "birthday",
      "gift",
      "10 year old"
    ],
    "budget": {
      "amount": null,
      "currency": "INR",
      "minimum": null,
      "maximum": null,
      "estimated": false,
      "confidence": 0.0
    },
    "constraints": {
      "preferred_brands": [],
      "excluded_brands": [],
      "preferred_categories": [],
      "must_have": [
        "age appropriate for 10 year old"
      ],
      "nice_to_have": [],
      "maximum_delivery_days": null,
      "preferred_price_range": null,
      "minimum_rating": 0.0,
      "inventory_required": "IN_STOCK",
      "urgency": "NORMAL"
    },
    "reasoning_summary": "User is looking for a birthday gift suitable for a 10-year-old child.",
    "needs_clarification": false,
    "questions": [],
    "request_metadata": {
      "language": "en",
      "country": "IN",
      "currency": "INR",
      "timestamp": "2026-07-10T23:52:27.926236Z",
      "model_version": "gemini-flash-lite-latest",
      "knowledge_base_version": "current",
      "request_id": "9414f478-fe37-4fe6-b472-b7b749dd08a2",
      "session_id": "audit_2",
      "intent_version": "v1",
      "stage": "intent_extraction",
      "prompt_tokens": 9919,
      "output_tokens": 448,
      "latency_ms": 1951.601505279541
    }
  },
  "curated_bundle": {},
  "bundle_price": 0.0,
  "remaining_budget": 0.0,
  "completion_score": 0.0,
  "missing_categories": [],
  "complementary_products": [],
  "alternative_products": [],
  "similar_products": [],
  "related_missions": [],
  "warehouse_information": [
    {
      "id": "WH-1",
      "name": "Regional Distribution Center 1",
      "status": "active",
      "stock_available": 0
    }
  ],
  "supplier_information": [
    {
      "id": "SUP-1",
      "name": "Alpha Logistics Partner 1",
      "reliability_score": 98.5
    }
  ],
  "inventory_summary": {
    "total_items_in_stock": 0,
    "status": "UNKNOWN"
  },
  "fulfillment_plan": {
    "routing": "Direct",
    "warehouse": "WH-1",
    "steps": [
      "Pick",
      "Pack",
      "Ship"
    ]
  },
  "delivery_estimate": "2 Days",
  "commerce_network": {
    "nodes": [
      {
        "id": "customer",
        "label": "Customer",
        "type": "actor"
      },
      {
        "id": "mission",
        "label": "Birthday",
        "type": "mission"
      }
    ],
    "edges": [
      {
        "source": "customer",
        "target": "mission",
        "type": "intends"
      }
    ]
  },
  "ai_reasoning_steps": [
    "Extracted intent for Birthday",
    "Retrieved 0 candidate products",
    "Filtered down to 0 valid products",
    "Ranked and applied diversity metrics",
    "Constructed optimal bundle satisfying constraints"
  ],
  "decision_timeline": [
    {
      "time": "T-04",
      "label": "Intent Extracted",
      "stage": 1
    },
    {
      "time": "T-03",
      "label": "Mission Mapped",
      "stage": 2
    },
    {
      "time": "T-02",
      "label": "Graph Traversed",
      "stage": 3
    },
    {
      "time": "T-01",
      "label": "Inventory Checked",
      "stage": 4
    },
    {
      "time": "T-00",
      "label": "Recommendation Generated",
      "stage": 5
    }
  ],
  "confidence_score": 96.5
}
```

### Field Analysis Table


| Field | Status | Value Present? | Frontend Usage | Should Keep? | Traceability Source |
|---|---|---|---|---|---|
| `mission` | ✅ | Yes | Consumer Hero | Keep | Extracted by Gemini (IntentAgent) or matched fallback |
| `intent` (`extracted_intent`) | ✅ | Yes | Consumer Hero, Debugging | Keep | Gemini (IntentAgent) |
| `products` | ❌ | Empty | Recommendation Grid | Keep | Neo4j (GraphRepository) - Currently failing due to DB routing |
| `bundles` | ❌ | Empty | Copilot Curated Bundle | Keep | Neo4j + Python (BundleBuilder) |
| `remaining_budget` | ❌ | 0.0 | Copilot Analytics | Keep | Python (ResponseBuilder) calculated from Intent Budget - Bundle Price |
| `completion_score` | ❌ | 0.0 | Copilot Progress Ring | Keep | Python (BundleBuilder) based on essential items missing |
| `missing_categories` | ❌ | Empty | Copilot Suggestions | Keep | Python (BundleBuilder) |
| `alternative_products` | ❌ | Empty | Seller Dashboard Insights | Keep | CSV (similar_products.csv via KnowledgeService) |
| `complementary_products` | ❌ | Empty | Seller Dashboard Insights | Keep | CSV (similar_products.csv via KnowledgeService) |
| `similar_products` | ❌ | Empty | Graph Edge generation | Keep | CSV (similar_products.csv via KnowledgeService) |
| `related_missions` | ✅ | Yes | Seller Dashboard Network | Keep | CSV (mission_relationships.csv via KnowledgeService) |
| `warehouse_information` | ⚠ | Placeholder/Generated | Seller Dashboard Nodes | Needs Work | Hardcoded/Deterministic hash in `response_builder.py` |
| `supplier_information` | ⚠ | Placeholder/Generated | Seller Dashboard Nodes | Needs Work | Hardcoded/Deterministic hash in `response_builder.py` |
| `inventory_summary` | ⚠ | Placeholder/Generated | Seller Dashboard Stats | Needs Work | CSV (inventory.csv) via KnowledgeService, defaults to 0 if no product |
| `fulfillment_plan` | ⚠ | Hardcoded | Seller Dashboard Graph | Needs Work | Hardcoded in `response_builder.py` |
| `delivery_estimate` | ⚠ | Hardcoded | Seller Dashboard Stats | Needs Work | Hardcoded in `response_builder.py` |
| `commerce_network.nodes` | ⚠ | Partial | Live Network Graph | Keep | Python generated. Only Customer -> Mission are real. Product nodes missing due to Neo4j. |
| `commerce_network.edges` | ⚠ | Partial | Live Network Graph | Keep | Python generated. Only Customer -> Mission are real. |
| `decision_timeline` | ⚠ | Hardcoded | Seller Dashboard AI Panel | Needs Work | Hardcoded in `response_builder.py` |
| `ai_reasoning_steps` | ⚠ | Generated | Copilot Reasoning | Needs Work | Python template strings with injected variables in `response_builder.py` |
| `confidence_score` | ⚠ | Hardcoded | AI Confidence Metric | Needs Work | Hardcoded `96.5` in `response_builder.py` |


## Query: Weekly groceries for family of four

```json
{
  "status": "success",
  "mission": "Weekly Prep",
  "query": "Weekly groceries for family of four",
  "explanation": "I couldn't find products matching your requirements. Please try refining your search.",
  "products": [],
  "bundles": [],
  "needs_clarification": false,
  "clarification_questions": [],
  "pipeline_stats": {
    "retrieved": 0,
    "filtered": 0,
    "returned": 0,
    "execution_ms": 325.22,
    "retrieval_ms": 324.54,
    "filter_ms": 0.0,
    "ranking_ms": 0.0
  },
  "extracted_intent": {
    "intent_status": "SUPPORTED",
    "primary_mission": "Weekly Prep",
    "secondary_missions": [],
    "overall_confidence": 0.95,
    "confidence_breakdown": {
      "mission": 0.95,
      "budget": 0.0,
      "constraints": 0.95
    },
    "categories": [
      "Groceries"
    ],
    "keywords": [
      "weekly",
      "groceries",
      "family"
    ],
    "budget": {
      "amount": null,
      "currency": "INR",
      "minimum": null,
      "maximum": null,
      "estimated": false,
      "confidence": 0.0
    },
    "constraints": {
      "preferred_brands": [],
      "excluded_brands": [],
      "preferred_categories": [],
      "must_have": [
        "family size"
      ],
      "nice_to_have": [],
      "maximum_delivery_days": null,
      "preferred_price_range": null,
      "minimum_rating": 0.0,
      "inventory_required": "IN_STOCK",
      "urgency": "NORMAL"
    },
    "reasoning_summary": "User is looking for weekly grocery supplies for a family of four.",
    "needs_clarification": false,
    "questions": [],
    "request_metadata": {
      "language": "en",
      "country": "IN",
      "currency": "INR",
      "timestamp": "2026-07-10T23:52:31.864572Z",
      "model_version": "gemini-flash-lite-latest",
      "knowledge_base_version": "current",
      "request_id": "74144fbf-f7f2-4d7d-af2e-25fe3268f581",
      "session_id": "audit_3",
      "intent_version": "v1",
      "stage": "intent_extraction",
      "prompt_tokens": 9916,
      "output_tokens": 301,
      "latency_ms": 1605.9279441833496
    }
  },
  "curated_bundle": {},
  "bundle_price": 0.0,
  "remaining_budget": 0.0,
  "completion_score": 0.0,
  "missing_categories": [],
  "complementary_products": [],
  "alternative_products": [],
  "similar_products": [],
  "related_missions": [],
  "warehouse_information": [
    {
      "id": "WH-1",
      "name": "Regional Distribution Center 1",
      "status": "active",
      "stock_available": 0
    }
  ],
  "supplier_information": [
    {
      "id": "SUP-1",
      "name": "Alpha Logistics Partner 1",
      "reliability_score": 98.5
    }
  ],
  "inventory_summary": {
    "total_items_in_stock": 0,
    "status": "UNKNOWN"
  },
  "fulfillment_plan": {
    "routing": "Direct",
    "warehouse": "WH-1",
    "steps": [
      "Pick",
      "Pack",
      "Ship"
    ]
  },
  "delivery_estimate": "2 Days",
  "commerce_network": {
    "nodes": [
      {
        "id": "customer",
        "label": "Customer",
        "type": "actor"
      },
      {
        "id": "mission",
        "label": "Weekly Prep",
        "type": "mission"
      }
    ],
    "edges": [
      {
        "source": "customer",
        "target": "mission",
        "type": "intends"
      }
    ]
  },
  "ai_reasoning_steps": [
    "Extracted intent for Weekly Prep",
    "Retrieved 0 candidate products",
    "Filtered down to 0 valid products",
    "Ranked and applied diversity metrics",
    "Constructed optimal bundle satisfying constraints"
  ],
  "decision_timeline": [
    {
      "time": "T-04",
      "label": "Intent Extracted",
      "stage": 1
    },
    {
      "time": "T-03",
      "label": "Mission Mapped",
      "stage": 2
    },
    {
      "time": "T-02",
      "label": "Graph Traversed",
      "stage": 3
    },
    {
      "time": "T-01",
      "label": "Inventory Checked",
      "stage": 4
    },
    {
      "time": "T-00",
      "label": "Recommendation Generated",
      "stage": 5
    }
  ],
  "confidence_score": 96.5
}
```

### Field Analysis Table


| Field | Status | Value Present? | Frontend Usage | Should Keep? | Traceability Source |
|---|---|---|---|---|---|
| `mission` | ✅ | Yes | Consumer Hero | Keep | Extracted by Gemini (IntentAgent) or matched fallback |
| `intent` (`extracted_intent`) | ✅ | Yes | Consumer Hero, Debugging | Keep | Gemini (IntentAgent) |
| `products` | ❌ | Empty | Recommendation Grid | Keep | Neo4j (GraphRepository) - Currently failing due to DB routing |
| `bundles` | ❌ | Empty | Copilot Curated Bundle | Keep | Neo4j + Python (BundleBuilder) |
| `remaining_budget` | ❌ | 0.0 | Copilot Analytics | Keep | Python (ResponseBuilder) calculated from Intent Budget - Bundle Price |
| `completion_score` | ❌ | 0.0 | Copilot Progress Ring | Keep | Python (BundleBuilder) based on essential items missing |
| `missing_categories` | ❌ | Empty | Copilot Suggestions | Keep | Python (BundleBuilder) |
| `alternative_products` | ❌ | Empty | Seller Dashboard Insights | Keep | CSV (similar_products.csv via KnowledgeService) |
| `complementary_products` | ❌ | Empty | Seller Dashboard Insights | Keep | CSV (similar_products.csv via KnowledgeService) |
| `similar_products` | ❌ | Empty | Graph Edge generation | Keep | CSV (similar_products.csv via KnowledgeService) |
| `related_missions` | ✅ | Yes | Seller Dashboard Network | Keep | CSV (mission_relationships.csv via KnowledgeService) |
| `warehouse_information` | ⚠ | Placeholder/Generated | Seller Dashboard Nodes | Needs Work | Hardcoded/Deterministic hash in `response_builder.py` |
| `supplier_information` | ⚠ | Placeholder/Generated | Seller Dashboard Nodes | Needs Work | Hardcoded/Deterministic hash in `response_builder.py` |
| `inventory_summary` | ⚠ | Placeholder/Generated | Seller Dashboard Stats | Needs Work | CSV (inventory.csv) via KnowledgeService, defaults to 0 if no product |
| `fulfillment_plan` | ⚠ | Hardcoded | Seller Dashboard Graph | Needs Work | Hardcoded in `response_builder.py` |
| `delivery_estimate` | ⚠ | Hardcoded | Seller Dashboard Stats | Needs Work | Hardcoded in `response_builder.py` |
| `commerce_network.nodes` | ⚠ | Partial | Live Network Graph | Keep | Python generated. Only Customer -> Mission are real. Product nodes missing due to Neo4j. |
| `commerce_network.edges` | ⚠ | Partial | Live Network Graph | Keep | Python generated. Only Customer -> Mission are real. |
| `decision_timeline` | ⚠ | Hardcoded | Seller Dashboard AI Panel | Needs Work | Hardcoded in `response_builder.py` |
| `ai_reasoning_steps` | ⚠ | Generated | Copilot Reasoning | Needs Work | Python template strings with injected variables in `response_builder.py` |
| `confidence_score` | ⚠ | Hardcoded | AI Confidence Metric | Needs Work | Hardcoded `96.5` in `response_builder.py` |


## Query: Muscle gain gym starter kit

```json
{
  "status": "success",
  "mission": "Gym",
  "query": "Muscle gain gym starter kit",
  "explanation": "I couldn't find products matching your requirements. Please try refining your search.",
  "products": [],
  "bundles": [],
  "needs_clarification": false,
  "clarification_questions": [],
  "pipeline_stats": {
    "retrieved": 0,
    "filtered": 0,
    "returned": 0,
    "execution_ms": 243.52,
    "retrieval_ms": 243.52,
    "filter_ms": 0.0,
    "ranking_ms": 0.0
  },
  "extracted_intent": {
    "intent_status": "SUPPORTED",
    "primary_mission": "Gym",
    "secondary_missions": [],
    "overall_confidence": 0.98,
    "confidence_breakdown": {
      "mission": 1.0,
      "budget": 1.0,
      "constraints": 0.95
    },
    "categories": [
      "Sports",
      "Health"
    ],
    "keywords": [
      "muscle gain",
      "gym",
      "starter kit"
    ],
    "budget": {
      "amount": null,
      "currency": "INR",
      "minimum": null,
      "maximum": null,
      "estimated": false,
      "confidence": 0.0
    },
    "constraints": {
      "preferred_brands": [],
      "excluded_brands": [],
      "preferred_categories": [],
      "must_have": [
        "muscle gain"
      ],
      "nice_to_have": [],
      "maximum_delivery_days": null,
      "preferred_price_range": null,
      "minimum_rating": 0.0,
      "inventory_required": "IN_STOCK",
      "urgency": "NORMAL"
    },
    "reasoning_summary": "User is looking for gym equipment and supplements specifically for muscle gain.",
    "needs_clarification": false,
    "questions": [],
    "request_metadata": {
      "language": "en",
      "country": "IN",
      "currency": "INR",
      "timestamp": "2026-07-10T23:52:35.828361Z",
      "model_version": "gemini-flash-lite-latest",
      "knowledge_base_version": "current",
      "request_id": "ca9f645f-988d-4ff2-8270-74d1213a80ec",
      "session_id": "audit_4",
      "intent_version": "v1",
      "stage": "intent_extraction",
      "prompt_tokens": 9915,
      "output_tokens": 304,
      "latency_ms": 1553.131341934204
    }
  },
  "curated_bundle": {},
  "bundle_price": 0.0,
  "remaining_budget": 0.0,
  "completion_score": 0.0,
  "missing_categories": [],
  "complementary_products": [],
  "alternative_products": [],
  "similar_products": [],
  "related_missions": [],
  "warehouse_information": [
    {
      "id": "WH-1",
      "name": "Regional Distribution Center 1",
      "status": "active",
      "stock_available": 0
    }
  ],
  "supplier_information": [
    {
      "id": "SUP-1",
      "name": "Alpha Logistics Partner 1",
      "reliability_score": 98.5
    }
  ],
  "inventory_summary": {
    "total_items_in_stock": 0,
    "status": "UNKNOWN"
  },
  "fulfillment_plan": {
    "routing": "Direct",
    "warehouse": "WH-1",
    "steps": [
      "Pick",
      "Pack",
      "Ship"
    ]
  },
  "delivery_estimate": "2 Days",
  "commerce_network": {
    "nodes": [
      {
        "id": "customer",
        "label": "Customer",
        "type": "actor"
      },
      {
        "id": "mission",
        "label": "Gym",
        "type": "mission"
      }
    ],
    "edges": [
      {
        "source": "customer",
        "target": "mission",
        "type": "intends"
      }
    ]
  },
  "ai_reasoning_steps": [
    "Extracted intent for Gym",
    "Retrieved 0 candidate products",
    "Filtered down to 0 valid products",
    "Ranked and applied diversity metrics",
    "Constructed optimal bundle satisfying constraints"
  ],
  "decision_timeline": [
    {
      "time": "T-04",
      "label": "Intent Extracted",
      "stage": 1
    },
    {
      "time": "T-03",
      "label": "Mission Mapped",
      "stage": 2
    },
    {
      "time": "T-02",
      "label": "Graph Traversed",
      "stage": 3
    },
    {
      "time": "T-01",
      "label": "Inventory Checked",
      "stage": 4
    },
    {
      "time": "T-00",
      "label": "Recommendation Generated",
      "stage": 5
    }
  ],
  "confidence_score": 96.5
}
```

### Field Analysis Table


| Field | Status | Value Present? | Frontend Usage | Should Keep? | Traceability Source |
|---|---|---|---|---|---|
| `mission` | ✅ | Yes | Consumer Hero | Keep | Extracted by Gemini (IntentAgent) or matched fallback |
| `intent` (`extracted_intent`) | ✅ | Yes | Consumer Hero, Debugging | Keep | Gemini (IntentAgent) |
| `products` | ❌ | Empty | Recommendation Grid | Keep | Neo4j (GraphRepository) - Currently failing due to DB routing |
| `bundles` | ❌ | Empty | Copilot Curated Bundle | Keep | Neo4j + Python (BundleBuilder) |
| `remaining_budget` | ❌ | 0.0 | Copilot Analytics | Keep | Python (ResponseBuilder) calculated from Intent Budget - Bundle Price |
| `completion_score` | ❌ | 0.0 | Copilot Progress Ring | Keep | Python (BundleBuilder) based on essential items missing |
| `missing_categories` | ❌ | Empty | Copilot Suggestions | Keep | Python (BundleBuilder) |
| `alternative_products` | ❌ | Empty | Seller Dashboard Insights | Keep | CSV (similar_products.csv via KnowledgeService) |
| `complementary_products` | ❌ | Empty | Seller Dashboard Insights | Keep | CSV (similar_products.csv via KnowledgeService) |
| `similar_products` | ❌ | Empty | Graph Edge generation | Keep | CSV (similar_products.csv via KnowledgeService) |
| `related_missions` | ✅ | Yes | Seller Dashboard Network | Keep | CSV (mission_relationships.csv via KnowledgeService) |
| `warehouse_information` | ⚠ | Placeholder/Generated | Seller Dashboard Nodes | Needs Work | Hardcoded/Deterministic hash in `response_builder.py` |
| `supplier_information` | ⚠ | Placeholder/Generated | Seller Dashboard Nodes | Needs Work | Hardcoded/Deterministic hash in `response_builder.py` |
| `inventory_summary` | ⚠ | Placeholder/Generated | Seller Dashboard Stats | Needs Work | CSV (inventory.csv) via KnowledgeService, defaults to 0 if no product |
| `fulfillment_plan` | ⚠ | Hardcoded | Seller Dashboard Graph | Needs Work | Hardcoded in `response_builder.py` |
| `delivery_estimate` | ⚠ | Hardcoded | Seller Dashboard Stats | Needs Work | Hardcoded in `response_builder.py` |
| `commerce_network.nodes` | ⚠ | Partial | Live Network Graph | Keep | Python generated. Only Customer -> Mission are real. Product nodes missing due to Neo4j. |
| `commerce_network.edges` | ⚠ | Partial | Live Network Graph | Keep | Python generated. Only Customer -> Mission are real. |
| `decision_timeline` | ⚠ | Hardcoded | Seller Dashboard AI Panel | Needs Work | Hardcoded in `response_builder.py` |
| `ai_reasoning_steps` | ⚠ | Generated | Copilot Reasoning | Needs Work | Python template strings with injected variables in `response_builder.py` |
| `confidence_score` | ⚠ | Hardcoded | AI Confidence Metric | Needs Work | Hardcoded `96.5` in `response_builder.py` |



## STEP 5: Traceability & Validation

- **Real Fields:** `mission`, `extracted_intent` (Gemini), `pipeline_stats`, `related_missions` (CSV).
- **Placeholder/Hardcoded Fields:** `decision_timeline` (Hardcoded), `confidence_score` (Hardcoded `96.5`), `delivery_estimate` (Hardcoded `2 Days`), `fulfillment_plan` (Hardcoded).
- **Generated Fields:** `commerce_network` (Python built array), `ai_reasoning_steps` (Python string interpolation).
- **Neo4j Fields (Currently Failing & Empty):** `products`, `bundles`, `curated_bundle`, `completion_score`, `remaining_budget`, `missing_categories`.
- **PostgreSQL Fields:** None utilized in this endpoint currently (Postgres is used for datasets generation, but API reads CSVs/Graph).
- **CSV Fields:** `related_missions` (from `mission_relationships.csv`), `alternative_products`/`complementary_products` (from `similar_products.csv`), `inventory_summary` (from `inventory.csv`).
- **Gemini Fields:** `extracted_intent`, `mission`.

## STEP 6: Commerce Network Inspection
```json
{
  "nodes": [
    {
      "id": "customer",
      "label": "Customer",
      "type": "actor"
    },
    {
      "id": "mission",
      "label": "Hostel Setup",
      "type": "mission"
    }
  ],
  "edges": [
    {
      "source": "customer",
      "target": "mission",
      "type": "intends"
    }
  ]
}
```
**Conclusion:** The Commerce Network graph is a hybrid. The `Customer` and `Mission` nodes are dynamically created based on the real Gemini extracted intent. However, because Neo4j is offline, no `Product` nodes are retrieved, meaning the subsequent `Warehouse` and `Supplier` nodes are skipped. If a product existed, the Warehouse/Supplier nodes generated would be **fake placeholders** based on deterministic hashing.

## STEP 7: AI Reasoning Inspection
```json
[
  "Extracted intent for Hostel Setup",
  "Retrieved 0 candidate products",
  "Filtered down to 0 valid products",
  "Ranked and applied diversity metrics",
  "Constructed optimal bundle satisfying constraints"
]
```
**Source:** `backend/api/response_builder.py` lines 195-201.
**Conclusion:** It is **NOT** from a true LLM reasoning pipeline. It is a Python array of hardcoded string templates with variables (`mission_context.mission`, `retrieved_count`, `filtered_count`) injected into them. 

## STEP 8: Warehouse & Supplier Code Path
**Source:** `backend/api/response_builder.py` lines 143-157
```python
wh_num = (hash(top_product_id) % 5) + 1 if top_product_id else 1
sup_num = (hash(top_product_id) % 3) + 1 if top_product_id else 1

response["warehouse_information"] = [{
    "id": f"WH-{wh_num}",
    "name": f"Regional Distribution Center {wh_num}",
    "status": "active",
    "stock_available": inv_status["stock_count"]
}]
```
**Conclusion:** Warehouse and Supplier names and IDs are **fake**. They are deterministically generated using the modulo of the `top_product_id` hash. This ensures the same product always maps to the same "fake" warehouse, avoiding UI flickering, but it is not real supply chain data.

## STEP 9: Final Report

------------------------------------------------
REAL DATA
- `mission` (Gemini)
- `extracted_intent` (Gemini)
- `related_missions` (CSV)
- `inventory_summary.stock_available` (CSV - currently 0 due to no product)

------------------------------------------------
GENERATED DATA
- `commerce_network.nodes` (Partial - Customer/Mission)
- `commerce_network.edges` (Partial - Customer/Mission)
- `ai_reasoning_steps` (String interpolation)

------------------------------------------------
PLACEHOLDER DATA
- `warehouse_information` (Deterministic Hash)
- `supplier_information` (Deterministic Hash)
- `decision_timeline` (Hardcoded)
- `confidence_score` (Hardcoded 96.5)
- `delivery_estimate` (Hardcoded 2 Days)
- `fulfillment_plan` (Hardcoded)

------------------------------------------------
NOT IMPLEMENTED / FAILING
- `products` (Neo4j connection error)
- `bundles` (Depends on products)
- `curated_bundle` (Depends on bundles)
- `alternative_products` (CSV lookup fails because `top_product_id` is None)
- `complementary_products` (CSV lookup fails because `top_product_id` is None)

------------------------------------------------
READY FOR FRONTEND
- Intent & Mission parsing
- Related Missions mapping
- UI empty states (since arrays cleanly return `[]` without crashing)

------------------------------------------------
NEEDS BACKEND WORK
- **Neo4j Database:** The Aura instance `neo4j+s://e3e58f9b.databases.neo4j.io` is unreachable. Products cannot be loaded.
- **Supply Chain Data:** We need actual tables/CSVs for Warehouses and Suppliers instead of hashing product IDs.
- **AI Reasoning:** The reasoning is just faked Python templates. A real LLM call (or utilizing the existing `ExplanationAgent` output more deeply) is needed for true CoT tracing.
------------------------------------------------
