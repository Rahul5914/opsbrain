"""Build the ET AI Hackathon Phase-2 submission document for OpsBrain."""
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image,
                                Table, TableStyle, HRFlowable, KeepTogether)

INK = HexColor("#16262E"); SOFT = HexColor("#4A5A62")
ORANGE = HexColor("#E8630A"); STEEL = HexColor("#3E6C8E")
PAPER = HexColor("#F6F7F4"); LINE = HexColor("#C9D1CC")

ss = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=ss["Heading1"], fontName="Helvetica-Bold",
                    fontSize=15, textColor=INK, spaceBefore=14, spaceAfter=6)
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontName="Helvetica-Bold",
                    fontSize=11.5, textColor=STEEL, spaceBefore=10, spaceAfter=4)
BODY = ParagraphStyle("BODY", parent=ss["Normal"], fontName="Helvetica",
                      fontSize=9.8, leading=14, textColor=INK, alignment=TA_LEFT,
                      spaceAfter=6)
MONO = ParagraphStyle("MONO", parent=BODY, fontName="Courier", fontSize=8.8,
                      leading=12, textColor=SOFT)
EYE = ParagraphStyle("EYE", parent=BODY, fontName="Courier-Bold", fontSize=8.5,
                     textColor=ORANGE, spaceBefore=2, spaceAfter=2)

doc = SimpleDocTemplate("OpsBrain_Submission.pdf", pagesize=A4,
                        leftMargin=18*mm, rightMargin=18*mm,
                        topMargin=16*mm, bottomMargin=16*mm,
                        title="OpsBrain — ET AI Hackathon 2026 Phase 2",
                        author="[Registered Participant Name]")
S = []

def hr(): S.append(HRFlowable(width="100%", thickness=1, color=LINE, spaceAfter=8))
def P(t, st=BODY): S.append(Paragraph(t, st))

# ── Title band ──────────────────────────────────────────────────────────
tb = Table([[Paragraph("<b>OPSBRAIN</b> <font color='#E8630A'>\u25a0</font>  Unified Asset &amp; Operations Intelligence",
                       ParagraphStyle("t", parent=H1, fontSize=19, spaceBefore=0)),
             Paragraph("ET AI HACKATHON 2026<br/>PHASE 2 · BUILD SPRINT<br/>PROBLEM STATEMENT 8",
                       ParagraphStyle("tt", parent=MONO, fontSize=8, textColor=SOFT))]],
           colWidths=[124*mm, 50*mm])
tb.setStyle(TableStyle([("BOX",(0,0),(-1,-1),1.5,INK),("VALIGN",(0,0),(-1,-1),"MIDDLE"),
                        ("LEFTPADDING",(0,0),(-1,-1),10),("TOPPADDING",(0,0),(-1,-1),8),
                        ("BOTTOMPADDING",(0,0),(-1,-1),8),
                        ("LINEBEFORE",(1,0),(1,0),0.75,LINE)]))
S.append(tb); S.append(Spacer(1, 4))
P("Participant: <b>[Registered Name]</b> &nbsp;·&nbsp; GitHub: <b>[repo URL]</b> &nbsp;·&nbsp; Demo video: <b>[video URL]</b>", MONO)
S.append(Spacer(1, 6))

# ── 1. Problem & Business Impact ───────────────────────────────────────
P("1 · THE PROBLEM AND WHY IT MATTERS", H1); hr()
P("Professionals in asset-intensive industries spend roughly a third of their working "
  "hours hunting for information that already exists somewhere in the organisation. A "
  "typical large Indian plant runs 7–12 disconnected document systems: work orders in the "
  "CMMS, inspection findings with the NDT contractor, incident reports in HSE archives, "
  "SOPs on a shared drive, standards in binders. This fragmentation is not an inconvenience "
  "— it contributes to an estimated 18–22% of unplanned downtime events, and it turns "
  "preventable accidents into fatalities when a deferred repair, an ignored condition-"
  "monitoring finding, and a safety rule sit in three different systems that never talk.")
P("The knowledge cliff makes it urgent: about a quarter of India's experienced industrial "
  "engineers will retire within a decade. Their undocumented judgement — <i>which</i> pump "
  "history matters, <i>which</i> clause applies — leaves with them unless it is captured as "
  "connected, queryable intelligence.")
