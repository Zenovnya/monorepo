"""Общие примитивы отрисовки слайдов 16:9 (1920×1080) в стиле «Хохлома».

Тот же визуальный язык, что в приложении: тёплый кремовый фон, бумажная
подложка, терракотовый и золотой акценты, глубокий коричневый текст,
толстые скруглённые карточки и «подошва» под кнопками.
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


def font(size, weight=700):
    key = (size, weight)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(os.path.join(FONT_DIR, "Nunito-%d.ttf" % weight), size)
    return _fonts[key]


def canvas(bg=CREAM):
    img = Image.new("RGB", (W, H), bg)
    return img


def grain(img, opacity=10, seed=7):
    """Очень мягкая бумажная зернистость — чтобы фон не был «пластиковым»."""
    import random
    rnd = random.Random(seed)
    noise = Image.new("L", (W // 2, H // 2))
    px = noise.load()
    for y in range(noise.height):
        for x in range(noise.width):
            px[x, y] = 128 + rnd.randint(-opacity * 6, opacity * 6)
    noise = noise.resize((W, H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(6))
    shade = Image.merge("RGB", (noise, noise, noise))
    return Image.blend(img.convert("RGB"), shade, opacity / 255.0 * 3)


def rounded(draw, box, radius, fill=None, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def card(img, box, radius=28, fill=CARD, shadow=True, outline=None, outline_w=2):
    x0, y0, x1, y1 = box
    if shadow:
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(sh)
        d.rounded_rectangle((x0 + 4, y0 + 10, x1 + 4, y1 + 12), radius=radius, fill=(44, 37, 32, 38))
        sh = sh.filter(ImageFilter.GaussianBlur(14))
        img.paste(Image.alpha_composite(img.convert("RGBA"), sh).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img)
    rounded(d, box, radius, fill=fill, outline=outline, width=outline_w)
    return img


def text(draw, xy, s, size=32, weight=700, color=INK, anchor="la", spacing=8, max_width=None):
    """Многострочный текст с ручным переносом по max_width (Pillow не умеет)."""
    f = font(size, weight)
    if max_width:
        lines = wrap(s, f, max_width)
        s = "\n".join(lines)
    draw.multiline_text(xy, s, font=f, fill=color, anchor=anchor, spacing=spacing)
    return draw


def wrap(s, f, max_width):
    out = []
    for para in s.split("\n"):
        words = para.split(" ")
        line = ""
        for w in words:
            test = (line + " " + w).strip()
            if f.getlength(test) <= max_width:
                line = test
            else:
                if line:
                    out.append(line)
                line = w
        out.append(line)
    return out


def text_height(s, size, weight, max_width=None, spacing=8):
    f = font(size, weight)
    lines = wrap(s, f, max_width) if max_width else s.split("\n")
    h = 0
    for line in lines:
        h += f.size + spacing
    return h


def pill(img, xy, s, size=22, weight=800, fg=INK, bg=GOLD_SOFT, padx=20, pady=10, outline=None, radius=None):
    d = ImageDraw.Draw(img)
    f = font(size, weight)
    w = f.getlength(s)
    x, y = xy
    h = size + pady * 2
    box = (x, y, x + w + padx * 2, y + h)
    rounded(d, box, radius if radius is not None else h // 2, fill=bg, outline=outline, width=2)
    d.text((x + padx, y + pady - 2), s, font=f, fill=fg)
    return box[2]


def button(draw, xy, s, size=26, weight=900, fg=WHITE, bg=GREEN, depth=GREEN_DARK, padx=40, pady=16):
    f = font(size, weight)
    x, y = xy
    w = f.getlength(s) + padx * 2
    h = size + pady * 2
    rounded(draw, (x, y + 6, x + w, y + h + 6), h // 2, fill=depth)
    rounded(draw, (x, y, x + w, y + h), h // 2, fill=bg)
    draw.text((x + padx, y + pady), s, font=f, fill=fg)
    return w


def arrow(draw, p0, p1, color=INK, width=4, head=14):
    draw.line([p0, p1], fill=color, width=width)
    import math
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    for da in (2.6, -2.6):
        draw.line([p1, (p1[0] + head * math.cos(ang + da), p1[1] + head * math.sin(ang + da))],
                  fill=color, width=width)


def khokhloma_corner(img, x=0, y=0, size=170, color=GOLD_DARK, flip_x=False, flip_y=False, opacity=255):
    """Завиток-ягода в углу листа — как KhokhlomaCorners в приложении."""
    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    c = color + (opacity,) if len(color) == 3 else color
    # стебель
    d.arc((size * 0.05, size * 0.05, size * 1.35, size * 1.35), 180, 270, fill=c, width=max(3, size // 40))
    d.arc((size * 0.15, size * 0.15, size * 0.95, size * 0.95), 180, 320, fill=c, width=max(2, size // 52))
    # листья
    d.ellipse((size * 0.42, size * 0.05, size * 0.56, size * 0.20), fill=c)
    d.ellipse((size * 0.06, size * 0.46, size * 0.21, size * 0.60), fill=c)
    # ягоды
    d.ellipse((size * 0.60, size * 0.20, size * 0.74, size * 0.34), fill=c)
    d.ellipse((size * 0.22, size * 0.62, size * 0.34, size * 0.74), fill=c)
    if flip_x:
        layer = layer.transpose(Image.FLIP_LEFT_RIGHT)
    if flip_y:
        layer = layer.transpose(Image.FLIP_TOP_BOTTOM)
    full = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    full.paste(layer, (x, y), layer)
    img.paste(Image.alpha_composite(img.convert("RGBA"), full).convert("RGB"), (0, 0))


def header(img, kicker, title, num=None, total=None):
    """Верхняя плашка слайда: надзаголовок и заголовок."""
    d = ImageDraw.Draw(img)
    khokhloma_corner(img, -30, -30, 150, GOLD_DARK, opacity=70)
    # надзаголовок
    d.text((110, 74), kicker.upper(), font=font(24, 800), fill=RED)
    d.line([(112, 112), (112 + font(24, 800).getlength(kicker.upper()), 112)], fill=GOLD, width=5)
    text(d, (110, 132), title, size=58, weight=900, color=INK, max_width=1560, spacing=6)
    if num is not None:
        d.text((W - 110, 70), "%02d" % num, font=font(30, 900), fill=LOCKED, anchor="ra")
    return img


def footer(img, left="«Лапа Закона» · LexBear", right=None):
    d = ImageDraw.Draw(img)
    y = H - 56
    d.line([(110, y - 22), (W - 110, y - 22)], fill=RULE, width=2)
    d.text((110, y - 8), left, font=font(20, 700), fill=MUTED)
    if right:
        d.text((W - 110, y - 8), right, font=font(20, 700), fill=MUTED, anchor="ra")


def save(img, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.convert("RGB").save(path, "PNG")
    return path
