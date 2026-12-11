import sys, pandas as pd
a, b = int(sys.argv[1]), int(sys.argv[2])
s = pd.read_csv("data/sample_neg_1000.csv", encoding="utf-8-sig")
for i in range(a, min(b, len(s))):
    r = s.loc[i]
    t = " ".join(str(r.review).split())
    print(f"{i}|{r.language[:2]}|{t[:600]}")
