"""Turn the API labels (data/llm/sample_v2.jsonl, recent_v2.jsonl: every complaint mentioned) into the CSV shape the analysis uses.
label_primary = the complaint stressed most (reference only), label_secondary = the other complaints mentioned. Together = every complaint mentioned.
Output: data/sample_neg_1000_labeled_api.csv, data/sample_recent_neg_241_labeled_api.csv (review text inside: not uploaded), data/labels_api.csv (ids + labels only: uploaded)"""
import json, pandas as pd
def load(f):
    d = pd.DataFrame([json.loads(l) for l in open(f, encoding="utf-8")]).drop_duplicates("review_id", keep="last")
    assert d.primary.notna().all(), d[d.primary.isna()]
    d["label_secondary"] = [" ".join(x for x in c if x != p) or None for c, p in zip(d.complaints, d.primary)]
    d["complaints"] = d.complaints.map(" ".join)
    return d.rename(columns={"primary": "label_primary"})[["review_id", "complaints", "label_primary", "label_secondary"]]
a = pd.concat([load("data/llm/sample_v2.jsonl"), load("data/llm/recent_v2.jsonl")]).drop_duplicates("review_id")
L = ["review_id", "label_primary", "label_secondary"]
s = pd.read_csv("data/sample_neg_1000_labeled_v2.csv", encoding="utf-8-sig", dtype={"review_id": str}).drop(columns=L[1:])
s = s.merge(a[L], on="review_id", how="left"); assert s.label_primary.notna().all() and len(s) == 1000
s.to_csv("data/sample_neg_1000_labeled_api.csv", index=False, encoding="utf-8-sig")
r = pd.read_csv("data/sample_recent_neg_241_labeled_v2.csv", encoding="utf-8-sig", dtype={"review_id": str}).drop(columns=L[1:])
r = r.merge(a[L], on="review_id", how="left"); assert r.label_primary.notna().all() and len(r) == 241
r.to_csv("data/sample_recent_neg_241_labeled_api.csv", index=False, encoding="utf-8-sig")
a[["review_id", "complaints", "label_primary"]].to_csv("data/labels_api.csv", index=False, encoding="utf-8-sig")
n = s.label_secondary.fillna("").str.split().str.len() + 1
print("complaints per review (sample): mean", round(n.mean(), 2), n.value_counts().sort_index().to_dict(), "| no_info", (s.label_primary == "no_info").sum())
