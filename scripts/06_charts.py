"""Turn the results/*.csv files from 05_analyze.py into PNG charts in charts/. (palette: dataviz reference palette, light)"""
import pandas as pd, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
plt.rcParams.update({"font.family": "Malgun Gothic", "axes.unicode_minus": False, "font.size": 10,
    "axes.edgecolor": "#cccccc", "axes.labelcolor": "#666666", "xtick.color": "#666666", "ytick.color": "#666666",
    "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 150, "savefig.bbox": "tight"})
TXT, TXT2, GRID = "#191919", "#666666", "#e6e6e6"
S1, S2 = "#257de0", "#f47230"
SEQ = LinearSegmentedColormap.from_list("blue", ["#ffffff", "#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"])
import os
VER = os.environ.get("VER", "api")
N_INFO = int((pd.read_csv(f"data/sample_neg_1000_labeled_{VER}.csv", encoding="utf-8-sig").label_primary != "no_info").sum())
_S = pd.read_csv(f"data/sample_neg_1000_labeled_{VER}.csv", encoding="utf-8-sig"); _S = _S[_S.label_primary != "no_info"]
PT_N = pd.cut(_S.playtime_at_review_min, [-1, 300, 1200, 3000, 10**9], labels=["<5h", "5-20h", "20-50h", "50h+"]).value_counts().to_dict()
LANG = {"english": "영어", "brazilian": "포르투갈어(브)", "russian": "러시아어", "spanish": "스페인어", "schinese": "중국어(간체)"}
KO = {"bug_perf": "버그·최적화", "launch": "접속·실행불가", "bm": "과금·가챠", "grind": "파밍·성장부담", "balance": "밸런스·난이도",
      "combat": "전투·조작감", "graphics": "그래픽", "content": "콘텐츠부족", "clone": "차별성부족(원신)", "ip_story": "원작·스토리·캐릭터",
      "ux": "UX·안내", "censor": "검열", "ops": "운영·업데이트", "l10n": "현지화·지역", "other": "기타"}
SRC = "자료: Steam 리뷰 API, 2026-03-16 ~ 2026-12-11 (UTC)"

# 1) Recommendation rate by language: first 2 weeks vs after
t = pd.read_csv("results/recommend_by_lang_period.csv", index_col=0).sort_values("all_rate")
fig, ax = plt.subplots(figsize=(7.5, 4)); y = np.arange(len(t)); h = 0.36
lab = [LANG.get(i, "전체(29개 언어)") for i in t.index]
for off, col, c, name in [(h/2, "mean_launch", S2, "출시 2주 (3/16~3/29)"), (-h/2, "mean_after", S1, "그 이후 (3/30~12/11)")]:
    ax.barh(y + off, t[col] * 100, h - 0.04, color=c, label=name)
    for yy, v in zip(y + off, t[col] * 100): ax.text(v + 1, yy, f"{v:.1f}%", va="center", fontsize=8.5, color=TXT)
ax.set_yticks(y, lab); ax.set_xlim(0, 100); ax.set_xlabel("추천 비율 (%)"); ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True)
ax.legend(frameon=False, loc="lower right", fontsize=9)
ax.set_title("언어별 추천 비율: 모든 언어에서 출시 2주 뒤 올라감", loc="left", color=TXT, fontsize=12, fontweight="bold")
fig.text(0, -0.02, SRC + " | 전체 16,873건", fontsize=8, color=TXT2); fig.savefig("charts/01_recommend_by_language.png"); plt.close()

# 2) Primary complaint share by language (heatmap): all periods / after 2 weeks
def heat(ax, df, title, n):
    df = df.reindex(order)[["english", "brazilian", "russian", "spanish", "schinese"]] * 100
    ax.imshow(df.values, cmap=SEQ, vmin=0, vmax=70, aspect="auto")
    for i in range(df.shape[0]):
        for j in range(df.shape[1]):
            v = df.values[i, j]; ax.text(j, i, f"{v:.0f}" if v >= 0.5 else "·", ha="center", va="center", fontsize=8.5, color="white" if v >= 40 else TXT)
    ax.set_xticks(range(5), [f"{LANG[c]}\n(n={n[c]})" for c in df.columns], fontsize=8.5); ax.set_yticks(range(len(order)), [KO[o] for o in order])
    ax.set_title(title, loc="left", fontsize=10.5, color=TXT); ax.tick_params(length=0)
    for s in ax.spines.values(): s.set_visible(False)
a = pd.read_csv("results/mention_by_lang_all.csv", index_col=0).T
b = pd.read_csv("results/mention_by_lang_after2w.csv", index_col=0).T
nn = pd.read_csv("results/complaint_n_by_lang.csv", index_col=0)
order = a.mean(axis=1).sort_values(ascending=False).index.tolist()
fig, axs = plt.subplots(1, 2, figsize=(12, 6.2), sharey=True)
heat(axs[0], a, "전체 기간", (nn.after + nn.launch).to_dict()); heat(axs[1], b.reindex(order).fillna(0), "출시 2주 이후만", nn.after.to_dict())
fig.suptitle("언어별 불만 언급률 (%): 러시아어는 접속, 중국어는 '원신 닮음', 포르투갈어·스페인어는 버그, 영어는 과금", x=0.01, ha="left", fontsize=12.5, fontweight="bold", color=TXT)
fig.text(0.01, -0.02, "비추천 리뷰 표본(언어당 200건)을 Claude API가 분류. 숫자 = 이유가 있는 리뷰 중 그 불만을 언급한 비율(%). 한 리뷰가 여러 불만을 말하면 모두 셈(합계 100% 아님). "
         "'이후만' 칸은 언어당 40~60건이라 오차가 큼.\n" + SRC, fontsize=8, color=TXT2)
fig.tight_layout(); fig.savefig("charts/02_complaint_share_by_language.png"); plt.close()

# 3) Complaint mention rate in 3 periods (launch 2 weeks / stable / since 2.0), 5 languages, weighted by real negatives
p = pd.read_csv("results/mention_by_3periods_weighted.csv", index_col=0).T * 100
ov = pd.read_csv("results/periods3_overview.csv", index_col=0)
p = p[(p.max(axis=1) >= 8)].copy(); p["d"] = p["3_since_2.0"] - p["1_launch"]; p = p.sort_values("d")
fig, ax = plt.subplots(figsize=(8, 5.2)); y = np.arange(len(p))
ax.hlines(y, p[["1_launch", "2_stable", "3_since_2.0"]].min(axis=1), p[["1_launch", "2_stable", "3_since_2.0"]].max(axis=1), color="#dddddd", lw=2)
for col, colr, lab in [("1_launch", S2, "출시 2주 (3/16~3/29)"), ("2_stable", "#84b9f3", "안정기 (3/30~8/24)"), ("3_since_2.0", "#1b64be", "2.0 이후 (8/25~12/11)")]:
    ax.scatter(p[col], y, s=58, color=colr, zorder=3, label=f"{lab}, n={int(ov.loc[col, 'classified_with_reason'])}", edgecolor="white", linewidth=1.5)
for yy, (mx, d) in zip(y, p[["d"]].assign(mx=p[["1_launch", "2_stable", "3_since_2.0"]].max(axis=1))[["mx", "d"]].values):
    ax.text(mx + 1.2, yy, f"{d:+.1f}%p", va="center", fontsize=8.5, color=TXT)
ax.set_yticks(y, [KO[i] for i in p.index]); ax.set_xlabel("불만 언급률 (%)"); ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True)
ax.legend(frameon=False, loc="lower right", fontsize=8.5); ax.set_xlim(0, 56)
ax.set_title("세 구간의 불만 변화: 과금·운영은 계속 늘고, 첫인상 불만은 줄고,\n버그는 안정기까지 그대로였다가 2.0 이후에야 줄어듦", loc="left", fontsize=12, fontweight="bold", color=TXT)
fig.text(0, -0.08, "5개 언어 비추천. 출시 2주·안정기는 표본 1,000건, 2.0 이후는 241건 전부. 언어·구간별 실제 비추천 수로 가중. 숫자 = 출시 2주 → 2.0 이후 변화.\n"
         "언급률 = 이유 있는 리뷰 중 그 불만을 언급한 비율(여러 개 셈). 한 구간이라도 8% 이상인 유형만. 안정기 n=217이라 약 ±7%p 오차.\n" + SRC, fontsize=8, color=TXT2)
