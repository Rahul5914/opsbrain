# OpsBrain — Unified Asset & Operations Intelligence

**ET AI Hackathon 2026 · Problem Statement 8: AI for Industrial Knowledge Intelligence**

Industrial plants run on 7–12 disconnected document systems. Maintenance teams make
decisions without the full equipment history, and decades of operational knowledge
walk out the door when engineers retire. OpsBrain ingests heterogeneous industrial
documents — work orders, inspection records, incident reports, SOPs, safety
standards, OEM manuals — and turns them into a single queryable intelligence layer
with **entity-grounded retrieval, a live knowledge graph, and citation-backed answers**.

## Why this is different from "RAG over PDFs"

1. **Entity-first, embedding-optional retrieval.** Industrial documents are dense
   with exact identifiers (equipment tags, WO numbers, standard clauses). We extract
   them deterministically with offsets, index chunks by entity, and resolve most
   queries by exact entity match + graph traversal — auditable and hallucination-resistant.
   Semantic search is a fallback, not the foundation.
2. **A knowledge graph that answers "why", not just "what".** `IR-2024-011` (pump fire)
   → `WO-2024-1004` (deferred seal repair) → `INSP-2024-503` (ignored vibration warning)
   → `IS-SAF-034 §6.2` (the deferral rule that was violated). One query, full causal chain,
   every hop citable to a source document.
3. **Rollup chunks.** Per-equipment history views are pre-materialized at ingestion,
   so "full history of P-101A" is a single retrieval hop, not a 60-document scatter-gather.

## Repository layout

```
opsbrain/
├── backend/
│   ├── ingestion/
│   │   ├── generate_corpus.py   # synthetic-but-realistic demo corpus (fictional plant)
│   │   ├── entities.py          # deterministic entity extraction (9 entity types)
│   │   ├── ingest.py            # docs → structured markdown chunks + entity index
│   │   └── graph_builder.py     # chunks → knowledge graph (NetworkX, node-link JSON)
│   └── app/                     # FastAPI service (Day 2)
├── data/
│   ├── raw/                     # source corpus
│   └── processed/               # chunks.jsonl, graph.json, corpus_stats.json
└── docs/                        # architecture diagram, submission doc (Day 3)
```

## Quickstart

```bash
pip install -r requirements.txt
cd backend/ingestion
python generate_corpus.py   # build the demo corpus
python ingest.py            # → data/processed/chunks.jsonl (168 chunks)
python graph_builder.py     # → data/processed/graph.json (185 nodes, 230 edges)

# Trace the causal neighborhood of any entity:
python graph_builder.py IR-2024-011
python graph_builder.py P-101A
```

## Corpus (fully synthetic, fictional facility)

Fictional "Sagarmala Petrochem Complex, Unit-3": 60 work orders, 40 inspection
records, 6 incident/near-miss reports, 2 SOPs, 2 internal safety standards
(OISD-style), 1 OEM manual excerpt. Records are **cross-referenced by design** —
incidents cite the exact work orders, inspections and standard clauses involved,
so multi-hop reasoning is demonstrable and verifiable.

## Roadmap

- [x] Day 1 — Corpus, ingestion pipeline, entity extraction, knowledge graph
- [x] Day 2 — FastAPI retrieval + Groq LLM answer layer with citations; demo UI; compliance-gap audit agent
- [x] Day 3 — Architecture diagram (docs/architecture.svg/.png), submission document (docs/OpsBrain_Submission.pdf), demo video script (docs/demo_video_script.md)

## Running the app (Day 2)

```bash
# Put your key in a .env file at the repo root (already done if you received this
# from the build environment): GROQ_API_KEY=<your key>   (omit = extractive fallback)
cd backend/app
uvicorn main:app --reload --port 8000
# or from the repo root: uvicorn backend.app.main:app --port 8000
# open http://localhost:8000
```

API: `POST /api/ask` (question -> cited answer), `GET /api/trace/{entity}`
(knowledge-graph neighborhood), `GET /api/compliance/psv` (audit agent),
`GET /api/stats`.

**Retrieval is entity-first:** the query is parsed with the same extractor used
at ingestion; exact entity hits score highest, then 1-hop graph-expanded
records, then keyword overlap — with a doc-type prior (incidents > rollups >
standards). No embeddings required; every citation is exact.

**The compliance agent is deterministic where it matters:** rule checks
(IS-SAF-012 §7.3 leak-test-recorded, §7.5 rectification timeline) are code, not
prompts. The LLM writes only the executive narrative — verdicts are re-runnable
and auditable.

## Tech

Python 3.12 · FastAPI · NetworkX · Next.js (Day 2) · LangGraph (Day 2)
