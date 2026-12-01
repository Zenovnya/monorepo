# -*- coding: utf-8 -*-
"""Редактируемый PowerPoint: текст — нативные текстовые блоки, графика — картинка.

Слайд рисуется тем же кодом, что и PNG (slides.py), но в режиме «без текста»:
подложка остаётся чистой, а каждый вызов text()/multiline_text() записывается в
список вместе с позицией, кеглем, начертанием, цветом и выравниванием. Потом
текст кладётся в PPTX настоящими текстовыми блоками Nunito — его можно править,
искать по нему и он не «запечён» в картинку.

Запуск (из docs/presentation/src):
    python slides.py      # 15 PNG → ../slides
    python export.py      # PDF + PPTX, где слайд целиком картинка
    python deck2pptx.py   # PPTX с редактируемым текстом
"""
import os

from PIL import ImageDraw
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Pt

import deck as D
from deck import W, H

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, ".."))
PPTX = os.path.join(OUT, "Лапа-Закона-презентация.pptx")

EMU_PER_PX = 6350          # 1920 px = 13.333" → 1 px = 1/144" = 6350 EMU
FONT_NAME = "Nunito"
PX_TO_PT = 0.5             # 1 pt = 2 px при 144 px/дюйм

COLLECT = None             # список текстов текущего слайда (None = обычная сборка)


# ---------------------------------------------------------------------------
# запись текста
# ---------------------------------------------------------------------------
def _rgb(fill):
    if isinstance(fill, (tuple, list)):
        return tuple(int(v) for v in fill[:3])
    return (0, 0, 0)


def _weight(font):
    """Начертание по имени файла: Nunito-900.ttf → 900."""
    try:
        tail = os.path.basename(font.path).rsplit("-", 1)[-1]
        return int(tail.replace(".ttf", ""))
    except (AttributeError, ValueError):
        return 700


def _record(xy, s, font, fill, anchor, spacing=None):
    text = str(s)
    if not text.strip() or not getattr(font, "size", 0):
        return
    COLLECT.append({
        "xy": (float(xy[0]), float(xy[1])),
        "text": text,
        "size": int(font.size),
        "weight": _weight(font),
        "color": _rgb(fill),
        "anchor": anchor or "la",
        "spacing": spacing,
    })


class TextRecorder(ImageDraw.ImageDraw):
    """ImageDraw, который не рисует текст, а записывает его в COLLECT."""

    def _on_slide(self):
        # текст внутри отдельных картинок (экраны телефонов) остаётся растром
        return COLLECT is not None and self._image.size == (W, H)

    def text(self, xy, s, font=None, fill=None, anchor=None, **kw):
        if not self._on_slide() or font is None:
            return super().text(xy, s, font=font, fill=fill, anchor=anchor, **kw)
        _record(xy, s, font, fill, anchor)

    def multiline_text(self, xy, s, font=None, fill=None, anchor=None, spacing=4, **kw):
        if not self._on_slide() or font is None:
            return super().multiline_text(xy, s, font=font, fill=fill, anchor=anchor,
                                          spacing=spacing, **kw)
        _record(xy, s, font, fill, anchor, spacing=spacing)


# ---------------------------------------------------------------------------
# геометрия: где PowerPoint должен поставить рамку
# ---------------------------------------------------------------------------
def _frame(draw, item):
    """Рамка текстового блока в px.

    Важно: textbbox() возвращает «чернильный» прямоугольник, а PowerPoint
    ставит в верхний левый угол рамки не чернила, а верх строки (асцендер).
    Поэтому из bbox вычитаем собственное смещение чернил шрифта — иначе каждый
    блок уезжает вниз на ~20 px и заголовок наезжает на подзаголовок.
    """
    font = D.font(item["size"], item["weight"])
    anchor = item["anchor"]
    text = item["text"]
    if "\n" in text and item["spacing"] is not None:
        box = draw.multiline_textbbox(item["xy"], text, font=font, anchor=anchor,
                                      spacing=item["spacing"])
    else:
        box = draw.textbbox(item["xy"], text, font=font, anchor=anchor)
    left, top, right, bottom = box

    first = text.split("\n")[0]
    ink = draw.textbbox((0, 0), first, font=font, anchor="la")
    left -= ink[0]
    top -= ink[1]
    right -= ink[0]
    bottom -= ink[1]

    # +2 px запаса: PowerPoint считает ширину строки чуть щедрее Pillow
    return (left, top, max(right - left, 1) + 2, max(bottom - top, 1))


