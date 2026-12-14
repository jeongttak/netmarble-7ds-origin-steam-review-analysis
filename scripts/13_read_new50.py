"""Read the user's answers from the 검증3 spreadsheet (every complaint mentioned, columns 1-4) into data/validation/eval_v1_new50.csv for 10_eval_llm.py.
Run with a Python that has openpyxl. Memo column = the user's notes (not extra labels), kept as 'memo'."""
import pandas as pd
from openpyxl import load_workbook
ws = load_workbook("data/validation/검증3_새50건_정답입력.xlsx").active
rows = [r for r in ws.iter_rows(min_row=2, values_only=True) if r[0]]
d = pd.DataFrame([{"val_no": r[0], "language": r[1], "review_ko": r[2], "human_primary": r[3], "human_sec1": r[4], "human_sec2": r[5], "human_sec3": r[6],
                   "memo": r[7], "review_id": str(r[9])} for r in rows])
assert len(d) == 50 and d.human_primary.notna().all()
d.to_csv("data/validation/eval_v1_new50.csv", index=False, encoding="utf-8-sig"); print("saved", len(d))
