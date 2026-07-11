import os
import sys
import psycopg2
from neo4j import GraphDatabase
from google import genai
import httpx
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"), override=True)

report = []

print("Testing PostgreSQL...")
try:
    db_url = os.getenv("DATABASE_URL")
    if db_url and db_url.startswith("postgres://"):
        db_url = db_url.replace("postgres://", "postgresql://", 1)
    conn = psycopg2.connect(db_url)
    cur = conn.cursor()
    cur.execute("SELECT 1")
    cur.fetchone()
    conn.close()
    report.append("PostgreSQL: Connection Successful, Query Successful")
except Exception as e:
    report.append(f"PostgreSQL Error: {e}")

print("Testing Neo4j...")
try:
    uri = os.getenv("NEO4J_URI")
    user = os.getenv("NEO4J_USERNAME")
    password = os.getenv("NEO4J_PASSWORD")
    driver = GraphDatabase.driver(uri, auth=(user, password))
    driver.verify_connectivity()
    records, _, _ = driver.execute_query("RETURN 1 AS n")
    driver.close()
    report.append("Neo4j: Connection Successful, Query Successful")
except Exception as e:
    report.append(f"Neo4j Error: {e}")

print("Testing Gemini...")
try:
    api_key = os.getenv("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)
    resp = client.models.generate_content(
        model='gemini-2.0-flash',
        contents='Say hello'
    )
    if resp.text:
        report.append("Gemini: Connection Successful, Query Successful")
    else:
        report.append("Gemini Error: Empty response")
except Exception as e:
    report.append(f"Gemini Error: {e}")

print("Testing API...")
try:
    resp = httpx.post("http://127.0.0.1:8000/api/v1/recommend", json={
        "query": "I want to buy a laptop for college",
        "profile": "balanced"
    }, timeout=30.0)
    
    if resp.status_code == 200:
        data = resp.json()
        report.append(f"API Endpoints: Connection Successful, Query Successful (Products: {len(data.get('recommended_products', []))})")
    else:
        report.append(f"API Endpoints Error: {resp.status_code} - {resp.text}")
except Exception as e:
    report.append(f"API Endpoints Error: {e}")

print("\n--- FINAL REPORT ---")
for line in report:
    print(line)
