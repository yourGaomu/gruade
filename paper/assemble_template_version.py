from pathlib import Path
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parent
SOURCE_DOCX = ROOT / "TOPCon_solar_cell_paper_Chinese_translation.docx"
OUTPUT_DOCX = ROOT / "外文翻译_模板版_中英文对照.docx"
PAGE_IMAGES = [ROOT / f"orig_page_{n}.png" for n in range(1, 14)]

missing = [p.name for p in PAGE_IMAGES if not p.exists()]
if missing:
    raise FileNotFoundError(f"Missing original PDF page images: {missing}")

doc = Document(SOURCE_DOCX)
section = doc.sections[0]
section.top_margin = Cm(2.5)
section.bottom_margin = Cm(2.5)
section.left_margin = Cm(2.5)
section.right_margin = Cm(2.5)

first = doc.paragraphs[0]

def add_before(text, *, size, bold=False, align=WD_ALIGN_PARAGRAPH.CENTER, east_asia="宋体", latin="Times New Roman", color=None, page_break=False):
    p = first.insert_paragraph_before()
    p.alignment = align
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(12)
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.page_break_before = page_break
    r = p.add_run(text)
    r.font.name = latin
    r._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), east_asia)
    r.font.size = Pt(size)
    r.bold = bold
    if color:
        r.font.color.rgb = RGBColor.from_string(color)
    return p

# Preserve the school's requested heading hierarchy on a clean first page.
add_before("成都工业学院", size=24, bold=True, east_asia="宋体", color="000000")
add_before("本科毕业论文（设计）外文翻译", size=20, bold=True, east_asia="宋体", color="000000")
add_before("基于机器学习的数据驱动型隧穿氧化层钝化接触太阳电池性能分析", size=17, bold=True, east_asia="宋体", color="1F4E5F")
add_before("英文原文", size=15, bold=True, east_asia="宋体", color="1F4E5F")
add_before("Data-Driven Tunnel Oxide Passivated Contact Solar Cell Performance Analysis Using Machine Learning", size=11, color="000000")

# Place full-resolution original PDF page images so the English text, figures, tables,
# equations, and references remain faithful to the publisher's typesetting.
for index, path in enumerate(PAGE_IMAGES, start=1):
    p = first.insert_paragraph_before()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.page_break_before = True
    p.paragraph_format.keep_together = True
    p.add_run().add_picture(str(path), width=Cm(15.8))

add_before("中文译文", size=18, bold=True, east_asia="宋体", color="1F4E5F", page_break=True)

# Keep Chinese source content and its existing editable figures/table intact.
doc.core_properties.title = "本科毕业论文（设计）外文翻译：TOPCon太阳电池性能分析"
doc.core_properties.subject = "英文原文（原文PDF页面）与中文译文"
doc.core_properties.author = ""
doc.save(OUTPUT_DOCX)
print(f"created={OUTPUT_DOCX}")
print(f"original_pages={len(PAGE_IMAGES)}; translated_paragraphs={len(doc.paragraphs)}; translated_tables={len(doc.tables)}; translated_figures={len(doc.inline_shapes)-len(PAGE_IMAGES)}")
