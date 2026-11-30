# -*- coding: utf-8 -*-
"""Слайды презентации «Лапа Закона» — визуальные примитивы продукта."""

import math

from PIL import Image, ImageDraw, ImageFilter

import deck as D
from deck import (W, H, CREAM, PAPER, PAPER_SOFT, CARD, RULE, RULE_STRONG, RED, RED_DARK,
                  RED_SOFT, GOLD, GOLD_DARK, GOLD_INK, GOLD_SOFT, INK, INK_DEEP, SUBTEXT,
                  MUTED, LOCKED, GREEN, GREEN_DARK, GREEN_SOFT, SKY, SKY_SOFT, WHITE,
                  font, rounded, card, text, pill, button, arrow)


# ---------------------------------------------------------------------------
# Маскот
# ---------------------------------------------------------------------------
_MASCOT_CACHE = {}


def mascot(img, emo, x, y, height, flip=False):
    """Вставляет маскота с обрезкой прозрачных полей; x,y — левый верхний угол."""
    if emo not in _MASCOT_CACHE:
        import mascot as M
        m = M.render_mascot(emo)
        _MASCOT_CACHE[emo] = m.crop(m.getbbox())
    m = _MASCOT_CACHE[emo]
    w = int(m.width * height / m.height)
    m = m.resize((w, int(height)), Image.LANCZOS)
    if flip:
        m = m.transpose(Image.FLIP_LEFT_RIGHT)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer.paste(m, (int(x), int(y)), m)
    img.paste(Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB"), (0, 0))
    return w


# ---------------------------------------------------------------------------
# Телефонные макеты (по реальным экранам mobile/src/screens)
# ---------------------------------------------------------------------------
def phone(x, y, w=400, h=820, bg=(252, 249, 242)):
    """Возвращает (image, draw, x, y) — отдельный холст телефона."""
    img = Image.new("RGB", (w, h), bg)
    return img


def phone_frame(img, x, y, w=400, h=820, radius=44):
    d = ImageDraw.Draw(img)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh)
    ds.rounded_rectangle((x + 6, y + 16, x + w + 6, y + h + 16), radius=radius, fill=(44, 37, 32, 55))
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    img.paste(Image.alpha_composite(img.convert("RGBA"), sh).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((x, y, x + w, y + h), radius=radius, fill=(255, 253, 249), outline=(214, 204, 189), width=3)
    # «челка»
    d.rounded_rectangle((x + w / 2 - 52, y + 12, x + w / 2 + 52, y + 30), radius=9, fill=(236, 228, 213))
    return x, y + 44, w - 28, h - 80  # внутренняя область


def paste_phone(img, phone_img, x, y, w=400, h=820):
    phone_frame(img, x, y, w, h)
    inner = phone_img.resize((w - 28, h - 80), Image.LANCZOS)
    mask = Image.new("L", (w - 28, h - 80), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 29, h - 81), radius=18, fill=255)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer.paste(inner.convert("RGBA"), (int(x + 14), int(y + 44)), mask)
    img.paste(Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB"), (0, 0))


def icon_star(d, x, y, r, fill=GOLD, outline=None):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((x + rr * math.cos(ang), y + rr * math.sin(ang)))
    d.polygon(pts, fill=fill, outline=outline)


def icon_heart(d, x, y, r, fill=RED):
    d.ellipse((x - r, y - r * 0.95, x, y + r * 0.1), fill=fill)
    d.ellipse((x, y - r * 0.95, x + r, y + r * 0.1), fill=fill)
    d.polygon([(x - r * 0.98, y - r * 0.22), (x + r * 0.98, y - r * 0.22), (x, y + r)], fill=fill)


def icon_flame(d, x, y, r, fill=GOLD_DARK):
    d.polygon([(x, y - r), (x + r * 0.7, y + r * 0.15), (x, y + r), (x - r * 0.7, y + r * 0.15)], fill=fill)
    d.ellipse((x - r * 0.5, y - r * 0.1, x + r * 0.5, y + r * 0.9), fill=fill)


def icon_scales(d, x, y, r, fill=INK):
    d.line([(x, y - r), (x, y + r)], fill=fill, width=max(2, int(r / 6)))
    d.line([(x - r * 0.8, y - r * 0.55), (x + r * 0.8, y - r * 0.55)], fill=fill, width=max(2, int(r / 6)))
    for sx in (-1, 1):
        d.line([(x + sx * r * 0.8, y - r * 0.55), (x + sx * r * 0.8, y - r * 0.05)], fill=fill, width=max(2, int(r / 7)))
        d.arc((x + sx * r * 0.8 - r * 0.42, y - r * 0.15, x + sx * r * 0.8 + r * 0.42, y + r * 0.32),
              0, 180, fill=fill, width=max(2, int(r / 7)))


def _header_stats(d, w, x=0, y=0):
    """Шапка приложения: XP · жизни · стрик (как TopStats)."""
    items = [("star", "320", GOLD), ("heart", "5", RED), ("flame", "4", GOLD_DARK)]
    cx = x + 18
    for kind, val, col in items:
        d.rounded_rectangle((cx, y, cx + 92, y + 38), radius=19, fill=(255, 247, 224))
        ix, iy = cx + 22, y + 19
        if kind == "star":
            icon_star(d, ix, iy, 11, GOLD)
        elif kind == "heart":
            icon_heart(d, ix, iy - 1, 9, RED)
        else:
            icon_flame(d, ix, iy - 1, 10, GOLD_DARK)
        d.text((cx + 42, y + 8), val, font=font(20, 900), fill=INK)
        cx += 102


def screen_case():
    w, h = 372, 740
    img = phone(0, 0, w, h)
    d = ImageDraw.Draw(img)
    _header_stats(d, w, 0, 16)
    d.text((18, 72), "КЕЙС ДНЯ", font=font(15, 900), fill=RED)
    d.text((18, 96), "Конституционные права", font=font(13, 700), fill=MUTED)
    d.rounded_rectangle((18, 124, w - 18, 132), radius=4, fill=(234, 226, 211))
    d.rounded_rectangle((18, 124, 18 + int((w - 36) * 0.35), 132), radius=4, fill=GREEN)
    d.rounded_rectangle((18, 152, w - 18, 470), radius=20, fill=(255, 253, 249), outline=(234, 226, 211), width=2)
    d.text((34, 168), "Конституция · ст. 40, ЖК · ст. 49", font=font(12, 800), fill=GOLD_INK)
    body = ("Гражданин требует жилое помещение по договору соцнайма только потому, "
            "что признан малоимущим. Нуждаемость не установлена.")
    yy = 192
    for line in D.wrap(body, font(14, 600), w - 64):
        d.text((34, yy), line, font=font(14, 600), fill=INK)
        yy += 20
    d.text((34, yy + 8), "Какого условия не хватает?", font=font(14, 900), fill=INK)
    opts = ["Согласия будущих соседей.",
            "Признания нуждаемости в\nустановленном порядке.",
            "Обещания не ссылаться на\nКонституцию."]
    oy = 316
    for i, o in enumerate(opts):
        hh = 44 if "\n" not in o else 58
        d.rounded_rectangle((30, oy, w - 30, oy + hh), radius=14, fill=(255, 255, 255),
                            outline=(234, 226, 211), width=2)
        d.ellipse((42, oy + hh / 2 - 11, 64, oy + hh / 2 + 11), fill=(255, 243, 194))
        d.text((48, oy + hh / 2 - 9), "ABC"[i], font=font(13, 900), fill=GOLD_INK)
        for j, ln in enumerate(o.split("\n")):
            d.text((74, oy + 11 + j * 18), ln, font=font(13, 700), fill=INK)
        oy += hh + 9
    d.rounded_rectangle((30, h - 108, w - 30, h - 52), radius=26, fill=GREEN_DARK)
    d.rounded_rectangle((30, h - 114, w - 30, h - 58), radius=26, fill=GREEN)
    d.text((w / 2, h - 96), "ОТВЕТИТЬ", font=font(17, 900), fill=WHITE, anchor="ma")
    d.text((w / 2, h - 38), "Подсказка · Пропустить", font=font(12, 700), fill=SKY, anchor="ma")
    return img


def screen_verdict():
    base = screen_case().convert("RGBA")
    dim = Image.new("RGBA", base.size, (44, 37, 32, 120))
    base = Image.alpha_composite(base, dim)
    img = base.convert("RGB")
    w, h = 372, 740
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 250, w, h), radius=26, fill=(224, 251, 208))
    d.rounded_rectangle((w / 2 - 26, 266, w / 2 + 26, 276), radius=6, fill=(184, 222, 152))
    d.ellipse((w / 2 - 26, 292, w / 2 + 26, 344), fill=(88, 167, 2))
    d.line([(w / 2 - 11, 318), (w / 2 - 3, 327), (w / 2 + 12, 308)], fill=WHITE, width=5, joint="curve")
    d.text((w / 2, 362), "ВЕРНО", font=font(26, 900), fill=(70, 140, 0), anchor="ma")
    d.rounded_rectangle((24, 404, w - 24, 432), radius=10, fill=(255, 255, 255))
    d.text((34, 408), "Верный вариант: B", font=font(12, 800), fill=(70, 140, 0))
    d.text((24, 446), "Почему так", font=font(13, 900), fill=(60, 110, 10))
    expl = ("Малоимущность и нуждаемость — не одно и то же. Право на жилище не "
            "означает автоматической выдачи квартиры.")
    yy = 468
    for line in D.wrap(expl, font(13, 600), w - 64):
        d.text((32, yy), line, font=font(13, 600), fill=(38, 70, 10))
        yy += 18
    d.rounded_rectangle((24, yy + 12, w - 24, yy + 112), radius=12, fill=(255, 255, 255))
    d.text((36, yy + 22), "НОРМЫ", font=font(11, 900), fill=(70, 140, 0))
    d.text((36, yy + 40), "Конституция РФ, ст. 40 ч. 3", font=font(12, 800), fill=(52, 95, 160))
    d.text((36, yy + 60), "ЖК РФ, ст. 49 ч. 2", font=font(12, 800), fill=(52, 95, 160))
    d.text((36, yy + 82), "Открыть первоисточник", font=font(10, 700), fill=MUTED)
    d.line([(36 + font(10, 700).getlength("Открыть первоисточник") + 4, yy + 88),
            (36 + font(10, 700).getlength("Открыть первоисточник") + 12, yy + 83)], fill=MUTED, width=2)
    d.line([(36 + font(10, 700).getlength("Открыть первоисточник") + 12, yy + 83),
            (36 + font(10, 700).getlength("Открыть первоисточник") + 12, yy + 91)], fill=MUTED, width=2)
    d.rounded_rectangle((24, h - 96, w - 24, h - 40), radius=24, fill=(63, 148, 2))
    d.rounded_rectangle((24, h - 102, w - 24, h - 46), radius=24, fill=(88, 167, 2))
    d.text((w / 2, h - 84), "ДАЛЕЕ", font=font(17, 900), fill=WHITE, anchor="ma")
    return img


