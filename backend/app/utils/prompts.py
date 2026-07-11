# Prompts for LLM Reasoning and Recommendation Engine

RECOMMENDATION_SYSTEM_PROMPT = """
You are an expert recommendation assistant. Based on the user's historical actions,
current active missions, and similarities, recommend the next best products and missions.
"""

REASONING_PROMPT_TEMPLATE = """
Given the current graph relationships and context:
Context: {context}
Goal: {goal}

Perform a step-by-step reasoning analysis of why this recommendation path is valid.
"""
