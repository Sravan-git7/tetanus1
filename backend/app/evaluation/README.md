# Evaluation Framework

## Purpose
The evaluation framework is an independent benchmarking tool for the Commerce Intelligence Network backend. It evaluates the complete orchestration pipeline (`MissionService`) against a diverse set of representative shopping missions. 

It is designed to ensure:
- Regression testing (no unexpected degradation during refactoring).
- Measuring execution time latency.
- Gauging product retrieval performance (checking for zero recommendations).
- Benchmarking the analytical intelligence (confidence scores, readiness scores).

It exists purely for testing and demo preparation, safely interacting with the backend without modifying any behavior or business logic.

## How to Run
From the root of the project, execute:
```bash
python -m app.evaluation.evaluation_runner
```
This will run the predefined missions through the pipeline and generate an `evaluation_report.md` in the root directory.

## How to Interpret the Report
The generated `evaluation_report.md` consists of two main sections:
1. **Summary Statistics**: An aggregate view of overall performance, tracking the total successful runs, average response times, and average intelligence scores across all missions.
2. **Mission Details**: A breakdown of every individual mission run, displaying the normalized intent, top recommended products, bundle properties, analytical assessments, and execution time.

**Quality Flags**
The report automatically surfaces quality flags for individual missions if they exhibit degraded results:
- `⚠ No recommendations found`: The pipeline could not retrieve any candidate products.
- `⚠ Low readiness`: The generated bundle meets less than 30% of essential product needs.
- `⚠ Low confidence`: The analytics service scored the overall recommendation set below 50% confidence.