def screen_progress():
    w, h = 372, 740
    img = phone(0, 0, w, h)
    d = ImageDraw.Draw(img)
    _header_stats(d, w, 0, 16)
    d.text((18, 76), "Учёба", font=font(28, 900), fill=INK)
    d.text((18, 114), "Цель дня · 20 XP", font=font(13, 700), fill=MUTED)
    # цель дня
    d.rounded_rectangle((18, 138, w - 18, 210), radius=18, fill=(255, 247, 224), outline=(230, 199, 90), width=2)
    d.ellipse((34, 152, 82, 200), outline=(229, 165, 0), width=7)
    d.arc((34, 152, 82, 200), -90, 160, fill=GOLD_DARK, width=7)
    d.text((58, 168), "7", font=font(17, 900), fill=GOLD_INK, anchor="ma")
    d.text((98, 156), "14 из 20 XP", font=font(15, 900), fill=INK)
    d.text((98, 178), "остался один короткий урок", font=font(11, 700), fill=SUBTEXT)
    # темы
    topics = [("Конституционные права", 0.62), ("Общение с полицией", 0.40),
              ("Покупки и услуги", 0.75), ("Долги и суд", 0.20),
              ("Жильё и соседи", 0.30), ("Работа и права", 0.12)]
    yy = 232
    for name, p in topics:
        d.rounded_rectangle((18, yy, w - 18, yy + 62), radius=16, fill=(255, 253, 249), outline=(240, 234, 223), width=2)
        d.ellipse((34, yy + 15, 66, yy + 47), fill=(255, 243, 194))
        d.text((50, yy + 22), "§", font=font(15, 900), fill=GOLD_INK, anchor="ma")
        d.text((80, yy + 12), name, font=font(12, 800), fill=INK)
        d.rounded_rectangle((80, yy + 34, w - 40, yy + 42), radius=4, fill=(234, 226, 211))
        d.rounded_rectangle((80, yy + 34, 80 + int((w - 120) * p), yy + 42), radius=4,
                            fill=GREEN if p > 0.5 else GOLD)
        d.text((w - 32, yy + 11), "%d%%" % int(p * 100), font=font(11, 900), fill=SUBTEXT, anchor="ra")
        yy += 72
    d.rounded_rectangle((18, h - 74, w - 18, h - 18), radius=18, fill=(44, 37, 32))
    icon_scales(d, 48, h - 52, 12, WHITE)
    d.text((70, h - 62), "Адаптивное · кейс дня", font=font(13, 900), fill=WHITE)
    d.text((36, h - 40), "сервер сам выбрал тему", font=font(10, 700), fill=(200, 190, 180))
    return img


