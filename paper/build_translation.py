from __future__ import annotations

import re
from pathlib import Path

from PIL import Image
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


ROOT = Path(__file__).resolve().parent
SOURCE_MD = ROOT / "paper_translation.md"
SOURCE_TEXT = ROOT / "paper_extracted.txt"
OUTPUT_DOCX = ROOT / "TOPCon_solar_cell_paper_Chinese_translation.docx"

PAGE_FILES = {
    2: ROOT / "render_p2.webp",
    4: ROOT / "render_p4.webp",
    6: ROOT / "render_p6.webp",
    7: ROOT / "render_p7.webp",
    8: ROOT / "render_p8.webp",
    9: ROOT / "render_p9.webp",
    10: ROOT / "render_p10.webp",
    11: ROOT / "render_p11.webp",
    12: ROOT / "render_p12.webp",
}

# Source-page crops omit the journal body text and retain the original figure labels.
CROPS = {
    1: (2, (350, 220, 1460, 1905)),
    2: (4, (130, 230, 1655, 1150)),
    3: (6, (125, 200, 1665, 2015)),
    4: (7, (130, 230, 1640, 1050)),
    5: (7, (130, 1120, 850, 1820)),
    6: (8, (130, 180, 1640, 740)),
    7: (9, (135, 210, 1645, 1410)),
    8: (10, (130, 170, 1650, 915)),
    9: (11, (130, 220, 1655, 1535)),
    10: (12, (130, 220, 1640, 970)),
}


def make_figures() -> dict[int, Path]:
    paths: dict[int, Path] = {}
    for number, (page, box) in CROPS.items():
        source = PAGE_FILES[page]
        if not source.exists():
            raise FileNotFoundError(source)
        image = Image.open(source).convert("RGB")
        figure = image.crop(box)
        if number == 3:
            # Remove the source page number while preserving the adjacent plot borders.
            figure.paste("white", (758, 1765, 788, 1800))
        if number == 5:
            # Keep the complete axis note while covering the adjacent article column.
            figure.paste("white", (760 - box[0], 0, figure.width, 640))
        figure.save(ROOT / f"figure_{number}.png", dpi=(240, 240), optimize=True)
        paths[number] = ROOT / f"figure_{number}.png"
    return paths


def read_references() -> list[str]:
    refs: dict[int, list[str]] = {}
    current: int | None = None
    for raw in SOURCE_TEXT.read_text(encoding="utf-8").splitlines():
        match = re.match(r"\[\s*([\d\s]+?)\s*\]\s*(.*)", raw)
        if match:
            current = int(re.sub(r"\s+", "", match.group(1)))
            refs[current] = [match.group(2).strip()]
            continue
        if (
            current is None
            or "Downloaded from" in raw
            or "Adv. Mater." in raw
            or "www.advancedsciencenews.com" in raw
            or "===== PAGE" in raw
        ):
            continue
        if raw.strip():
            refs[current].append(raw.strip())

    result: list[str] = []
    for i in range(1, 65):
        if i not in refs:
            raise ValueError(f"Reference [{i}] missing from extracted source")
        text = " ".join(refs[i])
        text = re.sub(r"(?<=[a-z])-(?=\s*[a-z])", "", text)
        text = re.sub(r"\s+", " ", text).strip()
        if i == 17:
            text = "A. Irfan, M. Hussien, M. Y. Mehboob, A. Ahmad, M. R. S. A. Janjua, Energy Technol. 2022, 10, 2101096."
        elif i == 24:
            text = "H. Park, H. Park, S. J. Park, S. Bae, H. Kim, J. W. Yang, J. Y. Hyun, C. H. Lee, S. H. Shin, Y. Kang, H.-S. Lee, D. Kim, Sol. Energy Mater. Sol. Cells 2019, 189, 21."
        else:
            text = re.sub(r"\.(?=[A-Z])", ". ", text)
            text = re.sub(r",(?=\S)", ", ", text)
            text = re.sub(r"(?<=[A-Za-z])(?=20\d{2}\b)", " ", text)
            text = re.sub(r"(?<=\d),(?=\d)", ", ", text)
            text = re.sub(r"\s+", " ", text).strip()
        result.append(f"[{i}] {text}")
    return result


