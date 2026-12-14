"""Compare API labels (data/llm/<set>.jsonl) with the human answers. Usage: py scripts/10_eval_llm.py <first|holdout|new50>"""
import json, sys, pandas as pd
SET = sys.argv[1]
h = pd.read_csv(f"data/validation/eval_v1_{SET}.csv", encoding="utf-8-sig", dtype={"review_id": str})[["val_no", "review_id", "language", "human"]]
a = pd.DataFrame([json.loads(l) for l in open(f"data/llm/{SET}.jsonl", encoding="utf-8")])
d = h.merge(a, on="review_id"); assert len(d) == len(h), (len(d), len(h))
d["human_list"] = d.human.str.split(); d["human_primary"] = d.human_list.str[0]
d["hit_primary"] = d.primary == d.human_primary
d["hit_any"] = d.apply(lambda r: r.human_primary in [r.primary] + list(r.secondary), axis=1)
print(f"[API v1 / {SET}] {len(d)}건 | 핵심 불만 일치 {d.hit_primary.mean()*100:.1f}% | 사람 정답이 AI 라벨(주+부) 안에 {d.hit_any.mean()*100:.1f}%")
d.drop(columns=["human_list"]).to_csv(f"data/validation/eval_api_{SET}.csv", index=False, encoding="utf-8-sig")
for _, r in d[~d.hit_primary].iterrows(): print(f"  #{r.val_no} 사람={r.human} AI={r.primary}+{' '.join(r.secondary)} | {r.reason[:90]}")