fig.savefig("charts/03_complaint_launch_vs_after.png"); plt.close()

# 4) Weekly recommendation rate + update dates (two panels sharing the x axis: rate / review count)
w = pd.read_csv("results/recommend_weekly.csv", parse_dates=["week"]); u = pd.read_csv("data/updates.csv", parse_dates=["date_utc"])
fig, (a1, a2) = plt.subplots(2, 1, figsize=(11, 5.6), sharex=True, gridspec_kw={"height_ratios": [2.2, 1]})
a1.axvspan(pd.Timestamp("2026-11-23"), pd.Timestamp("2026-11-30"), color="#f2f2f2", zorder=0)
a1.text(pd.Timestamp("2026-11-26"), 18, "스팀 어워드\n추천 기간", ha="center", fontsize=7.5, color=TXT2)
for d, v in zip(u.date_utc, u.version):
    if v == "1.0": continue
    for ax in (a1, a2): ax.axvline(d, color="#cccccc", lw=0.8, ls=(0, (3, 3)), zorder=1)
    a1.text(d, 101, "출시" if v == "grand_launch" else v, ha="center", fontsize=7.5, color=TXT2)
x = w.week + pd.Timedelta(days=3)
a1.plot(x, w["mean"] * 100, color=S1, lw=2, zorder=3); a1.scatter(x, w["mean"] * 100, s=14, color=S1, zorder=4)
a1.axhline(61.1, color=TXT2, lw=0.8); a1.text(x.iloc[-1] + pd.Timedelta(days=4), 61.1, "전체 평균\n61.1%", fontsize=8, color=TXT2, va="center")
for lbl, dd in [("최저 34.6%: 반주년 모드 철회에\n프랑스어 항의 리뷰 집중", "2026-08-31"), ("최고 88.9%", "2026-11-23")]:
    r_ = w[w.week == dd].iloc[0]; a1.annotate(lbl, (r_.week + pd.Timedelta(days=3), r_["mean"] * 100), xytext=(8, -4 if "최저" in lbl else 2), textcoords="offset points", fontsize=8.5, color=TXT)
