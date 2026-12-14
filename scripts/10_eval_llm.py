"""Compare API labels with the human answers, counting every complaint (no ranking).
Usage: py scripts/10_eval_llm.py <first|holdout|new50> [v1|v2]
- found (recall): of the complaints the person marked, the share the AI also marked
- correct (precision): of the complaints the AI marked, the share the person also marked
- per type: for each complaint type, does AI and person agree on whether the review mentions it (this is what the mention rate uses)"""
import json, sys, pandas as pd
from taxonomy import NAME2CODE
SET = sys.argv[1]; PV = sys.argv[2] if len(sys.argv) > 2 else "v2"
h = pd.read_csv(f"data/validation/eval_v1_{SET}.csv", encoding="utf-8-sig", dtype={"review_id": str})
a = pd.DataFrame([json.loads(l) for l in open(f"data/llm/{SET}{'' if PV == 'v1' else '_' + PV}.jsonl", encoding="utf-8")])
d = h.merge(a, on="review_id"); assert len(d) == len(h)
H = [{NAME2CODE.get(x.strip(), x.strip()) for x in [r.human_primary, r.human_sec1, r.human_sec2, getattr(r, 'human_sec3', None)] if isinstance(x, str) and x.strip()} for r in d.itertuples()]
A = [set(c) for c in d.complaints] if PV != "v1" else [set([p] + s) for p, s in zip(d.primary, d.secondary)]
tp = sum(len(x & y) for x, y in zip(H, A)); nh = sum(map(len, H)); na = sum(map(len, A))
codes = sorted(set().union(*H, *A) - {"no_info"})
cell = sum((c in x) == (c in y) for x, y in zip(H, A) for c in codes) / (len(d) * len(codes))
hp = d.human_primary.map(lambda x: NAME2CODE.get(x, x))  # (new50: column 1 is just the first listed, not a "core" answer)
print(f"[API {PV} / {SET}] {len(d)}건 | 사람 불만을 AI도 찾음 {tp/nh*100:.1f}% | AI 불만을 사람도 붙임 {tp/na*100:.1f}% | 묶음 완전일치 {sum(x == y for x, y in zip(H, A))/len(d)*100:.1f}%"
      f" | 유형별 언급 여부 일치 {cell*100:.1f}% | 리뷰당 불만 수 사람 {nh/len(d):.2f} / AI {na/len(d):.2f} | (참고) 핵심 불만 일치 {(d.primary == hp).mean()*100:.1f}%")
d["human_set"] = [" ".join(sorted(x)) for x in H]; d["ai_set"] = [" ".join(sorted(y)) for y in A]
d.to_csv(f"data/validation/eval_api{'' if PV == 'v1' else '_' + PV}_{SET}.csv", index=False, encoding="utf-8-sig")
if "-v" in sys.argv:
    for r, x, y in zip(d.itertuples(), H, A):
        if x != y: print(f"  #{r.val_no} 사람만 {sorted(x - y)} AI만 {sorted(y - x)} | {str(r[3])[:80]}")