ALIGN = {"l": PP_ALIGN.LEFT, "m": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}
ANCHOR_MAP = {
    "la": ("l", MSO_ANCHOR.TOP), "ma": ("m", MSO_ANCHOR.TOP), "ra": ("r", MSO_ANCHOR.TOP),
    "lm": ("l", MSO_ANCHOR.MIDDLE), "mm": ("m", MSO_ANCHOR.MIDDLE),
    "rm": ("r", MSO_ANCHOR.MIDDLE),
    "ld": ("l", MSO_ANCHOR.BOTTOM), "md": ("m", MSO_ANCHOR.BOTTOM),
    "rd": ("r", MSO_ANCHOR.BOTTOM),
    "lb": ("l", MSO_ANCHOR.BOTTOM), "mb": ("m", MSO_ANCHOR.BOTTOM),
    "rb": ("r", MSO_ANCHOR.BOTTOM),
}


# ---------------------------------------------------------------------------
# PPTX
# ---------------------------------------------------------------------------
def _px(v):
    return Emu(int(round(v * EMU_PER_PX)))


def add_text_box(slide, item, frame):
    left, top, w, h = frame
    box = slide.shapes.add_textbox(_px(left), _px(top), _px(w), _px(h))
    tf = box.text_frame
    tf.word_wrap = False
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.TOP

    align, _ = ANCHOR_MAP.get(item["anchor"], ("l", MSO_ANCHOR.TOP))
    p = tf.paragraphs[0]
    p.alignment = ALIGN[align]

    run = p.add_run()
    run.text = item["text"].replace("\n", "\v")
    f = run.font
    f.name = FONT_NAME
    f.size = Pt(item["size"] * PX_TO_PT)
    f.bold = item["weight"] >= 800
    f.color.rgb = RGBColor(*item["color"])
    # латиница и кириллица — из одного и того же файла шрифта
    f._rPr.set("spc", "0")

    if item["spacing"] is not None and "\n" in item["text"]:
        step = item["size"] + item["spacing"] - 2      # шаг строки в px, как у Pillow
        pPr = p._p.get_or_add_pPr()
        ln = pPr.makeelement(qn("a:lnSpc"), {})
        ln.append(ln.makeelement(qn("a:spcPts"), {"val": str(int(round(step * 50)))}))
        pPr.insert(0, ln)
    return box


def render_slide(fn):
    """Слайд с чистой подложкой + список текстов."""
    global COLLECT
    prev = D.painter
    COLLECT = []
    D.painter = TextRecorder
    try:
        img = fn()
        texts = COLLECT
    finally:
        D.painter = prev
        COLLECT = None

    probe = ImageDraw.Draw(img)
    for item in texts:
        item["frame"] = _frame(probe, item)
    return img, texts


def build(path=PPTX):
    import slides
    from export import NOTES

    prs = Presentation()
    prs.slide_width = Emu(W * EMU_PER_PX)
    prs.slide_height = Emu(H * EMU_PER_PX)
    blank = prs.slide_layouts[6]

    bg_dir = "/tmp/deck_edit"
    os.makedirs(bg_dir, exist_ok=True)

    from slides import PAGE_NO
    for i, fn in enumerate(slides.SLIDES, start=1):
        img, texts = render_slide(fn)
        note_key = PAGE_NO.get(fn.__name__, i)
        bg_path = os.path.join(bg_dir, "slide-%02d.png" % i)
        img.save(bg_path, "PNG")

        slide = prs.slides.add_slide(blank)
        slide.shapes.add_picture(bg_path, Emu(0), Emu(0),
                                 width=prs.slide_width, height=prs.slide_height)
        for item in texts:
            add_text_box(slide, item, item["frame"])
        if note_key in NOTES:
            slide.notes_slide.notes_text_frame.text = NOTES[note_key]

    prs.save(path)
    return path


if __name__ == "__main__":
    path = build()
    print("→", path, "—", os.path.getsize(path) // 1024, "KB")
