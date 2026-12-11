"""사람이 매긴 정답(human_primary)과 AI 분류(label_primary)를 비교한다.
사용: py scripts/03_evaluate.py [버전]   예) v1, v2
"""
import sys, pandas as pd
ver = sys.argv[1] if len(sys.argv) > 1 else "v1"
KO = {"접속불가":"launch","버그":"bug_perf","과금":"bm","파밍":"grind","밸런스":"balance","전투조작":"combat",
      "콘텐츠":"content","차별성":"clone","원작스토리":"ip_story","운영":"ops","현지화":"l10n","기타":"other","정보없음":"no_info"}
h = pd.read_csv("data/validation/validation_100_to_label.csv", encoding="utf-8-sig")
a = pd.read_csv(f"data/validation/ai_labels_{ver}_hidden.csv", encoding="utf-8-sig")
d = h.merge(a, on=["val_no", "review_id"])
norm = lambda x: KO.get(str(x).strip(), str(x).strip())
d["human"] = d.human_primary.map(norm)
d = d[d.human.ne("") & d.human.ne("nan")]
d["ai_all"] = (d.label_primary + " " + d.label_secondary.fillna("")).str.split()
d["hit_primary"] = d.human == d.label_primary
d["hit_any"] = d.apply(lambda r: r.human in r.ai_all, axis=1)
print(f"평가 {len(d)}건 | 주 유형 일치 {d.hit_primary.mean():.1%} | 사람 정답이 AI 라벨(주+부) 안에 있음 {d.hit_any.mean():.1%}")
print("\n[언어별 주 유형 일치율]"); print(d.groupby("language").hit_primary.agg(["mean","size"]).round(3).to_string())
print("\n[자주 틀린 조합: 사람 정답 → AI 답]")
print(d[~d.hit_primary].groupby(["human","label_primary"]).size().sort_values(ascending=False).head(15).to_string())
print("\n[혼동표]"); print(pd.crosstab(d.human, d.label_primary).to_string())
d.to_csv(f"data/validation/eval_{ver}.csv", index=False, encoding="utf-8-sig")
