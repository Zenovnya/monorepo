# -*- coding: utf-8 -*-
"""Сборка отчёта по ЛР в DOCX.

Запуск (из docs/report/src):
    python diagrams.py        # 8 рисунков → ../figures/
    python build.py           # → ../Лапа-Закона-отчёт-ЛР.docx

Оформление: A4, поля 3/1,5/2/2 см, Times New Roman 14 пт, интервал 1,5,
абзацный отступ 1,25 см, выравнивание по ширине; таблицы 10 пт, одинарный;
рисунки по центру с подписью снизу; нумерация страниц внизу по центру,
титульный лист без номера.
"""
import math
import os
import re

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import (WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING,
                            WD_TAB_ALIGNMENT, WD_TAB_LEADER)
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

import text_ru

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.abspath(os.path.join(HERE, ".."))
FIG_DIR = os.path.join(OUT_DIR, "figures")
DOCX = os.path.join(OUT_DIR, "Лапа-Закона-отчёт-ЛР.docx")

USABLE_W = 21.0 - 3.0 - 1.5          # см, ширина полосы набора
USABLE_H = 29.7 - 2.0 - 2.0          # см, высота полосы набора
LINE_CM = 14 * 1.5 / 28.35           # одна строка основного текста, см
CHAR_CM = 0.217                      # средняя ширина символа Times 14 пт
TBL_CHAR_CM = 0.176                  # 10 пт


# ---------------------------------------------------------------------------
# разбор разметки
# ---------------------------------------------------------------------------
def parse(text):
    blocks = []
    lines = [ln.rstrip() for ln in text.strip().split("\n")]
    i = 0
    while i < len(lines):
        raw = lines[i]
        ln = raw.strip()
        if not ln or ln.startswith("ГЛАВА"):
            i += 1
            continue
        if ln.startswith("# "):
            blocks.append(("h1", ln[2:].strip()))
            i += 1
        elif ln.startswith("## "):
            blocks.append(("h2", ln[3:].strip()))
            i += 1
        elif ln.startswith("### "):
            blocks.append(("h3", ln[4:].strip()))
            i += 1
        elif ln.startswith("%%%"):
            parts = [p.strip() for p in ln[3:].split("|", 1)]
            blocks.append(("figure", parts[0], parts[1] if len(parts) > 1 else ""))
            i += 1
        elif ln.startswith("| "):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(set(c) <= set("-—: ") for c in cells):
                    rows.append(cells)
                i += 1
            blocks.append(("table", rows))
        elif ln.startswith("- "):
            blocks.append(("bullet", ln[2:].strip()))
            i += 1
        else:
            blocks.append(("p", ln))
            i += 1
    return blocks


# ---------------------------------------------------------------------------
# оценка высот — для содержания с номерами страниц
# ---------------------------------------------------------------------------
def text_height(text, size=14, first_indent=1.25, width=USABLE_W, spacing=1.5):
    char = CHAR_CM if size >= 13 else TBL_CHAR_CM
    cpl = max(20, int((width - first_indent) / char))
    lines = max(1, math.ceil(len(text) / cpl))
    return lines * (size * spacing / 28.35)


def table_height(rows):
    if not rows:
        return 0.0
    ncol = max(len(r) for r in rows)
    widths = []
    for c in range(ncol):
        longest = max(len(r[c]) if c < len(r) else 0 for r in rows)
        widths.append(max(1.6, min(7.0, longest * TBL_CHAR_CM + 0.4)))
    total = sum(widths)
    widths = [w * USABLE_W / total for w in widths]
    h = 0.0
    for r in rows:
        maxlines = 1
        for c, cell in enumerate(r):
            cpl = max(6, int(widths[c] / TBL_CHAR_CM) - 1)
            maxlines = max(maxlines, math.ceil(len(cell) / cpl))
        h += maxlines * 0.44 + 0.14
    return h + 0.3


def figure_height(name):
    from PIL import Image
    path = os.path.join(FIG_DIR, name)
    with Image.open(path) as im:
        w, h = im.size
    draw_w = min(16.2, USABLE_W)
    return draw_w * h / w + 0.75


def paginate(blocks, toc_pages):
    """Возвращает {индекс блока: страница} и общее число страниц."""
    page = 1 + toc_pages          # 1 — титул, дальше содержание
    y = 0.0
    pages = {}
    for idx, b in enumerate(blocks):
        kind = b[0]
        if kind == "h1":
            if y > 0:
                page += 1
                y = 0.0
            pages[idx] = page
            h = 1.6
        elif kind == "h2":
            if y + 1.4 + 1.2 > USABLE_H:
                page += 1
                y = 0.0
            pages[idx] = page
            h = 1.25
        elif kind == "h3":
            h = 1.05
        elif kind == "table":
            h = table_height(b[1]) + 0.45
        elif kind == "figure":
            h = figure_height(b[1])
        elif kind == "bullet":
            h = text_height(b[1], width=USABLE_W - 0.8) + 0.1
        else:
            h = text_height(b[1])
            if b[1].startswith(("Введение",)):
                h += 0.4
        if y + h > USABLE_H:
            page += 1
            y = 0.0
        y += h
    return pages, page


