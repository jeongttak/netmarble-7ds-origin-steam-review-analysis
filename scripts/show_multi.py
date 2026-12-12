"""Print reviews with 2+ complaints so the primary can be re-chosen under the v3 rule. Usage: show_multi.py <sample|recent> <start> <end> <out>"""
import sys, pandas as pd
src, a, b, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
f = {"sample": "data/sample_neg_1000_labeled_v2.csv", "recent": "data/sample_recent_neg_241_labeled_v2.csv"}[src]
d = pd.read_csv(f, encoding="utf-8-sig", dtype={"review_id": str})
key = "idx" if src == "sample" else "review_id"
d = d[d.label_secondary.notna()].reset_index(drop=True).iloc[a:b]
with open(out, "w", encoding="utf-8") as fo:
    for _, r in d.iterrows():
        fo.write(f"{r[key]}|{r.language[:2]}|{r.label_primary} {r.label_secondary}|{' '.join(str(r.review).split())[:700]}\n")
