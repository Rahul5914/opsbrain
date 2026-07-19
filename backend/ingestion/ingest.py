"""
Ingestion: raw heterogeneous documents -> unified structured-Markdown chunk store.

Design (embedding-free, BANANA-style philosophy, clean-room implementation):
  1. Every source doc becomes one DocRecord with typed metadata.
  2. Markdown docs are split by heading sections; CSVs become one chunk per row
     PLUS a per-equipment rollup chunk (so "history of P-101A" is one hop).
  3. Every chunk carries its extracted entities -> the retrieval layer can do
     exact entity-match retrieval before any semantic fallback.

Output: data/processed/chunks.jsonl  +  data/processed/corpus_stats.json
"""
import csv
import json
import re
from pathlib import Path

from entities import extract_entities, entity_index

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"


def split_markdown_sections(text: str) -> list[tuple[str, str]]:
    """Split markdown by ## headings; keep the # title as context on each."""
    title_m = re.search(r"^#\s+(.+)$", text, re.MULTILINE)
    title = title_m.group(1).strip() if title_m else "Untitled"
    parts = re.split(r"(?=^##\s)", text, flags=re.MULTILINE)
    sections = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        head_m = re.match(r"^##\s+(.+)$", p, re.MULTILINE)
        heading = head_m.group(1).strip() if head_m else "Preamble"
        sections.append((f"{title} > {heading}", p))
    return sections


def chunk_id(doc_id: str, i: int) -> str:
    return f"{doc_id}::c{i:03d}"


def ingest_markdown(path: Path, doc_type: str, chunks: list):
    text = path.read_text()
    doc_id = path.stem
    for i, (heading, body) in enumerate(split_markdown_sections(text)):
        ents = extract_entities(body)
        chunks.append({
            "chunk_id": chunk_id(doc_id, i),
            "doc_id": doc_id,
            "doc_type": doc_type,
            "source_file": str(path.relative_to(ROOT)),
            "heading": heading,
            "text": body,
            "entities": [e.to_dict() for e in ents],
            "entity_index": entity_index(ents),
        })


def ingest_csv(path: Path, doc_type: str, key_field: str, chunks: list):
    doc_id = path.stem
    with open(path) as f:
        rows = list(csv.DictReader(f))

    # 1) row-level chunks
    for i, row in enumerate(rows):
        body = "\n".join(f"- **{k}**: {v}" for k, v in row.items())
        rec_id = row.get(key_field, f"row{i}")
        text = f"### {doc_type.replace('_', ' ').title()} {rec_id}\n{body}"
        ents = extract_entities(text)
        chunks.append({
            "chunk_id": f"{doc_id}::{rec_id}",
            "doc_id": doc_id,
            "doc_type": doc_type,
            "source_file": str(path.relative_to(ROOT)),
            "heading": rec_id,
            "text": text,
            "entities": [e.to_dict() for e in ents],
            "entity_index": entity_index(ents),
        })

    # 2) per-equipment rollup chunks (history views)
    by_eq: dict[str, list[dict]] = {}
    for row in rows:
        tag = row.get("equipment_tag")
        if tag:
            by_eq.setdefault(tag, []).append(row)
    date_key = "date_raised" if "date_raised" in rows[0] else "date"
    for tag, group in by_eq.items():
        group.sort(key=lambda r: r.get(date_key, ""))
        lines = [f"### {tag} — {doc_type.replace('_', ' ')} history ({len(group)} records)"]
        for r in group:
            rec = r.get(key_field, "")
            desc = r.get("problem_description") or r.get("finding") or ""
            status = r.get("status") or r.get("result") or ""
            lines.append(f"- {r.get(date_key,'')} | {rec} | {desc} | {status}")
        text = "\n".join(lines)
        ents = extract_entities(text)
        chunks.append({
            "chunk_id": f"{doc_id}::rollup::{tag}",
            "doc_id": doc_id,
            "doc_type": f"{doc_type}_rollup",
            "source_file": str(path.relative_to(ROOT)),
            "heading": f"{tag} history",
            "text": text,
            "entities": [e.to_dict() for e in ents],
            "entity_index": entity_index(ents),
        })


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    chunks: list[dict] = []

    ingest_csv(RAW / "work_orders.csv", "work_order", "work_order_id", chunks)
    ingest_csv(RAW / "inspection_records.csv", "inspection", "inspection_id", chunks)
    for p in sorted((RAW / "incident_reports").glob("*.md")):
        ingest_markdown(p, "incident_report", chunks)
    for p in sorted((RAW / "sop").glob("*.md")):
        ingest_markdown(p, "sop", chunks)
    for p in sorted((RAW / "standards").glob("*.md")):
        ingest_markdown(p, "standard", chunks)
    for p in sorted((RAW / "oem_manuals").glob("*.md")):
        ingest_markdown(p, "oem_manual", chunks)

    with open(OUT / "chunks.jsonl", "w") as f:
        for c in chunks:
            f.write(json.dumps(c) + "\n")

    # corpus stats — useful for the doc & demo
    from collections import Counter
    stats = {
        "total_chunks": len(chunks),
        "by_doc_type": dict(Counter(c["doc_type"] for c in chunks)),
        "unique_entities": {},
    }
    all_ents: dict[str, set] = {}
    for c in chunks:
        for t, vals in c["entity_index"].items():
            all_ents.setdefault(t, set()).update(vals)
    stats["unique_entities"] = {k: len(v) for k, v in sorted(all_ents.items())}
    with open(OUT / "corpus_stats.json", "w") as f:
        json.dump(stats, f, indent=2)
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
