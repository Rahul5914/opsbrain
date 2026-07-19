"""
Entity-first retrieval over the chunk store + knowledge graph.

Strategy (in priority order):
  1. Extract entities from the query with the SAME extractor used at ingestion.
  2. Exact entity match: chunks whose entity_index contains a query entity.
  3. Graph expansion: 1-hop neighbors of query entities -> their chunks too
     (this is how "why did the pump fire happen" pulls in the deferred WO and
     the ignored inspection without any embedding similarity).
  4. Keyword scoring as a tiebreaker / fallback when no entities are present.

Every returned chunk keeps its chunk_id + source_file so answers cite sources.
"""
import json
import re
from functools import lru_cache
from pathlib import Path

import networkx as nx

ROOT = Path(__file__).resolve().parents[2]
PROC = ROOT / "data" / "processed"

import sys
sys.path.insert(0, str(ROOT / "backend" / "ingestion"))
from entities import extract_entities  # noqa: E402

DOC_TYPE_WEIGHT = {
    "incident_report": 3.0,
    "work_order_rollup": 2.5,
    "inspection_rollup": 2.5,
    "standard": 2.2,
    "sop": 2.0,
    "work_order": 1.6,
    "inspection": 1.6,
    "oem_manual": 1.4,
}

STOPWORDS = set("""a an and are as at be by did do does for from had has have how in is it of on
or that the this to was what when where which who why will with""".split())


@lru_cache(maxsize=1)
def load_store():
    chunks = [json.loads(l) for l in open(PROC / "chunks.jsonl")]
    by_id = {c["chunk_id"]: c for c in chunks}
    # entity -> chunk_ids inverted index
    inv: dict[str, list[str]] = {}
    for c in chunks:
        for vals in c["entity_index"].values():
            for v in vals:
                inv.setdefault(v, []).append(c["chunk_id"])
    graph = nx.node_link_graph(
        json.load(open(PROC / "graph.json")), edges="links",
        directed=True, multigraph=True,
    )
    return chunks, by_id, inv, graph


def query_entities(query: str) -> list[str]:
    return sorted({e.normalized for e in extract_entities(query) if e.type != "date"})


def graph_neighbors(graph: nx.MultiDiGraph, ents: list[str]) -> list[str]:
    ug = graph.to_undirected()
    out: set[str] = set()
    for e in ents:
        if e in ug:
            out.update(ug.neighbors(e))
    return sorted(out - set(ents))


def graph_trace(entity: str, hops: int = 2) -> list[dict]:
    """Edge list around an entity for the UI trace panel."""
    _, _, _, graph = load_store()
    ug = graph.to_undirected()
    if entity not in ug:
        return []
    nodes = nx.single_source_shortest_path_length(ug, entity, cutoff=hops)
    seen, edges = set(), []
    for u, v, d in graph.subgraph(nodes).edges(data=True):
        key = (u, d.get("rel"), v)
        if key in seen:
            continue
        seen.add(key)
        edges.append({
            "source": u, "rel": d.get("rel"), "target": v,
            "source_type": graph.nodes[u].get("node_type"),
            "target_type": graph.nodes[v].get("node_type"),
        })
    return edges


def keywords(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z]{3,}", text.lower()) if w not in STOPWORDS}


def retrieve(query: str, k: int = 8) -> dict:
    chunks, by_id, inv, graph = load_store()
    q_ents = query_entities(query)
    q_kw = keywords(query)

    scores: dict[str, float] = {}

    def bump(cid: str, s: float):
        scores[cid] = scores.get(cid, 0.0) + s

    # 1) exact entity hits
    for e in q_ents:
        for cid in inv.get(e, []):
            bump(cid, 5.0)

    # 2) graph-expanded hits (weaker)
    expanded = graph_neighbors(graph, q_ents)
    for e in expanded:
        for cid in inv.get(e, []):
            bump(cid, 1.2)

    # 3) keyword overlap over candidates (or whole corpus if no entities)
    candidates = list(scores) if scores else [c["chunk_id"] for c in chunks]
    for cid in candidates:
        c = by_id[cid]
        overlap = len(q_kw & keywords(c["text"]))
        if overlap:
            bump(cid, 0.6 * overlap)

    # 4) doc-type prior
    for cid in list(scores):
        scores[cid] *= DOC_TYPE_WEIGHT.get(by_id[cid]["doc_type"], 1.0)

    ranked = sorted(scores.items(), key=lambda x: -x[1])[:k]
    return {
        "query": query,
        "query_entities": q_ents,
        "expanded_entities": expanded,
        "results": [
            {
                "chunk_id": cid,
                "score": round(s, 2),
                "doc_type": by_id[cid]["doc_type"],
                "heading": by_id[cid]["heading"],
                "source_file": by_id[cid]["source_file"],
                "text": by_id[cid]["text"],
            }
            for cid, s in ranked
        ],
    }
