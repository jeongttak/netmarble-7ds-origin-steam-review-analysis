"""What exactly do recent (since 2.0) monetization and operations complaints say? Sort them into fixed sub-types with the Claude API (one call per review, several sub-types allowed).
Input: data/sample_recent_neg_241_labeled_api.csv (reviews that mention bm or ops). Output: results/recent_bm_ops_subthemes.csv, data/llm/subthemes.jsonl (cache, not uploaded)"""
import json, os, pandas as pd, anthropic
from concurrent.futures import ThreadPoolExecutor
SUB = {"bm": {"p2w": "content or endgame (bosses, raids, leaderboards, co-op) effectively requires paying / pay-to-win",
              "dupes": "characters or weapons need duplicates / potential levels (P7, P10, constellations) to be usable",
              "free_currency": "too little free currency, pulls or rewards (events, anniversary, maintenance compensation)",
              "gacha_odds": "gacha rates, 50/50, pity, bad luck on banners",
              "power_creep": "new paid characters make older ones obsolete (power creep to sell units)",
              "price": "prices of packs, skins or currency are too high",
              "shop_push": "the shop or gacha is pushed early or with pop-ups",
              "greed_general": "only says the game/company is greedy or money-grabbing, nothing more specific"},
       "ops": {"delay": "updates, events or promised content delayed or cancelled",
               "communication": "poor communication, ignoring feedback, broken promises",
               "event_quality": "events are boring, reused or badly designed (incl. anniversary events)",
               "compensation": "too little compensation or rewards for problems or anniversaries",
               "update_direction": "disagrees with the direction of updates / system changes",
               "bugs_unfixed": "bugs introduced by patches or left unfixed"}}
key = next(l.split("=", 1)[1].strip() for l in open(".env", encoding="utf-8-sig") if l.startswith("ANTHROPIC_API_KEY="))
c = anthropic.Anthropic(api_key=key)
r = pd.read_csv("data/sample_recent_neg_241_labeled_api.csv", encoding="utf-8-sig", dtype={"review_id": str})
r["labs"] = (r.label_primary + " " + r.label_secondary.fillna("")).str.split()
out = "data/llm/subthemes.jsonl"; done = {json.loads(l)["review_id"] for l in open(out, encoding="utf-8")} if os.path.exists(out) else set()
def run(row):
    res = {"review_id": row.review_id}
    for k in ("bm", "ops"):
        if k not in row.labs: continue
        sch = {"type": "object", "additionalProperties": False, "required": ["sub"], "properties": {"sub": {"type": "array", "items": {"type": "string", "enum": list(SUB[k])}}}}
        sysm = ("A negative Steam review of 'The Seven Deadly Sins: Origin' complains about " + ("monetization" if k == "bm" else "operations / live service") +
                ". List every sub-type below that the review actually states (at least one). Use greed_general only if nothing more specific is said.\n" +
                "\n".join(f"- {a}: {b}" for a, b in SUB[k].items()))
        m = c.messages.create(model="claude-opus-5-5", max_tokens=2000, system=sysm, output_config={"effort": "low", "format": {"type": "json_schema", "schema": sch}},
                              messages=[{"role": "user", "content": f"<review>\n{row.review}\n</review>"}])
        res[k] = json.loads(next(b.text for b in m.content if b.type == "text"))["sub"]
    open(out, "a", encoding="utf-8").write(json.dumps(res, ensure_ascii=False) + "\n")
todo = r[r.labs.map(lambda x: "bm" in x or "ops" in x) & ~r.review_id.isin(done)]
with ThreadPoolExecutor(6) as ex: list(ex.map(run, todo.itertuples()))
s = pd.DataFrame([json.loads(l) for l in open(out, encoding="utf-8")]).merge(r[["review_id", "playtime_at_review_min"]], on="review_id")
rows = []
for k in ("bm", "ops"):
    d = s[s[k].notna()] if k in s else s.iloc[:0]
    for g, dd in [("all", d), ("50h+", d[d.playtime_at_review_min >= 3000])]:
        for sub in SUB[k]: rows.append({"type": k, "group": g, "sub": sub, "n": int(dd[k].map(lambda x: sub in x).sum()), "of": len(dd)})
t = pd.DataFrame(rows); t["pct"] = (t.n / t.of * 100).round(1); t.to_csv("results/recent_bm_ops_subthemes.csv", index=False, encoding="utf-8-sig")
print(t[t.group == "all"].sort_values(["type", "n"], ascending=[True, False]).to_string(index=False))
