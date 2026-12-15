"""Analysis step 5: every number is computed from data/reviews_raw.csv (full) and data/sample_neg_1000_labeled_<VER>.csv (classification sample; VER env var, default "api" = Claude API labels, "v3" = earlier hand-applied labels).
Outputs: results/*.csv"""
import pandas as pd, numpy as np
LANGS = ["english", "brazilian", "russian", "spanish", "schinese"]
LAUNCH_END = pd.Timestamp("2026-03-30", tz="UTC")   # first 2 weeks after launch (03-16 ~ 03-29)
r = pd.read_csv("data/reviews_raw.csv", encoding="utf-8-sig")
r["voted_up"] = r.voted_up.astype(bool)
r["created"] = pd.to_datetime(r.created_utc, utc=True)
r["period"] = np.where(r.created < LAUNCH_END, "launch", "after")
r5 = r[r.language.isin(LANGS)]

# 1) Recommendation rate by language × period (full data)
t = r5.groupby(["language", "period"]).voted_up.agg(["mean", "size"]).unstack()
t.columns = [f"{a}_{b}" for a, b in t.columns]
t["all_rate"] = r5.groupby("language").voted_up.mean(); t["all_n"] = r5.groupby("language").size()
t.loc["(all 29 languages)"] = [r[r.period=="after"].voted_up.mean(), r[r.period=="launch"].voted_up.mean(),
                       (r.period=="after").sum(), (r.period=="launch").sum(), r.voted_up.mean(), len(r)]
t.round(4).to_csv("results/recommend_by_lang_period.csv", encoding="utf-8-sig"); print(t.round(3).to_string())

# 2) Monthly recommendation rate (full data, all languages + 5 languages)
r["month"] = r.created.dt.strftime("%Y-%m")
m = r.groupby("month").voted_up.agg(["mean", "size"]).rename(columns={"mean": "rate_all", "size": "n_all"})
w = r.assign(week=r.created.dt.tz_localize(None).dt.to_period("W-SUN").dt.start_time).groupby("week").voted_up.agg(["mean","size"])
m.round(4).to_csv("results/recommend_monthly.csv", encoding="utf-8-sig"); w.round(4).to_csv("results/recommend_weekly.csv", encoding="utf-8-sig")
print(m.round(3).to_string())

# 3) Playtime buckets (playtime at review time, full data)
bins = [-1, 60, 300, 1200, 3000, 6000, 10**9]; lab = ["<1h", "1-5h", "5-20h", "20-50h", "50-100h", "100h+"]
r["pt"] = pd.cut(r.playtime_at_review_min, bins, labels=lab)
p = r.groupby("pt", observed=False).voted_up.agg(["mean", "size"]); p["share_of_negatives"] = r[~r.voted_up].groupby("pt", observed=False).size() / (~r.voted_up).sum()
p.round(4).to_csv("results/playtime_buckets.csv", encoding="utf-8-sig"); print(p.round(3).to_string())

# 4) Complaint shares (classification sample, v2 labels)
import os
VER = os.environ.get("VER", "api")
s = pd.read_csv(f"data/sample_neg_1000_labeled_{VER}.csv", encoding="utf-8-sig")
s["period"] = s.period.replace({"launch_2w": "launch"})
s["labels"] = (s.label_primary + " " + s.label_secondary.fillna("")).str.split()
neg = r5[~r5.voted_up].groupby(["language", "period"]).size()          # population negatives
smp = s.groupby(["language", "period"]).size()
s["w"] = [neg[(l, p)] / smp[(l, p)] for l, p in zip(s.language, s.period)]  # weight per review = population count it represents
def share(df, by, col="label_primary", weighted=False):
    d = df[df.label_primary != "no_info"]
    ww = d.w if weighted else pd.Series(1.0, index=d.index)
    return (ww.groupby([d[c] for c in by] + [d[col]]).sum() / ww.groupby([d[c] for c in by]).sum()).unstack(fill_value=0)
# 4a) Primary complaint share by language (excl. no_info) — sample is 200 per language, period-proportional within language, so unweighted
a_all = share(s, ["language"]); a_after = share(s[s.period == "after"], ["language"])
a_all.round(4).to_csv("results/complaint_share_by_lang_all.csv", encoding="utf-8-sig")
a_after.round(4).to_csv("results/complaint_share_by_lang_after2w.csv", encoding="utf-8-sig")
cnt = s[s.label_primary != "no_info"].groupby(["language", "period"]).size().unstack(); cnt.to_csv("results/complaint_n_by_lang.csv", encoding="utf-8-sig")
# (old) unweighted mention rate by language, kept for reference
ex = s[s.label_primary != "no_info"].explode("labels")
men = (ex.groupby(["language", "labels"]).idx.nunique() / s[s.label_primary != "no_info"].groupby("language").size()).unstack(fill_value=0)
men.round(4).to_csv("results/complaint_mention_by_lang.csv", encoding="utf-8-sig")
# MAIN METRIC (from 2026-12-14): mention rate = share of reviews (that give any reason) mentioning each complaint type. No ranking between complaints.
def mention(df, by, weighted=False):
    d = df[df.label_primary != "no_info"]
    ww = d.w if weighted else pd.Series(1.0, index=d.index)
    e = d.assign(ww=ww).explode("labels")
    return (e.groupby([e[c] for c in by] + [e.labels]).ww.sum() / ww.groupby([d[c] for c in by]).sum()).unstack(fill_value=0)
