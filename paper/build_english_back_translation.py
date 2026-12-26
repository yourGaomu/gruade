from __future__ import annotations

import re
from pathlib import Path

from PIL import Image
from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


ROOT = Path(__file__).resolve().parent
SOURCE_MD = ROOT / "TOPCon_solar_cell_paper_English_back_translation.md"
REFERENCE_DOCX = ROOT / "TOPCon_solar_cell_paper_Chinese_translation.docx"
OUTPUT_DOCX = ROOT / "TOPCon_solar_cell_paper_English_back_translation.docx"

BODY_FONT = "Cambria"
HEAD_FONT = "Cambria"
REF_FONT = "Times New Roman"
ACCENT = "1F4E5F"


def set_run_font(run, font_name: str = BODY_FONT) -> None:
    run.font.name = font_name
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.rFonts
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for key in ("ascii", "hAnsi", "cs", "eastAsia"):
        rfonts.set(qn(f"w:{key}"), font_name)


def add_inline(paragraph, text: str, *, font_size: float = 10.5, font_name: str = BODY_FONT) -> None:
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
    set_run_font(run, BODY_FONT)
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


def add_bottom_border(paragraph, color: str = ACCENT, size: str = "8", space: str = "8") -> None:
    ppr = paragraph._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), size)
    bottom.set(qn("w:space"), space)
    bottom.set(qn("w:color"), color)
    pbdr.append(bottom)
    ppr.append(pbdr)


def set_cell_shading(cell, fill: str) -> None:
    shading = OxmlElement("w:shd")
    shading.set(qn("w:val"), "clear")
    shading.set(qn("w:color"), "auto")
    shading.set(qn("w:fill"), fill)
    cell._tc.get_or_add_tcPr().append(shading)


def set_repeat_table_header(row) -> None:
    trpr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    trpr.append(tbl_header)


def prevent_row_split(row) -> None:
    trpr = row._tr.get_or_add_trPr()
    cant_split = OxmlElement("w:cantSplit")
    trpr.append(cant_split)


def set_table_borders(table, color: str = "A6BCC5") -> None:
    tblpr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        element = OxmlElement(f"w:{edge}")
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), "4")
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), color)
        borders.append(element)
    tblpr.append(borders)


def read_references() -> list[str]:
    reference_file = ROOT / "references_english_clean.txt"
    refs = [line.strip() for line in reference_file.read_text(encoding="utf-8").splitlines() if line.strip()]
    if len(refs) != 64 or any(not re.match(r"^\[\d+\]", ref) for ref in refs):
        raise ValueError("Expected 64 numbered reference entries")
    return refs


def add_reference_list(document, references: list[str]) -> None:
    for ref in references:
        p = document.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.72)
        p.paragraph_format.first_line_indent = Cm(-0.72)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.08
        run = p.add_run(ref)
        set_run_font(run, REF_FONT)
        run.font.size = Pt(8.7)
        run.font.color.rgb = RGBColor.from_string("222222")


def add_table(document, rows: list[list[str]]) -> None:
    widths = [Cm(3.8), Cm(7.7), Cm(4.7)]
    table = document.add_table(rows=1, cols=len(rows[0]))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table)
    for col, width in zip(table.columns, widths):
        col.width = width
    for row_index, values in enumerate(rows):
        row = table.rows[0] if row_index == 0 else table.add_row()
        prevent_row_split(row)
        for cell_index, value in enumerate(values):
            cell = row.cells[cell_index]
            cell.width = widths[cell_index]
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.line_spacing = 1.04
            add_inline(p, value, font_size=9.1, font_name=BODY_FONT)
            if row_index == 0:
                set_cell_shading(cell, "DDEBF0")
                for run in p.runs:
                    run.bold = True
            elif cell_index == 0 and value:
                for run in p.runs:
                    run.bold = True
    set_repeat_table_header(table.rows[0])
    spacer = document.add_paragraph()
    spacer.paragraph_format.space_after = Pt(0)
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.line_spacing = 1


