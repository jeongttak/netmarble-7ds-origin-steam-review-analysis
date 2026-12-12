"""사람이 매긴 정답과 AI 분류(주 유형)를 비교한다.
사용: python scripts/03_evaluate.py <AI 버전> [검증셋]   (openpyxl 필요)
  검증셋 first   : data/validation/검증_정답입력.xlsx  ↔ ai_labels_<버전>_hidden.csv   (처음 100건)
  검증셋 holdout : data/validation/검증2_새50건_정답입력.xlsx ↔ ai_labels_<버전>_holdout_hidden.csv (기준 수정 뒤 새 50건)
예) 03_evaluate.py v1 first / 03_evaluate.py v1 holdout / 03_evaluate.py v2 holdout
"""
import sys, pandas as pd
from taxonomy import NAME2CODE
ver = sys.argv[1] if len(sys.argv) > 1 else "v1"
vset = sys.argv[2] if len(sys.argv) > 2 else "first"
xlsx, ai = {"first": ("검증_정답입력.xlsx", f"ai_labels_{ver}_hidden.csv"),
            "holdout": ("검증2_새50건_정답입력.xlsx", f"ai_labels_{ver}_holdout_hidden.csv")}[vset]
h = pd.read_excel(f"data/validation/{xlsx}", sheet_name="정답 입력")
h = h.rename(columns={"번호":"val_no","언어":"language","핵심 불만 (필수)":"human_primary",
                      "부가 불만 1 (선택)":"human_sec1","부가 불만 2 (선택)":"human_sec2","메모 (애매하면 적기)":"memo"})
a = pd.read_csv(f"data/validation/{ai}", encoding="utf-8-sig")
d = h.merge(a, on="val_no")
d["human"] = d.human_primary.map(lambda x: NAME2CODE.get(str(x).strip(), str(x).strip()) if pd.notna(x) else None)
missing = d.human.isna().sum()
if missing: print(f"[주의] 정답이 비어 있는 행 {missing}건은 제외: 번호 {d[d.human.isna()].val_no.tolist()}")
d = d[d.human.notna()].copy()
d["ai_all"] = (d.label_primary + " " + d.label_secondary.fillna("")).str.split()
d["hit_primary"] = d.human == d.label_primary
d["hit_any"] = d.apply(lambda r: r.human in r.ai_all, axis=1)
print(f"[{ver} / {vset}] 평가 {len(d)}건 | 주 유형 일치 {d.hit_primary.mean():.1%} | 사람 정답이 AI 라벨(주+부) 안에 있음 {d.hit_any.mean():.1%}")
print("\n[언어별 주 유형 일치율]"); print(d.groupby("language").hit_primary.agg(["mean","size"]).round(3).to_string())
print("\n[자주 틀린 조합: 사람 정답 → AI 답]")
print(d[~d.hit_primary].groupby(["human","label_primary"]).size().sort_values(ascending=False).head(15).to_string())
d.drop(columns=["ai_all"]).to_csv(f"data/validation/eval_{ver}_{vset}.csv", index=False, encoding="utf-8-sig")
