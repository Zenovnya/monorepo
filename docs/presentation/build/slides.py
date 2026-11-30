# -*- coding: utf-8 -*-
"""Слайды презентации «Лапа Закона» (16:9, 1920×1080).

Все факты — из репозитория (docs/, backend/, mobile/) и материалов заявки.
"""
import os
import math

from PIL import Image, ImageDraw, ImageFilter

import deck as D
import ui
import mascot as M
from deck import (W, H, CREAM, PAPER, PAPER_SOFT, CARD, RULE, RULE_STRONG, RED, RED_DARK,
                  RED_SOFT, GOLD, GOLD_DARK, GOLD_INK, GOLD_SOFT, INK, INK_DEEP, SUBTEXT,
                  MUTED, LOCKED, GREEN, GREEN_DARK, GREEN_SOFT, SKY, SKY_SOFT, WHITE,
                  font, rounded, card, text, pill, button, arrow, wrap, text_height,
                  khokhloma_corner)

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "slides")
TOTAL = 15


# ---------------------------------------------------------------------------
# примитивы
# ---------------------------------------------------------------------------
def bg(img, kicker=None, title=None, num=None, page=True, corner=True):
    if corner:
        khokhloma_corner(img, -40, -40, 190, GOLD_DARK, opacity=60)
    if kicker:
        d = ImageDraw.Draw(img)
        d.text((110, 74), kicker.upper(), font=font(23, 900), fill=RED)
        tw = font(23, 900).getlength(kicker.upper())
        d.line([(112, 111), (112 + tw, 111)], fill=GOLD, width=5)
        text(d, (110, 132), title, size=56, weight=900, color=INK, max_width=1600, spacing=6)
    if num is not None:
        d = ImageDraw.Draw(img)
        d.text((W - 110, 72), "%02d" % num, font=font(30, 900), fill=LOCKED, anchor="ra")
    if page:
        D.footer(img, right="%02d / %d" % (num, TOTAL) if num else "")
    return img


def panel(img, box, fill=CARD, radius=30, outline=None, shadow=True):
    card(img, box, radius=radius, fill=fill, shadow=shadow, outline=outline, outline_w=2)
    return ImageDraw.Draw(img)


def numbered(img, x, y, n, r=24, fill=RED, fg=WHITE, size=22):
    d = ImageDraw.Draw(img)
    d.ellipse((x - r, y - r, x + r, y + r), fill=fill)
    d.text((x, y - 2), str(n), font=font(size, 900), fill=fg, anchor="mm")


def bullets(img, x, y, items, size=25, width=700, gap=18, color=INK, marker=GOLD_DARK, weight=600):
    d = ImageDraw.Draw(img)
    yy = y
    for it in items:
        d.ellipse((x, yy + size * 0.36, x + 12, yy + size * 0.36 + 12), fill=marker)
        lines = wrap(it, font(size, weight), width)
        for i, ln in enumerate(lines):
            d.text((x + 28, yy), ln, font=font(size, weight), fill=color)
            yy += size + 8
        yy += gap - 4
    return yy


def stat(img, box, value, label, color=INK, vcolor=None, vsize=54, lsize=20):
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    d.text((x0, y0), value, font=font(vsize, 900), fill=vcolor or color)
    text(d, (x0, y0 + vsize + 10), label, size=lsize, weight=700, color=color if color != INK else SUBTEXT,
         max_width=x1 - x0, spacing=4)
    return y1


def badge(img, x, y, s, fg=GOLD_INK, bgc=GOLD_SOFT, size=19):
    return pill(img, (x, y), s, size=size, weight=900, fg=fg, bg=bgc)


