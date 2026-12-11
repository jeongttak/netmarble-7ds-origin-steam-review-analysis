"""스팀 공식 Web API(IUserReviewsService/GetAppReviews)로 리뷰 전체를 수집한다.

- 기존 store.steampowered.com/appreviews/<appid>?json=1 은 Valve가 폐기(2026-10-22 종료 보도).
  현재 호출하면 스토어 메인으로 302 리다이렉트된다. 그래서 공식 후속 API를 사용한다.
  문서: https://partner.steamgames.com/doc/webapi/IUserReviewsService (키 없이 호출 가능)
- languages=all, filter=Recent(1), cursor 방식으로 빈 페이지가 나올 때까지 넘긴다.
- purchase_type=All(1): 스팀 구매 + 키 등록/무료 수령 리뷰를 모두 포함.
- filter_offtopic_activity=false: 리뷰 폭탄으로 분류된 리뷰도 포함(불만 분석이 목적이므로).
- 개인 식별 정보(steamid 등 author 필드)는 저장하지 않는다. 플레이타임만 author에서 꺼낸다.
"""
import csv, sys, time, json
from datetime import datetime, timezone
import requests

APP_ID = int(sys.argv[1]) if len(sys.argv) > 1 else 3679080
OUT = sys.argv[2] if len(sys.argv) > 2 else "data/reviews_raw.csv"
URL = "https://api.steampowered.com/IUserReviewsService/GetAppReviews/v1/"
FIELDS = ["review_id", "language", "voted_up", "created_utc",
          "playtime_at_review_min", "playtime_forever_min",
          "steam_purchase", "received_for_free", "review"]

def fetch(cursor):
    params = {"appid": APP_ID, "filter": 1, "languages[0]": "all", "num_per_page": 100,
              "cursor": cursor, "purchase_type": 1, "review_type": 0,
              "filter_offtopic_activity": "false"}
    for attempt in range(6):
        r = requests.get(URL, params=params, timeout=30)
        if r.status_code == 200:
            return r.json().get("response", {})
        wait = 10 * (attempt + 1)
        print(f"  HTTP {r.status_code} (시도 {attempt+1}), {wait}초 대기")
        time.sleep(wait)
    raise SystemExit("API 응답 실패: 수집 중단")

def main():
    cursor, seen, rows, summary = "*", set(), [], None
    while True:
        d = fetch(cursor)
        if summary is None:
            summary = d.get("query_summary")
            print("query_summary:", summary)
        batch = d.get("reviews", []) or []
        new = 0
        for rv in batch:
            rid = rv["recommendationid"]
            if rid in seen:
                continue
            seen.add(rid); new += 1
            a = rv.get("author", {})
            rows.append({
                "review_id": rid,
                "language": rv.get("language"),
                "voted_up": int(bool(rv.get("voted_up"))),
                "created_utc": datetime.fromtimestamp(rv["timestamp_created"], timezone.utc).isoformat(),
                "playtime_at_review_min": a.get("playtime_at_review"),
                "playtime_forever_min": a.get("playtime_forever"),
                "steam_purchase": int(bool(rv.get("steam_purchase"))),
                "received_for_free": int(bool(rv.get("received_for_free"))),
                "review": (rv.get("review") or "").replace("\r", " "),
            })
        if len(rows) % 1000 < 100:
            print(f"  누적 {len(rows)}건")
        nxt = d.get("cursor")
        if not batch or new == 0 or not nxt or nxt == cursor:
            break
        cursor = nxt
        time.sleep(1.0)
    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS); w.writeheader(); w.writerows(rows)
    with open(OUT.replace(".csv", "_summary.json"), "w", encoding="utf-8") as f:
        json.dump({"app_id": APP_ID, "collected_at_utc": datetime.now(timezone.utc).isoformat(),
                   "query_summary": summary, "rows_saved": len(rows)}, f, ensure_ascii=False, indent=2)
    print(f"저장: {OUT} ({len(rows)}건)")

if __name__ == "__main__":
    main()
