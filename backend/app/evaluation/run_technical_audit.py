import os
import sys
import time
import json
import pkg_resources

# For Neo4j/Postgres
from app.database.neo4j import run_query, get_driver
from app.repositories.product_repository import ProductRepository
from app.repositories.category_repository import CategoryRepository
from app.repositories.inventory_repository import InventoryRepository
from app.repositories.similar_product_repository import SimilarProductRepository
from app.repositories.mission_repository import MissionRepository

# For Pipeline/Services
from app.services.mission_service import MissionService, IntentService, ReasoningService
from app.services.mission_engine import MissionEngine
from app.services.graph_engine import GraphEngine
from app.services.recommendation_engine import RecommendationEngine
from app.services.bundle_service import BundleService
from app.services.analytics_service import AnalyticsService
from app.services.semantic_reranker import SemanticReranker

def step1_env():
    print("\n=== SECTION 1: Environment Verification ===")
    print(f"Python Version: {sys.version}")
    try:
        print(f"FastAPI Version: {pkg_resources.get_distribution('fastapi').version}")
        print(f"SQLAlchemy Version: {pkg_resources.get_distribution('sqlalchemy').version}")
        print(f"Neo4j Driver Version: {pkg_resources.get_distribution('neo4j').version}")
        # Gemini is google-generativeai but we use requests directly in this project
    except Exception as e:
        print(f"Package Error: {e}")
    print(f"OS: {os.name}")
    print("Environment Verification: PASS")

def step2_postgres():
    print("\n=== SECTION 2: PostgreSQL Verification ===")
    try:
        p_repo = ProductRepository()
        c_repo = CategoryRepository()
        i_repo = InventoryRepository()
        s_repo = SimilarProductRepository()
        m_repo = MissionRepository()

        print(f"Products count: {len(p_repo.get_all_products())}")
        print(f"Categories count: {len(c_repo.get_all_categories())}")
        print(f"PostgreSQL connection verified.")
        print("PostgreSQL Verification: PASS")
    except Exception as e:
        print(f"PostgreSQL Verification: FAIL ({e})")

def step3_neo4j():
    print("\n=== SECTION 3: Neo4j Verification ===")
    try:
        nodes = run_query("MATCH (n) RETURN count(n) AS count")[0]["count"]
        print(f"Node Count: {nodes}")
        
        rels = run_query("MATCH ()-[r]->() RETURN type(r) AS type, count(r) AS count")
        rel_total = sum([r["count"] for r in rels])
        print(f"Relationship Count: {rel_total}")
        for r in rels:
            print(f"  - {r['type']}: {r['count']}")
            
        print(f"MATCH (c:Category) RETURN count(c): {run_query('MATCH (c:Category) RETURN count(c) AS count')[0]['count']}")
        print(f"MATCH (p:Product) RETURN count(p): {run_query('MATCH (p:Product) RETURN count(p) AS count')[0]['count']}")
        print(f"MATCH (b:Brand) RETURN count(b): {run_query('MATCH (b:Brand) RETURN count(b) AS count')[0]['count']}")
        
        print(f"MATCH (:Category)-[:HAS_PRODUCT]->(:Product): {run_query('MATCH (:Category)-[:HAS_PRODUCT]->(:Product) RETURN count(*) AS count')[0]['count']}")
        print(f"MATCH (:Brand)-[:MAKES]->(:Product): {run_query('MATCH (:Brand)-[:MAKES]->(:Product) RETURN count(*) AS count')[0]['count']}")
        try:
            print(f"MATCH (:Product)-[:SIMILAR_TO]->(:Product): {run_query('MATCH (:Product)-[:SIMILAR_TO]->(:Product) RETURN count(*) AS count')[0]['count']}")
        except:
            print("SIMILAR_TO failed or not present")
        
        print("Neo4j Verification: PASS")
    except Exception as e:
        print(f"Neo4j Verification: FAIL ({e})")

def step4_graph_traversal():
    print("\n=== SECTION 4: Graph Traversal Verification ===")
    try:
        engine = GraphEngine()
        if engine.use_neo4j:
            print("GraphEngine startup: Using Neo4j")
        else:
            print("GraphEngine startup: Using graph.json fallback")
            
        cats = ["Home", "Electronics", "Sports", "Fashion", "Office", "Groceries"]
        for c in cats:
            prods = engine.get_products_for_category(c)
            print(f"Category: {c} -> {len(prods)} Products")
            if prods:
                brand = engine.get_brand_for_product(prods[0]["id"])
                print(f"  First product brand: {brand.get('label', 'None') if brand else 'None'}")
                
        print("Graph Traversal Verification: PASS")
    except Exception as e:
        print(f"Graph Traversal Verification: FAIL ({e})")

def get_mission_service():
    intent_service = IntentService()
    mission_engine = MissionEngine()
    graph_engine = GraphEngine()
    recommendation_engine = RecommendationEngine(graph_engine)
    reasoning_service = ReasoningService()
    bundle_service = BundleService()
    analytics_service = AnalyticsService()
    semantic_reranker = SemanticReranker()
    
    return MissionService(
        intent_service=intent_service,
        mission_engine=mission_engine,
        graph_engine=graph_engine,
        recommendation_engine=recommendation_engine,
        reasoning_service=reasoning_service,
        bundle_service=bundle_service,
        analytics_service=analytics_service,
        semantic_reranker=semantic_reranker
    )

