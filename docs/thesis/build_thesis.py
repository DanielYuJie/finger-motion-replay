# -*- coding: utf-8 -*-
"""生成重庆移通学院本科毕业论文 DOCX。

版式依据：移通学院毕业论文格式要求（A4，上下 2.54 cm / 左右 3.17 cm；
正文宋体小四、1.5 倍行距、首行缩进 2 字符；章标题宋体二号加粗居中；
节标题宋体小二号加粗；小节标题宋体三号加粗；摘要、目录、参考文献、
致谢标题宋体二号加粗居中；图表三线表、按章编号、图下表上）。
"""
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

sys.path.insert(0, str(Path(__file__).resolve().parent))
import thesis_content as C  # noqa: E402

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
FIG_DIR = PROJECT / "docs" / "softwarex" / "figures"
OUT_DIR = HERE / "deliverables"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT = OUT_DIR / "基于单目视觉的手部动作采集与多目标机械手映射系统设计与实现.docx"

CN_FONT = "宋体"
EN_FONT = "Times New Roman"
TEXT = RGBColor(0, 0, 0)
TEXT_WIDTH_CM = 14.6


def set_run_font(run, size, bold=False, italic=False, cn=CN_FONT, en=EN_FONT):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = TEXT
    run.font.name = en
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    rfonts.set(qn("w:ascii"), en)
    rfonts.set(qn("w:hAnsi"), en)
    rfonts.set(qn("w:eastAsia"), cn)
    rfonts.set(qn("w:cs"), en)


def clean_font_name(style, cn, en):
    style.font.name = en
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    rfonts.set(qn("w:ascii"), en)
    rfonts.set(qn("w:hAnsi"), en)
    rfonts.set(qn("w:eastAsia"), cn)
    rfonts.set(qn("w:cs"), en)


def para_format(p, before=0, after=0, line=1.5, indent_chars=0, size=12,
                align=WD_ALIGN_PARAGRAPH.JUSTIFY, keep_next=False, page_break=False):
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    if line is None:
        pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
    else:
        pf.line_spacing = line
    pf.first_line_indent = Pt(indent_chars * size)
    pf.left_indent = Pt(0)
    pf.right_indent = Pt(0)
    p.alignment = align
    pf.keep_with_next = keep_next
    pf.widow_control = True
    if page_break:
        pf.page_break_before = True


CITE = re.compile(r"\[\[(\d+)\]\]")


def add_rich(p, text, size, bold=False, cn=CN_FONT, en=EN_FONT):
    pos = 0
    for m in CITE.finditer(text):
        if m.start() > pos:
            r = p.add_run(text[pos:m.start()])
            set_run_font(r, size, bold, cn=cn, en=en)
        r = p.add_run(f"[{m.group(1)}]")
        set_run_font(r, size, bold, cn=cn, en=en)
        r.font.superscript = True
        pos = m.end()
    if pos < len(text):
        r = p.add_run(text[pos:])
        set_run_font(r, size, bold, cn=cn, en=en)


def add_field(paragraph, instr, placeholder=""):
    r1 = paragraph.add_run()
    fc = OxmlElement("w:fldChar")
    fc.set(qn("w:fldCharType"), "begin")
    r1._element.append(fc)

    r2 = paragraph.add_run()
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = instr
    r2._element.append(it)

    r3 = paragraph.add_run()
    sep = OxmlElement("w:fldChar")
    sep.set(qn("w:fldCharType"), "separate")
    r3._element.append(sep)

    r4 = paragraph.add_run(placeholder)

    r5 = paragraph.add_run()
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    r5._element.append(end)
    return [r1, r2, r3, r4, r5]


def set_cell_border(cell, **kwargs):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = tcPr.find(qn("w:tcBorders"))
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tcPr.append(borders)
    for edge, spec in kwargs.items():
        tag = "w:" + edge
        el = borders.find(qn(tag))
        if el is None:
            el = OxmlElement(tag)
            borders.append(el)
        for key, val in spec.items():
            el.set(qn("w:" + key), str(val))
        if "sz" in spec and "val" not in spec:
            el.set(qn("w:val"), "single")


