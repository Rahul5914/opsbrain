"""
Compliance Gap Audit Agent.

A deliberately auditable multi-step agent (gather -> check -> judge -> report):
  1. GATHER: all work orders concerning pressure-relief valves (PSV-*).
  2. CHECK : deterministic rule checks derived from IS-SAF-012:
       - cl 7.3: post-reinstallation leak verification recorded in the WO
       - cl 7.5: passing PSVs rectified / compensated within 30 days (via status)
  3. JUDGE : each WO -> compliant / non_compliant / needs_review with evidence.
  4. REPORT: findings + (optional) LLM executive summary.

Deterministic checks are the point: an auditor can re-run and verify every
finding. The LLM only writes the narrative summary, never the verdicts.
"""
import csv
import re
from pathlib import Path

from llm import synthesize

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"

LEAK_TEST_PAT = re.compile(r"leak\s*(test|verification|check)|acoustic|bubble", re.I)


def gather_psv_work_orders() -> list[dict]:
    with open(RAW / "work_orders.csv") as f:
        rows = list(csv.DictReader(f))
    return [r for r in rows if r["equipment_tag"].startswith("PSV")]


def check(wo: dict) -> dict:
    evidence, verdict = [], "compliant"

    has_leak_test = bool(LEAK_TEST_PAT.search(wo["action_taken"]))
    if wo["status"] == "Completed" and not has_leak_test:
        verdict = "non_compliant"
        evidence.append(
            "Closed without a recorded leak verification — IS-SAF-012 cl. 7.3 "
            "requires leak test recorded in the work order before closure."
        )
    elif wo["status"] == "Completed":
        evidence.append("Leak verification recorded — satisfies IS-SAF-012 cl. 7.3.")

    if wo["status"] in ("Open", "Deferred"):
        verdict = "needs_review"
        evidence.append(
            f"Status is {wo['status']} — verify rectification timeline against "
            "IS-SAF-012 cl. 7.5 (30-day limit for passing relief valves)."
        )

    return {
        "work_order_id": wo["work_order_id"],
        "equipment_tag": wo["equipment_tag"],
        "date_raised": wo["date_raised"],
        "status": wo["status"],
        "action_taken": wo["action_taken"],
        "verdict": verdict,
        "evidence": evidence,
        "rule_refs": ["IS-SAF-012#7.3", "IS-SAF-012#7.5"],
    }


def run_audit(with_summary: bool = True) -> dict:
    findings = [check(wo) for wo in gather_psv_work_orders()]
    counts = {"compliant": 0, "non_compliant": 0, "needs_review": 0}
    for f in findings:
        counts[f["verdict"]] += 1

    result = {
        "agent": "compliance_gap_audit",
        "scope": "PSV work orders vs IS-SAF-012 clauses 7.3 & 7.5",
        "audited": len(findings),
        "counts": counts,
        "findings": findings,
    }

    if with_summary and findings:
        pseudo_chunks = [
            {
                "chunk_id": f["work_order_id"],
                "doc_type": "audit_finding",
                "heading": f"{f['equipment_tag']} {f['verdict']}",
                "text": f"{f['work_order_id']} ({f['date_raised']}, {f['status']}): "
                        + " ".join(f["evidence"]),
            }
            for f in findings
        ]
        s = synthesize(
            "Write a 4-6 sentence executive summary of this PSV compliance audit for "
            "the plant HSE manager. State how many work orders were audited, the key "
            "systemic gap, and the single most important corrective action.",
            pseudo_chunks,
        )
        result["summary"] = s["answer"]
        result["summary_mode"] = s["mode"]
    return result
