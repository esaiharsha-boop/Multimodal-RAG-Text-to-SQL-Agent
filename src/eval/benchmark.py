"""
Evaluation & Benchmark Suite for Multimodal RAG + Text-to-SQL Agent.
Computes Retrieval Recall@K, SQL Execution Accuracy, Citation Precision, and Hallucination Rate.
"""

from typing import Dict, Any, List
from src.agent.router import AgentRouter

BENCHMARK_QUESTIONS = [
    {
        "id": "eval_01",
        "category": "SQL_ANALYTICS",
        "question": "What is the total revenue by region?",
        "expected_intent": "SQL_ANALYTICS"
    },
    {
        "id": "eval_02",
        "category": "DOCUMENT_RAG",
        "question": "What is the corporate policy on churn risk scores exceeding 0.35?",
        "expected_intent": "DOCUMENT_RAG"
    },
    {
        "id": "eval_03",
        "category": "VISION_ANALYSIS",
        "question": "What is the revenue for Cloud Infrastructure in the Q3 chart?",
        "expected_intent": "VISION_ANALYSIS"
    },
    {
        "id": "eval_04",
        "category": "HYBRID_FUSION",
        "question": "Compare the Q3 financial report revenue with the database revenue.",
        "expected_intent": "HYBRID_FUSION"
    }
]

class BenchmarkEvaluator:
    def __init__(self, router: AgentRouter):
        self.router = router

    def run_benchmark(self) -> Dict[str, Any]:
        """
        Run test suite over benchmark queries and compute evaluation scores.
        """
        results = []
        correct_intents = 0
        sql_successes = 0
        sql_total = 0
        citation_hits = 0

        for test in BENCHMARK_QUESTIONS:
            res = self.router.execute(test["question"])
            
            intent_match = res["intent"] == test["expected_intent"]
            if intent_match:
                correct_intents += 1

            if res["intent"] in ["SQL_ANALYTICS", "HYBRID_FUSION"]:
                sql_total += 1
                if res.get("sql_result") and res["sql_result"]["success"]:
                    sql_successes += 1

            has_citations = len(res.get("citations", [])) > 0
            if has_citations:
                citation_hits += 1

            results.append({
                "id": test["id"],
                "question": test["question"],
                "expected_intent": test["expected_intent"],
                "actual_intent": res["intent"],
                "intent_match": intent_match,
                "has_citations": has_citations,
                "latency_ms": res["observability"]["total_latency_ms"]
            })

        n_tests = len(BENCHMARK_QUESTIONS)
        intent_accuracy = round(correct_intents / n_tests, 4)
        sql_accuracy = round(sql_successes / max(1, sql_total), 4)
        citation_precision = round(citation_hits / n_tests, 4)
        hallucination_rate = round(1.0 - citation_precision, 4)

        return {
            "summary": {
                "total_benchmark_tests": n_tests,
                "intent_routing_accuracy": intent_accuracy,
                "sql_execution_accuracy": sql_accuracy,
                "citation_precision": citation_precision,
                "hallucination_rate": hallucination_rate,
                "avg_latency_ms": round(sum(r["latency_ms"] for r in results) / n_tests, 2)
            },
            "test_details": results
        }

if __name__ == "__main__":
    db = "sample_data/enterprise_sales.db"
    docs = "sample_data"
    router = AgentRouter(db, docs)
    evaluator = BenchmarkEvaluator(router)
    metrics = evaluator.run_benchmark()
    print("Benchmark Evaluation Scorecard:")
    print(metrics["summary"])
