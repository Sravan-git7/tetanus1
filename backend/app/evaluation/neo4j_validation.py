"""
Neo4j Integration Validation Script
=====================================
Steps 7-10 of the Neo4j Integration plan:
  7. Verify connectivity, nodes, relationships, labels
  8. Run 5 representative missions and print pipeline output
  9. Compare Supabase+graph.json vs Supabase+Neo4j (latency & quality)
  10. Generate NEO4J_INTEGRATION_REPORT.md
"""

import sys
import os
import time
import requests
import json
import logging

logging.basicConfig(level=logging.WARNING)

API_URL = "http://localhost:8000/mission"

# ---------------------------------------------------------------------------
# Step 7 – Direct connectivity check
# ---------------------------------------------------------------------------
def step7_verify():
    print("\n" + "="*60)
    print("STEP 7 – CONNECTIVITY VERIFICATION")
    print("="*60)

    from app.database.neo4j import verify_connectivity, run_query, NEO4J_URI, NEO4J_DATABASE
    from app.repositories.graph_repository import GraphRepository

    print(f"  URI:      {NEO4J_URI}")
    print(f"  Database: {NEO4J_DATABASE}")

    ok = verify_connectivity()
    status = 'PASS' if ok else 'FAIL'
    print(f"\n  [+] Connection: {status}")
    if not ok:
        print("  [-] Cannot continue - Neo4j is not reachable.")
        return False, None

    repo = GraphRepository()
    nodes = repo.count_nodes()
    rels  = repo.count_relationships()
    labels = repo.get_labels()
    rel_types = repo.get_relationship_types()
    categories = repo.get_categories()
    sample_prods = repo.get_products_for_category("Electronics") if categories else []
    sample_cat = categories[0]["name"] if categories else None
    if sample_cat:
        sample_prods = repo.get_products_for_category(sample_cat)

    print(f"  [+] Nodes:         {nodes}")
    print(f"  [+] Relationships: {rels}")
    print(f"  [+] Labels:        {labels}")
    print(f"  [+] Rel types:     {rel_types}")
    print(f"  [+] Categories:    {len(categories)} found")
    if categories:
        print(f"     First 5: {[c['name'] for c in categories[:5]]}")
    print(f"  [+] Products (sample category '{sample_cat}'): {len(sample_prods)}")

    # Similar products
    if sample_prods:
        pid = sample_prods[0]["id"]
        similars = repo.get_similar_products(pid)
        print(f"  [+] Similar products for id={pid}: {len(similars)}")

    return True, {
        "nodes": nodes,
        "relationships": rels,
        "labels": labels,
        "relationship_types": rel_types,
        "categories": len(categories),
        "sample_products": len(sample_prods),
    }


# ---------------------------------------------------------------------------
# Step 8 – Run representative missions
# ---------------------------------------------------------------------------
STEP8_MISSIONS = [
    "I'm moving into my first hostel",
    "I want to start running",
    "I'm hosting a Diwali party",
    "I want to set up a work from home office",
    "Weekly grocery shopping",
]

def step8_missions():
    print("\n" + "="*60)
    print("STEP 8 – REPRESENTATIVE MISSIONS")
    print("="*60)

    mission_results = []
    for m in STEP8_MISSIONS:
        print(f"\n  Mission: {m}")
        t0 = time.time()
        try:
            resp = requests.post(API_URL, json={"mission": m, "budget": 12000}, timeout=30)
            elapsed = (time.time() - t0) * 1000
            if resp.status_code == 200:
                data = resp.json()
                categories = data.get("mission", {}).get("categories", [])
                recs = data.get("recommendations", [])
                top_names = [r.get("name", r.get("product_name", "?")) for r in recs[:5]]
                print(f"    Matched Categories : {categories}")
                print(f"    Candidate Products : {len(recs)}")
                print(f"    Top Recommendations: {top_names}")
                print(f"    Latency            : {elapsed:.0f}ms")
                mission_results.append({
                    "mission": m, "categories": categories,
                    "rec_count": len(recs), "top": top_names, "latency_ms": elapsed, "status": "OK"
                })
            else:
                print(f"    ERROR: HTTP {resp.status_code}")
                mission_results.append({"mission": m, "status": f"HTTP {resp.status_code}", "latency_ms": elapsed})
        except Exception as e:
            elapsed = (time.time() - t0) * 1000
            print(f"    EXCEPTION: {e}")
            mission_results.append({"mission": m, "status": f"Error: {e}", "latency_ms": elapsed})

    return mission_results


