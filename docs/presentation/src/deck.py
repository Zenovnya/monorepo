# -*- coding: utf-8 -*-
"""Общие примитивы слайдов 16:9 (1920×1080) в стиле «Хохлома».

Ключевое отличие от «наивной» вёрстки: весь текст проходит через fit_text(),
который подбирает кегль под отведённую рамку. Поэтому длинная подпись
уменьшается, а не вылезает за карточку.
"""
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1920, 1080
HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, "fonts", "ttf")

# --- палитра из mobile/src/components/KhokhlomaOrnament.js -------------------
CREAM = (248, 244, 236)
PAPER = (239, 230, 208)
PAPER_SOFT = (244, 236, 216)
CARD = (255, 253, 249)
RULE = (234, 226, 211)
RULE_STRONG = (211, 200, 181)
RED = (217, 56, 41)
RED_DARK = (168, 36, 24)
RED_SOFT = (255, 229, 230)
GOLD = (255, 200, 0)
GOLD_DARK = (229, 165, 0)
GOLD_INK = (168, 118, 0)
GOLD_SOFT = (255, 243, 194)
INK = (44, 37, 32)
INK_DEEP = (30, 24, 20)
SUBTEXT = (122, 111, 103)
MUTED = (155, 142, 131)
LOCKED = (178, 161, 137)
GREEN = (88, 204, 2)
GREEN_DARK = (70, 163, 2)
GREEN_SOFT = (232, 251, 215)
SKY = (114, 152, 188)
SKY_SOFT = (227, 240, 249)
WHITE = (255, 255, 255)

_fonts = {}

# Фабрика слоя рисования. В обычной сборке это обычный ImageDraw; сборка
# редактируемого PPTX (deck2pptx.py) подменяет её на слой, который запоминает
# текст и оставляет вместо него заплатку.
painter = ImageDraw.Draw


def _painter(im):
    return painter(im)


def font(size, weight=700):
    key = (int(size), weight)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(os.path.join(FONT_DIR, "Nunito-%d.ttf" % weight), int(size))
    return _fonts[key]


def canvas(bg=CREAM):
    return Image.new("RGB", (W, H), bg)


