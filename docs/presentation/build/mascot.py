"""Рендер маскота LexBear из PNG-слоёв репозитория (mobile/assets/mascot).

Повторяет геометрию AnimatedMascot.js (риг 700×960), но в статике — для
слайдов презентации. Эмоции совпадают с приложением: neutral / happy /
thinking / sad / strict.
"""
import os
import re
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
ASSETS = os.path.join(ROOT, "mobile/assets/mascot")

S = 1.0  # риг рендерим 1:1, потом масштабируем

PARTS = {
    "legs": (241, 678, 317, 240),
    "torso": (232, 417, 329, 320),
    "headBase": (174, 74, 469, 417),
    "earLeft": (191, 34, 156, 155),
    "earRight": (495, 63, 159, 157),
    "browLeft": (283, 207, 82, 45),
    "browRight": (463, 220, 81, 46),
    "nose": (363, 326, 84, 57),
    "mouthNeutral": (351, 368, 107, 51),
    "mouthHappy": (347, 367, 112, 60),
    "mouthThink": (370, 367, 66, 41),
    "mouthSad": (364, 367, 78, 49),
    "mouthStrict": (361, 367, 85, 48),
    "sleeveRight": (90, 368, 233, 196),
    "pawRight": (38, 306, 134, 141),
    "sleeveLeft": (483, 452, 162, 232),
    "pawLeft": (546, 640, 103, 114),
    "sleeveRightDown": (162, 452, 162, 232),
    "pawRightDown": (158, 640, 103, 114),
    "armRightThink": (204, 405, 183, 211),
    "armRightStrict": (86, 321, 211, 271),
}

EYES = {
    "left": dict(x=285, y=260, rot=5.0),
    "right": dict(x=463, y=273, rot=-4.5),
}
EYE_W, EYE_H = 72, 84
IRIS_W, IRIS_H = 58, 74

_cache = {}


def _snake(name):
    return re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower()


def _load(name):
    if name not in _cache:
        path = os.path.join(ASSETS, _snake(name) + ".png")
        _cache[name] = Image.open(path).convert("RGBA")
    return _cache[name]


def _paste(canvas, name, box, rotate_deg=0.0, pivot=None, opacity=255):
    x, y, w, h = box
    img = _load(name)
    if img.size != (w, h):
        img = img.resize((w, h), Image.LANCZOS)
    if rotate_deg:
        if pivot is None:
            pivot = (w / 2, h / 2)
        # поворот вокруг точки pivot внутри изображения
        big = img.rotate(-rotate_deg, resample=Image.BICUBIC, center=pivot, expand=False)
        # компенсируем смещение, чтобы pivot остался на месте
        dx = (pivot[0] - w / 2)
        dy = (pivot[1] - h / 2)
        import math
        rad = math.radians(-rotate_deg)
        # позиция pivot после поворота вокруг центра
        px = (pivot[0] - w / 2) * math.cos(rad) - (pivot[1] - h / 2) * math.sin(rad) + w / 2
        py = (pivot[0] - w / 2) * math.sin(rad) + (pivot[1] - h / 2) * math.cos(rad) + h / 2
        offset = (int(round(px - pivot[0])), int(round(py - pivot[1])))
        img = big
        x += offset[0]
        y += offset[1]
    if opacity < 255:
        a = img.getchannel("A").point(lambda v: int(v * opacity / 255))
        img = img.copy()
        img.putalpha(a)
    canvas.alpha_composite(img, (int(round(x)), int(round(y))))


def _eye(canvas, side, emotion):
    cfg = EYES[side]
    x, y = cfg["x"], cfg["y"]
    inner_w, inner_h = EYE_W - 6, EYE_H - 6

    # белок с радужкой и бликами
    eye = Image.new("RGBA", (inner_w, inner_h), (0, 0, 0, 0))
    ImageDraw.Draw(eye).ellipse((0, 0, inner_w - 1, inner_h - 1), fill=(253, 251, 246, 255))
    iris = _load("eye_iris").resize((IRIS_W, IRIS_H), Image.LANCZOS)
    ix = int((12.5 - 3) + (0 if side == "left" else -10))
    iy = int(8.0 - 3)
    eye.alpha_composite(iris, (ix, iy))
    d = ImageDraw.Draw(eye)
    if side == "left":
        d.ellipse((17, 10, 34, 29), fill=(255, 255, 255, 255))
        d.ellipse((34, 42, 40, 48), fill=(255, 255, 255, 235))
    else:
        d.ellipse((15, 10, 32, 29), fill=(255, 255, 255, 255))
        d.ellipse((31, 42, 37, 48), fill=(255, 255, 255, 235))

    # клип по форме глаза
    clip = Image.new("L", (inner_w, inner_h), 0)
    ImageDraw.Draw(clip).ellipse((0, 0, inner_w - 1, inner_h - 1), fill=255)

    FUR = (143, 71, 21, 255)
    FUR_EDGE = (32, 13, 2, 255)

    def lid_cover(cover, rot):
        """Верхнее меховое веко: закрывает сверху `cover` доли высоты глаза."""
        layer = Image.new("RGBA", (inner_w, inner_h), (0, 0, 0, 0))
        dd = ImageDraw.Draw(layer)
        h = int(inner_h * cover)
        dd.rectangle((-inner_w, -inner_h, inner_w * 2, h), fill=FUR)
        dd.rectangle((-inner_w, h, inner_w * 2, h + 3), fill=FUR_EDGE)
        if rot:
            layer = layer.rotate(-rot, resample=Image.BICUBIC, center=(inner_w / 2, inner_h / 2))
        return layer

    if emotion == "happy":
        # улыбка глазами: нижнее веко поднимается, сверху узкая дуга
        layer = Image.new("RGBA", (inner_w, inner_h), (0, 0, 0, 0))
        dd = ImageDraw.Draw(layer)
        yy = int(inner_h * 0.46)
        dd.rectangle((-inner_w, -inner_h, inner_w * 2, -inner_h + 6), fill=FUR)
        dd.rectangle((-inner_w, yy + 3, inner_w * 2, inner_h * 3), fill=FUR)
        dd.rectangle((-inner_w, yy, inner_w * 2, yy + 3), fill=FUR_EDGE)
        eye.alpha_composite(layer)
    elif emotion in ("thinking", "strict", "sad"):
        cover = {"thinking": 0.10, "strict": 0.16, "sad": 0.12}[emotion]
        rot = {
            "thinking": (-6 if side == "right" else 2),
            "strict": (-10 if side == "right" else 10),
            "sad": (14 if side == "right" else -14),
        }[emotion]
        eye.alpha_composite(lid_cover(cover, rot))

    # применяем клип
    a = eye.getchannel("A")
    eye.putalpha(Image.composite(a, Image.new("L", (inner_w, inner_h), 0), clip))

    eye = eye.rotate(-cfg["rot"], resample=Image.BICUBIC, expand=False)
    canvas.alpha_composite(eye, (x + 3, y + 3))