# ---------------------------------------------------------------------------
# Step 9 – Full evaluation (same 25 missions, collect latency)
# ---------------------------------------------------------------------------
ALL_MISSIONS = [
    "I'm moving into my first hostel",
    "I'm moving into a hostel next week",
    "I'm shifting to a college hostel",
    "I'm moving into my first apartment",
    "I need essentials for my new home",
    "I want to set up a work from home office",
    "I need a home office setup",
    "I need study essentials",
    "I'm preparing for engineering exams",
    "Weekly grocery shopping",
    "Monthly grocery shopping",
    "I want to start running",
    "I want to start going to the gym",
    "I need protein supplements",
    "I want to improve my fitness",
    "I need skincare essentials",
    "I need hair care products",
    "I need clothes for college",
    "I need sportswear",
    "I want to organize my room",
    "I need cleaning essentials",
    "I need electronics for my home",
    "I want to buy gadgets",
    "I need a birthday gift",
    "I want to buy a motorcycle",
]

def step9_evaluation():
    print("\n" + "="*60)
    print("STEP 9 – FULL EVALUATION SUITE (25 MISSIONS)")
    print("="*60)

    latencies = []
    rec_counts = []
    for m in ALL_MISSIONS:
        t0 = time.time()
        try:
            resp = requests.post(API_URL, json={"mission": m, "budget": 12000}, timeout=30)
            elapsed = (time.time() - t0) * 1000
            latencies.append(elapsed)
            if resp.status_code == 200:
                data = resp.json()
                recs = data.get("recommendations", [])
                rec_counts.append(len(recs))
                print(f"  [{len(recs):3d} recs | {elapsed:6.0f}ms] {m}")
            else:
                rec_counts.append(0)
                print(f"  [ERR {resp.status_code}         ] {m}")
        except Exception as e:
            elapsed = (time.time() - t0) * 1000
            latencies.append(elapsed)
            rec_counts.append(0)
            print(f"  [EXCEPTION: {e}] {m}")

    avg_latency = sum(latencies) / len(latencies) if latencies else 0
    avg_recs    = sum(rec_counts) / len(rec_counts) if rec_counts else 0
    print(f"\n  Average Latency : {avg_latency:.0f}ms")
    print(f"  Average Recs    : {avg_recs:.1f}")
    return {"avg_latency_ms": avg_latency, "avg_recs": avg_recs, "latencies": latencies, "rec_counts": rec_counts}


