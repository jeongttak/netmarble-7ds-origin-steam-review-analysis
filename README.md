# 일곱 개의 대죄: 오리진 스팀 리뷰 분석

넷마블 「일곱 개의 대죄: 오리진(The Seven Deadly Sins: Origin)」의 스팀 리뷰를 모아, 언어권과 시기에 따라 유저 불만이 어떻게 다른지 분석하는 개인 프로젝트입니다.
게임 사업PM 업무 중 유저 피드백 분석, 글로벌 시장별 비교, AI 활용 분석을 직접 해 보는 것이 목적입니다.

> 진행 중 (2026-12). 현재 데이터 수집, 1차 AI 분류, 검증 준비까지 끝났습니다.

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
| 3. AI 분류 | 원문 기준으로 13개 불만 유형 분류(주 유형 1 + 부가 유형 최대 2) | `docs/taxonomy_v0.md` |
| 4. 검증 | 무작위 100건에 사람이 정답을 매기고 정확도를 계산한 뒤, 기준을 고쳐 재분류 | `scripts/03_evaluate.py`, `docs/labeling_guide.md` |
| 5. 분석 | 언어별·시기별 불만 비중, 월별 추천 비율과 업데이트 시점 | (예정) |
| 6. 정리 | 인사이트 3개 + 사업PM 관점 개선안 | `report.md` (예정) |

작업 과정과 판단 근거는 [`docs/worklog.md`](docs/worklog.md)에 날짜별로 기록합니다.

## 재현
```bash
pip install pandas requests matplotlib
python scripts/01_collect.py 3679080      # data/reviews_raw.csv
python scripts/02_sample.py               # data/sample_neg_1000.csv
```

## 한계
- 스팀 유저 리뷰만 포함합니다. 모바일·콘솔·자체 런처 유저는 빠져 있습니다.
- 스팀의 language는 유저가 설정한 언어라서 국가와 정확히 일치하지 않습니다.
- AI 분류는 사람 검증으로 정확도를 확인한 범위 안에서만 해석합니다.
