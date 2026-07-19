"""
Knowledge graph builder.

Nodes: equipment, work_order, inspection, incident, sop, standard, standard_clause, permit
Edges:
  - MENTIONS          chunk-derived: doc record -> entity it references
  - CONCERNS          work_order/inspection/incident -> equipment
  - CITES             incident/sop -> standard clause or SOP
  - GOVERNED_BY       equipment -> standard (via docs that link both)

Stored as data/processed/graph.json (node-link) — loadable by NetworkX or a
frontend force-graph. Neo4j optional later; this keeps Day 1 dependency-free.
"""
import json
from pathlib import Path

import networkx as nx

ROOT = Path(__file__).resolve().parents[2]
PROC = ROOT / "data" / "processed"

RECORD_TYPES = {
    "work_order": "work_order",
    "inspection": "inspection",
    "incident_report": "incident",
    "sop": "sop",
    "standard": "standard",
    "oem_manual": "oem_manual",
}

ENTITY_NODE_TYPES = {
    "equipment": "equipment",
    "work_order": "work_order",
    "inspection": "inspection",
    "permit": "permit",
    "incident": "incident",
    "sop": "sop",
    "standard": "standard",
    "standard_clause": "standard_clause",
}


def main():
    chunks = [json.loads(l) for l in open(PROC / "chunks.jsonl")]
    G = nx.MultiDiGraph()

    # document-record nodes
    doc_primary: dict[str, str] = {}  # doc_id -> its own primary entity id if any
    for c in chunks:
        if c["doc_type"].endswith("_rollup"):
            continue
        # CSV row chunks: heading == record id (WO-..., INSP-...)
        # markdown: doc_id is IR-..., SOP-..., IS-SAF-...
        rec = c["heading"] if c["doc_type"] in ("work_order", "inspection") else c["doc_id"]
        ntype = RECORD_TYPES.get(c["doc_type"])
        if ntype and not G.has_node(rec):
            G.add_node(rec, node_type=ntype, source_file=c["source_file"])
        doc_primary.setdefault(c["doc_id"], rec)

    # entity nodes + edges
    for c in chunks:
        if c["doc_type"].endswith("_rollup"):
            continue
        src = c["heading"] if c["doc_type"] in ("work_order", "inspection") else c["doc_id"]
        for etype, values in c["entity_index"].items():
            ntype = ENTITY_NODE_TYPES.get(etype)
            if not ntype:
                continue
            for v in values:
                if v == src:
                    continue  # self-reference
                if not G.has_node(v):
                    G.add_node(v, node_type=ntype)
                if etype == "equipment":
                    rel = "CONCERNS"
                elif etype in ("standard", "standard_clause", "sop"):
                    rel = "CITES"
                else:
                    rel = "MENTIONS"
                # dedup: one edge per (src, v, rel) — record all supporting chunks
                existing = None
                if G.has_edge(src, v):
                    for key, d in G[src][v].items():
                        if d.get("rel") == rel:
                            existing = d
                            break
                if existing is not None:
                    existing.setdefault("chunks", []).append(c["chunk_id"])
                else:
                    G.add_edge(src, v, rel=rel, chunks=[c["chunk_id"]])

    # derived GOVERNED_BY: equipment -> standard when an incident/sop links both
    for n, d in list(G.nodes(data=True)):
        if d.get("node_type") in ("incident", "sop"):
            eqs = [t for _, t in G.out_edges(n) if G.nodes[t]["node_type"] == "equipment"]
            stds = [t for _, t in G.out_edges(n)
                    if G.nodes[t]["node_type"] in ("standard", "standard_clause")]
            for e in eqs:
                for s in stds:
                    if not G.has_edge(e, s):
                        G.add_edge(e, s, rel="GOVERNED_BY", via=n)

    data = nx.node_link_data(G, edges="links")
    with open(PROC / "graph.json", "w") as f:
        json.dump(data, f, indent=1)

    by_type = {}
    for _, d in G.nodes(data=True):
        by_type[d["node_type"]] = by_type.get(d["node_type"], 0) + 1
    print(f"Graph: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")
    print("Nodes by type:", json.dumps(by_type, indent=2))


def trace(entity: str, hops: int = 2):
    """Debug helper: neighborhood of an entity — the 'why did X fail' view."""
    data = json.load(open(PROC / "graph.json"))
    G = nx.node_link_graph(data, edges="links", directed=True, multigraph=True)
    UG = G.to_undirected()
    if entity not in UG:
        print(f"{entity} not in graph")
        return
    nodes = nx.single_source_shortest_path_length(UG, entity, cutoff=hops)
    sub = G.subgraph(nodes)
    for u, v, d in sub.edges(data=True):
        print(f"{u} -[{d.get('rel')}]-> {v}")


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        trace(sys.argv[1])
    else:
        main()
