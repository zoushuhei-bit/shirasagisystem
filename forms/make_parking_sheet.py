"""駐車場支払い表（記入用）PDF を作成する。"""
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

FONT = "IPAGothic"
pdfmetrics.registerFont(TTFont(FONT, "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf"))

OUT = Path(__file__).with_name("駐車場支払い表.pdf")
ROWS = 30

W, H = A4
M = 10 * mm
# (見出し, 幅の比率, 枠内の補助表記)
COLS = [
    ("No.", 0.5, None),
    ("名前", 2.0, None),
    ("車両番号", 1.7, None),
    ("会員番号", 1.5, None),
    ("入庫時間", 1.3, ":"),
    ("退スタジオ時間", 1.9, ":"),
    ("概算金額", 1.6, "円"),
    ("受取", 0.9, None),
    ("備考", 1.6, None),
]
AMT = [n for n, _, _ in COLS].index("概算金額")  # 合計を書く列

c = canvas.Canvas(str(OUT), pagesize=(W, H))
c.setTitle("駐車場支払い表")

# タイトル・日付
c.setFont(FONT, 18)
c.drawString(M, H - M - 6 * mm, "駐車場支払い表")
c.setFont(FONT, 11)
c.drawRightString(W - M, H - M - 6 * mm, "　　　　年　　　月　　　日（　　）")
c.setLineWidth(0.6)
c.line(W - M - 70 * mm, H - M - 7.5 * mm, W - M, H - M - 7.5 * mm)

top = H - M - 14 * mm
head_h = 9 * mm
total_h = 9 * mm
row_h = (top - head_h - total_h - M - 6 * mm) / ROWS
table_w = W - 2 * M
unit = table_w / sum(r for _, r, _ in COLS)
xs = [M]
for _, r, _ in COLS:
    xs.append(xs[-1] + r * unit)
bottom = top - head_h - ROWS * row_h - total_h

# 見出し背景
c.setFillGray(0.88)
c.rect(M, top - head_h, table_w, head_h, stroke=0, fill=1)
c.setFillGray(0)
c.setFont(FONT, 10)
for i, (name, _, _) in enumerate(COLS):
    c.drawCentredString((xs[i] + xs[i + 1]) / 2, top - head_h + 3.2 * mm, name)

# 明細行
for r in range(ROWS):
    y = top - head_h - (r + 1) * row_h
    c.setFont(FONT, 9)
    c.drawCentredString((xs[0] + xs[1]) / 2, y + row_h / 2 - 1.2 * mm, str(r + 1))
    for i, (_, _, hint) in enumerate(COLS):
        if hint == ":":
            c.setFont(FONT, 11)
            c.drawCentredString((xs[i] + xs[i + 1]) / 2, y + row_h / 2 - 1.5 * mm, ":")
        elif hint == "円":
            c.setFont(FONT, 9)
            c.drawRightString(xs[i + 1] - 2 * mm, y + row_h / 2 - 1.2 * mm, "円")

# 合計行
ty = bottom
c.setFillGray(0.95)
c.rect(M, ty, table_w, total_h, stroke=0, fill=1)
c.setFillGray(0)
c.setFont(FONT, 11)
c.drawCentredString((xs[0] + xs[AMT]) / 2, ty + 3.2 * mm, "合　計")
c.setFont(FONT, 9)
c.drawRightString(xs[AMT + 1] - 2 * mm, ty + 3.2 * mm, "円")

# 罫線
c.setLineWidth(0.4)
for r in range(1, ROWS + 1):
    y = top - head_h - r * row_h
    c.line(M, y, W - M, y)
for i, x in enumerate(xs):
    if 0 < i < len(xs) - 1:
        if i < AMT:  # 合計行では左側の縦線を省く
            c.line(x, top, x, ty + total_h)
        else:
            c.line(x, top, x, ty)
c.setLineWidth(1.2)
c.rect(M, ty, table_w, top - ty)
c.line(M, top - head_h, W - M, top - head_h)
c.line(M, ty + total_h, W - M, ty + total_h)

c.setFont(FONT, 8)
c.drawString(M, M - 4 * mm, "※ 受取欄には受領確認のチェックまたは押印をしてください。")
c.showPage()
c.save()
print(OUT)
