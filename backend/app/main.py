"""
OpsBrain API.

Endpoints:
  GET  /                      -> demo UI
  POST /api/ask               -> {query} -> retrieval + synthesized answer + citations
  GET  /api/trace/{entity}    -> knowledge-graph neighborhood (edges) for an entity
  GET  /api/compliance/psv    -> run the compliance gap audit agent
  GET  /api/stats             -> corpus + graph stats

Run:  uvicorn main:app --reload --port 8000   (from backend/app)
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel

import retrieval
import llm
import compliance

ROOT = Path(__file__).resolve().parents[2]
STATIC = Path(__file__).resolve().parent / "static"

app = FastAPI(title="OpsBrain", version="0.2.0")


class AskRequest(BaseModel):
    query: str
    k: int = 8


@app.post("/api/ask")
def ask(req: AskRequest):
    r = retrieval.retrieve(req.query, k=req.k)
    s = llm.synthesize(req.query, r["results"])
    trace_entity = r["query_entities"][0] if r["query_entities"] else None
    return {
        "query": req.query,
        "answer": s["answer"],
        "mode": s["mode"],
        "query_entities": r["query_entities"],
        "expanded_entities": r["expanded_entities"],
        "citations": [
            {k: v for k, v in res.items() if k != "text"} for res in r["results"]
        ],
        "trace_entity": trace_entity,
    }


@app.get("/api/trace/{entity}")
def trace(entity: str, hops: int = 2):
    return {"entity": entity, "edges": retrieval.graph_trace(entity.upper(), hops)}


@app.get("/api/compliance/psv")
def compliance_audit(summary: bool = True):
    return compliance.run_audit(with_summary=summary)


@app.get("/api/stats")
def stats():
    proc = ROOT / "data" / "processed"
    corpus = json.load(open(proc / "corpus_stats.json"))
    graph = json.load(open(proc / "graph.json"))
    return {
        "corpus": corpus,
        "graph": {"nodes": len(graph["nodes"]), "edges": len(graph["links"])},
    }


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")