def set_cell_shading(cell, fill: str) -> None:
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), fill)
    cell._tc.get_or_add_tcPr().append(shading)


def set_run_font(run, east_asia: str = "等线", latin: str = "Cambria") -> None:
    run.font.name = latin
    run._element.rPr.rFonts.set(qn("w:eastAsia"), east_asia)


def add_inline(paragraph, text: str, *, font_size: float = 10.5, font_name: str = "等线") -> None:
    token = re.compile(r"(\*\*.*?\*\*|\*[^*]+\*|<sub>.*?</sub>|<sup>.*?</sup>)")
    last = 0
    for match in token.finditer(text):
        if match.start() > last:
            run = paragraph.add_run(text[last:match.start()])
            set_run_font(run, font_name)
            run.font.size = Pt(font_size)
        item = match.group(0)
        if item.startswith("**"):
            run = paragraph.add_run(item[2:-2])
            run.bold = True
        elif item.startswith("*"):
            run = paragraph.add_run(item[1:-1])
            run.italic = True
        elif item.startswith("<sub>"):
            run = paragraph.add_run(item[5:-6])
            run.font.subscript = True
        else:
            run = paragraph.add_run(item[5:-6])
            run.font.superscript = True
        set_run_font(run, font_name)
        run.font.size = Pt(font_size)
        last = match.end()
    if last < len(text):
        run = paragraph.add_run(text[last:])
        set_run_font(run, font_name)
        run.font.size = Pt(font_size)


def add_page_number(paragraph) -> None:
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    set_run_font(run)
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instruction = OxmlElement("w:instrText")
    instruction.set(qn("xml:space"), "preserve")
    instruction.text = " PAGE "
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = "1"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.extend([begin, instruction, separate, text, end])