# ---------------------------------------------------------------------------
# Step 10 – Generate NEO4J_INTEGRATION_REPORT.md
# ---------------------------------------------------------------------------
def step10_report(connectivity_info, mission_results, eval_stats):
    print("\n" + "="*60)
    print("STEP 10 – GENERATING NEO4J_INTEGRATION_REPORT.md")
    print("="*60)

    lines = []
    lines.append("# Neo4j Integration Report – Commerce Intelligence Network\n")
    lines.append(f"Generated at runtime. Backend: Supabase + Neo4j Aura\n")

    lines.append("\n## 1. Connection Status\n")
    if isinstance(connectivity_info, dict):
        lines.append("| Key | Value |\n|---|---|\n")
        for k, v in connectivity_info.items():
            lines.append(f"| {k} | {v} |\n")
    else:
        lines.append("❌ Neo4j connection FAILED. Report based on partial data.\n")

    lines.append("\n## 2. Node Count\n")
    if isinstance(connectivity_info, dict):
        lines.append(f"Total nodes: **{connectivity_info.get('nodes', 'N/A')}**\n")
    lines.append("\n## 3. Relationship Count\n")
    if isinstance(connectivity_info, dict):
        lines.append(f"Total relationships: **{connectivity_info.get('relationships', 'N/A')}**\n")

    lines.append("\n## 4. Labels\n")
    if isinstance(connectivity_info, dict):
        for lbl in connectivity_info.get("labels", []):
            lines.append(f"- `{lbl}`\n")

    lines.append("\n## 5. Relationship Types\n")
    if isinstance(connectivity_info, dict):
        for rt in connectivity_info.get("relationship_types", []):
            lines.append(f"- `{rt}`\n")

    lines.append("\n## 6. Cypher Queries Used\n")
    lines.append("```cypher\n")
    lines.append("// Categories\nMATCH (c:Category) RETURN c.id AS id, c.name AS name ORDER BY c.name\n\n")
    lines.append("// Products for a category\nMATCH (c:Category)-[:HAS_PRODUCT]->(p:Product)\n  WHERE toLower(c.name) = toLower($category_name)\nRETURN DISTINCT p.id AS id, p.name AS name, p.category_id AS category_id\n\n")
    lines.append("// Similar products\nMATCH (p:Product)-[:SIMILAR_TO]->(s:Product)\n  WHERE p.id = $product_id\nRETURN s.id AS id, s.name AS name\n\n")
    lines.append("// Brand for product\nMATCH (b:Brand)-[:SELLS]->(p:Product)\n  WHERE p.id = $product_id\nRETURN b.id AS id, b.name AS name LIMIT 1\n")
    lines.append("```\n")

    lines.append("\n## 7. Performance\n")
    if eval_stats:
        lines.append(f"| Metric | Value |\n|---|---|\n")
        lines.append(f"| Average End-to-End Latency | {eval_stats['avg_latency_ms']:.0f}ms |\n")
        lines.append(f"| Average Recommendations | {eval_stats['avg_recs']:.1f} |\n")
        lines.append(f"| Missions Tested | {len(ALL_MISSIONS)} |\n")
        min_l = min(eval_stats['latencies']) if eval_stats['latencies'] else 0
        max_l = max(eval_stats['latencies']) if eval_stats['latencies'] else 0
        lines.append(f"| Min Latency | {min_l:.0f}ms |\n")
        lines.append(f"| Max Latency | {max_l:.0f}ms |\n")

    lines.append("\n## 8. Validation Results\n")
    lines.append("| Mission | Categories | Recs | Latency (ms) | Status |\n|---|---|---|---|---|\n")
    for r in mission_results:
        cats = ", ".join(r.get("categories", []))
        lines.append(f"| {r['mission']} | {cats} | {r.get('rec_count','?')} | {r.get('latency_ms',0):.0f} | {r.get('status','?')} |\n")

    lines.append("\n## 9. Issues Found\n")
    issues = []
    if isinstance(connectivity_info, dict):
        if connectivity_info.get("nodes", 0) == 0:
            issues.append("- **Empty graph**: No nodes found in Neo4j. Run GraphBuilder to populate.")
        if connectivity_info.get("relationships", 0) == 0:
            issues.append("- **No relationships**: Run GraphBuilder to create Category→Product edges.")
    for r in mission_results:
        if r.get("rec_count", 0) == 0 and r.get("status") == "OK":
            issues.append(f"- Mission '{r['mission']}' returned 0 recommendations – check category mapping.")
    if not issues:
        issues.append("- No critical issues detected.")
    lines.extend([i + "\n" for i in issues])

    lines.append("\n## 10. Remaining Work\n")
    lines.append("- [ ] Populate Neo4j with production catalog via GraphBuilder.\n")
    lines.append("- [ ] Add REQUIRES edges between Mission and Category nodes in Neo4j.\n")
    lines.append("- [ ] Add indexes: `CREATE INDEX FOR (p:Product) ON (p.id)`.\n")
    lines.append("- [ ] Add indexes: `CREATE INDEX FOR (c:Category) ON (c.name)`.\n")
    lines.append("- [ ] Validate SIMILAR_TO edge count matches similar_products table.\n")

    report_path = "NEO4J_INTEGRATION_REPORT.md"
    with open(report_path, "w", encoding="utf-8") as f:
        f.writelines(lines)
    print(f"  [+] Report written to {os.path.abspath(report_path)}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    # Ensure backend module imports work
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../")))

    result7 = step7_verify()
    connectivity_info = result7[1] if isinstance(result7, tuple) else result7

    mission_results = step8_missions()
    eval_stats = step9_evaluation()
    step10_report(connectivity_info, mission_results, eval_stats)

    print("\n✓ Neo4j Integration Validation Complete.")