def three_line_table(doc, rows, widths, header_rows=1, font_size=10.5):
    table = doc.add_table(rows=len(rows), cols=len(rows[0]))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    tbl = table._tbl
    tblPr = tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblPr.append(layout)
    # 取消所有默认边框
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement("w:" + edge)
        el.set(qn("w:val"), "none")
        el.set(qn("w:sz"), "0")
        borders.append(el)
    tblPr.append(borders)

    total = sum(widths)
    scaled = [w / total * TEXT_WIDTH_CM for w in widths]
    for row in table.rows:
        trPr = row._tr.get_or_add_trPr()
        trHeight = OxmlElement("w:trHeight")
        trHeight.set(qn("w:val"), "260")
        trHeight.set(qn("w:hRule"), "atLeast")
        trPr.append(trHeight)
        cant = OxmlElement("w:cantSplit")
        trPr.append(cant)
    for idx, width in enumerate(scaled):
        for cell in table.columns[idx].cells:
            cell.width = Cm(width)

    # 整列对齐保持一致：整列都短则居中，否则整列左对齐
    col_align = []
    for c in range(len(rows[0])):
        longest = max(len(r[c]) for r in rows)
        col_align.append(WD_ALIGN_PARAGRAPH.CENTER if longest <= 12 else WD_ALIGN_PARAGRAPH.LEFT)

    for r, values in enumerate(rows):
        for c, value in enumerate(values):
            cell = table.cell(r, c)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            align = WD_ALIGN_PARAGRAPH.CENTER if c == 0 else col_align[c]
            para_format(p, 0, 0, 1.0, 0, font_size, align)
            p.paragraph_format.line_spacing = Pt(11.5)
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
            add_rich(p, value, font_size, bold=(r < header_rows))
            tcPr = cell._tc.get_or_add_tcPr()
            mar = OxmlElement("w:tcMar")
            for edge, w in (("top", "10"), ("bottom", "10"), ("left", "80"), ("right", "80")):
                el = OxmlElement("w:" + edge)
                el.set(qn("w:w"), w)
                el.set(qn("w:type"), "dxa")
                mar.append(el)
            tcPr.append(mar)

    for c in range(len(rows[0])):
        set_cell_border(table.cell(0, c), top={"sz": 12, "color": "000000"})
        set_cell_border(table.cell(header_rows - 1, c),
                        bottom={"sz": 6, "color": "000000"})
        set_cell_border(table.cell(len(rows) - 1, c),
                        bottom={"sz": 12, "color": "000000"})
    for c in range(len(rows[0])):
        for r in range(len(rows)):
            set_cell_border(table.cell(r, c), left={"val": "none"}, right={"val": "none"},
                            insideH={"val": "none"}, insideV={"val": "none"})
    trPr = table.rows[0]._tr.get_or_add_trPr()
    hdr = OxmlElement("w:tblHeader")
    trPr.append(hdr)
    # 整表尽量不跨页：除末行外，其余行与下一行保持同页
    for r in range(len(rows) - 1):
        for c in range(len(rows[0])):
            for p in table.cell(r, c).paragraphs:
                p.paragraph_format.keep_with_next = True
    return table


def add_caption(doc, text, before=4, after=4):
    p = doc.add_paragraph()
    para_format(p, before, after, 1.0, 0, 10.5, WD_ALIGN_PARAGRAPH.CENTER, keep_next=True)
    r = p.add_run(text)
    set_run_font(r, 10.5, bold=True)
    return p


def add_note(doc, text):
    p = doc.add_paragraph()
    para_format(p, 5, 8, 1.0, 0, 9, WD_ALIGN_PARAGRAPH.LEFT)
    r = p.add_run(text)
    set_run_font(r, 9)
    return p


def add_picture(doc, rel_path, width_cm):
    path = FIG_DIR / Path(rel_path).name
    p = doc.add_paragraph()
    para_format(p, 8, 2, 1.0, 0, 12, WD_ALIGN_PARAGRAPH.CENTER, keep_next=True)
    run = p.add_run()
    run.add_picture(str(path), width=Cm(width_cm))
    return p


