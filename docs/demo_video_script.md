# OpsBrain — Demo Video Script (target 3:30, hard max 4:00)

**Setup before recording:** server running with GROQ_API_KEY set · browser at
localhost:8000, 100% zoom, bookmarks bar hidden · close all other tabs ·
do a full dry run once · record at 1080p with cursor visible · use OBS or
built-in screen recorder · speak slightly slower than feels natural.

Screen-record everything; face cam optional (small corner overlay is a nice touch).

---

## SHOT 1 — The hook (0:00–0:25) · slide or plain title screen

> "In January 2025, eight workers died at a steel plant where every warning
> signal already existed — in different systems that never talked to each other.
> Indian plants run seven to twelve disconnected document systems. The data is
> there. The intelligence layer isn't. I built OpsBrain to be that layer."

*Cut to the app.*

## SHOT 2 — Orientation (0:25–0:45) · app home

Move cursor over the title block, then each panel as you speak.

> "OpsBrain ingests work orders, inspection records, incident reports, SOPs,
> safety standards and OEM manuals — here, a full synthetic corpus for a
> fictional refinery unit — and turns them into an entity-indexed store plus
> a knowledge graph. 168 chunks, 185 nodes, 230 edges, built in seconds."

## SHOT 3 — The money shot (0:45–1:45) · ask the fire question

Click the sample **"Why did P-101A catch fire?"**. Let the answer render fully.

> "Watch what happens when I ask why pump P-101A caught fire. OpsBrain parses
> the equipment tag from my question, pulls the incident report — and then the
> knowledge graph does what no single document can: it connects the fire to a
> seal-repair work order that was deferred for lack of spares… and to a
> vibration inspection one month earlier that flagged this exact pump… and to
> the safety standard clause that says a deferral in that situation must be
> escalated. Every claim is cited to the exact source record."

Point at the trace panel; click **IS-SAF-034#6.2** tag-plate.

> "This causal chain — incident, deferred work, ignored warning, violated rule —
> is exactly the pattern that investigation reports find after fatalities.
> OpsBrain surfaces it in two seconds, before the next one."

## SHOT 4 — Pivot & history (1:45–2:15)

Click the **P-101A** tag-plate, then ask **"Full maintenance history of E-204"**.

> "Every tag is clickable — maintenance, inspections, HSE and standards views
> pivot around any asset. Equipment histories are pre-materialised at ingestion,
> so a question that normally means searching three systems is one retrieval hop."

## SHOT 5 — Compliance agent (2:15–3:00)

Click **Run PSV audit**. Let counts + summary render.

> "OpsBrain also runs agents. This one audits every relief-valve work order
> against two clauses of the plant's safety standard. Eight audited: one
> compliant, four non-compliant — closed without the mandatory leak test —
> three needing review. And here's the design decision that matters for
> industry: the verdicts are deterministic code, re-runnable by any auditor.
> The LLM only writes the narrative. In safety-critical operations,
> 'the model said so' is not an audit trail. This is."

## SHOT 6 — Architecture & close (3:00–3:30) · architecture diagram

Show docs/architecture.png full screen.

> "Under the hood: deterministic ingestion, entity-first retrieval with graph
> expansion — embeddings optional, hallucination-resistant by construction —
> Groq-hosted Llama for synthesis with an extractive fallback, FastAPI
> throughout. Every component has a straight production analogue:
> Elasticsearch for the index, Neo4j for the graph.
> OpsBrain: the intelligence layer Indian industry already has the data for.
> Thank you."

---

## Recording checklist
- [ ] Dry run completed; all 4 interactions render correctly
- [ ] GROQ_API_KEY set (answers show "LLAMA-3.3-70B · GROQ" in the header)
- [ ] Timer visible to you while recording; each shot within budget
- [ ] Audio: quiet room, phone on silent, mic 15–20 cm away
- [ ] Exported at 1080p, checked audio sync, under 4:00
- [ ] Uploaded (YouTube unlisted or Drive with link-sharing ON) and link tested
      in an incognito window
