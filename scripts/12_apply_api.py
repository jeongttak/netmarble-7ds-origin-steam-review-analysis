"""Turn the API labels (data/llm/sample.jsonl, recent.jsonl) into the same CSV shape the analysis uses.
Output: data/sample_neg_1000_labeled_api.csv, data/sample_recent_neg_241_labeled_api.csv (review text inside: not uploaded), data/labels_api.csv (ids + labels only: uploaded)"""
import json, pandas as pd
def load(f):
    d = pd.DataFrame([json.loads(l) for l in open(f, encoding="utf-8")]).drop_duplicates("review_id", keep="last")
    d["label_secondary"] = d.secondary.map(lambda x: " ".join(x) or None)
    return d.rename(columns={"primary": "label_primary"})[["review_id", "label_primary", "label_secondary", "reason", "stop"]]
a = pd.concat([load("data/llm/sample.jsonl"), load("data/llm/recent.jsonl")]).drop_duplicates("review_id")
assert a.label_primary.notna().all(), a[a.label_primary.isna()]
s = pd.read_csv("data/sample_neg_1000_labeled_v2.csv", encoding="utf-8-sig", dtype={"review_id": str}).drop(columns=["label_primary", "label_secondary"])
s = s.merge(a[["review_id", "label_primary", "label_secondary"]], on="review_id", how="left"); assert s.label_primary.notna().all() and len(s) == 1000
s.to_csv("data/sample_neg_1000_labeled_api.csv", index=False, encoding="utf-8-sig")
r = pd.read_csv("data/sample_recent_neg_241_labeled_v2.csv", encoding="utf-8-sig", dtype={"review_id": str}).drop(columns=["label_primary", "label_secondary"])
r = r.merge(a[["review_id", "label_primary", "label_secondary"]], on="review_id", how="left"); assert r.label_primary.notna().all() and len(r) == 241
r.to_csv("data/sample_recent_neg_241_labeled_api.csv", index=False, encoding="utf-8-sig")
a[["review_id", "label_primary", "label_secondary"]].to_csv("data/labels_api.csv", index=False, encoding="utf-8-sig")
v3 = pd.read_csv("data/sample_neg_1000_labeled_v3.csv", encoding="utf-8-sig", dtype={"review_id": str}).set_index("review_id").label_primary
print("API vs v3 (manual) primary agreement on 1,000:", round((s.set_index("review_id").label_primary == v3).mean() * 100, 1), "%")
print(s.label_primary.value_counts().to_dict())