def chip_eq(img, x, y, s, size=20, fg=INK, bgc=WHITE, outline=RULE_STRONG):
    d = ImageDraw.Draw(img)
    f = font(size, 800)
    w = f.getlength(s) + 34
    d.rounded_rectangle((x, y, x + w, y + size + 22), radius=(size + 22) // 2, fill=bgc, outline=outline, width=2)
    d.text((x + 17, y + 10), s, font=f, fill=fg)
    return x + w + 12


def box(d, box, label, sub=None, fill=CARD, outline=RULE_STRONG, radius=22, size=22, sub_size=16,
        weight=900, color=INK, sub_color=SUBTEXT, center=True):
    x0, y0, x1, y1 = box
    d.rounded_rectangle((x0, y0, x1, y1), radius=radius, fill=fill, outline=outline, width=3)
    d.text(((x0 + x1) / 2 if center else x0 + 20, (y0 + y1) / 2 - (10 if sub else 0)),
           label, font=font(size, weight), fill=color, anchor="mm" if center else "lm")
    if sub:
        yy = (y0 + y1) / 2 + 12 if not center else (y0 + y1) / 2 + 16
        if center:
            d.text(((x0 + x1) / 2, yy), sub, font=font(sub_size, 700), fill=sub_color, anchor="ma")
        else:
            d.text((x0 + 20, yy), sub, font=font(sub_size, 700), fill=sub_color)
    return box


# ---------------------------------------------------------------------------
# 01 — титул
# ---------------------------------------------------------------------------
def s01():
    img = D.canvas()
    d = ImageDraw.Draw(img)
    khokhloma_corner(img, -60, -60, 300, GOLD_DARK, opacity=55)
    khokhloma_corner(img, W - 240, H - 240, 300, GOLD_DARK, flip_x=True, flip_y=True, opacity=45)
    d = ImageDraw.Draw(img)

    # бейдж-логотип
    d.rounded_rectangle((110, 96, 110 + 360, 96 + 58), radius=29, fill=WHITE, outline=RULE_STRONG, width=2)
    ui.icon_scales(d, 142, 125, 15, RED)
    d.text((172, 110), "ЛАПА ЗАКОНА · LEXBEAR", font=font(19, 900), fill=INK)

    text(d, (110, 208), "Право, которое\nможно применить", size=96, weight=900, color=INK, spacing=4)
    text(d, (110, 426), "Мобильный тренажёр практической правовой грамотности:\n"
                        "5–10 минут в день, проверенные алгоритмы действий, разбор по нормам РФ.",
         size=30, weight=600, color=SUBTEXT, spacing=10)

    # три «опоры»
    y = 566
    for title, sub, col in [
        ("Реальные кейсы", "не тесты на знание статей", RED),
        ("Детерминированный отбор", "сервер решает, что учить дальше", GOLD_DARK),
        ("Проверенный контент", "ссылка на норму в каждом разборе", GREEN_DARK),
    ]:
        d.rounded_rectangle((110, y, 110 + 760, y + 84), radius=22, fill=WHITE, outline=RULE, width=2)
        d.rounded_rectangle((110, y, 118, y + 84), radius=4, fill=col)
        d.text((140, y + 16), title, font=font(25, 900), fill=INK)
        d.text((140, y + 50), sub, font=font(17, 700), fill=SUBTEXT)
        y += 96

    # факты внизу
    facts = [("6 тем", "права в жизни"), ("30 уроков", "и 90 карточек"), ("72 нормы", "с пунктом статьи"),
             ("iOS + Android", "одна кодовая база")]
    x = 110
    for v, l in facts:
        d.text((x, 888), v, font=font(23, 900), fill=RED)
        d.text((x, 922), l, font=font(15, 700), fill=MUTED)
        x += 232

    d.rounded_rectangle((110, 972, 110 + 470, 972 + 46), radius=23, fill=(255, 253, 249), outline=RULE, width=2)
    d.text((134, 984), "Стартап как диплом · УрФУ · 2026", font=font(17, 800), fill=SUBTEXT)

    # маскот
    ui.mascot(img, "happy", 1235, 120, 830)
    # подпись к маскоту
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((1268, 900, 1798, 980), radius=24, fill=WHITE, outline=RULE, width=2)
    d.text((1296, 914), "LexBear — юрист, который объясняет", font=font(20, 800), fill=INK)
    d.text((1296, 944), "по-человечески и не выдумывает статьи", font=font(17, 600), fill=SUBTEXT)
    return img


# ---------------------------------------------------------------------------
# 02 — проблема
# ---------------------------------------------------------------------------
def s02():
    img = bg(D.canvas(), "Проблема", "Право есть у всех. Применить его — нет.", 2)
    d = ImageDraw.Draw(img)

    text(d, (110, 262), "Молодой взрослый сталкивается с конфликтом — и застревает: непонятно, что делать,\n"
                        "к кому идти и что говорить. Это не пробел в законах, а пробел в навыке.",
         size=26, weight=600, color=SUBTEXT, max_width=1280, spacing=10)

    cards = [
        ("30 000 руб.", "потерян залог за квартиру", "человек не знал, что делать с актом\nи как зафиксировать состояние жилья", RED),
        ("3–5 часов", "на поиск ответа", "кодексы и статьи в интернете написаны для\nюристов и противоречат друг другу", GOLD_DARK),
        ("до 5 лет", "эмоционального осадка", "страх и ступор в момент конфликта — даже\nесли право на стороне человека", SKY),
        ("от 3 000 руб.", "одна консультация юриста", "разовый совет без алгоритма и без\nподготовки к разговору", GREEN_DARK),
    ]
    x, y = 110, 400
    for i, (v, t, s, c) in enumerate(cards):
        cx = x + (i % 2) * 630
        cy = y + (i // 2) * 272
        panel(img, (cx, cy, cx + 590, cy + 240), fill=WHITE)
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((cx, cy, cx + 8, cy + 240), radius=4, fill=c)
        d.text((cx + 34, cy + 24), v, font=font(50, 900), fill=c)
        d.text((cx + 34, cy + 92), t, font=font(22, 900), fill=INK)
        text(d, (cx + 34, cy + 128), s, size=17, weight=600, color=SUBTEXT, max_width=520, spacing=4)

    # правая колонка «почему не решается»
    panel(img, (1390, 262, 1810, 950), fill=(44, 37, 32))
    d = ImageDraw.Draw(img)
    d.text((1424, 292), "ПОЧЕМУ НЕ ПОМОГАЕТ", font=font(18, 900), fill=GOLD)
    d.text((1424, 326), "то, что уже есть", font=font(26, 900), fill=WHITE)
    items = [
        ("Google и статьи", "много текста, нет алгоритма"),
        ("КонсультантПлюс", "интерфейс для юриста, сухой язык"),
        ("Онлайн-курсы", "5–20 тыс. руб. и 40 часов, которые бросают"),
        ("ИИ-ассистенты", "могут выдумать несуществующую статью"),
    ]
    yy = 396
    for t, s in items:
        d.line([(1424, yy), (1776, yy)], fill=(70, 60, 52), width=2)
        d.text((1424, yy + 18), t, font=font(21, 900), fill=WHITE)
        text(d, (1424, yy + 52), s, size=16, weight=600, color=(200, 190, 180), max_width=330, spacing=4)
        yy += 116
    d.rounded_rectangle((1424, 872, 1776, 924), radius=18, fill=(70, 60, 50))
    d.text((1444, 884), "Итог: информация есть,", font=font(17, 900), fill=GOLD_SOFT)
    d.text((1444, 906), "а навыка — нет", font=font(17, 900), fill=GOLD_SOFT)
    return img


# ---------------------------------------------------------------------------
# 03 — решение (очень кратко)
# ---------------------------------------------------------------------------
def s03():
    img = bg(D.canvas(), "Решение", "Пять минут в день вместо поиска и паники", 3)
    d = ImageDraw.Draw(img)

    text(d, (110, 252), "«Лапа Закона» — мобильное приложение: интерактивный кейс из реальной жизни,\n"
                        "мгновенный разбор, пошаговый алгоритм и шаблон обращения — в одном экране.",
         size=24, weight=600, color=SUBTEXT, max_width=1160, spacing=8)

    cards = [
        ("01", "Коротко", "Один кейс = 3–5 минут. Не «сесть заниматься», а разобрать ситуацию по дороге."),
        ("02", "По делу", "После ответа — что делать по шагам и какая норма это подтверждает."),
        ("03", "По силам", "Сервер подбирает следующий кейс по ошибкам и приоритету темы, а не по порядку списка."),
        ("04", "С мотивацией", "XP, серии дней, жизни, лиги и мишка-наставник: возвращаться хочется."),
    ]
    y = 372
    for n, t, s in cards:
        panel(img, (110, y, 1210, y + 130), fill=WHITE, shadow=True)
        d = ImageDraw.Draw(img)
        numbered(img, 158, y + 64, n, r=26, fill=GOLD_SOFT, fg=GOLD_INK, size=18)
        d.text((206, y + 28), t, font=font(26, 900), fill=INK)
        text(d, (206, y + 66), s, size=19, weight=600, color=SUBTEXT, max_width=960, spacing=4)
        y += 148

    d.text((110, 990), "", font=font(10, 700))
    ui.paste_phone(img, ui.screen_case(), 1330, 232, 430, 800)
    return img


# ---------------------------------------------------------------------------
# 04 — как это работает
# ---------------------------------------------------------------------------
def s04():
    img = bg(D.canvas(), "Как это работает", "Цикл: ответ, разбор, следующая карточка", 4)
    d = ImageDraw.Draw(img)

    steps = [
        ("01", "Кейс", "Ситуация из жизни:\n«вернуть залог»,\n«проверка документов»", RED),
        ("02", "Решение", "3 варианта действий,\nподсказка доступна,\nно ответ не засчитают", GOLD_DARK),
        ("03", "Разбор", "Почему верно, шаги\n1-2-3 и ссылка\nна норму РФ", GREEN_DARK),
        ("04", "Следующий кейс", "Движок обновляет\nприоритет темы\nи выбирает карточку", SKY),
    ]
    x = 110
    for i, (n, t, s, c) in enumerate(steps):
        panel(img, (x, 316, x + 386, 656), fill=WHITE)
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((x, 316, x + 386, 326), radius=5, fill=c)
        numbered(img, x + 52, 388, n, r=28, fill=c, size=20)
        d.text((x + 92, 360), t, font=font(24, 900), fill=INK)
        text(d, (x + 32, 440), s, size=19, weight=600, color=SUBTEXT, max_width=322, spacing=8)
        if i < 3:
            arrow(d, (x + 396, 486), (x + 428, 486), color=RULE_STRONG, width=5, head=14)
        x += 464

    # нижний ряд: что пользователь получает
    panel(img, (110, 712, 1810, 946), fill=PAPER_SOFT, shadow=False)
    d = ImageDraw.Draw(img)
    d.text((146, 740), "ПОСЛЕ КАЖДОГО ОТВЕТА ПОЛЬЗОВАТЕЛЬ ПОЛУЧАЕТ", font=font(18, 900), fill=RED)
    cols = [
        ("Проверку по ключу", "вердикт выносит сервер,\nа не языковая модель"),
        ("Ссылку на норму", "72 проверенных источника\nс точным пунктом статьи"),
        ("Запись в модель знаний", "что уже освоено, а какая\nтема просела"),
        ("Награду", "XP, короны, серия дней\nи прогресс по темам"),
    ]
    for i, (t, s) in enumerate(cols):
        xx = 146 + i * 420
        d.text((xx, 776), t, font=font(23, 900), fill=INK)
        text(d, (xx, 816), s, size=17, weight=600, color=SUBTEXT, max_width=380, spacing=4)
    return img


# ---------------------------------------------------------------------------
# 05 — целевая аудитория
# ---------------------------------------------------------------------------
def s05():
    img = bg(D.canvas(), "Целевая аудитория", "Кто платит и кто учится — разные люди", 5)
    d = ImageDraw.Draw(img)

    cols = [
        ("B2C · ядро", "18–25 лет", "Студенты и молодые специалисты: съёмное жильё, первая работа, покупки, споры с сервисами.",
         "20 млн", "человек — оценочно (Росстат)", RED, "200–300 руб./мес"),
        ("B2C · семья", "10–18 лет", "Подростки и родители: олимпиады по праву, бытовые ситуации, основы безопасности.",
         "школы и семьи", "платит родитель", GOLD_DARK, "подписка на семью"),
        ("B2B / B2G", "организации", "Вузы, колледжи, центры молодёжной политики и компании с клиентским персоналом.",
         "30 тыс.", "организаций — оценочно", SKY, "120–300 тыс. руб./год"),
    ]
    x = 110
    for kicker, who, desc, big, small, c, price in cols:
        panel(img, (x, 268, x + 540, 760), fill=WHITE)
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((x, 268, x + 540, 278), radius=5, fill=c)
        d.text((x + 34, 302), kicker.upper(), font=font(19, 900), fill=c)
        d.text((x + 34, 332), who, font=font(34, 900), fill=INK)
        text(d, (x + 34, 384), desc, size=18, weight=600, color=SUBTEXT, max_width=470, spacing=6)
        d.text((x + 34, 496), big, font=font(40, 900), fill=INK)
        d.text((x + 34, 544), small, font=font(16, 700), fill=MUTED)
        d.line([(x + 34, 598), (x + 506, 598)], fill=RULE, width=2)
        d.text((x + 34, 616), "Модель", font=font(15, 900), fill=MUTED)
        d.text((x + 34, 640), price, font=font(21, 900), fill=c)
        x += 570

    panel(img, (110, 790, 1810, 942), fill=(44, 37, 32), shadow=False)
    d = ImageDraw.Draw(img)
    d.text((146, 816), "Сценарий покупки", font=font(22, 900), fill=GOLD)
    d.text((146, 852), "B2C: сам себе покупает подписку после первого «сэкономленных 3 000 руб. на юристе»",
           font=font(19, 600), fill=WHITE)
    d.text((146, 886), "B2B: HR или декан покупает доступ на группу после пилота на 20 сотрудниках",
           font=font(19, 600), fill=WHITE)
    return img


# ---------------------------------------------------------------------------
# 06 — аналоги
# ---------------------------------------------------------------------------
def s06():
    img = bg(D.canvas(), "Рынок", "Аналоги есть. Практики и алгоритма — нет", 6)
    d = ImageDraw.Draw(img)

    rows = [
        ("Цена", "0–499 / мес", "от 10 тыс. / год", "5 000–20 000", "200–300 / мес"),
        ("Формат", "тесты к экзамену", "база законов", "видеокурс 40 ч", "кейс на 5 минут"),
        ("Практика", "нет", "нет", "мало, без симуляции", "ядро продукта"),
        ("Алгоритм действий", "нет", "нет", "нет", "шаг 1-2-3 + шаблон"),
        ("Отбор под слабую тему", "нет", "нет", "нет", "детерминированный"),
        ("Ссылка на норму", "иногда", "да, для юриста", "нет", "в каждом разборе"),
    ]
    headers = ["", "Приложения-\nтренажёры", "Консультант-\nПлюс", "Онлайн-\nкурсы", "Лапа Закона"]
    x0, y0 = 110, 268
    colw = [300, 320, 340, 300, 440]
    rowh = 86
    # шапка
    cx = x0
    for i, (h, cw) in enumerate(zip(headers, colw)):
        if i == 4:
            d.rounded_rectangle((cx, y0 - 14, cx + cw - 10, y0 + 116), radius=20, fill=GOLD_SOFT, outline=GOLD_DARK, width=2)
            d.text((cx + 22, y0 + 62), "наш продукт", font=font(15, 800), fill=GOLD_INK)
        d.text((cx + 22, y0 + 18), h, font=font(19, 900), fill=RED if i == 4 else SUBTEXT)
        cx += cw
    y = y0 + 124
    for ri, row in enumerate(rows):
        cx = x0
        for i, (cell, cw) in enumerate(zip(row, colw)):
            if i == 4:
                d.rounded_rectangle((cx, y - 10, cx + cw - 10, y + rowh - 24), radius=16, fill=(255, 251, 235))
            if i == 0:
                d.text((cx + 22, y + 4), cell, font=font(20, 900), fill=INK)
            else:
                col = GREEN_DARK if (i == 4 and cell not in ("нет", "мало, без симуляции")) else (
                    RED if cell == "нет" else SUBTEXT)
                wt = 900 if i == 4 else 700
                text(d, (cx + 22, y + 2), cell, size=19, weight=wt, color=col, max_width=cw - 50, spacing=2)
            cx += cw
        d.line([(x0, y + rowh - 28), (x0 + sum(colw) - 20, y + rowh - 28)], fill=RULE, width=2)
        y += rowh

    panel(img, (110, 892, 1810, 946), fill=PAPER_SOFT, shadow=False, radius=20)
    d = ImageDraw.Draw(img)
    d.text((140, 906), "Ключевое отличие: мы не отвечаем на вопрос «какая статья, которая это разрешает» — "
                       "мы тренируем «что делать в этой ситуации».",
           font=font(20, 800), fill=INK)
    return img


# ---------------------------------------------------------------------------
# 07 — архитектура
# ---------------------------------------------------------------------------
def s07():
    img = bg(D.canvas(), "Архитектура", "Один backend, один движок, один источник правды", 7)
    d = ImageDraw.Draw(img)

    # клиенты
    box(d, (96, 296, 392, 392), "Мобильное приложение", "Expo · React Native · iOS/Android", fill=WHITE, outline=RULE_STRONG, size=20, sub_size=14)
    box(d, (96, 420, 392, 508), "Веб-админка", "контент и юрпроверка", fill=WHITE, outline=RULE_STRONG, size=20, sub_size=14)
    box(d, (96, 690, 392, 806), "Контент-пак", "themes.json · validate()", fill=GOLD_SOFT, outline=GOLD_DARK, size=19, sub_size=13)

    # backend: большая панель
    panel(img, (520, 268, 1330, 880), fill=(44, 37, 32), shadow=True, radius=32)
    d = ImageDraw.Draw(img)
    d.text((556, 296), "FASTAPI · МОДУЛЬНЫЙ МОНОЛИТ", font=font(20, 900), fill=GOLD)
    d.text((556, 328), "12 доменных модулей, 48 HTTP-ручек", font=font(23, 800), fill=WHITE)

    mods = ["auth", "user", "adaptive", "gamification", "payments", "notifications",
            "mascot", "admin", "analytics", "progress"]
    x, y = 556, 380
    for i, m in enumerate(mods):
        w = font(17, 800).getlength(m) + 30
        d.rounded_rectangle((x, y, x + w, y + 40), radius=20, fill=(64, 55, 46), outline=(96, 83, 70), width=2)
        d.text((x + 15, y + 10), m, font=font(17, 800), fill=(228, 219, 207))
        x += w + 12
        if x > 1240:
            x, y = 556, y + 52

    # движок
    d.rounded_rectangle((556, 512, 1294, 672), radius=24, fill=(255, 253, 249))
    d.text((580, 530), "ADAPTIVE ENGINE — ДЕТЕРМИНИРОВАННЫЙ", font=font(17, 900), fill=RED)
    d.text((580, 558), "окно 5 ответов · приоритет темы · ротация · карточка",
           font=font(20, 800), fill=INK)
    d.text((580, 594), "Без нейросетей и без генерации: вердикт = сверка option_id с ключом.",
           font=font(17, 600), fill=SUBTEXT)
    d.rounded_rectangle((580, 626, 760, 656), radius=15, fill=GREEN_SOFT)
    d.text((596, 632), "объяснимо и проверяемо", font=font(15, 900), fill=GREEN_DARK)

    box(d, (556, 700, 740, 800), "PostgreSQL", "состояние,\nпопытки, XP", fill=(255, 253, 249), outline=RULE_STRONG, size=19, sub_size=13)
    box(d, (760, 700, 944, 800), "Redis", "кэш,\nrate-limit", fill=(255, 253, 249), outline=RULE_STRONG, size=19, sub_size=13)
    box(d, (964, 700, 1148, 800), "Alembic", "26 миграций", fill=(255, 253, 249), outline=RULE_STRONG, size=19, sub_size=13)
    box(d, (1168, 700, 1294, 800), "Sentry", "ошибки", fill=(255, 253, 249), outline=RULE_STRONG, size=18, sub_size=13)

    # внешние сервисы
    ext = [("ЮKassa", "платежи"), ("Expo Push", "уведомления"), ("Resend", "письма")]
    y = 316
    for t, s in ext:
        arrow(d, (1338, y + 48), (1462, y + 48), color=RULE_STRONG, width=3, head=12)
        box(d, (1470, y, 1810, y + 96), t, s, fill=WHITE, outline=RULE_STRONG, size=21, sub_size=15)
        y += 120

    arrow(d, (1338, 756), (1462, 756), color=RULE_STRONG, width=3, head=12)
    box(d, (1470, 700, 1810, 812), "Docker Compose / облако", "развёртывание одной командой",
        fill=PAPER_SOFT, outline=RULE_STRONG, size=19, sub_size=14)

    arrow(d, (398, 336), (512, 336), color=INK, width=4, head=14)
    d.text((402, 306), "HTTPS · JWT", font=font(13, 800), fill=SUBTEXT)
    arrow(d, (398, 456), (512, 456), color=INK, width=4, head=14)
    d.text((402, 426), "админ-токен", font=font(13, 800), fill=SUBTEXT)
    arrow(d, (398, 742), (512, 742), color=GOLD_DARK, width=4, head=14)
    d.text((402, 712), "импорт", font=font(13, 800), fill=GOLD_INK)
    arrow(d, (512, 380), (398, 380), color=RULE_STRONG, width=3, head=12)
    d.text((402, 392), "ответ без ключа", font=font(12, 700), fill=MUTED)

    d.text((96, 918), "Правило проекта: контент версионируется целиком, а клиент ничего не считает сам — "
                      "ни результат урока, ни остаток жизней, ни следующий кейс.",
           font=font(18, 700), fill=SUBTEXT)
    return img


# ---------------------------------------------------------------------------
# 08 — движок отбора
# ---------------------------------------------------------------------------
def s08():
    img = bg(D.canvas(), "Ядро", "Почему приложение показывает именно этот кейс", 8)
    d = ImageDraw.Draw(img)

    text(d, (110, 250), "Детерминированные правила, а не «ИИ решил». Одинаковое состояние пользователя\n"
                        "всегда даёт одинаковый следующий кейс — это проверяется тестом на случайных сценариях.",
         size=24, weight=600, color=SUBTEXT, max_width=1200, spacing=8)

    # формула
    panel(img, (110, 356, 890, 560), fill=(44, 37, 32), shadow=True)
    d = ImageDraw.Draw(img)
    d.text((146, 380), "ПРИОРИТЕТ ТЕМЫ", font=font(18, 900), fill=GOLD)
    d.text((146, 414), "need  =  (2 + ошибки) / (4 + ответы в окне)", font=font(24, 900), fill=WHITE)
    d.text((146, 458), "priority  =  need  ×  вес темы / 100", font=font(24, 900), fill=WHITE)
    d.text((146, 506), "сглаживание 2/4: тема без данных даёт 50%, а не 0 и не 100%",
           font=font(17, 600), fill=(200, 190, 180))

    # шаги выбора
    steps = ["Свежие кейсы\n(семья не показана)", "Сортировка:\nприоритет, новизна", "Ротация:\nне 3 раза подряд", "Карточка\nбез ключа ответа"]
    x = 930
    for i, s in enumerate(steps):
        panel(img, (x, 360, x + 200, 520), fill=WHITE)
        d = ImageDraw.Draw(img)
        d.text((x + 20, 380), str(i + 1), font=font(34, 900), fill=GOLD)
        text(d, (x + 20, 428), s, size=18, weight=700, color=INK, max_width=160, spacing=4)
        if i < 3:
            arrow(d, (x + 204, 440), (x + 224, 440), color=RULE_STRONG, width=4, head=10)
        x += 228

    # зачёт / незачёт
    panel(img, (110, 600, 890, 900), fill=WHITE)
    d = ImageDraw.Draw(img)
    d.text((146, 624), "ЧТО СЧИТАЕТСЯ ОТВЕТОМ", font=font(18, 900), fill=RED)
    ok = [("Засчитано", "новый кейс темы, ответ\nбез подсказки"),
          ("Не засчитано", "повтор, разбор, пропуск,\nподсказка, старая семья")]
    for i, (t, s) in enumerate(ok):
        yy = 664 + i * 116
        col = GREEN_DARK if i == 0 else RED
        d.rounded_rectangle((146, yy, 854, yy + 100), radius=18, fill=GREEN_SOFT if i == 0 else RED_SOFT)
        d.text((172, yy + 18), t, font=font(23, 900), fill=col)
        text(d, (172, yy + 56), s.replace("\n", " · "), size=18, weight=600, color=SUBTEXT, max_width=650, spacing=2)

    panel(img, (930, 600, 1810, 900), fill=PAPER_SOFT, shadow=False)
    d = ImageDraw.Draw(img)
    d.text((966, 624), "ПОЧЕМУ ЭТО ВАЖНО", font=font(18, 900), fill=GOLD_INK)
    txt = [
        "• Каждый ответ можно перепроверить по журналу: что показали, что выбрали, почему зачли.",
        "• Приоритет темы — это «польза практики», а не «процент знаний»; в интерфейсе так и подписано.",
        "• Спорное наблюдение не удаляется, а помечается voided: история не переписывается.",
        "• Клиент не может назначить себе засчитанную попытку: это закрыто на уровне API.",
    ]
    yy = 668
    for line in txt:
        for ln in wrap(line, font(21, 600), 790):
            d.text((966, yy), ln, font=font(21, 600), fill=INK)
            yy += 29
        yy += 22
    return img


# ---------------------------------------------------------------------------
# 09 — контент и достоверность
# ---------------------------------------------------------------------------
def s09():
    img = bg(D.canvas(), "Контент", "Юридическая истина не генерируется на лету", 9)
    d = ImageDraw.Draw(img)

    text(d, (110, 250), "Контент — один версионируемый пакет. Карточка не попадает к пользователю, пока не прошла\n"
                        "проверку и пока у неё есть подпись и дата. Это защита от главного риска продукта — неверной нормы.",
         size=24, weight=600, color=SUBTEXT, max_width=1300, spacing=8)

    # пайплайн
    stages = [("Черновик", "DRAFT", MUTED), ("Проверка", "REVIEW", GOLD_DARK), ("Валидация", "GATE", SKY),
              ("Опубликовано", "APPROVED", GREEN_DARK)]
    x = 110
    for i, (t, s, c) in enumerate(stages):
        d.rounded_rectangle((x, 388, x + 340, 500), radius=22, fill=WHITE, outline=RULE_STRONG, width=3)
        d.rounded_rectangle((x, 388, x + 340, 396), radius=4, fill=c)
        d.text((x + 26, 410), t, font=font(25, 900), fill=INK)
        d.text((x + 26, 452), s, font=font(16, 900), fill=c)
        if i < 3:
            arrow(d, (x + 348, 444), (x + 400, 444), color=RULE_STRONG, width=4, head=12)
        x += 418

    # цифры пака
    panel(img, (110, 548, 890, 934), fill=WHITE)
    d = ImageDraw.Draw(img)
    d.text((146, 572), "ПАКЕТ «MVP 1.0»", font=font(18, 900), fill=RED)
    stats = [("6", "тем"), ("30", "уроков"), ("90", "карточек"), ("72", "нормы")]
    x = 146
    for v, l in stats:
        d.text((x, 606), v, font=font(58, 900), fill=INK)
        d.text((x, 676), l, font=font(18, 700), fill=MUTED)
        x += 180
    d.line([(146, 726), (854, 726)], fill=RULE, width=2)
    for i, (t, s) in enumerate([
        ("Гейт в коде", "не примет «approved» без подписи и даты"),
        ("Гейт на выдаче", "карточка и её урок должны быть допустимы"),
        ("Отзыв на лету", "снятая карточка закрывает попытку без зачёта"),
    ]):
        yy = 756 + i * 54
        d.ellipse((146, yy + 8, 162, yy + 24), fill=GREEN)
        d.text((176, yy), t, font=font(19, 900), fill=INK)
        d.text((176 + font(19, 900).getlength(t) + 14, yy + 2), s, font=font(17, 600), fill=SUBTEXT)

    # честный статус
    panel(img, (930, 548, 1810, 934), fill=(44, 37, 32), shadow=False)
    d = ImageDraw.Draw(img)
    d.text((966, 572), "ЧЕСТНЫЙ СТАТУС СЕЙЧАС", font=font(18, 900), fill=GOLD)
    d.text((966, 606), "Пакет опубликован решением владельца,", font=font(23, 900), fill=WHITE)
    d.text((966, 640), "юридическая экспертиза не проводилась", font=font(23, 900), fill=WHITE)
    text(d, (966, 700),
         "В карточках стоит owner-approval-no-legal-review, пометка видна в приложении. "
         "Заявка на грант прямо предусматривает 150 000 руб. на экспертизу 30 уроков и 90 карточек "
         "профильными юристами — это первый шаг после MVP.",
         size=20, weight=600, color=(205, 195, 184), max_width=790, spacing=8)
    d.rounded_rectangle((966, 858, 1774, 906), radius=24, fill=(70, 60, 50))
    d.text((992, 872), "Проверка контента — процесс, а не обещание", font=font(18, 900), fill=GOLD_SOFT)
    return img


# ---------------------------------------------------------------------------
# 10 — MVP
# ---------------------------------------------------------------------------
def s10():
    img = bg(D.canvas(), "MVP", "Четыре экрана, которые уже работают", 10)
    d = ImageDraw.Draw(img)

    d.text((110, 246), "Не макеты: рабочий клиент на Expo, сервер на FastAPI, база с миграциями и админка контента.",
           font=font(21, 700), fill=SUBTEXT)

    screens = [(ui.screen_case, "Кейс", "ситуация, три варианта,\nподсказка", "GET /adaptive/next"),
               (ui.screen_verdict, "Разбор", "вердикт сервера, шаги\nи ссылки на нормы", "POST …/actions"),
               (ui.screen_progress, "Прогресс", "цель дня и приоритет\nшести тем", "GET /adaptive/overview"),
               (ui.screen_lesson, "Урок", "теория 1–3 карточки\nи проверка", "GET /adaptive/lessons")]
    x = 110
    for fn, title, cap, api in screens:
        ui.paste_phone(img, fn(), x, 292, 330, 600)
        d = ImageDraw.Draw(img)
        d.text((x + 8, 890), title, font=font(22, 900), fill=INK)
        text(d, (x + 8, 922), cap, size=15, weight=700, color=SUBTEXT, max_width=300, spacing=2)
        d.text((x + 8, 978), api, font=font(13, 800), fill=GOLD_INK)
        x += 352

    # правая колонка: статус
    panel(img, (1548, 292, 1810, 690), fill=WHITE)
    d = ImageDraw.Draw(img)
    d.text((1570, 312), "ГОТОВО", font=font(15, 900), fill=GREEN_DARK)
    done = ["Регистрация и вход", "Сброс пароля", "Онбординг", "Уроки и кейсы",
            "Движок отбора", "XP, серии, жизни", "Маскот 26 слоёв"]
    yy = 342
    for t in done:
        d.ellipse((1570, yy + 7, 1582, yy + 19), fill=GREEN)
        text(d, (1596, yy), t, size=15, weight=700, color=INK, max_width=196, spacing=2)
        yy += 26 + (18 if font(15, 700).getlength(t) > 196 else 0)

    panel(img, (1548, 706, 1810, 1002), fill=RED_SOFT)
    d = ImageDraw.Draw(img)
    d.text((1570, 726), "ДАЛЬШЕ", font=font(15, 900), fill=RED)
    nxt = ["Юрпроверка контента", "Бета 10–20 человек", "Платежи: ЮKassa",
           "Push-напоминания", "Регистрация ПО в Роспатенте"]
    yy = 756
    for t in nxt:
        d.ellipse((1570, yy + 7, 1582, yy + 19), fill=RED)
        text(d, (1596, yy), t, size=15, weight=700, color=INK, max_width=196, spacing=2)
        yy += 26 + (18 if font(15, 700).getlength(t) > 196 else 0) + 8
    return img


# ---------------------------------------------------------------------------
# 11 — цифры MVP
# ---------------------------------------------------------------------------
def s11():
    img = bg(D.canvas(), "Состояние", "Что уже в репозитории", 11)
    d = ImageDraw.Draw(img)

    d.text((110, 250), "Проект — не презентация идеи: это монорепозиторий с кодом, тестами и документацией.",
           font=font(23, 700), fill=SUBTEXT)

    stats = [("48", "HTTP-ручек API"), ("12", "доменных модулей"), ("26", "миграций Alembic"),
             ("175", "автотестов"), ("17", "экранов приложения"), ("72", "правовые нормы"),
             ("30", "уроков и 90 карточек"), ("26 070", "строк кода")]
    x, y = 110, 330
    for i, (v, l) in enumerate(stats):
        cx = x + (i % 4) * 430
        cy = y + (i // 4) * 210
        panel(img, (cx, cy, cx + 400, cy + 184), fill=WHITE)
        d = ImageDraw.Draw(img)
        d.text((cx + 34, cy + 26), v, font=font(64, 900), fill=RED if i % 2 == 0 else INK)
        text(d, (cx + 34, cy + 118), l, size=20, weight=700, color=SUBTEXT, max_width=340, spacing=4)

    # документация и CI
    docs = [("8", "файлов документации в docs/"), ("26", "экранов в аудите дизайна"),
            ("CI", "lint · тесты · security")] if False else None
    panel(img, (110, 800, 1810, 946), fill=(44, 37, 32), shadow=False)
    d = ImageDraw.Draw(img)
    d.text((140, 818), "Backend", font=font(15, 900), fill=GOLD)
    d.text((240, 818), "FastAPI · SQLAlchemy 2 async · PostgreSQL · Redis · Alembic · Docker Compose",
           font=font(18, 800), fill=WHITE)
    d.text((140, 856), "Mobile", font=font(15, 900), fill=GOLD)
    d.text((240, 856), "Expo 54 · React Native 0.81 · React Navigation · TanStack Query · Zustand · Reanimated",
           font=font(18, 800), fill=(214, 204, 192))
    d.text((140, 894), "Процесс", font=font(15, 900), fill=GOLD)
    d.text((240, 894), "CI: lint + тесты + security · Docker Compose поднимает стек одной командой",
           font=font(18, 800), fill=(214, 204, 192))
    return img


# ---------------------------------------------------------------------------
# 12 — экономика
# ---------------------------------------------------------------------------
def s12():
    img = bg(D.canvas(), "Экономика", "Freemium, подписка и лицензия", 12)
    d = ImageDraw.Draw(img)

    cols = [
        ("B2C · подписка", "200–300 руб./мес", ["Первый кейс и стартовые темы — бесплатно",
                                              "Полный доступ: шаблоны, углублённые сценарии",
                                              "Год: 2 400–3 600 руб."],
         "Цель беты: 1 платящий из 10 активных", RED),
        ("B2B · сотрудники", "200 руб./чел./мес", ["Доступ на группу при оплате за год",
                                                   "Кабинет администратора и отчётность",
                                                   "Пилот на 20 сотрудниках и договор"],
         "Цель: 3–5 компаний на пилоте в год", GOLD_DARK),
        ("Образование · B2G", "120–300 тыс. руб./год", ["Лицензия на школу, колледж, вуз",
                                                      "Факультативы по правовой грамотности",
                                                      "Кастомный модуль — от 30 тыс. руб."],
         "Цель: 2–3 вуза в первом полугодии", SKY),
    ]
    x = 110
    for t, price, items, goal, c in cols:
        panel(img, (x, 280, x + 540, 646), fill=WHITE)
        d = ImageDraw.Draw(img)
        d.text((x + 34, 306), t.upper(), font=font(18, 900), fill=c)
        d.text((x + 34, 336), price, font=font(32, 900), fill=INK)
        d.line([(x + 34, 392), (x + 506, 392)], fill=RULE, width=2)
        yy = 412
        for it in items:
            d.ellipse((x + 36, yy + 8, x + 48, yy + 20), fill=c)
            for ln in wrap(it, font(16, 600), 430):
                d.text((x + 62, yy), ln, font=font(16, 600), fill=SUBTEXT)
                yy += 22
            yy += 12
        d.rounded_rectangle((x + 26, 536, x + 514, 626), radius=18, fill=PAPER_SOFT)
        text(d, (x + 46, 552), goal, size=19, weight=900, color=c, max_width=440, spacing=4)
        x += 570

    # расчёт первого года
    panel(img, (110, 686, 1180, 946), fill=PAPER_SOFT, shadow=False)
    d = ImageDraw.Draw(img)
    d.text((146, 708), "СЦЕНАРИЙ ПЕРВОГО ГОДА (ГИПОТЕЗА)", font=font(18, 900), fill=RED)
    rows = [("1 000 подписчиков × 2 400 руб.", "2 400 000 руб."),
            ("1 компания · 100 сотрудников", "240 000 руб."),
            ("1 лицензия учебного заведения", "150 000 руб.")]
    yy = 748
    for a, b in rows:
        d.text((146, yy), a, font=font(20, 700), fill=INK)
        d.text((1140, yy), b, font=font(19, 900), fill=INK, anchor="ra")
        d.line([(146, yy + 36), (1140, yy + 36)], fill=RULE_STRONG, width=2)
        yy += 52
    d.text((146, 906), "ИТОГО ЗА ГОД", font=font(18, 900), fill=MUTED)
    d.text((1140, 896), "2 790 000 руб.", font=font(32, 900), fill=RED, anchor="ra")

    # unit-экономика
    panel(img, (1220, 686, 1810, 946), fill=(44, 37, 32), shadow=False)
    d = ImageDraw.Draw(img)
    d.text((1252, 708), "UNIT-ЭКОНОМИКА ОДНОГО B2C", font=font(16, 900), fill=GOLD)
    rows = [("Выручка в год", "2 400 руб."), ("Серверы и эксплуатация", "около 15%"),
            ("Юрпроверка контента", "грант"), ("Точка окупаемости", "около 1 200 подписчиков")]
    yy = 744
    for a, b in rows:
        d.text((1252, yy), a, font=font(17, 600), fill=(205, 195, 184))
        d.text((1778, yy), b, font=font(17, 900), fill=WHITE, anchor="ra")
        yy += 40
    d.text((1252, 916), "Гипотезы проверяем на закрытой бете, а не выдаём за факт",
           font=font(13, 700), fill=GOLD)
    return img


# ---------------------------------------------------------------------------
# 13 — смета гранта
# ---------------------------------------------------------------------------
def s13():
    img = bg(D.canvas(), "Ресурсы", "980 000 руб. гранта: на что и почему", 13)
    d = ImageDraw.Draw(img)

    items = [
        ("Оплата труда команды", 530000, "3 человека · 6 месяцев\nс НДФЛ и взносами", RED),
        ("Юридическая экспертиза", 150000, "30 уроков и 90 карточек,\nвнешние профильные юристы", GOLD_DARK),
        ("Оборудование", 150000, "техника для разработки\nи тестовые устройства", SKY),
        ("Права на РИД (ноу-хау)", 70000, "лицензионный договор\nс УрФУ", GREEN_DARK),
        ("Материалы и ПО", 50000, "облако, домены,\nсертификаты, лицензии", MUTED),
        ("Прочие расходы", 30000, "пошлины Роспатента,\nбухгалтерия, юрсопровождение", LOCKED),
    ]
    total = sum(i[1] for i in items)

    # диаграмма-полоса
    x0, y0, wbar = 110, 300, 1700
    d.rounded_rectangle((x0, y0, x0 + wbar, y0 + 74), radius=37, fill=RULE)
    x = x0
    for t, v, s, c in items:
        w = wbar * v / total
        d.rounded_rectangle((x, y0, x + w - 4, y0 + 74), radius=37, fill=c)
        x += w
    d.text((x0, y0 + 86), "ИТОГО 980 000 руб. за 12 месяцев", font=font(18, 900), fill=INK)

    # таблица
    y = 436
    for i, (t, v, s, c) in enumerate(items):
        cx = 110 + (i % 2) * 860
        cy = y + (i // 2) * 150
        panel(img, (cx, cy, cx + 820, cy + 136), fill=WHITE)
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((cx, cy, cx + 8, cy + 136), radius=4, fill=c)
        d.text((cx + 30, cy + 18), t, font=font(22, 900), fill=INK)
        d.text((cx + 30, cy + 54), s.replace("\n", " · "), font=font(15, 600), fill=SUBTEXT)
        d.text((cx + 790, cy + 24), "{:,}".format(v).replace(",", " ") + " руб.", font=font(24, 900), fill=c, anchor="ra")
        d.text((cx + 790, cy + 62), "%d%%" % round(v / total * 100), font=font(16, 900), fill=MUTED, anchor="ra")
        # мини-полоска доли
        d.rounded_rectangle((cx + 30, cy + 100, cx + 790, cy + 108), radius=4, fill=RULE)
        d.rounded_rectangle((cx + 30, cy + 100, cx + 30 + int(760 * v / total), cy + 108), radius=4, fill=c)

    d.text((110, 930), "Грант закрывает разработку и проверку контента; выручка первого года — "
                       "выход на самоокупаемость операционной части.", font=font(18, 700), fill=SUBTEXT)
    return img


# ---------------------------------------------------------------------------
# 14 — команда и план
# ---------------------------------------------------------------------------
def s14():
    img = bg(D.canvas(), "Команда и план", "Три роли, 12 месяцев, два этапа", 14)
    d = ImageDraw.Draw(img)

    team = [
        ("Иван Кайкы", "Руководитель проекта", "УрФУ, «Международный и корпоративный\nменеджмент», 4 курс. Продукт, методология, партнёры, IP.", RED),
        ("Константин Замураев", "Ведущий разработчик", "УрФУ, «Программная инженерия», 4 курс.\nАрхитектура, backend, движок отбора, тесты.", GOLD_DARK),
        ("Фронтенд-разработчик", "React Native · Expo", "Студент старших курсов УрФУ.\nЭкраны, анимации, интеграция с API.", SKY),
    ]
    x = 110
    for name, role, desc, c in team:
        panel(img, (x, 268, x + 540, 560), fill=WHITE)
        d = ImageDraw.Draw(img)
        d.ellipse((x + 34, 300, x + 98, 364), fill=c)
        d.text((x + 66, 332), name[0], font=font(28, 900), fill=WHITE, anchor="mm")
        d.text((x + 118, 302), name, font=font(20, 900), fill=INK)
        d.text((x + 118, 330), role, font=font(15, 900), fill=c)
        text(d, (x + 34, 392), desc, size=18, weight=600, color=SUBTEXT, max_width=470, spacing=6)
        x += 570

    # таймлайн
    panel(img, (110, 600, 1810, 900), fill=PAPER_SOFT, shadow=False)
    d = ImageDraw.Draw(img)
    d.text((146, 624), "КАЛЕНДАРНЫЙ ПЛАН · 12 МЕСЯЦЕВ", font=font(18, 900), fill=RED)

    def month_x(m):
        return 300 + (m - 1) * 120

    # шкала
    for m in range(0, 13):
        xx = month_x(m) if m >= 1 else 300
        xx = 300 + (m) * 120
        d.line([(xx, 690), (xx, 706)], fill=RULE_STRONG, width=2)
        d.text((xx, 712), str(m) if m else "", font=font(13, 800), fill=MUTED, anchor="ma")
    d.line([(300, 698), (300 + 12 * 120, 698)], fill=RULE_STRONG, width=2)

    # этап 1
    d.rounded_rectangle((300, 742, 300 + 2 * 120 - 8, 800), radius=18, fill=GOLD)
    d.text((316, 754), "Этап 1 · 2 мес", font=font(17, 900), fill=INK)
    d.text((316, 816), "ТЗ, архитектура,", font=font(14, 600), fill=SUBTEXT)
    d.text((316, 834), "модель данных", font=font(14, 600), fill=SUBTEXT)
    # этап 2
    d.rounded_rectangle((300 + 2 * 120 + 8, 742, 300 + 10 * 120, 800), radius=18, fill=RED)
    d.text((300 + 2 * 120 + 26, 754), "Этап 2 · 10 мес", font=font(16, 900), fill=WHITE)
    d.text((300 + 2 * 120 + 26, 816),
           "сервер и клиент · юрпроверка базы кейсов · тестирование на фокус-группе", font=font(14, 600), fill=SUBTEXT)
    d.text((300 + 2 * 120 + 26, 834), "доработка по итогам · документация", font=font(14, 600), fill=SUBTEXT)

    # что уже сделано: MVP собран, дальше — бета
    d.rounded_rectangle((300, 862, 300 + 9 * 120, 892), radius=15, fill=GREEN)
    d.text((300 + 9 * 120 - 16, 868), "MVP собран, дальше — закрытая бета", font=font(14, 900), fill=WHITE, anchor="ra")
    return img


# ---------------------------------------------------------------------------
# 15 — финал
# ---------------------------------------------------------------------------
def s15():
    img = D.canvas()
    khokhloma_corner(img, -60, -60, 300, GOLD_DARK, opacity=55)
    d = ImageDraw.Draw(img)
    d.text((110, 120), "ИТОГ", font=font(24, 900), fill=RED)
    d.line([(112, 158), (112 + font(24, 900).getlength("ИТОГ"), 158)], fill=GOLD, width=5)
    text(d, (110, 190), "Правовая грамотность —\nэто навык. Его можно\nнатренировать.", size=74, weight=900, color=INK, spacing=6)

    points = [
        ("Проблема", "знание нормы не равно умению\nдействовать в конфликте"),
        ("Решение", "кейс на 5 минут + разбор +\nалгоритм + шаблон"),
        ("MVP", "рабочее приложение и сервер,\nготовые к закрытой бете"),
        ("Дальше", "юрпроверка контента, бета,\nплатежи, регистрация ПО"),
    ]
    y = 520
    for t, s in points:
        d.rounded_rectangle((110, y, 1010, y + 96), radius=22, fill=WHITE, outline=RULE, width=2)
        d.text((138, y + 16), t, font=font(19, 900), fill=RED)
        text(d, (138, y + 46), s.replace("\n", " "), size=18, weight=600, color=SUBTEXT, max_width=840, spacing=2)
        y += 108

    d.text((110, 1000), "«Лапа Закона» · LexBear · команда УрФУ · 2026", font=font(17, 700), fill=MUTED)

    ui.mascot(img, "strict", 1180, 230, 660)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((1070, 856, 1740, 940), radius=24, fill=(44, 37, 32))
    d.text((1098, 872), "Материалы носят информационно-образовательный", font=font(16, 700), fill=(220, 210, 198))
    d.text((1098, 898), "характер и не заменяют консультацию юриста", font=font(16, 700), fill=(220, 210, 198))
    return img


SLIDES = [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15]


def build():
    os.makedirs(OUT, exist_ok=True)
    paths = []
    for i, fn in enumerate(SLIDES, start=1):
        img = fn()
        p = os.path.join(OUT, "slide-%02d.png" % i)
        img.save(p, "PNG")
        paths.append(p)
    print("saved", len(paths), "→", os.path.abspath(OUT))
    return paths


if __name__ == "__main__":
    build()