# ---------------------------------------------------------------------------
# низкоуровневое оформление
# ---------------------------------------------------------------------------
def set_cell_borders(cell, sz=6, color="808080"):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right"):
        el = OxmlElement("w:%s" % edge)
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), str(sz))
        el.set(qn("w:color"), color)
        borders.append(el)
    tcPr.append(borders)


def set_repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader")
    el.set(qn("w:val"), "true")
    trPr.append(el)


def col_widths(rows, ncol):
    """Пропорционально содержимому, но в пределах полосы набора."""
    raw = []
    for c in range(ncol):
        longest = max(len(r[c]) if c < len(r) else 0 for r in rows)
        raw.append(max(1.7, min(9.0, longest * TBL_CHAR_CM + 0.35)))
    k = USABLE_W / sum(raw)
    return [w * k for w in raw]


def add_page_field(paragraph):
    run = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)
    run.font.name = "Times New Roman"
    run.font.size = Pt(12)


def style_run(run, size=14, bold=False, italic=False, name="Times New Roman"):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = RGBColor(0, 0, 0)
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs"):
        rfonts.set(qn(attr), name)


def add_par(doc, text, size=14, bold=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
            indent=1.25, before=0, after=0, spacing=1.5, keep=False):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = align
    pf.first_line_indent = Cm(indent)
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.line_spacing = spacing
    if keep:
        pf.keep_with_next = True
    style_run(p.add_run(text), size=size, bold=bold)
    return p