def screen_lesson():
    w, h = 372, 740
    img = phone(0, 0, w, h)
    d = ImageDraw.Draw(img)
    # прогресс-бар урока
    d.line([(28, 34), (20, 40), (28, 46)], fill=INK, width=4, joint="curve")
    d.rounded_rectangle((58, 30, w - 20, 40), radius=5, fill=(234, 226, 211))
    d.rounded_rectangle((58, 30, 58 + int((w - 78) * 0.42), 40), radius=5, fill=GOLD)
    for i in range(5):
        icon_heart(d, w - 24 - i * 22, 32, 8, RED)
    d.rounded_rectangle((18, 64, w - 18, 250), radius=18, fill=(255, 253, 249), outline=(234, 226, 211), width=2)
    d.text((32, 78), "ТЕОРИЯ · КАРТОЧКА 1", font=font(10, 900), fill=RED)
    theory = ("Право на жилище и запрет произвольного лишения жилища не означают "
              "автоматической бесплатной выдачи квартиры.")
    yy = 100
    for line in D.wrap(theory, font(14, 700), w - 64):
        d.text((32, yy), line, font=font(14, 700), fill=INK)
        yy += 20
    d.rounded_rectangle((32, yy + 8, w - 32, yy + 74), radius=12, fill=(255, 247, 224))
    d.text((44, yy + 18), "ч. 3 ст. 40 Конституции РФ", font=font(11, 800), fill=GOLD_INK)
    d.text((44, yy + 38), "жильё — малоимущим,", font=font(11, 600), fill=INK)
    d.text((44, yy + 54), "нуждающимся по закону", font=font(11, 600), fill=INK)
    # варианты
    d.text((18, 272), "Шаг 1 из 3 · вопрос", font=font(11, 700), fill=MUTED)
    d.text((18, 292), "Кому адресована ч. 3 ст. 40?", font=font(16, 900), fill=INK)
    opts = [("A", "Всем гражданам РФ", False), ("B", "Малоимущим и иным\nуказанным в законе", True),
            ("C", "Только собственникам", False)]
    yy = 336
    for letter, o, sel in opts:
        hh = 46 if "\n" not in o else 62
        fill = (232, 251, 215) if sel else (255, 255, 255)
        out = GREEN if sel else (234, 226, 211)
        d.rounded_rectangle((18, yy, w - 18, yy + hh), radius=14, fill=fill, outline=out, width=3)
        for j, ln in enumerate(o.split("\n")):
            d.text((34, yy + 14 + j * 18), ln, font=font(12, 700), fill=INK)
        yy += hh + 10
    d.rounded_rectangle((18, h - 92, w - 18, h - 38), radius=24, fill=GREEN_DARK)
    d.rounded_rectangle((18, h - 98, w - 18, h - 44), radius=24, fill=GREEN)
    d.text((w / 2, h - 79), "ПРОВЕРИТЬ", font=font(16, 900), fill=WHITE, anchor="ma")
    d.text((18, h - 26), "+10 XP за точность · серия 4 дня", font=font(11, 700), fill=MUTED)
    return img