s["pt"] = pd.cut(s.playtime_at_review_min, [-1, 300, 1200, 3000, 10**9], labels=["<5h", "5-20h", "20-50h", "50h+"])
m_all = mention(s, ["language"]); m_after = mention(s[s.period == "after"], ["language"])
m_per = mention(s, ["period"], weighted=True); m_pt = mention(s, ["pt"], weighted=True)
m_all.round(4).to_csv("results/mention_by_lang_all.csv", encoding="utf-8-sig"); m_after.round(4).to_csv("results/mention_by_lang_after2w.csv", encoding="utf-8-sig")
m_per.round(4).to_csv("results/mention_by_period_weighted.csv", encoding="utf-8-sig"); m_pt.round(4).to_csv("results/mention_by_playtime_weighted.csv", encoding="utf-8-sig")
m_tot = mention(s.assign(one="all"), ["one"], weighted=True); m_tot.round(4).to_csv("results/mention_overall_weighted.csv", encoding="utf-8-sig")
print("\n[MENTION by language, all]\n", (m_all*100).round(1).T.to_string()); print("\n[MENTION by language, after 2w]\n", (m_after*100).round(1).T.to_string())
print("\n[MENTION period, weighted]\n", (m_per*100).round(1).T.to_string()); print("\n[MENTION playtime, weighted]\n", (m_pt*100).round(1).T.to_string())
print("\n[MENTION overall, weighted]\n", (m_tot*100).round(1).T.to_string())
# (reference) primary-complaint shares below
# 4b) Launch 2 weeks vs after (5 languages combined, weighted by actual negative counts)
b = share(s, ["period"], weighted=True); b.round(4).to_csv("results/complaint_share_by_period_weighted.csv", encoding="utf-8-sig")
# 4c) By playtime bucket (5 languages combined, weighted)
s["pt"] = pd.cut(s.playtime_at_review_min, [-1, 300, 1200, 3000, 10**9], labels=["<5h", "5-20h", "20-50h", "50h+"])
c = share(s, ["pt"], weighted=True); c.round(4).to_csv("results/complaint_share_by_playtime_weighted.csv", encoding="utf-8-sig")
c_n = s[s.label_primary != "no_info"].groupby("pt", observed=False).size()
noinfo = s.groupby("language").label_primary.apply(lambda x: (x == "no_info").mean())
pd.set_option("display.width", 250)
print("\n[primary share, all periods]\n", (a_all*100).round(1).T.to_string())
print("\n[primary share, after 2 weeks]\n", (a_after*100).round(1).T.to_string(), "\n n:\n", cnt.to_string())
print("\n[mention rate]\n", (men*100).round(1).T.to_string())
print("\n[period, weighted]\n", (b*100).round(1).T.to_string())
print("\n[playtime, weighted]\n", (c*100).round(1).T.to_string(), "\n n:", c_n.to_dict())
print("\nno_info share by language:", noinfo.round(3).to_dict())

# 5) THREE PERIODS (added 2026-12-15): launch 2 weeks (03-16~03-29) / stable (03-30~08-24) / since 2.0 (08-25~)
#    launch & stable: the 1,000 sample; since 2.0: ALL 241 negatives in the 5 languages (data/sample_recent_neg_241_labeled_<VER>.csv).
#    Combined over languages with weights = real negatives per language x period / reviews used.
T2, T3 = pd.Timestamp("2026-03-30", tz="UTC"), pd.Timestamp("2026-08-25", tz="UTC")
def per3(c): return np.where(c < T2, "1_launch", np.where(c < T3, "2_stable", "3_since_2.0"))
r["p3"] = per3(pd.to_datetime(r.created_utc, utc=True, format="ISO8601")); r5 = r[r.language.isin(LANGS)]
rec = pd.read_csv(f"data/sample_recent_neg_241_labeled_{VER}.csv", encoding="utf-8-sig")
s3 = s.drop(columns=["w"]).assign(p3=per3(pd.to_datetime(s.created_utc, utc=True, format="ISO8601")))
s3 = pd.concat([s3[s3.p3 != "3_since_2.0"], rec.assign(p3="3_since_2.0")], ignore_index=True)
s3["labels"] = (s3.label_primary + " " + s3.label_secondary.fillna("")).str.split()
neg3 = r5[~r5.voted_up].groupby(["language", "p3"]).size(); used3 = s3.groupby(["language", "p3"]).size()
s3["w"] = [neg3[(l, p)] / used3[(l, p)] for l, p in zip(s3.language, s3.p3)]
m3 = mention(s3, ["p3"], weighted=True); m3.round(4).to_csv("results/mention_by_3periods_weighted.csv", encoding="utf-8-sig")
n3 = s3[s3.label_primary != "no_info"].groupby("p3").size()
rec3 = pd.DataFrame({"rec_rate_all29": r.groupby("p3").voted_up.mean(), "reviews_all29": r.groupby("p3").size(),
                     "rec_rate_5lang": r5.groupby("p3").voted_up.mean(), "neg_5lang": r5[~r5.voted_up].groupby("p3").size(),
                     "neg_share_50h+_all29": r[~r.voted_up].groupby("p3").playtime_at_review_min.apply(lambda x: (x >= 3000).mean()),
                     "neg_share_lt5h_all29": r[~r.voted_up].groupby("p3").playtime_at_review_min.apply(lambda x: (x < 300).mean()),
                     "classified_with_reason": n3})
rec3.round(4).to_csv("results/periods3_overview.csv", encoding="utf-8-sig")
ml3 = s3[s3.label_primary != "no_info"]; ml3 = mention(ml3, ["language", "p3"])  # per language, unweighted (small n in stable/2.0: 33-48 / 5-36)
ml3.round(4).to_csv("results/mention_by_lang_3periods.csv", encoding="utf-8-sig")
print("\n[3 PERIODS overview]\n", rec3.round(3).T.to_string()); print("\n[3 PERIODS mention, weighted]\n", (m3*100).round(1).T.to_string())
