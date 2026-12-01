# -*- coding: utf-8 -*-
"""Оценка объёма: перенос строк по реальным метрикам глифов.

LibreOffice/Word в песочнице недоступны, поэтому считаем жадно: ширины
глифов берём у DejaVu Sans (единственный полный TTF с кириллицей) и
масштабируем коэффициентом под Times New Roman — Times уже на 8–10 %.
Результат — оценка числа страниц, а не точное значение.
"""
import math
import os

from fontTools.ttLib import TTFont
from PIL import Image

import build
import diagrams
import text_ru

SCALE = 0.90          # DejaVu → Times
PT_CM = 2.54 / 72.0


def load_font():
    path = os.path.join(os.path.dirname(diagrams.__file__), "..", "..", "presentation",
                        "src", "fonts", "ttf", "Nunito-600.ttf")
    import matplotlib
    path = os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf",
                        "DejaVuSans.ttf")
    return TTFont(path)


FONT = load_font()
CMAP = FONT.getBestCmap()
HMTX = FONT["hmtx"]
UPEM = FONT["head"].unitsPerEm


def char_w(ch, size):
    try:
        g = CMAP.get(ord(ch))
        if not g:
            return 0.5 * size
        adv = HMTX[g][0] / UPEM
        return adv * size * SCALE * PT_CM
    except Exception:
        return 0.5 * size * PT_CM


def wrap_lines(text, size, width_cm, first_indent=0.0):
    """Жадный перенос: сколько строк займёт абзац."""
    if not text:
        return 1
    words = text.split(" ")
    lines = 1
    cur = first_indent
    space = char_w(" ", size)
    for w in words:
        ww = sum(char_w(c, size) for c in w)
        add = (space if cur > 0 else 0) + ww
        if cur + add > width_cm and cur > 0:
            lines += 1
            cur = ww
        else:
            cur += add
    return lines


def main():
    blocks = build.parse(text_ru.BODY)
    usable_w = build.USABLE_W
    usable_h = build.USABLE_H
    page_h = usable_h
    pages = 0
    y = page_h          # титул уже занял страницу
    pages = 1
    detail = []
    for b in blocks:
        k = b[0]
        if k == "h1":
            y = 0
            pages += 1
            h = 14 * 1.5 * PT_CM * 2 + 0.5
        elif k == "h2":
            h = 14 * 1.5 * PT_CM * 2 + 0.3
        elif k == "h3":
            h = 14 * 1.5 * PT_CM * 2
        elif k == "p":
            n = wrap_lines(b[1], 14, usable_w, 1.25)
            h = n * 14 * 1.5 * PT_CM
        elif k == "bullet":
            n = wrap_lines(b[1], 14, usable_w - 1.0, 0.5)
            h = n * 14 * 1.5 * PT_CM
        elif k == "table":
            h = table_h(b[1])
        elif k == "figure":
            h = build.figure_height(b[1])
        elif k == "tablecap":
            h = 12 * 1.0 * PT_CM * 2
        else:
            h = 0
        if y + h > page_h:
            pages += 1
            y = 0
        y += h
    print("оценка: %d страниц (титул + текст)" % pages)
    print("плюс содержание ≈ %d страницы" % math.ceil((len([b for b in blocks if b[0] in ("h1", "h2")]) * 0.55 + 1.2) / page_h))
    return pages


def table_h(rows):
    ncol = max(len(r) for r in rows)
    widths = build.col_widths(rows, ncol)
    total = 0.0
    for r in rows:
        mx = 1
        for c in range(ncol):
            cell = r[c] if c < len(r) else ""
            mx = max(mx, wrap_lines(cell, 10, widths[c] - 0.3))
        total += mx * 10 * 1.0 * PT_CM + 0.15
    return total + 0.4


if __name__ == "__main__":
    main()
