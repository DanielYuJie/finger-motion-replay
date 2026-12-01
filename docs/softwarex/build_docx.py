from pathlib import Path
import re
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

BASE = Path(__file__).resolve().parent
SOURCE = BASE / ".workflow" / "paper_final.md"
OUT = BASE / "deliverables" / "FingerMotionReplay-SoftwareX-draft.docx"
OUT.parent.mkdir(exist_ok=True)

BODY_FONT = "Times New Roman"
UI_FONT = "Arial"
TEXT = RGBColor(0x18, 0x24, 0x2B)
MUTED = RGBColor(0x52, 0x63, 0x6C)
BLUE = RGBColor(0x00, 0x72, 0xB2)


def set_run_font(run, size=9, bold=None, italic=None, name=BODY_FONT, color=TEXT):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.font.color.rgb = color
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def add_inline(paragraph, text, size=9, default_bold=False, default_italic=False):
    # Supports the bold, italic, and inline-code spans used in the manuscript.
    token = re.compile(r"(\*\*.+?\*\*|\*[^*]+?\*|`.+?`)")
    pos = 0
    for match in token.finditer(text):
        if match.start() > pos:
            set_run_font(paragraph.add_run(text[pos:match.start()]), size, default_bold, default_italic)
        part = match.group(0)
        if part.startswith("**"):
            set_run_font(paragraph.add_run(part[2:-2]), size, True, default_italic)
        elif part.startswith("*"):
            set_run_font(paragraph.add_run(part[1:-1]), size, default_bold, True)
        else:
            set_run_font(paragraph.add_run(part[1:-1]), size, default_bold, default_italic, "Consolas")
        pos = match.end()
    if pos < len(text):
        set_run_font(paragraph.add_run(text[pos:]), size, default_bold, default_italic)


def format_paragraph(p, before=0, after=3, line=1.0, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    pf.widow_control = True


def set_columns(section, count, space_twips=280):
    sectPr = section._sectPr
    cols = sectPr.xpath("./w:cols")
    if cols:
        cols = cols[0]
    else:
        cols = OxmlElement("w:cols")
        sectPr.append(cols)
    cols.set(qn("w:num"), str(count))
    cols.set(qn("w:space"), str(space_twips))


def setup_section(section, columns=1):
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.top_margin = Inches(0.58)
    section.bottom_margin = Inches(0.58)
    section.left_margin = Inches(0.60)
    section.right_margin = Inches(0.60)
    section.header_distance = Inches(0.25)
    section.footer_distance = Inches(0.25)
    set_columns(section, columns)


def add_section(doc, columns):
    section = doc.add_section(WD_SECTION.CONTINUOUS)
    setup_section(section, columns)
    return section


def set_cell_margins(cell, top=45, start=65, bottom=45, end=65):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcMar = tcPr.first_child_found_in("w:tcMar")
    if tcMar is None:
        tcMar = OxmlElement("w:tcMar")
        tcPr.append(tcMar)
    for m, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tcMar.find(qn(f"w:{m}"))
        if node is None:
            node = OxmlElement(f"w:{m}")
            tcMar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_table_borders(table):
    tblPr = table._tbl.tblPr
    old = tblPr.find(qn("w:tblBorders"))
    if old is not None:
        tblPr.remove(old)
    borders = OxmlElement("w:tblBorders")
    for edge, val, size in (("top", "single", "8"), ("bottom", "single", "8"), ("insideH", "nil", "0"), ("left", "nil", "0"), ("right", "nil", "0"), ("insideV", "nil", "0")):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), val)
        el.set(qn("w:sz"), size)
        el.set(qn("w:color"), "000000")
        borders.append(el)
    tblPr.append(borders)
    # Header rule.
    for cell in table.rows[0].cells:
        tcPr = cell._tc.get_or_add_tcPr()
        tcBorders = OxmlElement("w:tcBorders")
        bottom = OxmlElement("w:bottom")
        bottom.set(qn("w:val"), "single")
        bottom.set(qn("w:sz"), "6")
        bottom.set(qn("w:color"), "000000")
        tcBorders.append(bottom)
        tcPr.append(tcBorders)


