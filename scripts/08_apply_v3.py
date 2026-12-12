"""v3 = v2 with only the primary-complaint rule changed (user's rule: if complaints are just listed -> the first one; otherwise -> the one stressed most by tone).
Only reviews with 2+ complaints were re-checked. Changes: data/labels_v3/primary_changes_*.txt (idx or review_id + new primary)
Output: data/sample_neg_1000_labeled_v3.csv, data/validation/ai_labels_{v2,v3}_hidden.csv, ai_labels_v3_holdout_hidden.csv"""
import glob, pandas as pd
ch = {}
for f in glob.glob("data/labels_v3/primary_changes_*.txt"):
    for l in open(f, encoding="utf-8"):
        if l.strip(): k, v = l.split(); ch[k] = v
def apply(d, key):
    d = d.copy(); n = 0
    for i, r in d.iterrows():
        k = str(r[key])
        if k in ch and ch[k] != r.label_primary:
            labs = [r.label_primary] + (str(r.label_secondary).split() if pd.notna(r.label_secondary) else [])
            assert ch[k] in labs, (k, ch[k], labs)  # the new primary must be one of the complaints already found
            d.at[i, "label_primary"] = ch[k]; d.at[i, "label_secondary"] = " ".join(x for x in labs if x != ch[k]); n += 1
    return d, n
s = pd.read_csv("data/sample_neg_1000_labeled_v2.csv", encoding="utf-8-sig", dtype={"review_id": str})
s3, n1 = apply(s, "idx")
s3.to_csv("data/sample_neg_1000_labeled_v3.csv", index=False, encoding="utf-8-sig")
print("sample changed:", n1, "| multi-complaint reviews in sample:", s.label_secondary.notna().sum())
for vset, src in [("", "ai_labels_v1_hidden.csv"), ("_holdout", "ai_labels_v2_holdout_hidden.csv")]:
    a = pd.read_csv(f"data/validation/{src}", encoding="utf-8-sig")
    for ver, d in [("v2", s), ("v3", s3)]:
        if vset == "_holdout" and ver == "v2": continue
        out = a[["val_no", "review_id", "idx"]].merge(d[["idx", "label_primary", "label_secondary"]], on="idx")
        assert len(out) == len(a); out.to_csv(f"data/validation/ai_labels_{ver}{vset}_hidden.csv", index=False, encoding="utf-8-sig")
