"""검증용 리뷰를 사람이 정답을 고르기 쉬운 엑셀 파일로 만든다.
(CSV는 엑셀에서 리뷰 ID가 2.21E+08처럼 깨지고 입력 칸이 안 보여서 엑셀로 바꿈)
사용: python scripts/make_label_xlsx.py <입력 CSV: idx, review_ko 포함> <출력 xlsx> <v0|v2|v3|all>  (all = write EVERY complaint the review mentions, no ranking)"""
import sys, pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from taxonomy import CODES_V0, CODES_V2, DESC

src_path, out_path, ver = sys.argv[1], sys.argv[2], sys.argv[3]
CODES = CODES_V2 if ver in ("v2", "v3", "all") else CODES_V0
src = pd.read_csv(src_path, encoding="utf-8-sig", dtype={"review_id": str})
LANG = {"english":"영어","brazilian":"포르투갈어(브라질)","russian":"러시아어","spanish":"스페인어","schinese":"중국어(간체)"}
wb = Workbook(); ws = wb.active; ws.title = "정답 입력"
if ver == "all":
    ws.append(["번호","언어","한국어 번역 (이걸 읽고 판단)","나온 불만 1 (필수)","나온 불만 2","나온 불만 3","나온 불만 4","메모 (5개 이상이면 여기에, 애매하면 적기)","원문","리뷰 ID"])
    INP, W = 4, [6, 12, 60, 20, 18, 18, 18, 30, 60, 14]
else:
    ws.append(["번호","언어","한국어 번역 (이걸 읽고 판단)","핵심 불만 (필수)","부가 불만 1 (선택)","부가 불만 2 (선택)","메모 (애매하면 적기)","원문","리뷰 ID"])
    INP, W = 3, [6, 12, 60, 22, 20, 20, 30, 60, 14]
for _, r in src.iterrows():
    ws.append([int(r.val_no), LANG.get(r.language, r.language), r.review_ko] + [None] * (INP + 1) + [r.review, str(r.review_id)])
thin = Side(style="thin", color="BBBBBB"); yellow = PatternFill("solid", fgColor="FFF2B3"); grey = PatternFill("solid", fgColor="DDDDDD")
for i, w in enumerate(W, 1):
    ws.column_dimensions[chr(64+i)].width = w
for c in ws[1]:
    c.font = Font(bold=True); c.fill = grey; c.alignment = Alignment(wrap_text=True, vertical="center")
for c in "DEFGH"[:INP + 1]:
    ws[f"{c}1"].fill = PatternFill("solid", fgColor="F4C430")
for row in ws.iter_rows(min_row=2):
    for c in row:
        c.alignment = Alignment(wrap_text=True, vertical="top"); c.border = Border(top=thin, bottom=thin, left=thin, right=thin)
    for c in row[3:3 + INP + 1]: c.fill = yellow
    row[-1].number_format = "@"
ws.freeze_panes = "D2"
n = len(src)
dv = DataValidation(type="list", formula1=f"=코드표!$A$2:$A${len(CODES)+1}", allow_blank=True, showErrorMessage=True,
                    errorTitle="목록에서 골라 주세요", error="칸 오른쪽 화살표(▼)를 눌러 목록에서 고르세요.")
ws.add_data_validation(dv); dv.add(f"D2:{chr(67 + INP)}{n+1}")
cs = wb.create_sheet("코드표"); cs.append(["유형", "코드", "이런 리뷰"])
for name, code in CODES: cs.append([name, code, DESC[code]])
cs.append([]); cs.append(["애매할 때 규칙"])
rules = ["시작 화면에서 멈춤 → 접속·실행불가 / 플레이 도중 화면 멈춤 → 버그·최적화",
         "'원신이랑 똑같다', '새로운 게 없다' → 차별성부족",
         "러시아 유저의 '긍정 리뷰를 보낼 수 없습니다, 연결이 불안정' 같은 농담 → 접속·실행불가"]
if ver == "v2":
    rules = ["핵심 불만 = 리뷰어가 가장 강조한 불만. '~인데/하지만' 뒤의 말, 느낌표, 결론의 이유를 보세요"] + rules + [
             "캐릭터 디자인·매력(못생김, 원작 캐릭터 부족) → 원작·스토리·캐릭터",
             "구체적인 측면을 하나라도 말하면 정보없음이 아님 (예: '그래픽 별로' → 그래픽·비주얼)"]
if ver == "v3":
    rules = ["핵심 불만 ① 불만을 같은 어조로 나열만 했으면 → 가장 앞에 말한 것",
             "핵심 불만 ② 나열이 아니면 → 어조로 가장 강조한 것 ('~인데/하지만' 뒤의 말, 느낌표·대문자·욕설, 결론의 이유). '~는 말할 것도 없고'처럼 제쳐 둔 것은 핵심이 아님"] + rules[1:] + [
             "플레이 도중 서버 끊김·랙 → 버그·최적화 / 접속·로그인 자체가 안 됨 → 접속·실행불가",
             "튜토리얼이 버그로 막혀 진행 불가 → 버그·최적화 / 튜토리얼이 강제·불친절 → UX·안내"]
if ver == "all":
    rules = ["리뷰에 나온 불만을 순서·중요도 상관없이 전부 고르세요. 지나가듯 한 번 말한 것도 포함 (같은 유형은 한 번만)",
             "칭찬은 넣지 않음 ('그래픽은 좋은데 ~' → 그래픽 아님). '쓰레기', '최악' 같은 평가만 있으면 아무것도 추가 안 함",
             "불만이 하나도 없으면 '정보없음' 하나만"] + [x for x in rules if not x.startswith("핵심 불만")] + [
             "캐릭터 디자인·매력(못생김, 원작 캐릭터 부족) → 원작·스토리·캐릭터",
             "플레이 도중 서버 끊김·랙 → 버그·최적화 / 접속·로그인 자체가 안 됨 → 접속·실행불가",
             "튜토리얼이 버그로 막혀 진행 불가 → 버그·최적화 / 튜토리얼이 강제·불친절 → UX·안내",
             "과금해야 넘을 수 있는 파밍·난이도 → 과금·가챠"]
for t in rules: cs.append([t])
cs.column_dimensions["A"].width = 24; cs.column_dimensions["B"].width = 12; cs.column_dimensions["C"].width = 70
for c in cs[1]: c.font = Font(bold=True); c.fill = grey
wb.save(out_path); print("saved", out_path)
