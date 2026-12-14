"""Do the complaints in the report still appear after the latest updates (2.0, 2026-08-25 onward)?
Input: all 241 negative reviews in 5 languages since 2.0 = 53 from the existing sample (v2) + 188 newly classified (data/labels_recent_188.txt, v2 criteria) -> v3 primary rule applied
Output: data/sample_recent_neg_241_labeled_v3.csv (contains review text, not uploaded), results/recent_*.csv"""
import pandas as pd
D = lambda x: pd.to_datetime(x, utc=True, format="ISO8601")
r = pd.read_csv("data/reviews_raw.csv", encoding="utf-8-sig", dtype={"review_id": str}); r["c"] = D(r.created_utc)
s = pd.read_csv("data/sample_neg_1000_labeled_v2.csv", encoding="utf-8-sig", dtype={"review_id": str})
t = pd.read_csv("data/sample_recent_neg_todo.csv", encoding="utf-8-sig", dtype={"review_id": str})
lab = {int(l.split()[0]): l.split()[1:] for l in open("data/labels_recent_188.txt", encoding="utf-8") if l.strip()}
t["label_primary"] = t.ridx.map(lambda i: lab[i][0]); t["label_secondary"] = t.ridx.map(lambda i: " ".join(lab[i][1:]) or None)
cols = ["review_id", "language", "created_utc", "playtime_at_review_min", "review", "label_primary", "label_secondary"]
s2 = s[D(s.created_utc) >= "2026-08-25"][cols]
rec = pd.concat([t[cols], s2], ignore_index=True); rec["c"] = D(rec.created_utc)
assert len(rec) == 241 and rec.review_id.is_unique
rec.drop(columns=["c"]).to_csv("data/sample_recent_neg_241_labeled_v2.csv", index=False, encoding="utf-8-sig")
# v3: same primary-rule changes as the sample (scripts/08_apply_v3.py); the 53 also in the sample follow the sample's idx
import glob
ch = {}
for f in glob.glob("data/labels_v3/primary_changes_*.txt"):
    for l in open(f, encoding="utf-8"):
        if l.strip(): k, v = l.split(); ch[k] = v
idmap = dict(zip(s.review_id, s.idx.astype(str)))
for i, row in rec.iterrows():
    k = idmap.get(row.review_id, row.review_id)
    if k in ch and ch[k] != row.label_primary:
        labs = [row.label_primary] + (str(row.label_secondary).split() if pd.notna(row.label_secondary) else [])
        assert ch[k] in labs
        rec.at[i, "label_primary"] = ch[k]; rec.at[i, "label_secondary"] = " ".join(x for x in labs if x != ch[k])
rec.drop(columns=["c"]).to_csv("data/sample_recent_neg_241_labeled_v3.csv", index=False, encoding="utf-8-sig")
import os
if os.environ.get("VER", "api") == "api":  # Claude API labels (scripts/09_llm_classify.py -> 12_apply_api.py); needs that file
    rec = pd.read_csv("data/sample_recent_neg_241_labeled_api.csv", encoding="utf-8-sig", dtype={"review_id": str}); rec["c"] = D(rec.created_utc)
def sh(d):
    d = d[d.label_primary != "no_info"]; return (d.label_primary.value_counts(normalize=True) * 100).round(1).rename(f"n={len(d)}")
spike = rec.c.between(pd.Timestamp("2026-11-23", tz="UTC"), pd.Timestamp("2026-12-01", tz="UTC"))
out = pd.concat([sh(rec).rename("all"), sh(rec[~spike]).rename("excl_11/23-30"), sh(rec[rec.language == "russian"]).rename("russian"),
                 sh(rec[rec.playtime_at_review_min < 300]).rename("lt5h"), sh(rec[rec.playtime_at_review_min >= 3000]).rename("50h+")], axis=1).fillna(0)
n = {"all": (rec.label_primary != "no_info").sum(), "excl_11/23-30": (rec[~spike].label_primary != "no_info").sum(),
     "russian": (rec[rec.language == "russian"].label_primary != "no_info").sum(),
     "lt5h": (rec[rec.playtime_at_review_min < 300].label_primary != "no_info").sum(), "50h+": (rec[rec.playtime_at_review_min >= 3000].label_primary != "no_info").sum()}
out.to_csv("results/recent_complaint_share_since_2_0.csv", encoding="utf-8-sig")
# MAIN METRIC: mention rate (every complaint mentioned, no ranking), compared with the launch 2 weeks in the same 5 languages (sample, weighted by real negatives)
def mn(d):
    d = d[d.label_primary != "no_info"]; labs = (d.label_primary + " " + d.label_secondary.fillna("")).str.split()
    return (labs.explode().value_counts() / len(d) * 100).round(1)
groups = {"all": rec, "excl_11/23-30": rec[~spike], "russian": rec[rec.language == "russian"], "lt5h": rec[rec.playtime_at_review_min < 300], "50h+": rec[rec.playtime_at_review_min >= 3000]}
mout = pd.concat({k: mn(v) for k, v in groups.items()}, axis=1).fillna(0)
mout.to_csv("results/recent_mention_since_2_0.csv", encoding="utf-8-sig"); print("[MENTION since 2.0]\n", mout.sort_values("all", ascending=False).to_string())
pd.Series(n).to_csv("results/recent_complaint_n_since_2_0.csv", encoding="utf-8-sig")
print("no_info:", (rec.label_primary == "no_info").sum(), "/", len(rec)); print(n); print(out.sort_values("all", ascending=False).to_string())
print("neg <5h share (5 langs since 2.0):", round((rec.playtime_at_review_min < 300).mean(), 3))
rr = r[(r.language == "russian") & (r.c >= "2026-08-25")]; rx = rr[~rr.c.between(pd.Timestamp("2026-11-23", tz="UTC"), pd.Timestamp("2026-12-01", tz="UTC"))]
print("RU rec since 2.0:", round(rr.voted_up.mean(), 3), len(rr), "| excl 11/23-30:", round(rx.voted_up.mean(), 3), len(rx))
