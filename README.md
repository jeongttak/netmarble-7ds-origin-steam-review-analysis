# 일곱 개의 대죄: 오리진 스팀 리뷰 분석

넷마블 「일곱 개의 대죄: 오리진(The Seven Deadly Sins: Origin)」의 스팀 리뷰를 모아, 언어권과 시기에 따라 유저 불만이 어떻게 다른지 분석하는 개인 프로젝트입니다.
게임 사업PM 업무 중 유저 피드백 분석, 글로벌 시장별 비교, AI 활용 분석을 직접 해 보는 것이 목적입니다.

> 완료 (2026-12-12). 한 장 요약: [`report.md`](report.md) · 전체 수치: [`results_summary.md`](results_summary.md)

## 주요 결과
지표는 **불만 언급률**(이유 있는 비추천 리뷰 중 그 불만을 언급한 비율, 여러 개면 모두 셈).
- **러시아어권 비추천의 50.0%가 접속·실행 불가를 언급** (다른 언어 5~6%). 게임보다 지역 서비스 문제. 최근(2.0 이후)엔 줄었지만 남아 있음.
- **불만의 중심이 기술·첫인상에서 과금·운영으로 단계적으로 이동** (출시 2주 → 안정기 → 2.0 이후): 과금 21.7 → 36.2 → 42.3%, 운영 5.7 → 14.4 → 17.0%. 버그는 안정기까지 그대로(46.8 → 46.0%)였다가 2.0 이후 34.1%. 비추천 중 50시간 이상 유저 7.3 → 39.9 → 58.2%.
- **비추천의 55.2%가 플레이 5시간 안에** 나오며, 이때 '원신 닮음' 언급이 27.6% (50시간 이상은 9.9%). 최근엔 튜토리얼 진행 불가 버그(공식 Known Issues 미해결)도 초반 이탈 원인.
- **우선순위**: ①장기 유저의 과금·엔드게임(2.0 이후 비추천의 58.2%가 50시간 이상, 출시 2주 7.3%. 과금 불만의 53.2%가 'P2W 엔드게임') ②튜토리얼 버그 즉시 수정 ③첫 1시간 차별점 ④다음 출시용 지역 접속 정책.
- AI 분류: 처음엔 '핵심 불만 1개'를 골랐으나(새 50건 일치 76 → 82%), 불일치 대부분이 우선순위 판단 차이라 '나온 불만 전부'로 바꿈. Claude API 고정 지시문으로 분류. 아무도 안 본 새 50건을 사람이 같은 기준으로 판정해 비교: 사람 불만의 80.0%를 AI도 찾고, AI 불만의 68.3%가 사람과 같음(유형별 언급 여부 일치 94.7%). 가장 큰 차이는 '실행 직후 멈춤'을 접속으로 볼지 버그로 볼지.

![언어별 불만 언급률](charts/02_complaint_share_by_language.png)

## 핵심 질문
1. 언어(국가)별로 유저가 불만을 느끼는 지점이 다른가?
2. 출시 직후(첫 2주)와 그 이후에 불만 유형이 어떻게 달라졌는가? (론칭 대응 관점)
3. 업데이트 시점 전후로 추천 비율이 어떻게 변했는가?

## 데이터
- 출처: Steam 공식 Web API `IUserReviewsService/GetAppReviews` (앱 ID 3679080, 키 없이 호출)
  - 원래 쓰려던 `store.steampowered.com/appreviews/<appid>?json=1`은 Valve가 폐기해서 공식 후속 API로 바꿨습니다.
- 수집: 16,873건 (2026-03-16 ~ 2026-12-11, 29개 언어, 전체 추천 비율 61.1%)
- 저장 필드: 리뷰 ID, 언어, 추천 여부, 작성일, 플레이타임, 본문. steamid 등 작성자 식별 정보는 저장하지 않습니다.
- 리뷰 원문은 레포에 올리지 않습니다. `scripts/01_collect.py`로 다시 수집할 수 있습니다.

## 방법
| 단계 | 내용 | 파일 |
|---|---|---|
| 1. 수집 | 공식 API, cursor 방식으로 전체 리뷰 수집 | `scripts/01_collect.py` |
| 2. 정제·샘플링 | 분석 언어 5개(영어, 브라질 포르투갈어, 러시아어, 스페인어, 중국어 간체), 비추천 리뷰에서 언어별 200건 층화 샘플 | `scripts/02_sample.py` |
| 3. AI 분류 | 원문 기준으로 불만 유형 분류(처음엔 주 유형 1 + 부가 최대 2, 최종은 나온 불만 전부). 13개(v0) → 검증 후 16개(v2) → 핵심 불만 규칙 변경(v3) → Claude API 고정 지시문 → '나온 불만 전부'로 바꿔 언급률로 분석 | `docs/taxonomy_v0.md`, `docs/taxonomy_v2.md`, `docs/taxonomy_v3.md`, `prompts/classify_v2.md`, `scripts/09_llm_classify.py`, `scripts/10_eval_llm.py` |
| 4. 검증 | 무작위 100건에 사람이 정답을 매겨 오류 패턴을 찾고 기준 수정 → 새 50건으로 수정 전후 정확도 비교 | `scripts/03_evaluate.py`, `docs/labeling_guide.md` |
| 5. 분석 | 언어별·시기별·플레이 시간별 불만 언급률, 주간 추천 비율과 공식 업데이트 날짜 | `scripts/05_analyze.py`, `scripts/06_charts.py`, `results/`, `charts/` |
| 6. 정리 | 인사이트 3개 + 사업PM 관점 개선안 | `report.md`, `results_summary.md` |

작업 과정과 판단 근거는 [`docs/worklog.md`](docs/worklog.md)에 날짜별로 기록합니다.

## 재현
```bash
pip install pandas requests matplotlib
python scripts/01_collect.py 3679080      # data/reviews_raw.csv
python scripts/02_sample.py               # data/sample_neg_1000.csv
# (AI 분류 결과 data/sample_neg_1000_labeled_v2.csv가 있을 때)
python scripts/07_recent_check.py         # 2.0 이후 비추천 241건 (v3 규칙 적용)
python scripts/08_apply_v3.py             # v3 라벨: data/sample_neg_1000_labeled_v3.csv
python scripts/09_llm_classify.py sample   # Claude API 분류, 나온 불만 전부 (.env에 ANTHROPIC_API_KEY 필요). recent / first / holdout / new50 도 같음
python scripts/12_apply_api.py            # API 라벨 → 분석용 CSV (05·07은 기본으로 이 라벨을 씀, VER=v3로 바꿀 수 있음)
python scripts/05_analyze.py              # results/*.csv
python scripts/06_charts.py               # charts/*.png
```

## 한계
- 스팀 유저 리뷰만 포함합니다. 모바일·콘솔·자체 런처 유저는 빠져 있습니다.
- 스팀의 language는 유저가 설정한 언어라서 국가와 정확히 일치하지 않습니다.
- AI 분류는 사람 검증으로 정확도를 확인한 범위 안에서만 해석합니다.
