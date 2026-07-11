from typing import List, Dict, Any
from app.utils.constants import DEFAULT_SIMULATION_STEPS

class SimulationEngine:
    def __init__(self):
        pass

    def run_simulation(self, user_profile: Dict[str, Any], steps: int = DEFAULT_SIMULATION_STEPS) -> List[Dict[str, Any]]:
        """Simulates customer scenarios and records timeline of actions."""
        timeline = []
        for step in range(steps):
            timeline.append({
                "step": step + 1,
                "action": "view_product",
                "details": {"product_id": f"p_{step}", "score": 0.95 - (step * 0.05)}
            })
        return timeline