# ---------------------------------------------------------------------------
# сборка документа
# ---------------------------------------------------------------------------
def build():
    blocks = parse(text_ru.BODY)

    # нумерация рисунков и таблиц в порядке появления
    fig_no, tbl_no = 0, 0
    numbered = []
    for b in blocks:
        if b[0] == "figure":
            if b[1] == "table":
                tbl_no += 1
                numbered.append(("tablecap", tbl_no, b[2]))
            else:
                fig_no += 1
                numbered.append(("figure", b[1], fig_no, b[2]))
        else:
            numbered.append(b)
    blocks = numbered

    toc_pages = 1
    for _ in range(3):
        pages, total = paginate(blocks, toc_pages)
        entries = [(i, b) for i, b in enumerate(blocks) if b[0] in ("h1", "h2")]
        need = 1 + max(0, (len(entries) * 0.62 + 2.4 - USABLE_H) // USABLE_H)
        if need == toc_pages:
            break
        toc_pages = need

    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.left_margin, sec.right_margin = Cm(3), Cm(1.5)
    sec.top_margin, sec.bottom_margin = Cm(2), Cm(2)
    sec.different_first_page_header_footer = True

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(14)
    normal.paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    normal.paragraph_format.line_spacing = 1.5

    footer_p = sec.footer.paragraphs[0]
    footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_page_field(footer_p)

    # ---- титульный лист
    t = text_ru.TITLE_PAGE
    add_par(doc, t["ministry"], 13, True, WD_ALIGN_PARAGRAPH.CENTER, 0, spacing=1.0)
    add_par(doc, t["university"], 13, False, WD_ALIGN_PARAGRAPH.CENTER, 0, spacing=1.0)
    add_par(doc, t["institute"], 13, False, WD_ALIGN_PARAGRAPH.CENTER, 0, spacing=1.0)
    if t.get("department"):
        add_par(doc, t["department"], 13, False, WD_ALIGN_PARAGRAPH.CENTER, 0, spacing=1.0)
    add_par(doc, "", 12, spacing=1.0)
    add_par(doc, "", 12, spacing=1.0)
    add_par(doc, t["kind"], 16, True, WD_ALIGN_PARAGRAPH.CENTER, 0, spacing=1.0)
    add_par(doc, t["subject"], 14, False, WD_ALIGN_PARAGRAPH.CENTER, 0, spacing=1.0)
    add_par(doc, "", 12, spacing=1.0)
    add_par(doc, t["topic"], 16, True, WD_ALIGN_PARAGRAPH.CENTER, 0, spacing=1.2)
    add_par(doc, t["role"], 13, False, WD_ALIGN_PARAGRAPH.CENTER, 0, spacing=1.0)
    # подпись и дата — в нижней трети листа, как в типовых формах УрФУ
    for _ in range(27):
        add_par(doc, "", 12, spacing=1.0)
    add_par(doc, t["student"], 13, False, WD_ALIGN_PARAGRAPH.LEFT, 0, spacing=1.0)
    add_par(doc, "", 12, spacing=1.0)
    add_par(doc, t["supervisor"], 13, False, WD_ALIGN_PARAGRAPH.LEFT, 0, spacing=1.0)
    for _ in range(7):
        add_par(doc, "", 12, spacing=1.0)
    add_par(doc, t["city"], 13, False, WD_ALIGN_PARAGRAPH.CENTER, 0, spacing=1.0)
    add_par(doc, t["year"], 13, False, WD_ALIGN_PARAGRAPH.CENTER, 0, spacing=1.0)
    doc.add_page_break()

    # ---- содержание
    add_par(doc, "СОДЕРЖАНИЕ", 14, True, WD_ALIGN_PARAGRAPH.CENTER, 0, after=12)
    for i, b in enumerate(blocks):
        if b[0] not in ("h1", "h2"):
            continue
        text = b[1]
        page = pages.get(i, 1)
        if b[0] == "h1":
            text = text.upper() if len(text) < 30 else text
        par = doc.add_paragraph()
        pf = par.paragraph_format
        pf.space_before = Pt(6 if b[0] == "h1" else 0)
        pf.space_after = Pt(0)
        pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
        pf.line_spacing = 1.15
        pf.left_indent = Cm(0 if b[0] == "h1" else 0.75)
        tab_stops = pf.tab_stops
        tab_stops.add_tab_stop(Cm(USABLE_W), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        style_run(par.add_run("%s\t%d" % (text, page)), size=13, bold=(b[0] == "h1"))
    doc.add_page_break()

    # ---- тело
    for i, b in enumerate(blocks):
        kind = b[0]
        if kind == "h1":
            p = add_par(doc, b[1], 14, True, WD_ALIGN_PARAGRAPH.CENTER, 0, before=0, after=12,
                        spacing=1.5, keep=True)
        elif kind == "h2":
            add_par(doc, b[1], 14, True, WD_ALIGN_PARAGRAPH.LEFT, 0, before=12, after=6,
                    spacing=1.5, keep=True)
        elif kind == "h3":
            add_par(doc, b[1], 14, True, WD_ALIGN_PARAGRAPH.LEFT, 0, before=8, after=4,
                    spacing=1.5, keep=True)
        elif kind == "p":
            add_par(doc, b[1])
        elif kind == "bullet":
            p = doc.add_paragraph(style="List Bullet")
            pf = p.paragraph_format
            pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            pf.left_indent = Cm(1.0)
            pf.first_line_indent = Cm(-0.5)
            pf.space_before = Pt(0)
            pf.space_after = Pt(0)
            pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
            pf.line_spacing = 1.5
            style_run(p.add_run(b[1]), size=14)
        elif kind == "tablecap":
            add_par(doc, "Таблица %d — %s" % (b[1], b[2]), 12, False,
                    WD_ALIGN_PARAGRAPH.LEFT, 0, before=8, after=3, spacing=1.0, keep=True)
        elif kind == "table":
            rows = b[1]
            ncol = max(len(r) for r in rows)
            table = doc.add_table(rows=len(rows), cols=ncol)
            table.alignment = WD_TABLE_ALIGNMENT.CENTER
            table.autofit = False
            widths = col_widths(rows, ncol)
            for ci, w in enumerate(widths):
                for cell in table.columns[ci].cells:
                    cell.width = Cm(w)
            for ri, row in enumerate(rows):
                for ci in range(ncol):
                    cell = table.cell(ri, ci)
                    cell.text = ""
                    par = cell.paragraphs[0]
                    par.paragraph_format.space_before = Pt(1)
                    par.paragraph_format.space_after = Pt(1)
                    par.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
                    cell.paragraphs[0].alignment = (
                        WD_ALIGN_PARAGRAPH.CENTER if ri == 0 else WD_ALIGN_PARAGRAPH.LEFT)
                    style_run(par.add_run(row[ci] if ci < len(row) else ""), size=10,
                              bold=(ri == 0))
                    set_cell_borders(cell)
                if ri == 0:
                    set_repeat_header(table.rows[0])
            add_par(doc, "", 6, spacing=1.0)
        elif kind == "figure":
            name, no, caption = b[1], b[2], b[3]
            path = os.path.join(FIG_DIR, name)
            from PIL import Image
            with Image.open(path) as im:
                w, h = im.size
            draw_w = min(16.2, USABLE_W)
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
            p.add_run().add_picture(path, width=Cm(draw_w), height=Cm(draw_w * h / w))
            cap = add_par(doc, "Рисунок %d — %s" % (no, caption), 12, False,
                          WD_ALIGN_PARAGRAPH.CENTER, 0, before=0, after=10, spacing=1.0)

    doc.save(DOCX)
    return DOCX, total, len(blocks)


def estimate_pages():
    """Оценка объёма по ширине глифов (Word/LibreOffice в песочнице нет)."""
    try:
        import verify_pages
        return verify_pages.main()
    except Exception as exc:          # оценка не должна валить сборку
        print("оценка страниц недоступна:", exc)
        return None


if __name__ == "__main__":
    path, pages, nblocks = build()
    print("→ %s  (%.1f КБ)" % (path, os.path.getsize(path) / 1024))
    print("блоков: %d, рисунков и таблиц нумеруется автоматически" % nblocks)
