"""Рендер маскота LexBear из PNG-слоёв репозитория (mobile/assets/mascot).

Повторяет геометрию AnimatedMascot.js (риг 700×960), но в статике — для
слайдов презентации. Эмоции совпадают с приложением: neutral / happy /
thinking / sad / strict.

Главное отличие от первой версии: поднятая рука собирается в ОДИН слой
(рукав + кисть в манжете) и поворачивается целиком вокруг плеча. Раньше
рукав и кисть вращались вокруг разных точек, и кисть отрывалась от рукава.
"""
import os
import re

from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
ASSETS = os.path.join(ROOT, "mobile/assets/mascot")

RIG_W, RIG_H = 700, 960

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
    "sleeveLeft": (483, 452, 162, 232),
    "pawLeft": (546, 640, 103, 114),
    "sleeveRightDown": (162, 452, 162, 232),
    "pawRightDown": (158, 640, 103, 114),
    "armRightThink": (204, 405, 183, 211),
    "armRightStrict": (86, 321, 211, 271),
}

# плечо, вокруг которого поднимается правая рука (joints из AnimatedMascot)
SHOULDER_R = (271, 499)
# правая рука в опущенном состоянии: рукав + кисть
ARM_R_SLEEVE = (90, 368, 233, 196)   # x, y, w, h
ARM_R_PAW = (38, 306, 134, 141)

EYES = {"left": dict(x=285, y=260, rot=5.0), "right": dict(x=463, y=273, rot=-4.5)}
EYE_W, EYE_H = 72, 84
IRIS_W, IRIS_H = 58, 74

FUR = (143, 71, 21, 255)
FUR_EDGE = (32, 13, 2, 255)

_cache = {}


def _snake(name):
    return re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower()


def _load(name):
    if name not in _cache:
        _cache[name] = Image.open(os.path.join(ASSETS, _snake(name) + ".png")).convert("RGBA")
    return _cache[name]


def _paste(canvas, name, box, rotate_deg=0.0, pivot=None, opacity=255):
    x, y, w, h = box
    img = _load(name)
    if img.size != (w, h):
        img = img.resize((w, h), Image.LANCZOS)
    if rotate_deg:
        pivot = pivot or (w / 2, h / 2)
        img = img.rotate(-rotate_deg, resample=Image.BICUBIC, center=pivot, expand=False)
    if opacity < 255:
        a = img.getchannel("A").point(lambda v: int(v * opacity / 255))
        img = img.copy()
        img.putalpha(a)
    canvas.alpha_composite(img, (int(round(x)), int(round(y))))


def _raised_arm(canvas, angle):
    """Поднятая правая рука: рукав и кисть в одном слое, поворот вокруг плеча.

    Угол задаётся в «экранных» градусах: положительный — против часовой
    стрелки (рука поднимается вверх-в сторону), как у AnimatedMascot.
    """
    x0, y0 = 20, 280
    x1, y1 = 340, 580
    w, h = x1 - x0, y1 - y0
    arm = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # порядок слоёв как в AnimatedMascot.js: сначала кисть, затем рукав поверх,
    # чтобы манжета закрывала запястье и кисть не «выглядывала» из рукава
    px, py, pw, ph = ARM_R_PAW
    paw = _load("pawRight")
    if paw.size != (pw, ph):
        paw = paw.resize((pw, ph), Image.LANCZOS)
    arm.alpha_composite(paw, (px - x0, py - y0))

    sx, sy, sw, sh = ARM_R_SLEEVE
    sleeve = _load("sleeveRight")
    if sleeve.size != (sw, sh):
        sleeve = sleeve.resize((sw, sh), Image.LANCZOS)
    arm.alpha_composite(sleeve, (sx - x0, sy - y0))

    pivot = (SHOULDER_R[0] - x0, SHOULDER_R[1] - y0)
    arm = arm.rotate(angle, resample=Image.BICUBIC, center=pivot, expand=False)
    canvas.alpha_composite(arm, (x0, y0))


