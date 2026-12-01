# -*- coding: utf-8 -*-
"""Грубый рендер PPTX в PNG — только чтобы глазами проверить вёрстку.

Читает уже собранный файл (не исходники!), рисует фигуры, картинки и текст
через Pillow. LibreOffice в песочнице нет, поэтому это единственный способ
увидеть, не вылезает ли текст за карточки.

    python preview_pptx.py [файл.pptx]
"""
import io
import os
import sys

from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.enum.dml import MSO_FILL
from pptx.oxml.ns import qn

import deck as D

SCALE = 144.0
W, H = 1920, 1080


def px(v):
    return int(round(v * SCALE / 914400))


def rgb_of(color, default=(0, 0, 0)):
    try:
        return tuple(color.rgb)
    except Exception:
        return default


def fill_rgb(shape):
    try:
        f = shape.fill
        if f.type == MSO_FILL.SOLID:
            return rgb_of(f.fore_color)
    except Exception:
        pass
    return None


def line_rgb(shape):
    try:
        ln = shape.line
        if ln.color and ln.color.type is not None:
            return rgb_of(ln.color)
    except Exception:
        pass
    return None


def alpha_of(shape):
    try:
        srgb = shape.fill._xPr.find(qn("a:solidFill")).find(qn("a:srgbClr"))
        a = srgb.find(qn("a:alpha"))
        if a is not None:
            return int(a.get("val")) / 100000.0
    except Exception:
        pass
    return 1.0


def text_lines(shape):
    """(текст, кегль_px, bold, цвет, align, line_spacing_px) по абзацам."""
    out = []
    for p in shape.text_frame.paragraphs:
        text = "".join(r.text for r in p.runs)
        if not p.runs:
            continue
        sz = p.runs[0].font.size.pt if p.runs[0].font.size else 18
        bold = bool(p.runs[0].font.bold)
        col = rgb_of(p.runs[0].font.color, (44, 37, 32))
        align = str(p.alignment).split(".")[0] if p.alignment is not None else "LEFT"
        ls = p.line_spacing
        ls_px = (ls.pt * 2) if hasattr(ls, "pt") else None
        out.append((text, sz * 2, bold, col, align, ls_px))
    return out


def render(path, outdir):
    prs = Presentation(path)
    os.makedirs(outdir, exist_ok=True)
    for idx, slide in enumerate(prs.slides, start=1):
        img = Image.new("RGB", (W, H), (248, 244, 236))
        d = ImageDraw.Draw(img)
        for sh in slide.shapes:
            x, y = px(sh.left), px(sh.top)
            w, h = px(sh.width), px(sh.height)
            st = str(sh.shape_type)
            if "PICTURE" in st:
                try:
                    im = Image.open(io.BytesIO(sh.image.blob)).convert("RGBA")
                    im = im.resize((max(1, w), max(1, h)), Image.LANCZOS)
                    img.paste(im, (x, y), im)
                except Exception:
                    pass
                continue
            if "LINE" in st or sh.shape_type == 20:
                col = line_rgb(sh) or (0, 0, 0)
                try:
                    wpx = max(1, int(round(sh.line.width.pt * 2)))
                except Exception:
                    wpx = 3
                el = sh._element
                flip_h = el.spPr.xfrm.get("flipH") == "1"
                flip_v = el.spPr.xfrm.get("flipV") == "1"
                x0, y0 = x, y
                x1 = x - w if flip_h else x + w
                y1 = y - h if flip_v else y + h
                d.line([(x0, y0), (x1, y1)], fill=col, width=wpx)
                if el.spPr.find(qn("a:ln")) is not None and \
                        el.spPr.find(qn("a:ln")).find(qn("a:tailEnd")) is not None:
                    d.ellipse((x1 - 6, y1 - 6, x1 + 6, y1 + 6), fill=col)
                continue

            f = fill_rgb(sh)
            lc = line_rgb(sh)
            try:
                name = str(sh.auto_shape_type)
            except Exception:
                name = ""
            if f is not None:
                a = alpha_of(sh)
                f = tuple(int(c * a + 248 * (1 - a)) for c in f) if a < 1 else f
            if "OVAL" in name:
                d.ellipse((x, y, x + w, y + h), fill=f, outline=lc)
            elif "ROUNDED_RECTANGLE" in name:
                r = min(w, h) // 2
                try:
                    r = int(sh.adjustments[0] * min(w, h))
                except Exception:
                    pass
                d.rounded_rectangle((x, y, x + w, y + h), radius=max(0, r), fill=f, outline=lc)
            elif f is not None or lc is not None:
                d.rectangle((x, y, x + w, y + h), fill=f, outline=lc)

            if not sh.has_text_frame or not sh.text_frame.text.strip():
                continue
            lines = text_lines(sh)
            if not lines:
                continue
            # мягкие переносы (\v) и обычные (\n) — это явные границы строк
            expanded = []
            for text, size, bold, col, align, ls_px in lines:
                parts = text.replace("\v", "\n").split("\n")
                for part in parts:
                    expanded.append((part, size, bold, col, align, ls_px))
            lines = expanded
            wrap_ok = bool(sh.text_frame.word_wrap)
            # простая укладка: перенос по словам внутри ширины
            inset = 0
            cy = y + inset
            for text, size, bold, col, align, ls_px in lines:
                fnt = D.font(max(6, int(round(size))), 900 if bold else 700)
                step = int(ls_px) if ls_px else int(size * 1.3)
                words = text.split(" ")
                cur = ""
                for word in words:
                    probe = (cur + " " + word).strip()
                    if (not wrap_ok) or fnt.getlength(probe) <= (w - 2 * inset) or not cur:
                        cur = probe
                    else:
                        d.text((x + inset, cy), cur, font=fnt, fill=col)
                        cy += step
                        cur = word
                if cur:
                    if "CENTER" in align:
                        d.text((x + w / 2, cy + step * 0.72), cur, font=fnt, fill=col, anchor="mm")
                    elif "RIGHT" in align:
                        d.text((x + w - inset, cy), cur, font=fnt, fill=col, anchor="ra")
                    else:
                        d.text((x + inset, cy), cur, font=fnt, fill=col)
                    cy += step
        img.save(os.path.join(outdir, "preview-%02d.png" % idx))
    print("preview →", outdir)


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "Лапа-Закона-презентация-редактируемая.pptx")
    render(src, "/tmp/preview")
