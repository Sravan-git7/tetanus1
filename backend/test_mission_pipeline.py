import json
from app.services.mission_service import IntentService
from app.services.mission_engine import MissionEngine

def test_pipeline():
    intent_service = IntentService()
    mission_engine = MissionEngine()
    
    missions = [
        "I'm moving into my first hostel",
        "I want to start running",
        "I'm hosting a Diwali party",
        "I'm moving into my first apartment",
        "I want to set up a work from home office"
    ]
    
    for m in missions:
        print(f"==================================================")
        print(f"INPUT MISSION: {m}")
        
        # 1. Extract Intent
        structured = intent_service.extract_intent(m)
        
        # 2. Normalize
        normalized = mission_engine.process_mission(structured)
        
        print("\nNORMALIZED JSON:")
        print(json.dumps(normalized, indent=2))
        print("==================================================\n")

if __name__ == "__main__":
    test_pipeline()