def init_styles(doc):
    styles = doc.styles
    normal = styles["Normal"]
    clean_font_name(normal, CN_FONT, EN_FONT)
    normal.font.size = Pt(12)
    normal.font.color.rgb = TEXT
    pf = normal.paragraph_format
    pf.line_spacing = 1.5
    pf.first_line_indent = Pt(24)
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.widow_control = True

    spec = {
        "Heading 1": (22, 24, 18, True, WD_ALIGN_PARAGRAPH.CENTER),
        "Heading 2": (18, 12, 6, True, WD_ALIGN_PARAGRAPH.LEFT),
        "Heading 3": (16, 9, 6, True, WD_ALIGN_PARAGRAPH.LEFT),
    }
    for name, (size, before, after, bold, align) in spec.items():
        st = styles[name]
        clean_font_name(st, CN_FONT, EN_FONT)
        st.font.size = Pt(size)
        st.font.bold = bold
        st.font.italic = False
        st.font.color.rgb = TEXT
        st.paragraph_format.space_before = Pt(before)
        st.paragraph_format.space_after = Pt(after)
        st.paragraph_format.line_spacing = 1.5
        st.paragraph_format.first_line_indent = Pt(0)
        st.paragraph_format.keep_with_next = True
        st.paragraph_format.widow_control = True

    for i, indent in ((1, 0), (2, 0.74), (3, 1.48)):
        st = None
        for name in (f"toc {i}", f"目录 {i}", f"TOC {i}"):
            try:
                st = styles[name]
                break
            except KeyError:
                continue
        if st is None:
            from docx.enum.style import WD_STYLE_TYPE
            st = styles.add_style(f"TOC {i}", WD_STYLE_TYPE.PARAGRAPH)
        clean_font_name(st, CN_FONT, EN_FONT)
        st.font.size = Pt(12)
        st.font.bold = False
        st.font.color.rgb = TEXT
        st.paragraph_format.line_spacing = 1.15
        st.paragraph_format.space_before = Pt(0)
        st.paragraph_format.space_after = Pt(3)
        st.paragraph_format.first_line_indent = Pt(0)
        st.paragraph_format.left_indent = Cm(indent)


def head_page(doc, text, center=True):
    p = doc.add_paragraph()
    para_format(p, 0, 0, 1.0, 0, 22, WD_ALIGN_PARAGRAPH.CENTER, keep_next=True)
    r = p.add_run(text)
    set_run_font(r, 22, bold=True)
    if center:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return p


def set_header(section):
    section.header.is_linked_to_previous = False
    hp = section.header.paragraphs[0]
    hp.text = ""
    para_format(hp, 0, 0, 1.0, 0, 9, WD_ALIGN_PARAGRAPH.CENTER)
    r = hp.add_run("重庆移通学院本科毕业论文（设计）")
    set_run_font(r, 9)
    pPr = hp._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "000000")
    pbdr.append(bottom)
    pPr.append(pbdr)


def set_page_number(section, fmt=None, start=None, show=True):
    if not show:
        section.footer.is_linked_to_previous = False
        for p in section.footer.paragraphs:
            p.text = ""
        return
    section.footer.is_linked_to_previous = False
    fp = section.footer.paragraphs[0]
    fp.text = ""
    para_format(fp, 0, 0, 1.0, 0, 10.5, WD_ALIGN_PARAGRAPH.CENTER)
    add_field(fp, " PAGE ", "1")
    for r in fp.runs:
        set_run_font(r, 10.5)
    if fmt or start:
        sectPr = section._sectPr
        pg = sectPr.find(qn("w:pgNumType"))
        if pg is None:
            pg = OxmlElement("w:pgNumType")
            anchor = None
            for tag in ("w:cols", "w:formProt", "w:vAlign", "w:noEndnote", "w:titlePg",
                        "w:textDirection", "w:bidi", "w:rtlGutter", "w:docGrid",
                        "w:printerSettings", "w:sectPrChange"):
                anchor = sectPr.find(qn(tag))
                if anchor is not None:
                    break
            if anchor is not None:
                anchor.addprevious(pg)
            else:
                sectPr.append(pg)
        if fmt:
            pg.set(qn("w:fmt"), fmt)
        if start:
            pg.set(qn("w:start"), str(start))


