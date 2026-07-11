import os
from pathlib import Path

# Base Paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

# JSON Data File Paths

GRAPH_FILE = DATA_DIR / "graph.json"

# Defaults
DEFAULT_SIMULATION_STEPS = 10
MAX_RECOMMENDATIONS = 5