BROWS = {
    "neutral": ((0, 0, 0), (0, 0, 0)),
    "happy": ((0, -9, 0), (0, -9, 0)),
    "thinking": ((0, -4, -7), (-3, 10, -10)),
    "sad": ((4, -4, -15), (-4, -4, 15)),
    "strict": ((6, 10, 8), (-6, 10, -8)),
}


def render_mascot(emotion="neutral", scale=1.0, show_strict_badge=False):
    """Возвращает RGBA-изображение рига 700×960 (или масштабированное)."""
    W, H = 700, 960
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # контактная тень
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((226, 896, 226 + 348, 896 + 36), fill=(43, 29, 20, 40))
    sh = sh.filter(ImageFilter.GaussianBlur(8))
    canvas.alpha_composite(sh)

    _paste(canvas, "legs", PARTS["legs"])
    _paste(canvas, "sleeveLeft", PARTS["sleeveLeft"])
    _paste(canvas, "pawLeft", PARTS["pawLeft"])

    # правая рука под эмоцию
    if emotion == "thinking":
        _paste(canvas, "armRightThink", PARTS["armRightThink"])
    elif emotion == "strict":
        _paste(canvas, "armRightStrict", PARTS["armRightStrict"])
    elif emotion == "sad":
        _paste(canvas, "sleeveRightDown", PARTS["sleeveRightDown"])
        _paste(canvas, "pawRightDown", PARTS["pawRightDown"])
    else:
        # приветствие: плечо поднято, кисть с инерцией
        rot = -18 if emotion == "happy" else -22
        _paste(canvas, "sleeveRight", PARTS["sleeveRight"], rotate_deg=rot, pivot=(181, 131))
        _paste(canvas, "pawRight", PARTS["pawRight"], rotate_deg=rot * 0.4, pivot=(97, 103))

    _paste(canvas, "torso", PARTS["torso"])
    _paste(canvas, "earLeft", PARTS["earLeft"])
    _paste(canvas, "earRight", PARTS["earRight"])
    _paste(canvas, "headBase", PARTS["headBase"])

    # глаза
    _eye(canvas, "left", emotion)
    _eye(canvas, "right", emotion)

    # румянец
    if emotion in ("happy", "sad"):
        blush = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(blush)
        col = (232, 150, 120, 120 if emotion == "happy" else 70)
        d.ellipse((300, 350, 340, 372), fill=col)
        d.ellipse((470, 358, 510, 380), fill=col)
        canvas.alpha_composite(blush.filter(ImageFilter.GaussianBlur(6)))

    # брови
    bx, by, bw, bh = PARTS["browLeft"]
    dx, dy, deg = BROWS[emotion][0]
    _paste(canvas, "browLeft", (bx + dx, by + dy, bw, bh), rotate_deg=deg)
    bx, by, bw, bh = PARTS["browRight"]
    dx, dy, deg = BROWS[emotion][1]
    _paste(canvas, "browRight", (bx + dx, by + dy, bw, bh), rotate_deg=deg)

    # мордочка
    mouth_map = {
        "neutral": ("mouthNeutral", PARTS["mouthNeutral"]),
        "happy": ("mouthHappy", PARTS["mouthHappy"]),
        "thinking": ("mouthThink", PARTS["mouthThink"]),
        "sad": ("mouthSad", PARTS["mouthSad"]),
        "strict": ("mouthStrict", PARTS["mouthStrict"]),
    }
    mn, mb = mouth_map[emotion]
    _paste(canvas, mn, mb)
    _paste(canvas, "nose", PARTS["nose"])

    if emotion == "thinking":
        _paste(canvas, "armRightThink", PARTS["armRightThink"])
    if emotion == "strict" and show_strict_badge:
        pass

    if scale != 1.0:
        canvas = canvas.resize((int(W * scale), int(H * scale)), Image.LANCZOS)
    return canvas


if __name__ == "__main__":
    out = os.path.dirname(os.path.abspath(__file__))
    for emo in ["neutral", "happy", "thinking", "sad", "strict"]:
        img = render_mascot(emo, scale=1.0)
        bbox = img.getbbox()
        img.save(os.path.join(out, "mascot_%s.png" % emo))
        print(emo, bbox)