# ---------------------------------------------------------------- 封面
def build_cover(doc):
    for _ in range(2):
        p = doc.add_paragraph()
        para_format(p, 0, 0, 1.0, 0, 12, WD_ALIGN_PARAGRAPH.CENTER)

    p = doc.add_paragraph()
    para_format(p, 0, 6, 1.0, 0, 40, WD_ALIGN_PARAGRAPH.CENTER)
    r = p.add_run("重庆移通学院")
    set_run_font(r, 40, bold=True, cn="黑体", en="Arial")

    p = doc.add_paragraph()
    para_format(p, 0, 30, 1.0, 0, 28, WD_ALIGN_PARAGRAPH.CENTER)
    r = p.add_run("本科毕业论文（设计）")
    set_run_font(r, 28, bold=True, cn="黑体", en="Arial")

    p = doc.add_paragraph()
    para_format(p, 6, 4, 1.0, 0, 14, WD_ALIGN_PARAGRAPH.CENTER)
    r = p.add_run("题目：基于单目视觉的手部动作采集")
    set_run_font(r, 22, bold=True)

    p = doc.add_paragraph()
    para_format(p, 0, 24, 1.0, 0, 22, WD_ALIGN_PARAGRAPH.CENTER)
    r = p.add_run("与多目标机械手映射系统设计与实现")
    set_run_font(r, 22, bold=True)

    info = [
        ("学　　院", "计算机学院"),
        ("专　　业", "计算机科学与技术"),
        ("学生姓名", "刘吉鑫"),
        ("学　　号", "【待填写】"),
        ("指导教师", "【待填写】"),
        ("完成日期", "二〇二六年十二月"),
    ]
    table = doc.add_table(rows=len(info), cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    for row in table.rows:
        row.height = Cm(1.15)
    for i, (label, value) in enumerate(info):
        left, right = table.cell(i, 0), table.cell(i, 1)
        left.width = Cm(4.6)
        right.width = Cm(8.4)
        p = left.paragraphs[0]
        para_format(p, 0, 0, 1.0, 0, 15, WD_ALIGN_PARAGRAPH.RIGHT)
        r = p.add_run(label + "：")
        set_run_font(r, 15, bold=False)
        p = right.paragraphs[0]
        para_format(p, 0, 0, 1.0, 0, 15, WD_ALIGN_PARAGRAPH.LEFT)
        r = p.add_run(value)
        set_run_font(r, 15)
        set_cell_border(right, bottom={"sz": 8, "color": "000000"})
        for cell in (left, right):
            set_cell_border(cell, top={"val": "none"}, left={"val": "none"},
                            right={"val": "none"}, insideH={"val": "none"})
        tcPr = right._tc.get_or_add_tcPr()
        for edge in ("w:tcBorders",):
            pass


def build_declaration(doc):
    doc.add_page_break()
    head_page(doc, "独创性声明")
    body = [
        "本人郑重声明：所呈交的毕业论文（设计）是本人在指导教师的指导下独立完成的研究成果。除文中已经注明引用的内容外，本论文不包含任何其他个人或集体已经发表或撰写过的作品成果。对本文的研究做出重要贡献的个人和集体，均已在文中以明确方式标明。本人完全意识到本声明的法律结果由本人承担。",
        "本人同意学校保留并向有关部门送交论文的复印件和电子版本，允许论文被查阅和借阅。本人授权重庆移通学院可以将本论文的全部或部分内容编入有关数据库进行检索，可以采用影印、缩印或其他复制手段保存和汇编本论文。",
    ]
    for text in body:
        p = doc.add_paragraph()
        para_format(p, 6, 6, 1.5, 2, 12, WD_ALIGN_PARAGRAPH.JUSTIFY)
        add_rich(p, text, 12)

    for _ in range(4):
        p = doc.add_paragraph()
        para_format(p, 0, 0, 1.5, 0, 12, WD_ALIGN_PARAGRAPH.LEFT)

    for label in ("作者签名：　　　　　　　　　", "指导教师签名：　　　　　　　　　"):
        p = doc.add_paragraph()
        para_format(p, 0, 6, 1.5, 0, 12, WD_ALIGN_PARAGRAPH.RIGHT)
        r = p.add_run(label)
        set_run_font(r, 12)
    p = doc.add_paragraph()
    para_format(p, 0, 0, 1.5, 0, 12, WD_ALIGN_PARAGRAPH.RIGHT)
    r = p.add_run("二〇二六年十二月")
    set_run_font(r, 12)


def build_abstract_cn(doc):
    head_page(doc, "摘　要")
    for text in C.ABSTRACT:
        p = doc.add_paragraph()
        para_format(p, 0, 0, 1.5, 2, 12, WD_ALIGN_PARAGRAPH.JUSTIFY)
        add_rich(p, text, 12)

    p = doc.add_paragraph()
    para_format(p, 18, 0, 1.5, 2, 12, WD_ALIGN_PARAGRAPH.JUSTIFY)
    r = p.add_run("关键词：")
    set_run_font(r, 12, bold=True)
    r = p.add_run(C.KEYWORDS)
    set_run_font(r, 12)


def build_abstract_en(doc):
    doc.add_page_break()
    head_page(doc, "Abstract")
    for text in C.ABSTRACT_EN:
        p = doc.add_paragraph()
        para_format(p, 0, 0, 1.5, 2, 12, WD_ALIGN_PARAGRAPH.LEFT)
        add_rich(p, text, 12)

    p = doc.add_paragraph()
    para_format(p, 18, 0, 1.5, 2, 12, WD_ALIGN_PARAGRAPH.LEFT)
    r = p.add_run("Key words: ")
    set_run_font(r, 12, bold=True)
    r = p.add_run(C.KEYWORDS_EN)
    set_run_font(r, 12)


def build_toc(doc):
    doc.add_page_break()
    head_page(doc, "目　录")
    p = doc.add_paragraph()
    para_format(p, 6, 0, 1.0, 0, 12, WD_ALIGN_PARAGRAPH.LEFT)
    add_field(p, ' TOC \\o "1-3" \\h \\z \\u ', "目录内容将在打开文档后自动生成，请按 Ctrl+A 后按 F9 更新。")
    for r in p.runs:
        set_run_font(r, 12)


def build_body(doc):
    first_h1 = True
    for block in C.BODY:
        kind = block[0]
        if kind == "h1":
            p = doc.add_paragraph(style="Heading 1")
            para_format(p, 24, 18, 1.5, 0, 22, WD_ALIGN_PARAGRAPH.CENTER,
                        keep_next=True, page_break=not first_h1)
            first_h1 = False
            add_rich(p, block[1], 22, bold=True)
        elif kind == "h2":
            p = doc.add_paragraph(style="Heading 2")
            para_format(p, 12, 6, 1.5, 0, 18, WD_ALIGN_PARAGRAPH.LEFT, keep_next=True)
            add_rich(p, block[1], 18, bold=True)
        elif kind == "h3":
            p = doc.add_paragraph(style="Heading 3")
            para_format(p, 9, 6, 1.5, 0, 16, WD_ALIGN_PARAGRAPH.LEFT, keep_next=True)
            add_rich(p, block[1], 16, bold=True)
        elif kind == "p":
            p = doc.add_paragraph()
            para_format(p, 0, 0, 1.5, 2, 12, WD_ALIGN_PARAGRAPH.JUSTIFY)
            add_rich(p, block[1], 12)
        elif kind == "fig":
            add_picture(doc, block[2], 14.5 if block[1] == "图4-1" else (13.4 if block[1] != "图5-3" else 13.0))
            add_caption(doc, f"{block[1]}　{block[3]}", before=2, after=2)
            add_note(doc, block[4])
        elif kind == "table":
            add_caption(doc, block[1], before=8, after=4)
            three_line_table(doc, block[2], block[3])
            add_note(doc, block[4])
            spacer = doc.add_paragraph()
            para_format(spacer, 0, 0, 1.0, 0, 6, WD_ALIGN_PARAGRAPH.LEFT)


def build_references(doc):
    p = doc.add_paragraph(style="Heading 1")
    para_format(p, 24, 18, 1.5, 0, 22, WD_ALIGN_PARAGRAPH.CENTER,
                keep_next=True, page_break=True)
    add_rich(p, "参考文献", 22, bold=True)
    for i, ref in enumerate(C.REFERENCES, start=1):
        p = doc.add_paragraph()
        para_format(p, 0, 4, 1.5, 0, 12, WD_ALIGN_PARAGRAPH.LEFT)
        pf = p.paragraph_format
        pf.left_indent = Pt(24)
        pf.first_line_indent = Pt(-24)
        add_rich(p, f"[{i}] {ref}", 12)


def build_ack(doc):
    p = doc.add_paragraph(style="Heading 1")
    para_format(p, 24, 18, 1.5, 0, 22, WD_ALIGN_PARAGRAPH.CENTER,
                keep_next=True, page_break=True)
    add_rich(p, "致　谢", 22, bold=True)
    for text in C.ACKNOWLEDGEMENT:
        p = doc.add_paragraph()
        para_format(p, 0, 0, 1.5, 2, 12, WD_ALIGN_PARAGRAPH.JUSTIFY)
        add_rich(p, text, 12)


def build_appendix(doc):
    p = doc.add_paragraph(style="Heading 1")
    para_format(p, 24, 18, 1.5, 0, 22, WD_ALIGN_PARAGRAPH.CENTER,
                keep_next=True, page_break=True)
    add_rich(p, C.APPENDIX_TITLE, 22, bold=True)
    for block in C.APPENDIX:
        if isinstance(block, tuple) and block[0] == "table":
            add_caption(doc, block[1], before=8, after=4)
            three_line_table(doc, block[2], block[3])
            add_note(doc, block[4])
        else:
            text = block[1] if isinstance(block, tuple) else block
            p = doc.add_paragraph()
            para_format(p, 0, 0, 1.5, 2, 12, WD_ALIGN_PARAGRAPH.JUSTIFY)
            add_rich(p, text, 12)


def main():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.54)
    sec.bottom_margin = Cm(2.54)
    sec.left_margin = Cm(3.17)
    sec.right_margin = Cm(3.17)
    sec.header_distance = Cm(1.5)
    sec.footer_distance = Cm(1.75)

    init_styles(doc)

    # 第 1 节：封面与声明，无页眉页码
    set_page_number(sec, show=False)
    sec.header.is_linked_to_previous = False
    for p in sec.header.paragraphs:
        p.text = ""
    build_cover(doc)
    build_declaration(doc)

    # 第 2 节：摘要与目录，罗马数字
    sec2 = doc.add_section(WD_SECTION.NEW_PAGE)
    set_header(sec2)
    set_page_number(sec2, fmt="upperRoman", start=1)
    build_abstract_cn(doc)
    build_abstract_en(doc)
    build_toc(doc)

    # 第 3 节：正文，阿拉伯数字从 1 开始
    sec3 = doc.add_section(WD_SECTION.NEW_PAGE)
    set_header(sec3)
    set_page_number(sec3, fmt="decimal", start=1)
    build_body(doc)
    build_references(doc)
    build_ack(doc)
    build_appendix(doc)

    # 打开文档时自动更新域（目录）
    settings = doc.settings.element
    upd = settings.find(qn("w:updateFields"))
    if upd is None:
        upd = OxmlElement("w:updateFields")
        settings.append(upd)
    upd.set(qn("w:val"), "true")

    props = doc.core_properties
    props.title = C.TITLE
    props.subject = "重庆移通学院本科毕业论文（设计）"
    props.author = "刘吉鑫"
    props.comments = ""

    doc.save(str(OUT))
    print("SAVED", OUT)


if __name__ == "__main__":
    main()
