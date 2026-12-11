"""정제 + 층화 샘플링.
- 분석 대상 언어: english, brazilian, russian, spanish, schinese (사용자 결정 2026-12-11)
- 분류 대상: 비추천(voted_up=0) 리뷰
- 짧은 리뷰: 길이로 자르지 않음. 본문이 완전히 비어 있는 리뷰만 제외하고,
  나머지는 AI가 '정보 없음(no_info)'으로 판단한 경우 분류 통계에서 제외 (사용자 결정)
- 샘플: 언어별 200건. 언어 안에서는 출시 2주(2026-03-16~03-29 UTC)/이후 비율을 실제 비율대로 배분
- 재현을 위해 random_state=42 고정
"""
import pandas as pd
LANGS = ["english", "brazilian", "russian", "spanish", "schinese"]
N_PER_LANG = 200
LAUNCH_END = "2026-03-30"

df = pd.read_csv("data/reviews_raw.csv", encoding="utf-8-sig", parse_dates=["created_utc"])
df["review"] = df.review.fillna("").str.strip()
df["period"] = (df.created_utc < LAUNCH_END).map({True: "launch_2w", False: "after"})
neg = df[df.language.isin(LANGS) & (df.voted_up == 0)]
empty = (neg.review.str.len() == 0).sum()
neg = neg[neg.review.str.len() > 0]

parts = []
for lang, g in neg.groupby("language"):
    n_launch = round(N_PER_LANG * (g.period == "launch_2w").mean())
    alloc = {"launch_2w": n_launch, "after": N_PER_LANG - n_launch}
    for per, n in alloc.items():
        parts.append(g[g.period == per].sample(n=n, random_state=42))
s = pd.concat(parts).sample(frac=1, random_state=42).reset_index(drop=True)
s.to_csv("data/sample_neg_1000.csv", index=False, encoding="utf-8-sig")
print("빈 리뷰 제외:", empty)
print(pd.crosstab(s.language, s.period, margins=True))
