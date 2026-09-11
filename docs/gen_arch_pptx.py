#!/usr/bin/env python3
"""単一AIモデル(UC)を Serving/バッチ両面で使い回すアーキ図を編集可能な PPTX で生成する。

生成物: docs/architecture.pptx (PowerPoint でそのまま編集可能なネイティブ図形)
実行:   python3 docs/gen_arch_pptx.py
依存:   pip install python-pptx
"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.oxml.ns import qn

JP_FONT = "Meiryo"

prs = Presentation()
prs.slide_width = Inches(13.33)
prs.slide_height = Inches(7.5)
slide = prs.slides.add_slide(prs.slide_layouts[6])  # 空白


def set_ea_font(run, name=JP_FONT):
    run.font.name = name
    rPr = run._r.get_or_add_rPr()
    ea = rPr.find(qn('a:ea'))
    if ea is None:
        ea = rPr.makeelement(qn('a:ea'), {})
        rPr.append(ea)
    ea.set('typeface', name)


def add_box(text, x, y, w, h, fill="FFFFFF", line="666666",
            font_size=13, bold=False, font_color="222222", line_w=1.25,
            shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    sp = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    sp.fill.solid()
    sp.fill.fore_color.rgb = RGBColor.from_string(fill)
    sp.line.color.rgb = RGBColor.from_string(line)
    sp.line.width = Pt(line_w)
    sp.shadow.inherit = False
    tf = sp.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    for i, ln in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = ln
        r.font.size = Pt(font_size); r.font.bold = bold
        r.font.color.rgb = RGBColor.from_string(font_color)
        set_ea_font(r)
    return sp


def add_label(text, x, y, w=2.0, h=0.35, font_size=10, color="C0504D"):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = text
    r.font.size = Pt(font_size); r.font.bold = True
    r.font.color.rgb = RGBColor.from_string(color)
    set_ea_font(r)
    return tb


def add_arrow(x1, y1, x2, y2, dashed=False, color="595959", width=1.75):
    cxn = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,
                                     Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    cxn.line.color.rgb = RGBColor.from_string(color)
    cxn.line.width = Pt(width)
    ln = cxn.line._get_or_add_ln()
    if dashed:
        ln.append(ln.makeelement(qn('a:prstDash'), {'val': 'dash'}))
    ln.append(ln.makeelement(qn('a:tailEnd'), {'type': 'triangle', 'w': 'med', 'len': 'med'}))
    return cxn


# タイトル
add_label("単一AIモデル(Unity Catalog)をオンデマンド/バッチで共用するアーキテクチャ",
          0.4, 0.05, 12.5, 0.4, font_size=16, color="1F3864")

# 上段: GitHub / CICD
add_box("GitHub\nコード管理", 0.4, 0.7, 2.0, 0.85, fill="F2F2F2", line="333333", bold=True)
add_box("GitHub Actions (CICD)\n1. パッケージ化\n2. UC登録\n3. Model Serving 配置",
        2.9, 0.6, 3.7, 1.15, fill="DEEAF6", line="2E74B5", bold=True, font_size=12)

# Databricks 枠
add_box("", 3.7, 2.05, 9.2, 4.25, fill="FBF7FF", line="7030A0",
        shape=MSO_SHAPE.RECTANGLE, line_w=1.5)
dbx_title = slide.shapes.add_textbox(Inches(3.85), Inches(2.1), Inches(2.5), Inches(0.35))
p = dbx_title.text_frame.paragraphs[0]; r = p.add_run(); r.text = "Databricks"
r.font.size = Pt(13); r.font.bold = True; r.font.color.rgb = RGBColor.from_string("7030A0")
set_ea_font(r)

# UC モデル(中心・黄色)
add_box("Unity Catalog\n登録モデル(単一)\n※実体はここに1つ",
        7.6, 2.7, 3.1, 1.15, fill="FFE699", line="BF9000", bold=True, font_size=13)
# Model Serving
add_box("Model Serving\n(オンデマンド実行面)", 4.3, 4.75, 2.7, 1.05,
        fill="E2EFDA", line="548235", bold=True, font_size=12)
# バッチJob
add_box("バッチJob\nspark_udf 並列推論", 9.8, 4.7, 2.8, 1.15,
        fill="FCE4D6", line="C55A11", bold=True, font_size=12)

# 左: 呼び出し側 (Azure)
add_box("Web UI\n1件実行", 0.4, 4.8, 1.5, 0.95, fill="F0FFF0", line="33AA88", bold=True, font_size=12)
add_box("FastAPI", 2.0, 4.8, 1.5, 0.95, fill="F0FFF0", line="33AA88", bold=True, font_size=12)

# 右下: Azure Blob
add_box("Azure Blob\n(CSV格納)", 9.8, 6.5, 2.8, 0.8, fill="DDEBF7", line="2E74B5", bold=True, font_size=12)

# 矢印
add_arrow(2.4, 1.12, 2.9, 1.15)                       # GitHub -> Actions
add_arrow(5.8, 1.75, 8.9, 2.7, color="2E74B5")        # Actions -> UC
add_label("UC登録", 6.7, 1.95, color="2E74B5")
add_arrow(4.6, 1.75, 5.5, 4.75, color="2E74B5")       # Actions -> Serving
add_label("配置", 4.4, 2.5, w=1.2, color="2E74B5")

add_arrow(1.9, 5.27, 2.0, 5.27)                       # UI -> FastAPI
add_arrow(3.5, 5.27, 4.3, 5.27)                       # FastAPI -> Serving
add_label("REST で叩く", 3.3, 5.3, w=1.6)

add_arrow(6.0, 4.75, 8.3, 3.85, dashed=True, color="7030A0")   # Serving -> UC
add_label("モデル取り出す", 6.3, 4.25, w=2.0, color="7030A0")
add_arrow(10.6, 4.7, 9.8, 3.85, dashed=True, color="7030A0")   # Job -> UC
add_label("spark_udf で取り出す", 9.9, 4.2, w=2.4, color="7030A0")

add_arrow(11.2, 5.85, 11.2, 6.5, color="C55A11")      # Job -> Blob
add_label("CSV格納", 11.3, 6.0, w=1.4, color="C55A11")

# 凡例
leg = slide.shapes.add_textbox(Inches(0.4), Inches(6.6), Inches(7.0), Inches(0.8))
tf = leg.text_frame; tf.word_wrap = True
for i, t in enumerate([
    "実線: 配置/呼び出しの流れ    破線(紫): UCの単一モデルを参照(取り出し)",
    "オンデマンド=Model Serving経由 / バッチ=spark_udfで直接ロード(Serving非経由) → 参照先は同一モデル",
]):
    p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
    r = p.add_run(); r.text = t; r.font.size = Pt(10.5)
    r.font.color.rgb = RGBColor.from_string("444444")
    set_ea_font(r)

out = os.path.join(os.path.dirname(__file__), "architecture.pptx")
prs.save(out)
print("saved:", out)