def build_docx() -> None:
    figures = make_figures()
    references = read_references()
    document = Document()
    section = document.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.25)
    section.right_margin = Cm(2.25)
    section.footer_distance = Cm(1.0)

    styles = document.styles
    normal = styles["Normal"]
    normal.font.name = "等线"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "等线")
    normal.font.size = Pt(10.5)
    normal.paragraph_format.line_spacing = 1.28
    normal.paragraph_format.space_after = Pt(5)
    for name, size, color in (("Heading 1", 15, "1F4E5F"), ("Heading 2", 13, "1F4E5F"), ("Heading 3", 11.5, "333333")):
        style = styles[name]
        style.font.name = "等线"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "等线")
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(color)
        style.paragraph_format.keep_with_next = True
        style.paragraph_format.space_before = Pt(12 if name != "Heading 1" else 14)
        style.paragraph_format.space_after = Pt(6)

    footer = section.footer.paragraphs[0]
    add_page_number(footer)

    lines = SOURCE_MD.read_text(encoding="utf-8").splitlines()
    i = 0
    in_refs = False
    while i < len(lines):
        line = lines[i].strip()
        i += 1
        if not line or line == "<!-- REFERENCES -->":
            continue
        if line.startswith("| "):
            table_lines = [line]
            while i < len(lines) and lines[i].strip().startswith("|"):
                table_lines.append(lines[i].strip())
                i += 1
            rows = [[cell.strip() for cell in row.strip("|").split("|")] for row in table_lines if not re.fullmatch(r"\|[\s|:-]+\|", row)]
            table = document.add_table(rows=1, cols=len(rows[0]))
            table.style = "Table Grid"
            table.autofit = False
            widths = [Cm(3.1), Cm(8.1), Cm(5.0)]
            for col, width in zip(table.columns, widths):
                col.width = width
            for row_index, values in enumerate(rows):
                cells = table.rows[0].cells if row_index == 0 else table.add_row().cells
                for cell_index, value in enumerate(values):
                    cell = cells[cell_index]
                    cell.width = widths[cell_index]
                    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                    p = cell.paragraphs[0]
                    p.paragraph_format.space_after = Pt(1)
                    p.paragraph_format.space_before = Pt(1)
                    add_inline(p, value, font_size=9.2)
                    if row_index == 0:
                        set_cell_shading(cell, "DDEBF0")
                        for run in p.runs:
                            run.bold = True
            document.add_paragraph()
            continue
        if line.startswith("# "):
            p = document.add_paragraph(style="Title")
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(12)
            run = p.add_run(line[2:])
            set_run_font(run)
            run.font.size = Pt(20)
            run.bold = True
            run.font.color.rgb = RGBColor.from_string("1F4E5F")
            continue
        if line.startswith("## "):
            title = line[3:]
            p = document.add_paragraph(title, style="Heading 1")
            if title == "参考文献":
                in_refs = True
            continue
        if line.startswith("### "):
            document.add_paragraph(line[4:], style="Heading 2")
            continue
        caption_match = re.match(r"\*\*图(\d+)图注：\*\*(.*)", line)
        if caption_match:
            number = int(caption_match.group(1))
            picture = document.add_paragraph()
            picture.alignment = WD_ALIGN_PARAGRAPH.CENTER
            picture.paragraph_format.keep_with_next = True
            picture.paragraph_format.space_before = Pt(5)
            width = {1: 13.0, 5: 12.0}.get(number, 16.2)
            with Image.open(figures[number]) as image:
                max_height = 19.2
                width = min(width, max_height * image.width / image.height)
            picture.add_run().add_picture(str(figures[number]), width=Cm(width))
            caption = document.add_paragraph()
            caption.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            caption.paragraph_format.left_indent = Cm(0.25)
            caption.paragraph_format.right_indent = Cm(0.25)
            caption.paragraph_format.space_after = Pt(8)
            add_inline(caption, f"图{number}图注：{caption_match.group(2).strip()}", font_size=9.3)
            for run in caption.runs:
                run.font.color.rgb = RGBColor.from_string("444444")
            continue
        if in_refs:
            for ref in references:
                p = document.add_paragraph()
                p.paragraph_format.left_indent = Cm(0.7)
                p.paragraph_format.first_line_indent = Cm(-0.7)
                p.paragraph_format.space_after = Pt(2)
                p.paragraph_format.line_spacing = 1.08
                run = p.add_run(ref)
                set_run_font(run, east_asia="等线", latin="Times New Roman")
                run.font.size = Pt(8.5)
            in_refs = False
            continue

        p = document.add_paragraph()
        if line.startswith("**期刊信息：**") or line.startswith("**作者：**"):
            p.paragraph_format.first_line_indent = Cm(0)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            add_inline(p, line, font_size=10)
        elif line.startswith("**关键词：**"):
            add_inline(p, line, font_size=10)
        elif line.startswith("**") and "：**" in line:
            p.paragraph_format.first_line_indent = Cm(0)
            add_inline(p, line, font_size=10)
        else:
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            if not line.startswith("本文作者的ORCID"):
                p.paragraph_format.first_line_indent = Cm(0.74)
            add_inline(p, line)

    document.core_properties.title = "基于机器学习的数据驱动型隧穿氧化层钝化接触太阳电池性能分析"
    document.core_properties.subject = "Advanced Materials 2024, 36, 2309351 中文译稿"
    document.core_properties.author = ""
    document.save(OUTPUT_DOCX)
    print(f"Created {OUTPUT_DOCX}")
    print(f"References: {len(references)}; figures: {len(figures)}")
    for number, path in figures.items():
        with Image.open(path) as image:
            print(f"Figure {number}: {image.width}x{image.height}")


if __name__ == "__main__":
    build_docx()
