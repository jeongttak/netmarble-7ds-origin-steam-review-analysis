"""Classify negative reviews with the Claude API using one fixed prompt (prompts/classify_v1.md), so every review is judged the same way.
Usage: py scripts/09_llm_classify.py <first|holdout|sample|recent|new50> [limit]
PROMPT env var: v2 (default) = list EVERY complaint mentioned (prompts/classify_v2.md, output data/llm/<set>_v2.jsonl); v1 = primary + up to 2 secondary (data/llm/<set>.jsonl)
Key: read from .env (ANTHROPIC_API_KEY=...), never printed or saved elsewhere. Output: data/llm/<set>.jsonl (resumable; skips done reviews)."""
import json, os, sys, threading, pandas as pd, anthropic
from concurrent.futures import ThreadPoolExecutor
SET = sys.argv[1]; LIMIT = int(sys.argv[2]) if len(sys.argv) > 2 else None
CODES = ["launch", "bug_perf", "graphics", "bm", "grind", "balance", "combat", "content", "clone", "ip_story", "ux", "censor", "ops", "l10n", "other", "no_info"]
PV = os.environ.get("PROMPT", "v2")
PROMPT = open(f"prompts/classify_{PV}.md", encoding="utf-8").read()
MODEL, EFFORT = "claude-opus-5-5", "medium"
key = next(l.split("=", 1)[1].strip() for l in open(".env", encoding="utf-8-sig") if l.startswith("ANTHROPIC_API_KEY="))
client = anthropic.Anthropic(api_key=key)
SCHEMA_V2 = {"type": "object", "additionalProperties": False, "required": ["reason", "complaints", "primary"],
          "properties": {"reason": {"type": "string"}, "complaints": {"type": "array", "items": {"type": "string", "enum": CODES}},
                         "primary": {"type": "string", "enum": CODES}}}
SCHEMA = {"type": "object", "additionalProperties": False, "required": ["reason", "primary", "secondary"],
          "properties": {"reason": {"type": "string"}, "primary": {"type": "string", "enum": CODES},
                         "secondary": {"type": "array", "items": {"type": "string", "enum": CODES}}}}

s = pd.read_csv("data/sample_neg_1000_labeled_v2.csv", encoding="utf-8-sig", dtype={"review_id": str})
if SET in ("first", "holdout"):
    ids = pd.read_csv(f"data/validation/{'ai_labels_v1_hidden.csv' if SET == 'first' else 'holdout50_ids.csv'}", encoding="utf-8-sig", dtype={"review_id": str}).review_id
    df = s[s.review_id.isin(ids)]
elif SET == "sample": df = s
elif SET == "recent": df = pd.read_csv("data/sample_recent_neg_todo.csv", encoding="utf-8-sig", dtype={"review_id": str})
elif SET == "new50": df = pd.read_csv("data/validation/new50_ids.csv", encoding="utf-8-sig", dtype={"review_id": str}).merge(s, on="review_id")
df = df[["review_id", "language", "review"]].head(LIMIT) if LIMIT else df[["review_id", "language", "review"]]
os.makedirs("data/llm", exist_ok=True); out = f"data/llm/{SET}.jsonl" if PV == "v1" else f"data/llm/{SET}_{PV}.jsonl"
done = {json.loads(l)["review_id"] for l in open(out, encoding="utf-8")} if os.path.exists(out) else set()
todo = df[~df.review_id.isin(done)]; lock = threading.Lock(); usage = {"in": 0, "out": 0, "cache_read": 0}

def run(row):
    try:
        r = client.beta.messages.create(
            model=MODEL, max_tokens=4000, betas=["server-side-fallback-2026-07-01"], fallbacks="default",
            system=[{"type": "text", "text": PROMPT, "cache_control": {"type": "ephemeral"}}],
            output_config={"effort": EFFORT, "format": {"type": "json_schema", "schema": SCHEMA if PV == "v1" else SCHEMA_V2}},
            messages=[{"role": "user", "content": f"Review language: {row.language}\n<review>\n{row.review}\n</review>"}])
        if r.stop_reason == "refusal": res = {"primary": None, "secondary": [], "complaints": [], "reason": "refusal"}
        else: res = json.loads(next(b.text for b in r.content if b.type == "text"))
        if PV == "v1": res["secondary"] = [x for x in res["secondary"] if x != res["primary"]][:2]
        elif res["primary"]:
            c = list(dict.fromkeys(res["complaints"])) or [res["primary"]]
            if len(c) > 1: c = [x for x in c if x != "no_info"]
            if res["primary"] not in c: c.append(res["primary"])
            res["complaints"] = c
        res.update(review_id=row.review_id, model=r.model, stop=r.stop_reason)
        with lock:
            usage["in"] += r.usage.input_tokens; usage["out"] += r.usage.output_tokens; usage["cache_read"] += r.usage.cache_read_input_tokens or 0
            open(out, "a", encoding="utf-8").write(json.dumps(res, ensure_ascii=False) + "\n")
    except anthropic.APIStatusError as e: print("API error", row.review_id, e.status_code, str(e.message)[:150])
    except Exception as e: print("error", row.review_id, type(e).__name__, str(e)[:150])

with ThreadPoolExecutor(6) as ex: list(ex.map(run, [r for r in todo.itertuples()]))
cost = usage["in"] * 4 / 1e6 + usage["cache_read"] * 0.2 / 1e6 + usage["out"] * 20 / 1e6
print(f"{SET}: {len(todo)} sent, now {sum(1 for _ in open(out, encoding='utf-8'))} done | tokens in {usage['in']} cache_read {usage['cache_read']} out {usage['out']} | approx ${cost:.2f} (cache writes not counted)")