def build_docx() -> None:
    document = Document()
    section = document.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(1.9)
    section.left_margin = Cm(2.25)
    section.right_margin = Cm(2.25)
    section.header_distance = Cm(0.9)
    section.footer_distance = Cm(0.95)

    styles = document.styles
    normal = styles["Normal"]
    normal.font.name = BODY_FONT
    normal.font.size = Pt(10.5)
    rpr = normal._element.get_or_add_rPr()
    rfonts = rpr.rFonts
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for key in ("ascii", "hAnsi", "cs", "eastAsia"):
        rfonts.set(qn(f"w:{key}"), BODY_FONT)
    normal.paragraph_format.line_spacing = 1.28
    normal.paragraph_format.space_after = Pt(5)
    for name, size in (("Heading 1", 15), ("Heading 2", 12.5), ("Heading 3", 11.5)):
        style = styles[name]
        style.font.name = HEAD_FONT
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.italic = False
        style.font.color.rgb = RGBColor.from_string(ACCENT if name != "Heading 3" else "333333")
        hr = style._element.get_or_add_rPr()
        hf = hr.rFonts
        if hf is None:
            hf = OxmlElement("w:rFonts")
            hr.insert(0, hf)
        for key in ("ascii", "hAnsi", "cs", "eastAsia"):
            hf.set(qn(f"w:{key}"), HEAD_FONT)
        style.paragraph_format.keep_with_next = True
        style.paragraph_format.space_before = Pt(14 if name == "Heading 1" else 12)
        style.paragraph_format.space_after = Pt(6)
        style.paragraph_format.keep_together = True

    footer = section.footer.paragraphs[0]
    add_page_number(footer)
    for run in footer.runs:
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor.from_string("666666")

    references = read_references()
    lines = SOURCE_MD.read_text(encoding="utf-8").splitlines()
    i = 0
    in_refs = False
    in_abstract = False
    paragraph_count = 0
    caption_count = 0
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
            add_table(document, rows)
            continue
        if line.startswith("# "):
            p = document.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(11)
            p.paragraph_format.line_spacing = 1.12
            p.paragraph_format.keep_with_next = True
            run = p.add_run(line[2:])
            set_run_font(run, HEAD_FONT)
            run.font.size = Pt(21)
            run.bold = True
            run.font.color.rgb = RGBColor.from_string(ACCENT)
            continue
        if line.startswith("## "):
            title = line[3:]
            document.add_paragraph(title, style="Heading 1")
            in_refs = title == "References"
            in_abstract = title == "Abstract"
            if in_refs:
                continue
            continue
        if line.startswith("### "):
            document.add_paragraph(line[4:], style="Heading 2")
            in_abstract = False
            continue
        caption_match = re.match(r"^\*\*Figure (\d+)\.\*\*\s*(.*)", line)
        if caption_match:
            number = int(caption_match.group(1))
            image_path = ROOT / f"figure_{number}.png"
            picture = document.add_paragraph()
            picture.alignment = WD_ALIGN_PARAGRAPH.CENTER
            picture.paragraph_format.keep_with_next = True
            picture.paragraph_format.space_before = Pt(6)
            picture.paragraph_format.space_after = Pt(3)
            picture.paragraph_format.line_spacing = 1
            width = {1: 13.0, 5: 12.0}.get(number, 16.2)
            with Image.open(image_path) as image:
                max_height = 19.0
                width = min(width, max_height * image.width / image.height)
            picture.add_run().add_picture(str(image_path), width=Cm(width))
            caption = document.add_paragraph()
            caption.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            caption.paragraph_format.left_indent = Cm(0.25)
            caption.paragraph_format.right_indent = Cm(0.25)
            caption.paragraph_format.space_after = Pt(9)
            caption.paragraph_format.line_spacing = 1.08
            add_inline(caption, line, font_size=9.2, font_name=BODY_FONT)
            for run in caption.runs:
                run.font.color.rgb = RGBColor.from_string("404040")
            caption_count += 1
            continue
        if line.startswith("**Table 1. Details"):
            p = document.add_paragraph()
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = True
            add_inline(p, line, font_size=10.0)
            for run in p.runs:
                run.font.color.rgb = RGBColor.from_string("222222")
            continue
        if line.startswith("**Note:** The reference entries"):
            p = document.add_paragraph()
            p.paragraph_format.space_after = Pt(7)
            add_inline(p, line, font_size=9.4)
            for run in p.runs:
                run.italic = True
                run.font.color.rgb = RGBColor.from_string("555555")
            if in_refs:
                add_reference_list(document, references)
                in_refs = False
            continue

        p = document.add_paragraph()
        if line.startswith("- "):
            p.paragraph_format.left_indent = Cm(0.68)
            p.paragraph_format.first_line_indent = Cm(-0.42)
            p.paragraph_format.space_after = Pt(3)
            add_inline(p, "• " + line[2:], font_size=10.2)
        elif line.startswith("**Authors:**") or line.startswith("**Journal information:**"):
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(3)
            add_inline(p, line, font_size=10.2)
        elif line.startswith("*English back-translation"):
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(8)
            add_inline(p, line, font_size=9.3)
            for run in p.runs:
                run.font.color.rgb = RGBColor.from_string("5A6870")
            add_bottom_border(p)
        elif re.match(r"^\*\*[^*]+:\*\*", line):
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.space_before = Pt(2)
            add_inline(p, line)
        elif in_abstract:
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.left_indent = Cm(0.25)
            p.paragraph_format.right_indent = Cm(0.25)
            p.paragraph_format.space_after = Pt(7)
            add_inline(p, line, font_size=10.5)
        elif line.startswith("Information on the ORCID") or line.startswith("Note: For categorical") or line.startswith("Received:") or line.startswith("Revised:") or line.startswith("Published online:") or line.startswith("accelerated design;"):
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.first_line_indent = Cm(0)
            if line.startswith("Note: For categorical"):
                p.paragraph_format.space_before = Pt(1)
                p.paragraph_format.space_after = Pt(7)
                add_inline(p, line, font_size=9.3)
                for run in p.runs:
                    run.font.color.rgb = RGBColor.from_string("444444")
            elif line.startswith("Received:") or line.startswith("Revised:") or line.startswith("Published online:"):
                p.paragraph_format.space_after = Pt(1)
                add_inline(p, line, font_size=9.6)
                for run in p.runs:
                    run.font.color.rgb = RGBColor.from_string("444444")
            else:
                add_inline(p, line, font_size=10.2)
        else:
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.first_line_indent = Cm(0.74)
            add_inline(p, line)
        paragraph_count += 1

    document.core_properties.title = "Data-Driven Performance Analysis of Tunnel Oxide Passivated Contact Solar Cells Using Machine Learning"
    document.core_properties.subject = "English back-translation of the Chinese translated manuscript"
    document.core_properties.author = ""
    document.core_properties.comments = "Back-translated from the Chinese translated manuscript; not the publisher's original English text."
    document.save(OUTPUT_DOCX)
    print(f"Created {OUTPUT_DOCX}")
    print(f"References: {len(references)}; figures: {caption_count}; text paragraphs: {paragraph_count}")


if __name__ == "__main__":
    build_docx()
