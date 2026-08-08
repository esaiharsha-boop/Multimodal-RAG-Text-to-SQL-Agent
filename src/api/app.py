"""
FastAPI Application Backend for Multimodal RAG + Text-to-SQL Agent.
Exposes query routing, schema discovery, document ingestion, and live evaluation endpoints.
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import os

from src.agent.router import AgentRouter
from src.eval.benchmark import BenchmarkEvaluator

app = FastAPI(
    title="Multimodal RAG + Text-to-SQL Agent API",
    description="Enterprise Knowledge & Analytics System (Docs + SQL + Vision)",
    version="1.0.0"
)

# Enable CORS for React frontend dashboard
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global Agent State
STATE: Dict[str, Any] = {
    "router": None,
    "evaluator": None
}

class QueryRequest(BaseModel):
    question: str = Field(..., example="What is the total revenue by region?")
    mode: Optional[str] = Field("AUTO", example="AUTO")

@app.on_event("startup")
def startup_event():
    """Initialize database connection, document parser, hybrid retriever, and agent router."""
    print("🚀 Initializing Multimodal RAG + Text-to-SQL Agent...")
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    db_path = os.path.join(base_dir, "sample_data", "enterprise_sales.db")
    docs_dir = os.path.join(base_dir, "sample_data")

    router = AgentRouter(db_path, docs_dir)
    evaluator = BenchmarkEvaluator(router)

    STATE["router"] = router
    STATE["evaluator"] = evaluator
    print("✅ Multimodal Agent Backend Ready!")

@app.get("/api/v1/health")
def health():
    return {
        "status": "healthy",
        "agent_initialized": STATE["router"] is not None
    }

@app.post("/api/v1/query")
def process_query(req: QueryRequest):
    router: AgentRouter = STATE["router"]
    if router is None:
        raise HTTPException(status_code=500, detail="Agent router not initialized")

    result = router.execute(req.question, mode_override=req.mode)
    return result

@app.get("/api/v1/schema")
def get_schema():
    router: AgentRouter = STATE["router"]
    if router is None or router.sql_engine is None:
        raise HTTPException(status_code=500, detail="SQL Engine not ready")
    return {
        "schema": router.sql_engine.schema_info,
        "prompt_summary": router.sql_engine.get_schema_prompt_summary()
    }

@app.get("/api/v1/documents")
def get_documents():
    router: AgentRouter = STATE["router"]
    if router is None:
        raise HTTPException(status_code=500, detail="Retriever not ready")

    chunks = router.retriever.chunks
    doc_summary = {}
    for c in chunks:
        dname = c["document_name"]
        if dname not in doc_summary:
            doc_summary[dname] = {"chunk_count": 0, "types": set()}
        doc_summary[dname]["chunk_count"] += 1
        doc_summary[dname]["types"].add(c["chunk_type"])

    for d in doc_summary:
        doc_summary[d]["types"] = list(doc_summary[d]["types"])

    return {
        "total_chunks": len(chunks),
        "documents": doc_summary
    }

@app.get("/api/v1/eval")
def run_evaluation():
    evaluator: BenchmarkEvaluator = STATE["evaluator"]
    if evaluator is None:
        raise HTTPException(status_code=500, detail="Evaluator not ready")

    scorecard = evaluator.run_benchmark()
    return scorecard

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.api.app:app", host="0.0.0.0", port=8001, reload=True)
