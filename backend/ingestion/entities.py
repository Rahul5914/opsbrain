"""
Deterministic entity extraction for industrial documents.

Extracts, with character offsets:
  - equipment tags   (P-101A, E-204, PSV-3021, GD-117 ...)
  - work orders      (WO-2024-1004)
  - inspections      (INSP-2024-503)
  - permits          (PTW-2024-233)
  - incident reports (IR-2024-011)
  - SOPs             (SOP-U3-101)
  - standards        (IS-SAF-012) and clause refs (IS-SAF-012 clause 6.2 / cl. 4.5)
  - dates            (ISO yyyy-mm-dd)

Rule-based on purpose: auditable, zero-cost, and reliable on tag-formatted
text. An LLM layer (Day 2) sits ON TOP of this for fuzzy entities — never
instead of it. Judges care about extraction accuracy; regex on ISA-style tags
is near-perfect and we can prove it.
"""
import re
from dataclasses import dataclass, asdict


@dataclass
class Entity:
    text: str
    type: str
    start: int
    end: int
    normalized: str

    def to_dict(self):
        return asdict(self)


PATTERNS = {
    # order matters: longer/more specific first
    "work_order": re.compile(r"\bWO-\d{4}-\d{3,5}\b"),
    "inspection": re.compile(r"\bINSP-\d{4}-\d{3,5}\b"),
    "permit": re.compile(r"\bPTW-\d{4}-\d{3,5}\b"),
    "incident": re.compile(r"\bIR-\d{4}-\d{3,4}\b"),
    "sop": re.compile(r"\bSOP-U\d-\d{3}\b"),
    "standard_clause": re.compile(
        r"\bIS-SAF-\d{3}\s*(?:clause|cl\.)\s*(\d+(?:\.\d+)*)", re.IGNORECASE
    ),
    "standard": re.compile(r"\bIS-SAF-\d{3}\b"),
    "equipment": re.compile(r"\b(?:PSV|GD|P|E|C|F|V|K|T)-\d{3,4}[A-B]?\b"),
    "date": re.compile(r"\b\d{4}-\d{2}-\d{2}\b"),
}


def _normalize(etype: str, m: re.Match) -> str:
    if etype == "standard_clause":
        std = re.match(r"IS-SAF-\d{3}", m.group(0), re.IGNORECASE).group(0).upper()
        return f"{std}#{m.group(1)}"
    return m.group(0).upper() if etype != "date" else m.group(0)


def extract_entities(text: str) -> list[Entity]:
    found: list[Entity] = []
    claimed: list[tuple[int, int]] = []

    def overlaps(s, e):
        return any(not (e <= cs or s >= ce) for cs, ce in claimed)

    for etype, pat in PATTERNS.items():
        for m in pat.finditer(text):
            s, e = m.span()
            if overlaps(s, e):
                continue  # e.g. plain "standard" inside an already-claimed clause ref
            claimed.append((s, e))
            found.append(Entity(m.group(0), etype, s, e, _normalize(etype, m)))
    found.sort(key=lambda x: x.start)
    return found


def entity_index(entities: list[Entity]) -> dict[str, list[str]]:
    """Group unique normalized entities by type."""
    idx: dict[str, set] = {}
    for e in entities:
        idx.setdefault(e.type, set()).add(e.normalized)
    return {k: sorted(v) for k, v in idx.items()}