a1.set_ylim(0, 108); a1.set_ylabel("주간 추천 비율 (%)"); a1.yaxis.grid(True, color=GRID); a1.set_axisbelow(True)
a2.bar(x, w["size"], width=5, color="#9dc8f7"); a2.set_yscale("log"); a2.set_ylabel("주간 리뷰 수\n(로그)")
a1.set_title("주간 추천 비율과 업데이트 날짜 (점선 = 공식 패치노트의 버전 업데이트일)", loc="left", fontsize=12, fontweight="bold", color=TXT)
fig.text(0.01, -0.03, "주 = 월~일. 리뷰가 적은 주(30건 미만)는 한두 건에 크게 흔들림. 업데이트 날짜: Steam 공식 뉴스(ISteamNews) 'Update Details' 공지일.\n" + SRC, fontsize=8, color=TXT2)
fig.tight_layout(); fig.savefig("charts/04_weekly_recommend_updates.png"); plt.close()

# 5) Playtime: recommendation rate + complaint mix by playtime
pt = pd.read_csv("results/playtime_buckets.csv", index_col=0)
c = pd.read_csv("results/mention_by_playtime_weighted.csv", index_col=0).T * 100
fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4.6), gridspec_kw={"width_ratios": [1, 1.25]})
ptl = ["1시간 미만", "1~5시간", "5~20시간", "20~50시간", "50~100시간", "100시간+"]
a1.bar(range(6), pt["mean"] * 100, 0.7, color=S1)
for i, (v, n) in enumerate(zip(pt["mean"] * 100, pt["size"])): a1.text(i, v + 1.5, f"{v:.0f}%", ha="center", fontsize=9, color=TXT); a1.text(i, 3, f"n={n:,}", ha="center", fontsize=7.5, color="white")
a1.set_xticks(range(6), ptl, fontsize=8.5); a1.set_ylim(0, 100); a1.set_ylabel("추천 비율 (%)"); a1.yaxis.grid(True, color=GRID); a1.set_axisbelow(True)
a1.set_title("리뷰 작성 시점 플레이 시간별 추천 비율", loc="left", fontsize=10.5, color=TXT)
top = ["launch", "clone", "bug_perf", "combat", "bm", "balance", "grind", "ops", "content"]; c = c.reindex(top)[["<5h", "5-20h", "20-50h", "50h+"]]
a2.imshow(c.values, cmap=SEQ, vmin=0, vmax=70, aspect="auto")
for i in range(c.shape[0]):
    for j in range(c.shape[1]): v = c.values[i, j]; a2.text(j, i, f"{v:.0f}", ha="center", va="center", fontsize=9, color="white" if v >= 40 else TXT)
a2.set_xticks(range(4), [f"{k}\n(n={PT_N[b]})" for k, b in zip(["5시간 미만", "5~20시간", "20~50시간", "50시간+"], ["<5h", "5-20h", "20-50h", "50h+"])], fontsize=8.5)
a2.set_yticks(range(len(top)), [KO[t] for t in top]); a2.tick_params(length=0)
for s in a2.spines.values(): s.set_visible(False)
a2.set_title("플레이 시간별 불만 언급률 (%)", loc="left", fontsize=10.5, color=TXT)
fig.suptitle("초반 이탈자는 '접속·원신 닮음', 오래 한 사람은 '과금·밸런스·파밍·운영'으로 떠남", x=0.01, ha="left", fontsize=12.5, fontweight="bold", color=TXT)
fig.text(0.01, -0.04, f"왼쪽: 전체 16,873건. 오른쪽: 5개 언어 비추천 표본(정보없음 제외 {N_INFO:,}건), 실제 비추천 수로 가중. 한 리뷰가 여러 불만을 말하면 모두 셈(열 합계 100% 아님).\n" + SRC, fontsize=8, color=TXT2)
fig.tight_layout(); fig.savefig("charts/05_playtime.png"); plt.close()
print("ok")
