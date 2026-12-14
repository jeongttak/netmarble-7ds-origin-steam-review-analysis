"""Pick 50 new reviews nobody has labeled yet (not in the first 100, not in the held-out 50, not used as prompt examples), translate them to Korean with the API,
and write the labeling spreadsheet. The API labels for these are made separately and kept hidden until the user finishes."""
import json, pandas as pd, anthropic
s = pd.read_csv("data/sample_neg_1000_labeled_v2.csv", encoding="utf-8-sig", dtype={"review_id": str})
used = set(pd.read_csv("data/validation/ai_labels_v1_hidden.csv", encoding="utf-8-sig", dtype={"review_id": str}).review_id) | \
       set(pd.read_csv("data/validation/holdout50_ids.csv", encoding="utf-8-sig", dtype={"review_id": str}).review_id)
new = s[~s.review_id.isin(used)].sample(50, random_state=2027).reset_index(drop=True)
new.insert(0, "val_no", range(1, 51))
new[["val_no", "review_id", "idx"]].to_csv("data/validation/new50_ids.csv", index=False, encoding="utf-8-sig")
key = next(l.split("=", 1)[1].strip() for l in open(".env", encoding="utf-8-sig") if l.startswith("ANTHROPIC_API_KEY="))
c = anthropic.Anthropic(api_key=key)
def ko(t):
    r = c.messages.create(model="claude-opus-5-5", max_tokens=3000, output_config={"effort": "low"},
        system="Translate the Steam review into natural Korean. Keep the tone (rudeness, sarcasm, caps, exclamation marks). Output only the translation.",
        messages=[{"role": "user", "content": t}])
    return next(b.text for b in r.content if b.type == "text").strip()
new["review_ko"] = [ko(t) for t in new.review]
new[["val_no", "idx", "review_id", "language", "review", "review_ko"]].to_csv("data/validation/new50_for_label.csv", index=False, encoding="utf-8-sig")
print("ok", new.language.value_counts().to_dict())
