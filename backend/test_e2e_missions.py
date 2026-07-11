import requests
import time
import json
import os

API_URL = "http://localhost:8000/mission"

MISSIONS = [
    "I'm moving into my first hostel",
    "I'm moving into my first apartment",
    "I want to start running",
    "I want to set up a work from home office",
    "Weekly grocery shopping",
    "Monthly grocery shopping",
    "I need study essentials",
    "I need electronics for my home",
    "I need skincare essentials",
    "I need cleaning essentials",
    "I need a birthday gift"
]

def run_tests():
    print("Waiting for backend to be ready...")
    time.sleep(2)
    
    results = []
    
    for mission in MISSIONS:
        print(f"Testing mission: {mission}")
        start_time = time.time()
        try:
            response = requests.post(API_URL, json={"mission": mission}, timeout=30)
            elapsed = time.time() - start_time
            
            if response.status_code == 200:
                data = response.json()
                print(f"  [SUCCESS] {elapsed:.2f}s")
                
                # Verify structure
                has_intent = "intent" in data
                has_mission_context = "mission_context" in data
                has_bundle = "bundle" in data
                has_analytics = "analytics" in data
                has_reasoning = "reasoning" in data or "summary" in data
                has_recommendations = "recommendations" in data or "shoppingPlan" in data
                
                results.append({
                    "mission": mission,
                    "status": "SUCCESS",
                    "time": elapsed,
                    "checks": {
                        "intent_extraction": has_intent,
                        "mission_mapping": has_mission_context,
                        "bundle": has_bundle,
                        "analytics": has_analytics,
                        "recommendations": has_recommendations
                    },
                    "response": data
                })
            else:
                print(f"  [FAILED] HTTP {response.status_code}")
                results.append({
                    "mission": mission,
                    "status": f"FAILED HTTP {response.status_code}",
                    "time": elapsed,
                    "error": response.text
                })
        except Exception as e:
            print(f"  [ERROR] {str(e)}")
            results.append({
                "mission": mission,
                "status": "ERROR",
                "time": time.time() - start_time,
                "error": str(e)
            })
            
    with open("e2e_results.json", "w") as f:
        json.dump(results, f, indent=2)
        
    print("Saved results to e2e_results.json")

if __name__ == "__main__":
    run_tests()
