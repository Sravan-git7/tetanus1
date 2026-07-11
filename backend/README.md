# Backend Service

This is the FastAPI backend service for the application.

## Directory Structure

```
backend/
├── app/
│   ├── api/
│   │   ├── routes.py          # FastAPI endpoints
│   │   └── main.py            # FastAPI app
│   ├── services/
│   │   ├── graph_builder.py   # Reconstructs graph relationships
│   │   ├── graph_engine.py    # Querying and traversing graph
│   │   ├── mission_engine.py  # User progress & active missions
│   │   ├── recommendation_engine.py # Recommends products/missions
│   │   ├── reasoning_engine.py      # LLM or rule-based reasoning
│   │   └── simulation_engine.py     # Runs customer simulation scenarios
│   ├── models/
│   │   ├── product.py         # Product model definitions
│   │   ├── mission.py         # Mission model definitions
│   │   ├── category.py        # Category model definitions
│   │   ├── recommendation.py  # Recommendation structures
│   │   └── event.py           # Activity tracking logs
│   ├── data/                  # Static and dynamic JSON stores
│   └── utils/                 # Auxiliary helper functions
├── requirements.txt
├── .env
└── README.md
```

## Running Locally

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Start the dev server:
   ```bash
   uvicorn app.api.main:app --reload
   ```