P("BUSINESS IMPACT (25% OF EVALUATION)", EYE)
P("OpsBrain's target outcomes, all measurable: <b>(a)</b> time-to-answer for operational "
  "queries reduced from tens of minutes of manual cross-system search to seconds with cited "
  "sources; <b>(b)</b> compliance gaps surfaced continuously instead of at annual audit — in "
  "our demo corpus the agent finds 4 non-compliant PSV reinstallations that a manual review "
  "missed; <b>(c)</b> repeat incidents prevented by making the incident → deferred-work → "
  "ignored-warning chain visible <i>before</i> the next occurrence, not in the post-mortem.")

# ── 2. Solution & Innovation ───────────────────────────────────────────
P("2 · THE SOLUTION AND WHAT IS GENUINELY NEW", H1); hr()
P("OpsBrain ingests heterogeneous industrial documents — work orders, inspection records, "
  "incident reports, SOPs, internal safety standards, OEM manuals — and turns them into a "
  "single intelligence layer: an entity-indexed chunk store plus a knowledge graph, exposed "
  "through a conversational console where <b>every answer cites the exact source record</b>.")
P("INNOVATION (25% OF EVALUATION) — THREE DELIBERATE BETS", EYE)
P("<b>1. Entity-first, embedding-optional retrieval.</b> Industrial text is dense with exact "
  "identifiers (P-101A, WO-2024-1004, IS-SAF-012 §7.3). We extract them deterministically "
  "with character offsets using the same extractor at ingestion and at query time, index "
  "chunks by entity, and resolve most queries by exact match plus graph traversal. Vector "
  "similarity is a fallback, not the foundation. The result is auditable, hallucination-"
  "resistant retrieval with zero embedding infrastructure cost — a deliberate contrast to "
  "the default RAG-over-PDFs recipe.")
P("<b>2. A knowledge graph that answers 'why', not just 'what'.</b> Ingestion links records "
  "into CONCERNS / CITES / MENTIONS / GOVERNED_BY edges. Asking about the P-101A pump fire "
  "traces: incident IR-2024-011 → deferred seal-repair WO-2024-1004 → ignored vibration "
  "warning INSP-2024-503 → violated deferral rule IS-SAF-034 §6.2. One question, the full "
  "causal chain, every hop clickable and citable.")
P("<b>3. Deterministic agents, narrative LLM.</b> The compliance audit agent's verdicts are "
  "code — rule checks derived from standard clauses — and only the executive narrative is "
  "LLM-written. An auditor can re-run and verify every finding. In safety-critical industry, "
  "'the model said so' is not an acceptable audit trail; this design makes the AI usable "
  "where it would otherwise be rejected.")

# ── 3. Architecture ────────────────────────────────────────────────────
S.append(KeepTogether([Paragraph("3 · ARCHITECTURE", H1),
                       HRFlowable(width="100%", thickness=1, color=LINE, spaceAfter=8),
                       Image("architecture.png", width=174*mm, height=112*mm)]))
S.append(Spacer(1, 4))
P("TECHNICAL EXCELLENCE (20% OF EVALUATION)", EYE)
P("<b>Pipeline.</b> Markdown documents are chunked by heading sections; CSVs become one "
  "chunk per record <i>plus</i> pre-materialised per-equipment rollup chunks, so 'full "
  "history of E-204' is a single retrieval hop instead of a 60-record scatter-gather. "
  "Nine entity types are extracted with offsets (equipment tags, work orders, inspections, "
  "permits, incidents, SOPs, standards, standard clauses, dates). Output: 168 chunks with "
  "inverted entity index; graph of 185 nodes / 230 edges (NetworkX node-link JSON, "
  "Neo4j-ready).")
P("<b>Retrieval scoring.</b> Exact entity hits (+5.0) → 1-hop graph-expanded records "
  "(+1.2) → keyword overlap (+0.6/term) → multiplied by a doc-type prior (incident 3.0, "
  "rollup 2.5, standard 2.2 …). Simple, inspectable, and tuned for causal questions.")
P("<b>Answer synthesis.</b> Groq-hosted Llama-3.3-70B at temperature 0.1 with cite-every-"
  "claim prompting; chunk ids in square brackets render as clickable tag-plates. A "
  "deterministic extractive fallback engages on any API failure — the demo cannot die.")
P("<b>Stack.</b> Python 3.12 · FastAPI · NetworkX · Groq API · vanilla-JS console (Next.js "
  "port planned). Zero-dependency retrieval core; ~1,300 lines total, all reproducible from "
  "the repo in under two minutes.", BODY)