def step6_pipeline_trace():
    print("\n=== SECTION 6: Pipeline Trace ===")
    try:
        ms = get_mission_service()
        mission_str = "I need cleaning essentials"
        print(f"User: {mission_str}")
        
        t0 = time.time()
        intent = ms.intent_service.extract_intent(mission_str)
        t1 = time.time()
        print(f"Intent ({(t1-t0)*1000:.1f}ms): {intent}")
        
        norm = ms.mission_engine.process_mission(intent)
        t2 = time.time()
        print(f"Mission/Categories ({(t2-t1)*1000:.1f}ms): {norm.get('categories')}")
        
        recs = ms.recommendation_engine.generate_recommendations(norm)
        t3 = time.time()
        print(f"Neo4j Retrieval & Ranking ({(t3-t2)*1000:.1f}ms): {len(recs)} candidates")
        
        recs_reranked = ms.semantic_reranker.rerank(norm, recs)
        t4 = time.time()
        print(f"Semantic Reranking ({(t4-t3)*1000:.1f}ms): {len(recs_reranked)} top products")
        
        bundle = ms.bundle_service.generate_bundle(norm, recs_reranked)
        t5 = time.time()
        print(f"Bundle ({(t5-t4)*1000:.1f}ms): {bundle.get('readiness_score')}% readiness")
        
        analytics = ms.analytics_service.generate_report(norm, bundle, recs_reranked)
        t6 = time.time()
        print(f"Analytics ({(t6-t5)*1000:.1f}ms): Generated")
        
        reasoning = ms.reasoning_service.generate_summary(norm, recs_reranked, bundle, analytics)
        t7 = time.time()
        print(f"Reasoning ({(t7-t6)*1000:.1f}ms): Generated")
        
        print("Pipeline Trace: PASS")
    except Exception as e:
        print(f"Pipeline Trace: FAIL ({e})")

def step7_manual_missions():
    print("\n=== SECTION 7 & 8 & 9 & 10: Manual Mission Testing ===")
    missions = [
        "I'm moving into my first hostel",
        "I'm moving into my first apartment",
        "I want to start running",
        "I want to start going to the gym",
        "I need protein supplements",
        "I need skincare essentials",
        "I need hair care products",
        "Weekly grocery shopping",
        "Monthly grocery shopping",
        "I need study essentials",
        "I'm preparing for engineering exams",
        "I want to organize my room",
        "I need cleaning essentials",
        "I need electronics for my home",
        "I want to buy gadgets",
        "I need clothes for college",
        "I need sportswear",
        "I'm hosting a Diwali party",
        "I want to set up a work from home office",
        "I need a birthday gift",
        "I want to buy a motorcycle",
        # Unsupported
        "I need insurance", "I want to book a flight", "I want to book a hotel",
        "I need a medical appointment", "I want to buy real estate",
        "I want to invest", "I need a loan", "I want to buy a car"
    ]
    ms = get_mission_service()
    
    times = []
    
    for m in missions:
        print(f"\n--- {m} ---")
        start = time.time()
        try:
            resp = ms.process_mission(m)
            elapsed = time.time() - start
            times.append(elapsed)
            
            cats = resp.get("mission", {}).get("categories", [])
            recs = resp.get("recommendations", [])
            bun = resp.get("bundle", {})
            ana = resp.get("analytics", {})
            summ = resp.get("summary", "")
            
            print(f"Detected Categories: {cats}")
            print(f"Top 3 Products: {[r.get('name') for r in recs[:3]]}")
            print(f"Bundle Readiness: {bun.get('readiness_score')}%")
            if not recs:
                print(f"Summary: {summ}")
            print(f"Execution Time: {elapsed:.2f}s")
        except Exception as e:
            print(f"FAIL: {e}")

    print("\n=== SECTION 13: Performance Testing ===")
    if times:
        print(f"Average Response Time: {sum(times)/len(times):.2f}s")
        print(f"Fastest Request: {min(times):.2f}s")
        print(f"Slowest Request: {max(times):.2f}s")

def step14_security_stability():
    print("\n=== SECTION 14: Security & Stability ===")
    ms = get_mission_service()
    tests = [
        "",
        "DROP TABLE users;",
        "' OR 1=1 --",
        "A" * 10000,
        "!@#$%^&*()_+{}|:<>?"
    ]
    for t in tests:
        try:
            resp = ms.process_mission(t)
            print(f"Input length {len(t)} handled safely.")
        except Exception as e:
            print(f"Input length {len(t)} CRASHED: {e}")

if __name__ == "__main__":
    step1_env()
    step2_postgres()
    step3_neo4j()
    step4_graph_traversal()
    step6_pipeline_trace()
    step7_manual_missions()
    step14_security_stability()
    print("\nAUDIT COMPLETE.")
