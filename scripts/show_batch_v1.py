import sys, pandas as pd
a, b, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
m = pd.read_csv("data/sample_neg_1000_labeled_v1.csv", encoding="utf-8-sig")
with open(out, "w", encoding="utf-8") as f:
    for _, r in m[(m.idx >= a) & (m.idx < b)].iterrows():
        t = " ".join(str(r.review).split())
        sec = r.label_secondary if isinstance(r.label_secondary, str) else ""
        f.write(f"{r.idx}|{r.language[:2]}|v1={r.label_primary} {sec}|{t[:450]}\n")