def add_markdown_table(doc, rows, font_size=7.6, widths=None):
    table = doc.add_table(rows=len(rows), cols=len(rows[0]))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False if widths else True
    for r, row in enumerate(rows):
        for c, value in enumerate(row):
            cell = table.cell(r, c)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(cell)
            if widths:
                cell.width = Inches(widths[c])
            p = cell.paragraphs[0]
            format_paragraph(p, after=0, line=1.0, align=WD_ALIGN_PARAGRAPH.LEFT if c != 1 else WD_ALIGN_PARAGRAPH.CENTER)
            p.paragraph_format.keep_with_next = r < len(rows) - 1
            add_inline(p, value, font_size, default_bold=(r == 0))
        trPr = table.rows[r]._tr.get_or_add_trPr()
        cant = OxmlElement("w:cantSplit")
        trPr.append(cant)
    set_table_borders(table)
    return table


def add_heading(doc, text, level):
    p = doc.add_paragraph()
    p.style = doc.styles["Heading 2" if level >= 3 else "Heading 1"]
    if level >= 3:
        format_paragraph(p, before=6, after=3, align=WD_ALIGN_PARAGRAPH.LEFT)
        add_inline(p, text, 9.8, default_bold=True)
    else:
        format_paragraph(p, before=7, after=3, align=WD_ALIGN_PARAGRAPH.LEFT)
        add_inline(p, text, 10.4, default_bold=True)
    p.paragraph_format.keep_with_next = True
    return p


def add_figure(doc, number, title, image_path, note):
    add_section(doc, 1)
    p = doc.add_paragraph()
    format_paragraph(p, before=4, after=0, align=WD_ALIGN_PARAGRAPH.LEFT)
    add_inline(p, number, 8.8, default_bold=True)
    p.paragraph_format.keep_with_next = True
    p = doc.add_paragraph()
    format_paragraph(p, after=3, align=WD_ALIGN_PARAGRAPH.LEFT)
    add_inline(p, title, 8.8, default_italic=True)
    p.paragraph_format.keep_with_next = True
    p = doc.add_paragraph()
    format_paragraph(p, after=2, align=WD_ALIGN_PARAGRAPH.CENTER)
    run = p.add_run()
    figure_width = {"Figure 1": 6.5, "Figure 2": 6.5, "Figure 3": 5.8, "Figure 4": 6.0}[number]
    run.add_picture(str(image_path), width=Inches(figure_width))
    p.paragraph_format.keep_with_next = True
    p = doc.add_paragraph()
    format_paragraph(p, after=5, line=1.0, align=WD_ALIGN_PARAGRAPH.LEFT)
    add_inline(p, note, 7.8)
    add_section(doc, 2)