def rounded(draw, box, radius, fill=None, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def card(img, box, radius=28, fill=CARD, shadow=True, outline=None, outline_w=2):
    x0, y0, x1, y1 = box
    if shadow:
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = _painter(sh)
        d.rounded_rectangle((x0 + 4, y0 + 10, x1 + 4, y1 + 12), radius=radius, fill=(44, 37, 32, 38))
        sh = sh.filter(ImageFilter.GaussianBlur(14))
        img.paste(Image.alpha_composite(img.convert("RGBA"), sh).convert("RGB"), (0, 0))
    d = _painter(img)
    rounded(d, box, radius, fill=fill, outline=outline, width=outline_w)
    return img


def wrap(s, f, max_width):
    """Перенос по словам. Слишком длинное слово режется посимвольно."""
    out = []
    for para in s.split("\n"):
        words = para.split(" ")
        line = ""
        for w in words:
            test = (line + " " + w).strip()
            if f.getlength(test) <= max_width:
                line = test
                continue
            if line:
                out.append(line)
                line = ""
            while f.getlength(w) > max_width:  # слово шире рамки
                cut = len(w)
                while cut > 1 and f.getlength(w[:cut]) > max_width:
                    cut -= 1
                out.append(w[:cut])
                w = w[cut:]
            line = w
        out.append(line)
    return out


def text_height(s, size, weight, max_width=None, spacing=8):
    f = font(size, weight)
    lines = wrap(s, f, max_width) if max_width else s.split("\n")
    return len(lines) * (f.size + spacing) - spacing


def fit_text(s, size, weight, max_width, max_height, spacing=8, min_size=10):
    """Подбирает кегль так, чтобы текст влез в рамку и по ширине, и по высоте."""
    size = int(size)
    while size > min_size:
        f = font(size, weight)
        lines = wrap(s, f, max_width)
        h = len(lines) * (size + spacing - 2) - spacing
        if h <= max_height and all(f.getlength(ln) <= max_width + 1 for ln in lines):
            return size, lines
        size -= 1
    f = font(min_size, weight)
    return min_size, wrap(s, f, max_width)


def draw_fit(d, xy, s, size, weight, color, max_width, max_height, spacing=8,
             anchor_va="top", min_size=10):
    """Рисует текст, подогнанный под рамку. Возвращает нижнюю границу."""
    size, lines = fit_text(s, size, weight, max_width, max_height, spacing, min_size)
    f = font(size, weight)
    x, y = xy
    line_h = size + spacing - 2
    for i, ln in enumerate(lines):
        d.text((x, y + i * line_h), ln, font=f, fill=color)
    return y + len(lines) * line_h - spacing


def text(d, xy, s, size=32, weight=700, color=INK, anchor="la", spacing=8, max_width=None,
         max_height=None, min_size=12):
    """Многострочный текст. Если заданы рамки — подбирает кегль, а не вылезает."""
    f = font(size, weight)
    if max_width is None:
        d.multiline_text(xy, s, font=f, fill=color, anchor=anchor, spacing=spacing)
        return xy[1]
    if max_height is None:
        lines = wrap(s, f, max_width)
        d.multiline_text(xy, "\n".join(lines), font=f, fill=color, anchor=anchor, spacing=spacing)
        return xy[1] + len(lines) * (size + spacing)
    return draw_fit(d, xy, s, size, weight, color, max_width, max_height, spacing, min_size=min_size)


def pill(img, xy, s, size=22, weight=800, fg=INK, bg=GOLD_SOFT, padx=20, pady=10, outline=None, radius=None):
    d = _painter(img)
    f = font(size, weight)
    w = f.getlength(s)
    x, y = xy
    h = size + pady * 2
    box = (x, y, x + w + padx * 2, y + h)
    rounded(d, box, radius if radius is not None else h // 2, fill=bg, outline=outline, width=2)
    d.text((x + padx, y + pady - 2), s, font=f, fill=fg)
    return box[2]


def arrow(draw, p0, p1, color=INK, width=4, head=14):
    import math
    draw.line([p0, p1], fill=color, width=width)
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    for da in (2.6, -2.6):
        draw.line([p1, (p1[0] + head * math.cos(ang + da), p1[1] + head * math.sin(ang + da))],
                  fill=color, width=width)


def khokhloma_corner(img, x=0, y=0, size=170, color=GOLD_DARK, flip_x=False, flip_y=False, opacity=255):
    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = _painter(layer)
    c = color + (opacity,) if len(color) == 3 else color
    d.arc((size * 0.05, size * 0.05, size * 1.35, size * 1.35), 180, 270, fill=c, width=max(3, size // 40))
    d.arc((size * 0.15, size * 0.15, size * 0.95, size * 0.95), 180, 320, fill=c, width=max(2, size // 52))
    d.ellipse((size * 0.42, size * 0.05, size * 0.56, size * 0.20), fill=c)
    d.ellipse((size * 0.06, size * 0.46, size * 0.21, size * 0.60), fill=c)
    d.ellipse((size * 0.60, size * 0.20, size * 0.74, size * 0.34), fill=c)
    d.ellipse((size * 0.22, size * 0.62, size * 0.34, size * 0.74), fill=c)
    if flip_x:
        layer = layer.transpose(Image.FLIP_LEFT_RIGHT)
    if flip_y:
        layer = layer.transpose(Image.FLIP_TOP_BOTTOM)
    full = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    full.paste(layer, (x, y), layer)
    img.paste(Image.alpha_composite(img.convert("RGBA"), full).convert("RGB"), (0, 0))


def header(img, kicker, title, num=None, title_size=60, title_max_h=150, painter=None):
    """Верхняя плашка. Заголовок сам уменьшается, но не выходит за две строки."""
    painter = painter or _painter
    khokhloma_corner(img, -40, -40, 190, GOLD_DARK, opacity=60)
    d = painter(img)
    d.text((110, 74), kicker.upper(), font=font(23, 900), fill=RED)
    tw = font(23, 900).getlength(kicker.upper())
    d.line([(112, 111), (112 + tw, 111)], fill=GOLD, width=5)
    bottom = draw_fit(d, (110, 130), title, title_size, 900, INK, 1560, title_max_h, spacing=4, min_size=40)
    if num is not None:
        label = num if isinstance(num, str) else "%02d" % num
        d.text((W - 110, 72), label, font=font(30, 900), fill=LOCKED, anchor="ra")
    return img, bottom


def footer(img, left="«Лапа Закона» · LexBear", right=None, painter=None):
    painter = painter or _painter
    d = painter(img)
    y = H - 56
    d.line([(110, y - 22), (W - 110, y - 22)], fill=RULE, width=2)
    d.text((110, y - 8), left, font=font(20, 700), fill=MUTED)
    if right:
        d.text((W - 110, y - 8), right, font=font(20, 700), fill=MUTED, anchor="ra")


def save(img, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.convert("RGB").save(path, "PNG")
    return path
