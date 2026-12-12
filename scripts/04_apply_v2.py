"""v1 라벨에 v2 수정분(data/labels_v2/changes_*.txt)을 덮어써 v2 라벨 파일을 만든다.
수정분 형식: 'idx 핵심 [부가 부가]' 한 줄에 한 건. 없는 줄은 v1 라벨 그대로."""
import glob, pandas as pd
V2 = {"launch","bug_perf","bm","grind","balance","combat","graphics","content","clone","ip_story",
      "ux","censor","ops","l10n","other","no_info"}
m = pd.read_csv("data/sample_neg_1000_labeled_v1.csv", encoding="utf-8-sig", dtype={"review_id": str})
m = m.rename(columns={"label_primary": "v1_primary", "label_secondary": "v1_secondary"})
m["label_primary"], m["label_secondary"] = m.v1_primary, m.v1_secondary
n = 0
for f in sorted(glob.glob("data/labels_v2/changes_*.txt")):
    for line in open(f, encoding="utf-8"):
        p = line.split()
        if not p: continue
        idx, labs = int(p[0]), p[1:]
        assert all(l in V2 for l in labs), line
        assert (m.idx == idx).sum() == 1, idx
        m.loc[m.idx == idx, "label_primary"] = labs[0]
        m.loc[m.idx == idx, "label_secondary"] = " ".join(labs[1:3]) if len(labs) > 1 else None
        n += 1
assert m.label_primary.isin(V2).all()
m.to_csv("data/sample_neg_1000_labeled_v2.csv", index=False, encoding="utf-8-sig")
print("changed rows:", n, "| primary changed:", (m.label_primary != m.v1_primary).sum())
print(pd.concat([m.v1_primary.value_counts().rename("v1"), m.label_primary.value_counts().rename("v2")], axis=1).fillna(0).astype(int).to_string())