def _eye(canvas, side, emotion):
    cfg = EYES[side]
    x, y = cfg["x"], cfg["y"]
    inner_w, inner_h = EYE_W - 6, EYE_H - 6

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

    clip = Image.new("L", (inner_w, inner_h), 0)
    ImageDraw.Draw(clip).ellipse((0, 0, inner_w - 1, inner_h - 1), fill=255)

    def lid_cover(cover, rot):
        layer = Image.new("RGBA", (inner_w, inner_h), (0, 0, 0, 0))
        dd = ImageDraw.Draw(layer)
        hh = int(inner_h * cover)
        dd.rectangle((-inner_w, -inner_h, inner_w * 2, hh), fill=FUR)
        dd.rectangle((-inner_w, hh, inner_w * 2, hh + 3), fill=FUR_EDGE)
        if rot:
            layer = layer.rotate(-rot, resample=Image.BICUBIC, center=(inner_w / 2, inner_h / 2))
        return layer

    if emotion == "happy":
        layer = Image.new("RGBA", (inner_w, inner_h), (0, 0, 0, 0))
        dd = ImageDraw.Draw(layer)
        yy = int(inner_h * 0.46)
        dd.rectangle((-inner_w, -inner_h, inner_w * 2, -inner_h + 6), fill=FUR)
        dd.rectangle((-inner_w, yy + 3, inner_w * 2, inner_h * 3), fill=FUR)
        dd.rectangle((-inner_w, yy, inner_w * 2, yy + 3), fill=FUR_EDGE)
        eye.alpha_composite(layer)
    elif emotion in ("thinking", "strict", "sad"):
        cover = {"thinking": 0.10, "strict": 0.16, "sad": 0.12}[emotion]
        rot = {"thinking": (-6 if side == "right" else 2),
               "strict": (-10 if side == "right" else 10),
               "sad": (14 if side == "right" else -14)}[emotion]
        eye.alpha_composite(lid_cover(cover, rot))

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

ARM_ANGLE = {"neutral": 26, "happy": 34, "thinking": 0, "sad": 0, "strict": 0}


def render_mascot(emotion="neutral", scale=1.0):
    """RGBA-изображение рига 700×960 (или масштабированное)."""
    canvas = Image.new("RGBA", (RIG_W, RIG_H), (0, 0, 0, 0))

    shadow = Image.new("RGBA", (RIG_W, RIG_H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).ellipse((226, 896, 226 + 348, 896 + 36), fill=(43, 29, 20, 40))
    canvas.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(8)))

    _paste(canvas, "legs", PARTS["legs"])
    _paste(canvas, "sleeveLeft", PARTS["sleeveLeft"])
    _paste(canvas, "pawLeft", PARTS["pawLeft"])

    if emotion == "thinking":
        _paste(canvas, "armRightThink", PARTS["armRightThink"])
    elif emotion == "strict":
        _paste(canvas, "armRightStrict", PARTS["armRightStrict"])
    elif emotion == "sad":
        _paste(canvas, "sleeveRightDown", PARTS["sleeveRightDown"])
        _paste(canvas, "pawRightDown", PARTS["pawRightDown"])
    else:
        _raised_arm(canvas, ARM_ANGLE.get(emotion, 26))

    _paste(canvas, "torso", PARTS["torso"])
    _paste(canvas, "earLeft", PARTS["earLeft"])
    _paste(canvas, "earRight", PARTS["earRight"])
    _paste(canvas, "headBase", PARTS["headBase"])

    _eye(canvas, "left", emotion)
    _eye(canvas, "right", emotion)

    if emotion in ("happy", "sad"):
        blush = Image.new("RGBA", (RIG_W, RIG_H), (0, 0, 0, 0))
        d = ImageDraw.Draw(blush)
        col = (232, 150, 120, 120 if emotion == "happy" else 70)
        d.ellipse((300, 350, 340, 372), fill=col)
        d.ellipse((470, 358, 510, 380), fill=col)
        canvas.alpha_composite(blush.filter(ImageFilter.GaussianBlur(6)))

    bx, by, bw, bh = PARTS["browLeft"]
    dx, dy, deg = BROWS[emotion][0]
    _paste(canvas, "browLeft", (bx + dx, by + dy, bw, bh), rotate_deg=deg)
    bx, by, bw, bh = PARTS["browRight"]
    dx, dy, deg = BROWS[emotion][1]
    _paste(canvas, "browRight", (bx + dx, by + dy, bw, bh), rotate_deg=deg)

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

    if scale != 1.0:
        canvas = canvas.resize((int(RIG_W * scale), int(RIG_H * scale)), Image.LANCZOS)
    return canvas


if __name__ == "__main__":
    for emo in ["neutral", "happy", "thinking", "sad", "strict"]:
        img = render_mascot(emo)
        img.save(os.path.join(HERE, "mascot_%s.png" % emo))
        print(emo, img.getbbox())