# ── 4. Evaluation ──────────────────────────────────────────────────────
P("4 · EVALUATION AGAINST THE STATED FOCUS AREAS", H1); hr()
rows = [
    ["Stated evaluation focus", "How OpsBrain demonstrates it"],
    ["Entity extraction accuracy",
     "Deterministic extraction on tag-formatted text; 9 types with offsets; verifiable by re-running on any document in the repo."],
    ["Query answer quality",
     "Cite-every-claim answers; multi-hop causal questions (pump fire, compressor trip) answered with exact record citations."],
    ["Knowledge graph linkage completeness",
     "185 nodes / 230 edges across 6 document types; GOVERNED_BY edges derived, not hand-written; trace API exposes any neighborhood."],
    ["Time-to-answer vs traditional search",
     "Sub-second retrieval + ~1–2 s synthesis vs manual search across 6 systems; measured live in the demo."],
    ["Compliance gap detection",
     "8 PSV work orders audited against IS-SAF-012 §7.3/§7.5 → 1 compliant, 4 non-compliant, 3 needs-review; every verdict carries evidence text."],
    ["Cross-functional discovery",
     "Clickable tag-plates pivot between maintenance, inspection, HSE and standards views — the connection no single team member holds."],
]
t = Table([[Paragraph(f"<b>{r[0]}</b>", BODY), Paragraph(r[1], BODY)] for r in rows],
          colWidths=[52*mm, 122*mm])
t.setStyle(TableStyle([
    ("BOX",(0,0),(-1,-1),1.2,INK), ("INNERGRID",(0,0),(-1,-1),0.5,LINE),
    ("BACKGROUND",(0,0),(-1,0),PAPER), ("VALIGN",(0,0),(-1,-1),"TOP"),
    ("LEFTPADDING",(0,0),(-1,-1),6), ("RIGHTPADDING",(0,0),(-1,-1),6),
    ("TOPPADDING",(0,0),(-1,-1),4), ("BOTTOMPADDING",(0,0),(-1,-1),4),
]))
S.append(t); S.append(Spacer(1, 6))
P("The demo corpus is fully synthetic (fictional 'Sagarmala Petrochem, Unit-3') but "
  "structured exactly like real plant records, with cross-references planted so multi-hop "
  "reasoning is provable — and no proprietary or personal data is involved.", MONO)

# ── 5. Scalability & UX ────────────────────────────────────────────────
P("5 · SCALABILITY (15%) AND USER EXPERIENCE (15%)", H1); hr()
P("<b>Scalability path.</b> Every component was chosen with a production analogue: the "
  "chunk store maps to any document DB or object store; the entity inverted index to "
  "OpenSearch/Elasticsearch keyword indices; the NetworkX graph exports node-link JSON "
  "loadable directly into Neo4j; the retrieval core is stateless and horizontally "
  "scalable behind FastAPI. Because retrieval is entity-first, cost scales with corpus "
  "size only at ingestion — query-time cost is an index lookup plus one bounded LLM call. "
  "Adding a new document system means one ingestion adapter, not a re-architecture; P&amp;ID "
  "drawing digitisation (vision) slots in as another adapter on the same contracts.")
P("<b>UX.</b> The console is built for a plant, not a lab: an engineering-drawing title "
  "block, equipment tag-plates as the core interaction (click any tag anywhere to pivot "
  "the knowledge trace), sample questions one tap away, and answers written for an "
  "engineer reading on the floor. The compliance board shows counts before findings — "
  "the manager's view first, the auditor's drill-down second.")

# ── 6. Roadmap ─────────────────────────────────────────────────────────
P("6 · WHAT WE BUILD NEXT", H1); hr()
P("<b>Near term:</b> P&amp;ID parsing adapter (vision) to link drawings into the graph; "
  "Neo4j backend with the same trace API; per-crew record-quality trending (the K-401 "
  "pattern in the demo corpus). <b>Then:</b> shift-handover integration so deferral "
  "escalations reach the people the rule says they must reach — closing the exact gap "
  "that turns deferred work orders into incidents.")
S.append(Spacer(1, 8))
P("Repository, corpus, and one-command reproduction instructions: <b>[GitHub URL]</b>", MONO)

doc.build(S)
print("OpsBrain_Submission.pdf built")