def add_page_number(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    fldChar1 = OxmlElement("w:fldChar")
    fldChar1.set(qn("w:fldCharType"), "begin")
    instrText = OxmlElement("w:instrText")
    instrText.set(qn("xml:space"), "preserve")
    instrText.text = " PAGE "
    fldChar2 = OxmlElement("w:fldChar")
    fldChar2.set(qn("w:fldCharType"), "end")
    run._r.extend([fldChar1, instrText, fldChar2])
    set_run_font(run, 8, name=UI_FONT, color=MUTED)


def parse_table(lines, start):
    rows = []
    i = start
    while i < len(lines) and lines[i].strip().startswith("|"):
        raw = lines[i].strip().strip("|")
        cells = [c.strip() for c in raw.split("|")]
        if not all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
            rows.append(cells)
        i += 1
    return rows, i


def build():
    doc = Document()
    setup_section(doc.sections[0], 1)
    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = BODY_FONT
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)
    normal.font.size = Pt(9.0)
    normal.paragraph_format.space_after = Pt(3)
    normal.paragraph_format.line_spacing = 1.0
    for style_name, size in (("Heading 1", 10.4), ("Heading 2", 9.8)):
        style = styles[style_name]
        style.font.name = BODY_FONT
        style._element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = TEXT
        style.paragraph_format.space_before = Pt(6)
        style.paragraph_format.space_after = Pt(3)
        style.paragraph_format.keep_with_next = True
        style.paragraph_format.line_spacing = 1.0
    add_page_number(doc.sections[0])

    lines = SOURCE.read_text(encoding="utf-8-sig").splitlines()
    title = lines[0][2:].strip()
    p = doc.add_paragraph()
    format_paragraph(p, before=2, after=8, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_inline(p, title, 15.5, default_bold=True)
    p = doc.add_paragraph()
    format_paragraph(p, after=3, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_inline(p, "[Author names to be confirmed]", 10.5)
    p = doc.add_paragraph()
    format_paragraph(p, after=3, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_inline(p, "[Affiliations to be confirmed]", 9.2, default_italic=True)
    p = doc.add_paragraph()
    format_paragraph(p, after=2, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_inline(p, "Original Software Publication", 9.2, default_bold=True)
    p = doc.add_paragraph()
    format_paragraph(p, after=7, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_inline(p, "Corresponding author: [Name and email to be confirmed]", 8.8)

    i = 1
    body_started = False
    while i < len(lines):
        raw = lines[i]
        line = raw.strip()
        if not line:
            i += 1
            continue
        if line.startswith("**Figure "):
            number = line.replace("**", "")
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            title_fig = lines[j].strip().strip("*")
            j += 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            image_line = lines[j].strip()
            match = re.search(r"\((.+?)\)", image_line)
            if match is None:
                raise ValueError(f"Figure image link not found at line {j+1}: {image_line}")
            image_path = (SOURCE.parent / match.group(1)).resolve()
            j += 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            note = lines[j].strip()
            add_figure(doc, number, title_fig, image_path, note)
            i = j+1
            continue
        if line == "**Table 1**":
            add_section(doc, 1)
            p = doc.add_paragraph()
            format_paragraph(p, before=4, after=0, align=WD_ALIGN_PARAGRAPH.LEFT)
            add_inline(p, line, 8.8, default_bold=True)
            p.paragraph_format.keep_with_next = True
            title_table = lines[i+1].strip()
            p = doc.add_paragraph()
            format_paragraph(p, after=3, align=WD_ALIGN_PARAGRAPH.LEFT)
            add_inline(p, title_table, 8.8, default_italic=True)
            p.paragraph_format.keep_with_next = True
            j = i+2
            while j < len(lines) and not lines[j].strip():
                j += 1
            rows, j = parse_table(lines, j)
            add_markdown_table(doc, rows, 7.8, [2.45, 1.65, 2.65])
            while j < len(lines) and not lines[j].strip():
                j += 1
            note = lines[j].strip()
            p = doc.add_paragraph()
            format_paragraph(p, before=2, after=5, align=WD_ALIGN_PARAGRAPH.LEFT)
            add_inline(p, note, 7.7)
            add_section(doc, 2)
            i = j+1
            continue
        if line.startswith("## "):
            heading = line[3:].strip()
            if heading.startswith("1. ") and not body_started:
                add_section(doc, 2)
                body_started = True
            add_heading(doc, heading, 2)
            i += 1
            continue
        if line.startswith("### "):
            add_heading(doc, line[4:].strip(), 3)
            i += 1
            continue
        if line.startswith("|"):
            rows, i = parse_table(lines, i)
            add_markdown_table(doc, rows, 7.2, [0.38, 1.82, 4.75])
            continue
        p = doc.add_paragraph()
        is_abstract = i > 0 and any(l.strip() == "## Abstract" for l in lines[:i]) and not any(l.strip() == "## Code metadata" for l in lines[:i])
        is_references = any(l.strip() == "## References" for l in lines[:i])
        format_paragraph(p, after=3 if not is_abstract else 4, line=1.0)
        add_inline(p, line, 8.8 if is_references else 9.0)
        if is_references:
            p.paragraph_format.left_indent = Inches(0.18)
            p.paragraph_format.first_line_indent = Inches(-0.18)
            p.paragraph_format.keep_together = True
        i += 1

    # Balance the final two-column page rather than leaving the right column empty.
    if body_started:
        add_section(doc, 2)

    # Document metadata and compatibility settings.
    props = doc.core_properties
    props.title = title
    props.subject = "SoftwareX Original Software Publication draft"
    props.keywords = "hand tracking, teleoperation, robotic hand, SoftwareX"
    settings = doc.settings._element
    update = OxmlElement("w:updateFields")
    update.set(qn("w:val"), "true")
    settings.append(update)
    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    build()
