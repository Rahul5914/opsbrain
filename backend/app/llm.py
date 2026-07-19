"""
Answer synthesis over retrieved chunks.

Provider: Groq free tier (OpenAI-compatible), model llama-3.3-70b-versatile.
Set GROQ_API_KEY in the environment. Without a key (or on any API failure),
falls back to a deterministic extractive answer so the demo NEVER dies.
"""
import os
import re
from pathlib import Path

import requests

# Auto-load .env from repo root (kept out of git by .gitignore)
_env = Path(__file__).resolve().parents[2] / ".env"
if _env.exists():
    for _line in _env.read_text().splitlines():
        _line = _line.strip()
        if _line and not _line.startswith("#") and "=" in _line:
            _k, _, _v = _line.partition("=")
            os.environ.setdefault(_k.strip(), _v.strip())

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL = os.environ.get("GROQ_MODEL", "llama-3.3-70b-versatile")

SYSTEM = """You are OpsBrain, an industrial operations intelligence assistant for a refinery.
Answer the user's question using ONLY the provided document excerpts.

Rules:
- Cite every factual claim with the chunk id in square brackets, e.g. [IR-2024-011::c001].
- If excerpts disagree or are insufficient, say so explicitly.
- Always give the COMPLETE causal chain when explaining an incident: what happened -> every prior warning sign (work orders, inspections) -> which standard clause or rule was violated. Do not stop at the first cause.
- Be concise: an operations engineer is reading this on a plant floor.
- Never invent equipment tags, record numbers, or clause numbers not present in excerpts."""


def _context_block(results: list[dict], max_chars: int = 9000) -> str:
    parts, used = [], 0
    for r in results:
        block = f"--- [{r['chunk_id']}] ({r['doc_type']}) {r['heading']}\n{r['text']}\n"
        if used + len(block) > max_chars:
            break
        parts.append(block)
        used += len(block)
    return "\n".join(parts)


def _mock_answer(query: str, results: list[dict]) -> str:
    """Extractive fallback: top excerpts stitched with citations."""
    if not results:
        return ("No matching records found in the corpus for this query. "
                "Try referencing an equipment tag (e.g. P-101A) or a record id.")
    lines = [f"**Top findings for:** {query}\n"]
    for r in results[:4]:
        snippet = re.sub(r"\s+", " ", r["text"])[:300]
        lines.append(f"- {snippet}… `[{r['chunk_id']}]`")
    lines.append("\n*(Extractive mode — set GROQ_API_KEY for synthesized answers.)*")
    return "\n".join(lines)


def synthesize(query: str, results: list[dict]) -> dict:
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        return {"answer": _mock_answer(query, results), "mode": "extractive"}
    try:
        resp = requests.post(
            GROQ_URL,
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "model": MODEL,
                "temperature": 0.1,
                "max_tokens": 900,
                "messages": [
                    {"role": "system", "content": SYSTEM},
                    {"role": "user", "content":
                        f"Question: {query}\n\nDocument excerpts:\n{_context_block(results)}"},
                ],
            },
            timeout=30,
        )
        resp.raise_for_status()
        return {"answer": resp.json()["choices"][0]["message"]["content"], "mode": "groq"}
    except Exception as e:  # any failure -> demo keeps working
        fallback = _mock_answer(query, results)
        return {"answer": fallback, "mode": "extractive", "llm_error": str(e)[:200]}
