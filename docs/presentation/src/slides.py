# -*- coding: utf-8 -*-
"""Слайды презентации «Лапа Закона» (16:9, 1920×1080).

Все факты — из репозитория (docs/, backend/, mobile/) и материалов заявки.
Весь текст рисуется через draw_fit(): кегль подбирается под рамку, поэтому
подписи не вылезают из карточек.
"""
import os

from PIL import Image, ImageDraw

import deck as D
import ui
from deck import (W, H, CREAM, PAPER, PAPER_SOFT, CARD, RULE, RULE_STRONG, RED, RED_DARK,
                  RED_SOFT, GOLD, GOLD_DARK, GOLD_INK, GOLD_SOFT, INK, INK_DEEP, SUBTEXT,
                  MUTED, LOCKED, GREEN, GREEN_DARK, GREEN_SOFT, SKY, SKY_SOFT, WHITE,
                  font, rounded, card, text, pill, draw_fit, wrap, khokhloma_corner)

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "slides")
TOTAL = 17


# ---------------------------------------------------------------------------
# примитивы
# ---------------------------------------------------------------------------
def bg(kicker=None, title=None, num=None, title_size=60, title_max_h=150,
       painter=D._painter):
    img = D.canvas()
    bottom = 250
    if kicker:
        # num — строка для добавочных слайдов вида «07б»
        safe_num = num if isinstance(num, str) else num
        _, bottom = D.header(img, kicker, title, safe_num, title_size, title_max_h,
                             painter=painter)
    elif num is not None:
        d = painter(img)
        d.text((W - 110, 72), "%02d" % num, font=font(30, 900), fill=LOCKED, anchor="ra")
    if num:
        label = num if isinstance(num, str) else "%02d" % num
        D.footer(img, right="%s / %d" % (label, TOTAL), painter=painter)
    return img, bottom


def panel(img, box, fill=CARD, radius=30, outline=None, shadow=True, painter=D._painter):
    card(img, box, radius=radius, fill=fill, shadow=shadow, outline=outline, outline_w=2)
    return painter(img)


def numbered(img, x, y, n, r=24, fill=RED, fg=WHITE, size=22, painter=D._painter):
    d = painter(img)
    d.ellipse((x - r, y - r, x + r, y + r), fill=fill)
    d.text((x, y - 1), str(n), font=font(size, 900), fill=fg, anchor="mm")


def box(d, box_, label, sub=None, fill=CARD, outline=RULE_STRONG, radius=22, size=22, sub_size=16,
        weight=900, color=INK, sub_color=SUBTEXT, center=True):
    x0, y0, x1, y1 = box_
    d.rounded_rectangle((x0, y0, x1, y1), radius=radius, fill=fill, outline=outline, width=3)
    pad = 18
    inner_w = (x1 - x0) - pad * 2
    if sub:
        draw_fit(d, (x0 + pad, y0 + 14), label, size, weight, color, inner_w, (y1 - y0) / 2 - 8, spacing=2, min_size=12)
        draw_fit(d, (x0 + pad, y0 + (y1 - y0) / 2 + 2), sub, sub_size, 700, sub_color, inner_w,
                 (y1 - y0) / 2 - 14, spacing=2, min_size=10)
    else:
        draw_fit(d, (x0 + pad, y0 + 14), label, size, weight, color, inner_w, (y1 - y0) - 24, spacing=2, min_size=12)
    return box_


def fact(img, x, y, value, label, vcolor=RED, vsize=24, lsize=15, w=234,
         painter=D._painter):
    d = painter(img)
    d.text((x, y), value, font=font(vsize, 900), fill=vcolor)
    draw_fit(d, (x, y + vsize + 8), label, lsize, 700, MUTED, w, 44, spacing=2, min_size=11)


# ---------------------------------------------------------------------------
# 01 — титул
# ---------------------------------------------------------------------------
def s01(painter=D._painter):
    img = D.canvas()
    khokhloma_corner(img, -60, -60, 300, GOLD_DARK, opacity=55)
    khokhloma_corner(img, W - 240, H - 240, 300, GOLD_DARK, flip_x=True, flip_y=True, opacity=45)
    d = painter(img)

    d.rounded_rectangle((110, 96, 470, 154), radius=29, fill=WHITE, outline=RULE_STRONG, width=2)
    ui.icon_scales(d, 142, 125, 15, RED)
    d.text((172, 110), "ЛАПА ЗАКОНА · LEXBEAR", font=font(19, 900), fill=INK)

    title_bottom = draw_fit(d, (110, 226), "Право, которое\nможно применить", 96, 900, INK, 900, 230,
                            spacing=6, min_size=60)
    sub_bottom = draw_fit(d, (110, title_bottom + 26),
                          "Мобильный тренажёр практической правовой грамотности: 5–10 минут в день, "
                          "проверенные алгоритмы действий, разбор по нормам РФ.",
                          24, 600, SUBTEXT, 760, 100, spacing=6, min_size=16)

    y = max(sub_bottom + 34, 560)
    for title, sub, col in [
        ("Реальные кейсы", "не тесты на знание статей", RED),
        ("Детерминированный отбор", "сервер решает, что учить дальше", GOLD_DARK),
        ("Проверенный контент", "ссылка на норму в каждом разборе", GREEN_DARK),
    ]:
        d.rounded_rectangle((110, y, 870, y + 84), radius=22, fill=WHITE, outline=RULE, width=2)
        d.rounded_rectangle((110, y, 118, y + 84), radius=4, fill=col)
        d.text((140, y + 16), title, font=font(25, 900), fill=INK)
        d.text((140, y + 50), sub, font=font(17, 700), fill=SUBTEXT)
        y += 96

    facts = [("6 тем", "права в жизни"), ("30 уроков", "и 90 карточек"),
             ("72 нормы", "с пунктом статьи"), ("iOS + Android", "одна кодовая база")]
    x = 110
    for v, l in facts:
        fact(img, x, 862, v, l, vsize=23, lsize=15, w=222)
        x += 232

    d.rounded_rectangle((110, 962, 590, 1010), radius=24, fill=(255, 253, 249), outline=RULE, width=2)
    d.text((134, 974), "Стартап как диплом · УрФУ · 2026", font=font(17, 800), fill=SUBTEXT)

    ui.mascot(img, "neutral", 1210, 96, 860)
    d = painter(img)
    d.rounded_rectangle((1236, 884, 1790, 962), radius=24, fill=WHITE, outline=RULE, width=2)
    d.text((1260, 898), "LexBear — юрист, который объясняет", font=font(19, 800), fill=INK)
    d.text((1260, 926), "по-человечески и не выдумывает статьи", font=font(16, 600), fill=SUBTEXT)
    return img


# ---------------------------------------------------------------------------
# 02 — проблема
# ---------------------------------------------------------------------------
def s02(painter=D._painter):
    img, _ = bg("Проблема", "Право есть у всех. Применить его — нет.", 2, painter=painter)
    d = painter(img)

    draw_fit(d, (110, 300),
             "Молодой взрослый сталкивается с конфликтом — и застревает: непонятно, что делать, "
             "к кому идти и что говорить. Это не пробел в законах, а пробел в навыке.",
             24, 600, SUBTEXT, 1180, 62, spacing=8, min_size=17)

    cards = [
        ("30 000 руб.", "потерян залог за квартиру",
         "человек не знал, что делать с актом и как зафиксировать состояние жилья", RED),
        ("3–5 часов", "на поиск ответа",
         "кодексы и статьи в интернете написаны для юристов и противоречат друг другу", GOLD_DARK),
        ("до 5 лет", "эмоционального осадка",
         "страх и ступор в момент конфликта — даже если право на стороне человека", SKY),
        ("от 3 000 руб.", "одна консультация юриста",
         "разовый совет без алгоритма и без подготовки к разговору", GREEN_DARK),
    ]
    for i, (v, t, s, c) in enumerate(cards):
        cx = 110 + (i % 2) * 625
        cy = 384 + (i // 2) * 224
        panel(img, (cx, cy, cx + 585, cy + 208), fill=WHITE)
        d = painter(img)
        d.rounded_rectangle((cx, cy, cx + 8, cy + 208), radius=4, fill=c)
        d.text((cx + 34, cy + 18), v, font=font(44, 900), fill=c)
        d.text((cx + 34, cy + 78), t, font=font(21, 900), fill=INK)
        draw_fit(d, (cx + 34, cy + 112), s, 17, 600, SUBTEXT, 515, 84, spacing=4, min_size=13)

    # мостик к слайду 3: как выглядит обычный путь против продукта
    panel(img, (110, 858, 1350, 946), fill=(44, 37, 32), shadow=False, radius=22)
    d = painter(img)
    d.text((138, 870), "СЕЙЧАС", font=font(13, 900), fill=MUTED)
    d.text((138, 890), "Google, 3–5 часов чтения, консультация за 3 000 руб. — и всё равно "
                       "непонятно, что делать", font=font(17, 700), fill=(205, 195, 184))
    d.text((138, 918), "ЛАПА ЗАКОНА", font=font(13, 900), fill=GOLD)
    d.text((276, 916), "5 минут на кейс, разбор, шаги 1-2-3 и шаблон обращения — "
                       "на следующий слайд", font=font(17, 800), fill=WHITE)

    panel(img, (1390, 300, 1810, 946), fill=(44, 37, 32))
    d = painter(img)
    d.text((1424, 324), "ПОЧЕМУ НЕ ПОМОГАЕТ", font=font(18, 900), fill=GOLD)
    d.text((1424, 352), "то, что уже есть", font=font(24, 900), fill=WHITE)
    items = [
        ("Google и статьи", "много текста, нет алгоритма"),
        ("КонсультантПлюс", "интерфейс для юриста, сухой язык"),
        ("Онлайн-курсы", "5–20 тыс. руб. и 40 часов, которые бросают"),
        ("ИИ-ассистенты", "могут выдумать несуществующую статью"),
    ]
    yy = 412
    for t, s in items:
        d.line([(1424, yy), (1776, yy)], fill=(70, 60, 52), width=2)
        d.text((1424, yy + 16), t, font=font(20, 900), fill=WHITE)
        draw_fit(d, (1424, yy + 48), s, 17, 600, (200, 190, 180), 350, 62, spacing=4, min_size=12)
        yy += 112
    d.rounded_rectangle((1424, 862, 1776, 920), radius=18, fill=(70, 60, 50))
    d.text((1444, 872), "Итог: информация есть,", font=font(16, 900), fill=GOLD_SOFT)
    d.text((1444, 894), "а навыка — нет", font=font(16, 900), fill=GOLD_SOFT)
    return img


# ---------------------------------------------------------------------------
# 03 — решение
# ---------------------------------------------------------------------------
def s03(painter=D._painter):
    img, _ = bg("Решение", "Пять минут в день вместо поиска и паники", 3, painter=painter)
    d = painter(img)

    draw_fit(d, (110, 288),
             "«Лапа Закона» — мобильное приложение: интерактивный кейс из реальной жизни, "
             "мгновенный разбор, пошаговый алгоритм и шаблон обращения — в одном экране.",
             24, 600, SUBTEXT, 1140, 66, spacing=8, min_size=16)

    cards = [
        ("01", "Коротко", "Один кейс — 3–5 минут. Не «сесть заниматься», а разобрать ситуацию по дороге."),
        ("02", "По делу", "После ответа — что делать по шагам и какая норма это подтверждает."),
        ("03", "По силам", "Сервер подбирает следующий кейс по ошибкам и приоритету темы, а не по порядку списка."),
        ("04", "С мотивацией", "XP, серии дней, жизни, лиги и мишка-наставник: возвращаться хочется."),
    ]
    y = 360
    for n, t, s in cards:
        panel(img, (110, y, 1210, y + 100), fill=WHITE)
        d = painter(img)
        numbered(img, 152, y + 50, n, r=22, fill=GOLD_SOFT, fg=GOLD_INK, size=16)
        d.text((196, y + 14), t, font=font(23, 900), fill=INK)
        draw_fit(d, (196, y + 48), s, 18, 600, SUBTEXT, 976, 44, spacing=4, min_size=13)
        y += 112

    # Сравнение «что дают аналоги — что есть у нас» (перенесено со слайда 6).
    # Слева перечислено то, чем пользуются сейчас, справа — чем это закрывает продукт.
    panel(img, (110, 806, 1350, 1006), fill=(44, 37, 32), shadow=False, radius=24)
    d = painter(img)
    d.text((140, 818), "ЧТО ЕСТЬ СЕЙЧАС", font=font(14, 900), fill=GOLD)
    D.arrow(d, (330, 830), (382, 830), color=GOLD, width=3, head=10)
    d.text((398, 818), "ЧТО ПОЯВЛЯЕТСЯ У НАС", font=font(14, 900), fill=GOLD)
    rows = [
        ("Google и КонсультантПлюс", "текст законов, поиск по статьям",
         "разбор ситуации по шагам и шаблон обращения"),
        ("Приложения-тренажёры", "тесты к экзамену на знание статей",
         "кейс из жизни: что делать в конкретной ситуации"),
        ("Онлайн-курсы", "видеокурс на 40 часов, который бросают",
         "кейс на 5 минут в день и детерминированный отбор"),
    ]
    yy = 852
    for left, what, ours in rows:
        d.text((140, yy), left, font=font(15, 900), fill=WHITE)
        draw_fit(d, (416, yy + 1), what, 14, 600, (185, 175, 165), 360, 40, spacing=2, min_size=11)
        D.arrow(d, (806, yy + 12), (828, yy + 12), color=GOLD, width=3, head=9)
        draw_fit(d, (840, yy), ours, 15, 800, GOLD_SOFT, 492, 42, spacing=2, min_size=11)
        yy += 50
    d.line([(140, 844), (1320, 844)], fill=(70, 60, 52), width=2)

    ui.paste_phone(img, ui.screen_case(), 1400, 268, 400, 700)
    return img


# ---------------------------------------------------------------------------
# 04 — как это работает
# ---------------------------------------------------------------------------
def s04(painter=D._painter):
    img, _ = bg("Как это работает", "Цикл: ответ, разбор, следующая карточка", 4, painter=painter)
    d = painter(img)

    steps = [
        ("01", "Кейс", "Ситуация из жизни: «вернуть залог», «проверка документов»", RED),
        ("02", "Решение", "3 варианта действий, подсказка доступна, но ответ не засчитают", GOLD_DARK),
        ("03", "Разбор", "Почему верно, шаги 1-2-3 и ссылка на норму РФ", GREEN_DARK),
        ("04", "Следующий кейс", "Движок обновляет приоритет темы и выбирает карточку", SKY),
    ]
    x = 110
    for i, (n, t, s, c) in enumerate(steps):
        panel(img, (x, 300, x + 386, 656), fill=WHITE)
        d = painter(img)
        d.rounded_rectangle((x, 300, x + 386, 310), radius=5, fill=c)
        numbered(img, x + 52, 372, n, r=28, fill=c, size=20)
        d.text((x + 92, 344), t, font=font(24, 900), fill=INK)
        draw_fit(d, (x + 32, 424), s, 20, 600, SUBTEXT, 322, 200, spacing=8, min_size=14)
        if i < 3:
            D.arrow(d, (x + 394, 478), (x + 428, 478), color=RULE_STRONG, width=5, head=13)
        x += 464

    panel(img, (110, 700, 1810, 946), fill=PAPER_SOFT, shadow=False)
    d = painter(img)
    d.text((146, 722), "ПОСЛЕ КАЖДОГО ОТВЕТА ПОЛЬЗОВАТЕЛЬ ПОЛУЧАЕТ", font=font(18, 900), fill=RED)
    cols = [
        ("Проверку по ключу", "вердикт выносит сервер, а не языковая модель"),
        ("Ссылку на норму", "72 проверенных источника с точным пунктом статьи"),
        ("Запись в модель знаний", "что уже освоено, а какая тема просела"),
        ("Награду", "XP, короны, серия дней и прогресс по темам"),
    ]
    for i, (t, s) in enumerate(cols):
        xx = 146 + i * 416
        d.text((xx, 766), t, font=font(22, 900), fill=INK)
        draw_fit(d, (xx, 806), s, 17, 600, SUBTEXT, 380, 110, spacing=6, min_size=12)
    return img


# ---------------------------------------------------------------------------
# 05 — аудитория
# ---------------------------------------------------------------------------
def s05(painter=D._painter):
    img, _ = bg("Целевая аудитория", "Кто платит и кто учится — разные люди", 5, painter=painter)
    d = painter(img)

    cols = [
        ("B2C · ядро", "18–25 лет",
         "Студенты и молодые специалисты: съёмное жильё, первая работа, покупки, споры с сервисами.",
         "20 млн", "человек — оценочно (Росстат)", "200–300 руб./мес",
         "Цель беты: 1 платящий из 10 активных", RED),
        ("B2C · семья", "10–18 лет",
         "Подростки и родители: олимпиады по праву, бытовые ситуации, основы безопасности.",
         "школы и семьи", "платит родитель", "подписка на семью",
         "Цель: 3–5 школ на пилоте в год", GOLD_DARK),
        ("B2B / B2G", "организации",
         "Вузы, колледжи, центры молодёжной политики и компании с клиентским персоналом.",
         "30 тыс.", "организаций — оценочно", "120–300 тыс. руб./год",
         "Цель: 2–3 вуза в первом полугодии", SKY),
    ]
    x = 110
    for kicker, who, desc, big, small, price, goal, c in cols:
        panel(img, (x, 288, x + 540, 776), fill=WHITE)
        d = painter(img)
        d.rounded_rectangle((x, 288, x + 540, 298), radius=5, fill=c)
        d.text((x + 34, 320), kicker.upper(), font=font(19, 900), fill=c)
        d.text((x + 34, 350), who, font=font(34, 900), fill=INK)
        draw_fit(d, (x + 34, 404), desc, 19, 600, SUBTEXT, 470, 96, spacing=6, min_size=14)
        v_size = 40 if len(big) < 10 else 30
        d.text((x + 34, 512), big, font=font(v_size, 900), fill=INK)
        draw_fit(d, (x + 34, 512 + v_size + 10), small, 16, 700, MUTED, 460, 44, spacing=2, min_size=12)
        d.line([(x + 34, 610), (x + 506, 610)], fill=RULE, width=2)
        d.text((x + 34, 626), "Модель", font=font(15, 900), fill=MUTED)
        d.text((x + 34, 650), price, font=font(21, 900), fill=c)
        d.rounded_rectangle((x + 26, 696, x + 514, 760), radius=18, fill=PAPER_SOFT)
        draw_fit(d, (x + 46, 708), goal, 18, 900, c, 442, 44, spacing=2, min_size=13)
        x += 570

    panel(img, (110, 806, 1810, 942), fill=(44, 37, 32), shadow=False)
    d = painter(img)
    d.text((146, 826), "Сценарий покупки", font=font(21, 900), fill=GOLD)
    d.text((146, 862), "B2C: сам покупает подписку после первой сэкономленной консультации юриста",
           font=font(19, 600), fill=WHITE)
    d.text((146, 894), "B2B: HR или декан покупает доступ на группу после пилота на 20 сотрудниках",
           font=font(19, 600), fill=WHITE)
    return img


# ---------------------------------------------------------------------------
# 06 — аналоги
# ---------------------------------------------------------------------------
def s06(painter=D._painter):
    img, _ = bg("Рынок · продолжение слайда 3", "Аналоги закрывают знание, а не навык", 6,
                painter=painter)
    d = painter(img)

    headers = ["", "Приложения-\nтренажёры", "Консультант-\nПлюс", "Онлайн-\nкурсы", "Лапа Закона"]
    rows = [
        ("Цена", "0–499 / мес", "от 10 тыс. / год", "5 000–20 000", "200–300 / мес"),
        ("Формат", "тесты к экзамену", "база законов", "видеокурс 40 ч", "кейс на 5 минут"),
        ("Практика", "нет", "нет", "мало, без симуляции", "ядро продукта"),
        ("Алгоритм действий", "нет", "нет", "нет", "шаг 1-2-3 + шаблон"),
        ("Отбор под слабую тему", "нет", "нет", "нет", "детерминированный"),
        ("Ссылка на норму", "иногда", "да, для юриста", "нет", "в каждом разборе"),
    ]
    x0, y0 = 110, 286
    colw = [300, 320, 340, 300, 440]
    rowh = 80

    cx = x0
    for i, (h, cw) in enumerate(zip(headers, colw)):
        if i == 4:
            d.rounded_rectangle((cx, y0 - 14, cx + cw - 10, y0 + 108), radius=20,
                                fill=GOLD_SOFT, outline=GOLD_DARK, width=2)
            d.text((cx + 22, y0 + 16), h, font=font(19, 900), fill=RED)
            d.text((cx + 22, y0 + 66), "наш продукт", font=font(15, 800), fill=GOLD_INK)
        else:
            draw_fit(d, (cx + 22, y0 + 16), h, 19, 900, SUBTEXT, cw - 46, 70, spacing=2, min_size=14)
        cx += cw

    y = y0 + 118
    for row in rows:
        cx = x0
        for i, (cell, cw) in enumerate(zip(row, colw)):
            if i == 4:
                d.rounded_rectangle((cx, y - 10, cx + cw - 10, y + rowh - 26), radius=16, fill=(255, 251, 235))
            if i == 0:
                d.text((cx + 22, y + 4), cell, font=font(20, 900), fill=INK)
            else:
                col = GREEN_DARK if (i == 4 and cell not in ("нет", "мало, без симуляции")) else (
                    RED if cell == "нет" else SUBTEXT)
                draw_fit(d, (cx + 22, y + 2), cell, 19, 900 if i == 4 else 700, col, cw - 48, 56,
                         spacing=2, min_size=12)
            cx += cw
        d.line([(x0, y + rowh - 28), (x0 + sum(colw) - 20, y + rowh - 28)], fill=RULE, width=2)
        y += rowh

    # Вместо повторного «чем мы отличаемся» (оно уже на слайде 3) — выводим
    # таблицу обратно к проблеме со слайда 2 и к решению со слайда 3.
    panel(img, (110, 846, 1810, 944), fill=(44, 37, 32), shadow=False, radius=22)
    d = painter(img)
    d.text((140, 856), "КАК ЭТО СВЯЗАНО", font=font(13, 900), fill=GOLD)
    cols = [
        ("Слайд 2 · проблема", "у аналогов нет шага «что делать» — отсюда 3–5 часов поиска"),
        ("Слайд 3 · решение", "разбор по шагам, шаблон обращения и отбор под слабую тему"),
        ("Слайд 6 · рынок", "ни один из трёх аналогов не закрывает весь путь целиком"),
    ]
    x = 140
    for i, (h, body) in enumerate(cols):
        d.text((x, 876), h, font=font(14, 900), fill=WHITE)
        draw_fit(d, (x, 898), body, 14, 600, (200, 190, 180), 500, 40, spacing=2, min_size=11)
        if i < 2:
            d.line([(x + 530, 872), (x + 530, 934)], fill=(70, 60, 52), width=2)
        x += 556
    return img


# ---------------------------------------------------------------------------
# 07 — архитектура
# ---------------------------------------------------------------------------
def s07(painter=D._painter):
    img, _ = bg("Архитектура", "Один backend, один движок, один источник правды", 7,
                title_size=46, title_max_h=80, painter=painter)
    d = painter(img)

    box(d, (96, 300, 384, 396), "Мобильное приложение", "Expo · React Native · iOS/Android",
        fill=WHITE, outline=RULE_STRONG, size=20, sub_size=14)
    box(d, (96, 424, 384, 520), "Веб-админка", "контент и юрпроверка",
        fill=WHITE, outline=RULE_STRONG, size=20, sub_size=14)
    box(d, (96, 690, 384, 806), "Контент-пак", "themes.json · validate()",
        fill=GOLD_SOFT, outline=GOLD_DARK, size=19, sub_size=13)

    panel(img, (520, 292, 1330, 880), fill=(44, 37, 32), shadow=True, radius=32)
    d = painter(img)
    d.text((556, 316), "FASTAPI · МОДУЛЬНЫЙ МОНОЛИТ", font=font(20, 900), fill=GOLD)
    d.text((556, 348), "12 доменных модулей, 48 HTTP-ручек", font=font(22, 800), fill=WHITE)

    mods = ["auth", "user", "adaptive", "gamification", "payments", "notifications",
            "mascot", "admin", "analytics", "progress"]
    x, y = 556, 396
    for m in mods:
        w = font(17, 800).getlength(m) + 30
        d.rounded_rectangle((x, y, x + w, y + 40), radius=20, fill=(64, 55, 46),
                            outline=(96, 83, 70), width=2)
        d.text((x + 15, y + 10), m, font=font(17, 800), fill=(228, 219, 207))
        x += w + 12
        if x > 1240:
            x, y = 556, y + 52

    d.rounded_rectangle((556, 512, 1294, 672), radius=24, fill=(255, 253, 249))
    d.text((580, 530), "ADAPTIVE ENGINE — ДЕТЕРМИНИРОВАННЫЙ", font=font(17, 900), fill=RED)
    d.text((580, 558), "окно 5 ответов · приоритет темы · ротация · карточка", font=font(20, 800), fill=INK)
    d.text((580, 594), "Без нейросетей: вердикт = сверка option_id с ключом.", font=font(17, 600), fill=SUBTEXT)
    d.rounded_rectangle((580, 626, 760, 656), radius=15, fill=GREEN_SOFT)
    d.text((596, 632), "объяснимо и проверяемо", font=font(15, 900), fill=GREEN_DARK)

    box(d, (556, 700, 740, 800), "PostgreSQL", "состояние, попытки, XP",
        fill=(255, 253, 249), outline=RULE_STRONG, size=18, sub_size=12)
    box(d, (760, 700, 944, 800), "Redis", "кэш, rate-limit",
        fill=(255, 253, 249), outline=RULE_STRONG, size=18, sub_size=12)
    box(d, (964, 700, 1148, 800), "Alembic", "26 миграций",
        fill=(255, 253, 249), outline=RULE_STRONG, size=18, sub_size=12)
    box(d, (1168, 700, 1294, 800), "Sentry", "ошибки",
        fill=(255, 253, 249), outline=RULE_STRONG, size=17, sub_size=12)

    for i, (t, s) in enumerate([("ЮKassa", "платежи"), ("Expo Push", "уведомления"), ("Resend", "письма")]):
        yy = 316 + i * 120
        D.arrow(d, (1338, yy + 48), (1462, yy + 48), color=RULE_STRONG, width=3, head=12)
        box(d, (1470, yy, 1810, yy + 96), t, s, fill=WHITE, outline=RULE_STRONG, size=21, sub_size=15)
    D.arrow(d, (1338, 756), (1462, 756), color=RULE_STRONG, width=3, head=12)
    box(d, (1470, 700, 1810, 812), "Docker Compose / облако", "развёртывание одной командой",
        fill=PAPER_SOFT, outline=RULE_STRONG, size=19, sub_size=14)

    # Коридор между карточками клиентов и бэкендом — 118 px (398…516).
    # Подписи в одну строку кеглем 11, чтобы ничего не обрезалось по краям.
    D.arrow(d, (398, 338), (512, 338), color=INK, width=4, head=14)
    D.arrow(d, (398, 362), (512, 362), color=RULE_STRONG, width=3, head=12)
    D.arrow(d, (398, 466), (512, 466), color=INK, width=4, head=14)
    D.arrow(d, (398, 742), (512, 742), color=GOLD_DARK, width=4, head=14)

    d.text((455, 310), "HTTPS + JWT", font=font(11, 800), fill=SUBTEXT, anchor="ma")
    d.text((455, 372), "ответ без ключа", font=font(11, 700), fill=MUTED, anchor="ma")
    d.text((455, 480), "админ-токен", font=font(11, 800), fill=SUBTEXT, anchor="ma")
    d.text((455, 712), "импорт", font=font(11, 800), fill=GOLD_INK, anchor="ma")

    draw_fit(d, (96, 912),
             "Правило проекта: контент версионируется целиком, а клиент ничего не считает сам — "
             "ни результат урока, ни остаток жизней, ни следующий кейс.",
             18, 700, SUBTEXT, 1720, 48, spacing=2, min_size=14)
    return img



# ---------------------------------------------------------------------------
# 07б — ER-диаграмма
# ---------------------------------------------------------------------------
ER_MODULES = [
    ("Auth · 4", [
        ("users", "id PK · email · хэш пароля\nxp · уровень · серия · гемы\nжизни · лига · цель дня", True),
        ("refresh_tokens", "id PK · user_id FK · срок", False),
        ("user_achievements", "id PK · user_id FK · ключ", False),
        ("password_reset_tokens", "id PK · user_id FK", False),
    ], RED),
    ("Adaptive · 5", [
        ("adaptive_states", "user_id PK/FK · seq · окно", False),
        ("adaptive_attempts", "id «a{seq}» · user_id FK\nitem_id · status · counted", False),
        ("adaptive_observations", "id PK · user_id FK · topic_id\ncorrect · voided", False),
        ("adaptive_seen_families", "user_id + family_id (unq)", False),
        ("adaptive_topic_priorities", "user_id + topic_id (unq)\nneed · priority", False),
    ], GOLD_DARK),
    ("Геймификация · 2", [
        ("daily_xp", "user_id FK · дата · xp", False),
        ("user_mascot_state", "user_id FK · настроение\nlast_phrase_id FK", False),
    ], GREEN_DARK),
    ("Деньги и уведомления · 8", [
        ("subscriptions", "user_id FK · план · статус", False),
        ("payment_history", "user_id FK · сумма · статус", False),
        ("notifications", "user_id FK · тип · прочитано", False),
        ("push_tokens", "user_id FK · токен (unq)", False),
        ("notification_settings", "user_id FK (unq)", False),
        ("notification_deliveries", "user_id FK · канал", False),
        ("mascot_phrases", "id PK · триггер · вес", False),
        ("user_shown_phrases", "user_id FK · phrase_id FK", False),
    ], SKY),
]


def er_table(d, x, y, w, name, fields, root=False):
    """Карточка таблицы: имя + поля. Возвращает высоту."""
    from deck import font as F
    lines = fields.split("\n")
    fh = 19
    h = 46 + len(lines) * fh + 8
    fill = (44, 37, 32) if root else WHITE
    d.rounded_rectangle((x, y, x + w, y + h), radius=14, fill=fill,
                        outline=GOLD_DARK if root else RULE_STRONG, width=2)
    d.text((x + 14, y + 9), name, font=F(17, 900), fill=GOLD if root else INK)
    for i, ln in enumerate(lines):
        d.text((x + 14, y + 36 + i * fh), ln, font=F(13, 600),
               fill=(214, 205, 195) if root else MUTED)
    return h


def s07b(painter=D._painter):
    img, _ = bg("Данные", "19 таблиц и один корень — пользователь", "07б", title_size=46,
                title_max_h=70, painter=painter)
    d = painter(img)

    draw_fit(d, (110, 226),
             "Схема ровно такая, как в коде: все пользовательские таблицы висят на users "
             "с ON DELETE CASCADE, а контент в базу не копируется — он приходит файлом-пакетом.",
             21, 600, SUBTEXT, 1600, 44, spacing=6, min_size=15)

    left_x, right_x = 110, 1010
    top = 300
    gap = 22
    widths = (860, 800)

    # левая колонка: корень и адаптивный движок
    y = top
    h = er_table(d, left_x, y, widths[0], "users — корень дерева владения",
                 "id PK · email (unique) · username · hashed_password · is_active\n"
                 "xp · level · streak · last_active_day · gems · lives · lives_updated_at\n"
                 "name · league · daily_goal · onboarded · bear_mood · bear_hunger · bear_outfit (JSON)",
                 root=True)
    y += h + gap

    mod = ER_MODULES[1]
    d.text((left_x, y), mod[0].upper(), font=font(15, 900), fill=mod[2])
    d.line([(left_x + 130, y + 11), (left_x + widths[0] - 40, y + 11)], fill=RULE, width=2)
    y += 30
    for i, (name, fields, _) in enumerate(mod[1]):
        cx = left_x + (i % 2) * 436
        if i % 2 == 0 and i:
            y += 96 + gap // 2
        h = er_table(d, cx, y, 424, name, fields)
    y += 96 + gap + 10

    mod = ER_MODULES[2]
    d.text((left_x, y), mod[0].upper(), font=font(15, 900), fill=mod[2])
    d.line([(left_x + 160, y + 11), (left_x + widths[0] - 40, y + 11)], fill=RULE, width=2)
    y += 30
    for i, (name, fields, _) in enumerate(mod[1]):
        er_table(d, left_x + i * 436, y, 424, name, fields)

    # правая колонка: auth-служебные и деньги/уведомления
    y = top
    mod = ER_MODULES[0]
    d.text((right_x, y), "AUTH · СЛУЖЕБНЫЕ", font=font(15, 900), fill=mod[2])
    d.line([(right_x + 160, y + 11), (right_x + widths[1] - 40, y + 11)], fill=RULE, width=2)
    y += 30
    for i, (name, fields, _) in enumerate(mod[1][1:]):
        h = er_table(d, right_x + (i % 2) * 404, y, 392, name, fields)
        if i % 2 == 1:
            y += h + 12
    y += 96 + gap

    mod = ER_MODULES[3]
    d.text((right_x, y), mod[0].upper(), font=font(15, 900), fill=mod[2])
    d.line([(right_x + 262, y + 11), (right_x + widths[1] - 40, y + 11)], fill=RULE, width=2)
    y += 30
    for i, (name, fields, _) in enumerate(mod[1]):
        er_table(d, right_x + (i % 2) * 404, y, 392, name, fields)
        if i % 2 == 1:
            y += 84 + 12

    # связи
    d.line([(110, 924), (1810, 924)], fill=RULE, width=2)
    d.text((110, 934), "19 таблиц · 18 внешних ключей на users · CASCADE",
           font=font(15, 800), fill=MUTED)
    d.text((1810, 934), "Контента в базе нет: 6 тем · 30 уроков · 90 карточек лежат в themes.json",
           font=font(15, 800), fill=MUTED, anchor="ra")
    return img


# ---------------------------------------------------------------------------
# 07в — Swagger
# ---------------------------------------------------------------------------
SWAGGER = [
    ("adaptive", RED, [
        ("GET", "/adaptive/next"), ("POST", "/adaptive/attempts"),
        ("POST", "/adaptive/attempts/{attempt_id}/actions"), ("GET", "/adaptive/overview"),
        ("GET", "/adaptive/lessons/{lesson_id}"), ("GET", "/adaptive"),
    ]),
    ("auth", GOLD_DARK, [
        ("POST", "/auth/register"), ("POST", "/auth/login"), ("POST", "/auth/refresh"),
        ("POST", "/auth/logout"), ("GET", "/auth/me"), ("POST", "/auth/forgot-password"),
        ("POST", "/auth/reset-password"),
    ]),
    ("gamification", GREEN_DARK, [
        ("GET", "/gamification/me"), ("POST", "/gamification/add-xp"),
        ("GET", "/gamification/achievements"), ("GET", "/gamification/daily-goal"),
        ("GET", "/gamification/leaderboard"), ("POST", "/gamification/shop/purchase"),
        ("POST", "/gamification/lives/regenerate"),
    ]),
    ("user", SKY, [
        ("GET", "/user/me"), ("PATCH", "/user/me"), ("POST", "/user/onboard"),
        ("POST", "/user/bear/pet"), ("DELETE", "/user/me"),
    ]),
    ("notifications", GOLD_DARK, [
        ("GET", "/notifications"), ("POST", "/notifications/push-token"),
        ("GET", "/notifications/settings"), ("PATCH", "/notifications/settings"),
        ("POST", "/notifications/test"),
    ]),
    ("payments", RED, [
        ("GET", "/payments/subscriptions"), ("GET", "/payments/premium-status"),
        ("POST", "/payments/create-payment"), ("POST", "/payments/webhook"),
    ]),
    ("mascot", GREEN_DARK, [
        ("GET", "/mascot/phrases"), ("GET", "/mascot/phrase/{trigger}"),
        ("GET", "/mascot/pet-count"), ("POST", "/mascot/pet"),
    ]),
    ("admin", GOLD_DARK, [
        ("GET", "/admin/content/pack"), ("POST", "/admin/content/pack/validate"),
        ("GET", "/admin/content/status"), ("GET", "/admin/ui"),
        ("POST", "/admin/content/validate/case"), ("POST", "/admin/content/validate/lesson"),
        ("GET", "/admin/content/pack/structure"), ("GET", "/admin/content/pack/{lesson_id}"),
    ]),
    ("analytics · health", MUTED, [
        ("POST", "/analytics/track"), ("GET", "/health"),
    ]),
]

METHOD_COLOR = {"GET": SKY, "POST": GREEN_DARK, "PATCH": GOLD_DARK, "DELETE": RED}


def s07c(painter=D._painter):
    img, _ = bg("API", "48 ручек API — 9 групп, одна схема OpenAPI", "07в", title_size=54,
                painter=painter)
    d = painter(img)

    draw_fit(d, (110, 262),
             "Документация генерируется из кода: FastAPI отдаёт OpenAPI-схему, а Swagger UI "
             "доступен по /docs. Ниже — все 48 ручек по тегам, как их видно в интерфейсе.",
             22, 600, SUBTEXT, 1220, 46, spacing=6, min_size=15)

    # ---- макет окна Swagger ----
    panel(img, (110, 330, 1400, 984), fill=WHITE, radius=18, shadow=True)
    d = painter(img)
    d.rounded_rectangle((110, 330, 1400, 372), radius=18, fill=(59, 65, 74))
    d.rounded_rectangle((110, 352, 1400, 372), radius=0, fill=(59, 65, 74))
    for i, c in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))):
        d.ellipse((132 + i * 24, 342, 148 + i * 24, 360), fill=c)
    d.text((220, 340), "http://localhost:8000/docs", font=font(15, 700), fill=(230, 230, 230))

    d.rounded_rectangle((110, 372, 1400, 430), radius=0, fill=(250, 250, 250))
    d.text((134, 382), "LexBear API", font=font(24, 900), fill=(59, 65, 74))
    d.text((300, 392), "0.1.0  ·  OAS 3.1", font=font(15, 700), fill=MUTED)
    d.rounded_rectangle((1160, 384, 1268, 416), radius=6, fill=(73, 204, 144))
    d.text((1178, 391), "Authorize", font=font(15, 800), fill=WHITE)
    d.text((1284, 392), "/openapi.json", font=font(15, 700), fill=SKY)

    # ---- группы ручек: три колонки, высота карточки считается по числу ручек ----
    ROW = 23
    HEAD = 26
    GAP = 10
    col_w = 396
    max_y = 966
    cols = [[], [], []]
    heights = [0, 0, 0]
    for name, color, routes in SWAGGER:
        h = HEAD + len(routes) * ROW + 6
        for ci in range(3):
            extra = GAP if cols[ci] else 0
            if 444 + heights[ci] + extra + h <= max_y:
                cols[ci].append((name, color, routes, h))
                heights[ci] += extra + h
                break
        else:
            # не влезло ни в одну колонку — дописываем в самую короткую
            ci = heights.index(min(heights))
            cols[ci].append((name, color, routes, h))
            heights[ci] += (GAP if len(cols[ci]) > 1 else 0) + h

    for ci, col in enumerate(cols):
        x = 130 + ci * (col_w + 12)
        y = 444
        for name, color, routes, h in col:
            d.rounded_rectangle((x, y, x + col_w, y + h - 6), radius=8, fill=(247, 247, 247),
                                outline=(228, 228, 228), width=1)
            d.text((x + 12, y + 4), name, font=font(17, 900), fill=color)
            d.line([(x + 12, y + HEAD - 2), (x + col_w - 12, y + HEAD - 2)],
                   fill=(228, 228, 228), width=1)
            yy = y + HEAD + 2
            for meth, path in routes:
                mc = METHOD_COLOR[meth]
                bw = 10 + font(11, 900).getlength(meth)
                d.rounded_rectangle((x + 12, yy, x + 12 + bw, yy + 18), radius=4, fill=mc)
                d.text((x + 12 + (bw - font(11, 900).getlength(meth)) / 2, yy + 2), meth,
                       font=font(11, 900), fill=WHITE)
                draw_fit(d, (x + 12 + bw + 10, yy + 2), path, 13, 600, (59, 65, 74),
                         col_w - bw - 40, 18, spacing=2, min_size=9)
                yy += ROW
            y += h + GAP

    # ---- правая панель ----
    panel(img, (1430, 330, 1810, 984), fill=(44, 37, 32), shadow=False, radius=18)
    d = painter(img)
    d.text((1454, 348), "ЧТО ЭТО ДАЁТ", font=font(14, 900), fill=GOLD)
    notes = [
        ("Схема не расходится с кодом", "OpenAPI собирается из тех же обработчиков"),
        ("Клиент знает контракт", "типы ответов и ошибок описаны явно"),
        ("Админка отдельно", "8 ручек доступны только с админ-токеном"),
        ("Отладка без клиента", "любую ручку можно вызвать прямо в браузере"),
    ]
    yy = 386
    for t, sub in notes:
        d.ellipse((1454, yy + 5, 1466, yy + 17), fill=GOLD_DARK)
        tt = draw_fit(d, (1476, yy), t, 15, 900, WHITE, 310, 40, spacing=2, min_size=12)
        yy = draw_fit(d, (1476, tt + 2), sub, 13, 600, (200, 190, 180), 310, 52,
                      spacing=2, min_size=10) + 18

    counts = [("48", "ручек всего"), ("9", "групп по тегам"), ("1", "схема OpenAPI")]
    for i, (v, l) in enumerate(counts):
        yy2 = 744 + i * 62
        d.text((1454, yy2), v, font=font(30, 900), fill=GOLD_SOFT)
        d.text((1510, yy2 + 12), l, font=font(14, 700), fill=(200, 190, 180))

    d.rounded_rectangle((1454, 906, 1786, 956), radius=14, fill=(70, 60, 50))
    d.text((1470, 918), "Документация — из кода, не из Word", font=font(14, 900),
           fill=GOLD_SOFT)
    return img


# ---------------------------------------------------------------------------
# 08 — движок
# ---------------------------------------------------------------------------
def s08(painter=D._painter):
    img, _ = bg("Ядро", "Почему приложение показывает именно этот кейс", 8, painter=painter)
    d = painter(img)

    draw_fit(d, (110, 292),
             "Детерминированные правила, а не «ИИ решил». Одинаковое состояние пользователя "
             "всегда даёт одинаковый следующий кейс — это проверяется тестом на случайных сценариях.",
             23, 600, SUBTEXT, 1180, 76, spacing=6, min_size=15)

    panel(img, (110, 380, 890, 560), fill=(44, 37, 32))
    d = painter(img)
    d.text((146, 404), "ПРИОРИТЕТ ТЕМЫ", font=font(18, 900), fill=GOLD)
    d.text((146, 436), "need  =  (2 + ошибки) / (4 + ответы в окне)", font=font(23, 900), fill=WHITE)
    d.text((146, 478), "priority  =  need  ×  вес темы / 100", font=font(23, 900), fill=WHITE)
    draw_fit(d, (146, 520), "сглаживание 2/4: тема без данных даёт 50%, а не 0 и не 100%",
             17, 600, (200, 190, 180), 720, 30, spacing=2, min_size=13)

    steps = ["Свежие кейсы:\nсемья не показана", "Сортировка:\nприоритет, новизна",
             "Ротация:\nне 3 раза подряд", "Карточка\nбез ключа ответа"]
    x = 930
    for i, s in enumerate(steps):
        panel(img, (x, 396, x + 200, 540), fill=WHITE)
        d = painter(img)
        d.text((x + 20, 410), str(i + 1), font=font(32, 900), fill=GOLD)
        draw_fit(d, (x + 20, 458), s, 17, 700, INK, 160, 70, spacing=4, min_size=12)
        if i < 3:
            D.arrow(d, (x + 204, 468), (x + 224, 468), color=RULE_STRONG, width=4, head=10)
        x += 228

    panel(img, (110, 596, 890, 934), fill=WHITE)
    d = painter(img)
    d.text((146, 620), "ЧТО СЧИТАЕТСЯ ОТВЕТОМ", font=font(18, 900), fill=RED)
    pairs = [("Засчитано", "новый кейс темы, ответ без подсказки", GREEN_DARK, GREEN_SOFT),
             ("Не засчитано", "повтор, разбор, пропуск, подсказка, старая семья", RED, RED_SOFT)]
    for i, (t, s, col, bgc) in enumerate(pairs):
        yy = 660 + i * 128
        d.rounded_rectangle((146, yy, 854, yy + 112), radius=18, fill=bgc)
        d.text((172, yy + 18), t, font=font(23, 900), fill=col)
        draw_fit(d, (172, yy + 58), s, 18, 600, SUBTEXT, 650, 42, spacing=2, min_size=13)

    panel(img, (930, 596, 1810, 934), fill=PAPER_SOFT, shadow=False)
    d = painter(img)
    d.text((966, 620), "ПОЧЕМУ ЭТО ВАЖНО", font=font(18, 900), fill=GOLD_INK)
    txt = [
        "Каждый ответ можно перепроверить по журналу: что показали, что выбрали, почему зачли.",
        "Приоритет темы — это «польза практики», а не «процент знаний»; в интерфейсе так и подписано.",
        "Спорное наблюдение не удаляется, а помечается voided: история не переписывается.",
        "Клиент не может назначить себе засчитанную попытку: это закрыто на уровне API.",
    ]
    yy = 660
    for line in txt:
        d.ellipse((966, yy + 9, 978, yy + 21), fill=GOLD_DARK)
        yy = draw_fit(d, (992, yy), line, 20, 600, INK, 780, 74, spacing=4, min_size=14) + 20
    return img


# ---------------------------------------------------------------------------
# 09 — контент
# ---------------------------------------------------------------------------
def s09(painter=D._painter):
    img, _ = bg("Контент", "Норму проверяет человек, а не генератор текста", 9, painter=painter)
    d = painter(img)

    draw_fit(d, (110, 292),
             "Все кейсы лежат в одном версионируемом пакете. Карточка попадает к пользователю только "
             "с подписью и датой проверки — так мы закрываем главный риск продукта: неверную норму.",
             23, 600, SUBTEXT, 1280, 76, spacing=6, min_size=15)

    stages = [("Черновик", "DRAFT", MUTED), ("Проверка", "REVIEW", GOLD_DARK),
              ("Валидация", "GATE", SKY), ("Опубликовано", "APPROVED", GREEN_DARK)]
    x = 110
    for i, (t, s, c) in enumerate(stages):
        d.rounded_rectangle((x, 388, x + 340, 500), radius=22, fill=WHITE, outline=RULE_STRONG, width=3)
        d.rounded_rectangle((x, 388, x + 340, 396), radius=4, fill=c)
        d.text((x + 26, 410), t, font=font(25, 900), fill=INK)
        d.text((x + 26, 452), s, font=font(16, 900), fill=c)
        if i < 3:
            D.arrow(d, (x + 348, 444), (x + 400, 444), color=RULE_STRONG, width=4, head=12)
        x += 418

    panel(img, (110, 548, 890, 934), fill=WHITE)
    d = painter(img)
    d.text((146, 572), "ПАКЕТ «MVP 1.0»", font=font(18, 900), fill=RED)
    for i, (v, l) in enumerate([("6", "тем"), ("30", "уроков"), ("90", "карточек"), ("72", "нормы")]):
        xx = 146 + i * 180
        d.text((xx, 606), v, font=font(56, 900), fill=INK)
        d.text((xx, 676), l, font=font(18, 700), fill=MUTED)
    d.line([(146, 726), (854, 726)], fill=RULE, width=2)
    gates = [("Проверка в коде", "статус «опубликован» не встанет без подписи и даты"),
             ("Проверка при выдаче", "карточка и её урок должны быть действующими"),
             ("Отзыв карточки", "снятую карточку нельзя засчитать в попытке")]
    for i, (t, s) in enumerate(gates):
        yy = 750 + i * 56
        d.ellipse((146, yy + 8, 162, yy + 24), fill=GREEN)
        d.text((176, yy), t, font=font(19, 900), fill=INK)
        tw = font(19, 900).getlength(t)
        draw_fit(d, (176 + tw + 14, yy + 2), s, 16, 600, SUBTEXT, 850 - (176 + tw + 14), 26,
                 spacing=2, min_size=11)

    panel(img, (930, 548, 1810, 934), fill=(44, 37, 32), shadow=False)
    d = painter(img)
    d.text((966, 572), "СТАТУС НА СЕГОДНЯ", font=font(18, 900), fill=GOLD)
    d.text((966, 604), "Пакет «MVP 1.0» выпущен", font=font(22, 900), fill=WHITE)
    d.text((966, 638), "без внешней юридической экспертизы", font=font(22, 900), fill=WHITE)
    draw_fit(d, (966, 686),
             "Так решил владелец продукта, и это честно написано в карточках "
             "(owner-approval-no-legal-review) и видно в приложении. Цифры и статьи сверены с "
             "кодексами, но заключение профильных юристов ещё впереди: 150 000 руб. на экспертизу "
             "30 уроков и 90 карточек заложены в смету и стоят первым шагом после MVP.",
             19, 600, (205, 195, 184), 792, 150, spacing=6, min_size=14)
    d.rounded_rectangle((966, 856, 1774, 906), radius=24, fill=(70, 60, 50))
    d.rounded_rectangle((980, 870, 992, 882), radius=6, fill=GOLD)
    d.text((1006, 866), "Проверка контента — процесс, а не обещание", font=font(18, 900),
           fill=GOLD_SOFT)
    return img


# ---------------------------------------------------------------------------
# 10 — MVP
# ---------------------------------------------------------------------------
def s10(painter=D._painter):
    img, _ = bg("MVP", "Четыре экрана, которые уже работают", 10, painter=painter)
    d = painter(img)

    d.text((110, 282), "Не макеты: рабочий клиент на Expo, сервер на FastAPI, база с миграциями и админка контента.",
           font=font(21, 700), fill=SUBTEXT)

    screens = [(ui.screen_case, "Кейс", "ситуация, три варианта, подсказка"),
               (ui.screen_verdict, "Разбор", "вердикт сервера, шаги и ссылки на нормы"),
               (ui.screen_progress, "Прогресс", "цель дня и приоритет шести тем"),
               (ui.screen_lesson, "Урок", "теория 1–3 карточки и проверка")]
    x = 110
    for fn, title, cap in screens:
        ui.paste_phone(img, fn(), x, 330, 320, 545)
        d = painter(img)
        d.text((x + 8, 894), title, font=font(21, 900), fill=INK)
        draw_fit(d, (x + 8, 926), cap, 14, 700, SUBTEXT, 296, 40, spacing=2, min_size=11)
        x += 352

    panel(img, (1560, 326, 1810, 720), fill=WHITE)
    d = painter(img)
    d.text((1584, 346), "ГОТОВО", font=font(15, 900), fill=GREEN_DARK)
    yy = 376
    for t in ["Регистрация и вход", "Сброс пароля", "Онбординг", "Уроки и кейсы",
              "Движок отбора", "XP, серии, жизни", "Маскот 26 слоёв"]:
        d.ellipse((1584, yy + 6, 1596, yy + 18), fill=GREEN)
        lines = wrap(t, font(15, 700), 186)
        for ln in lines:
            d.text((1608, yy), ln, font=font(15, 700), fill=INK)
            yy += 20
        yy += 6

    panel(img, (1560, 736, 1810, 1002), fill=RED_SOFT)
    d = painter(img)
    d.text((1584, 754), "ДАЛЬШЕ", font=font(15, 900), fill=RED)
    yy = 784
    for t in ["Юрпроверка контента", "Бета 10–20 человек", "Платежи: ЮKassa",
              "Push-напоминания", "Регистрация ПО"]:
        d.ellipse((1584, yy + 6, 1596, yy + 18), fill=RED)
        for ln in wrap(t, font(15, 700), 186):
            d.text((1608, yy), ln, font=font(15, 700), fill=INK)
            yy += 20
        yy += 8
    return img


# ---------------------------------------------------------------------------
# 11 — состояние репозитория
# ---------------------------------------------------------------------------
def s11(painter=D._painter):
    img, _ = bg("Состояние", "Что уже в репозитории", 11, painter=painter)
    d = painter(img)

    d.text((110, 282), "Проект — не презентация идеи: это монорепозиторий с кодом, тестами и документацией.",
           font=font(21, 700), fill=SUBTEXT)

    stats = [("48", "HTTP-ручек API"), ("12", "доменных модулей"), ("26", "миграций Alembic"),
             ("175", "автотестов"), ("17", "экранов приложения"), ("72", "правовые нормы"),
             ("30", "уроков и 90 карточек"), ("26 070", "строк кода")]
    for i, (v, l) in enumerate(stats):
        cx = 110 + (i % 4) * 430
        cy = 350 + (i // 4) * 214
        panel(img, (cx, cy, cx + 400, cy + 190), fill=WHITE)
        d = painter(img)
        d.text((cx + 34, cy + 26), v, font=font(62, 900), fill=RED if i % 2 == 0 else INK)
        draw_fit(d, (cx + 34, cy + 120), l, 20, 700, SUBTEXT, 330, 50, spacing=2, min_size=13)

    panel(img, (110, 786, 1810, 946), fill=(44, 37, 32), shadow=False)
    d = painter(img)
    rows = [("Backend", "FastAPI · SQLAlchemy 2 async · PostgreSQL · Redis · Alembic · Docker Compose"),
            ("Mobile", "Expo 54 · React Native 0.81 · React Navigation · TanStack Query · Zustand · Reanimated"),
            ("Процесс", "CI: lint + тесты + security · Docker Compose поднимает стек одной командой")]
    for i, (k, v) in enumerate(rows):
        yy = 808 + i * 40
        d.text((140, yy), k, font=font(15, 900), fill=GOLD)
        draw_fit(d, (250, yy - 1), v, 18, 800, (220, 210, 198) if i else WHITE, 1520, 34, spacing=2, min_size=12)
    return img


# ---------------------------------------------------------------------------
# 12 — экономика
# ---------------------------------------------------------------------------
def s12(painter=D._painter):
    img, _ = bg("Экономика", "Freemium, подписка и лицензия", 12, painter=painter)
    d = painter(img)

    cols = [
        ("B2C · подписка", "200–300 руб./мес",
         ["Первый кейс и стартовые темы — бесплатно", "Полный доступ: шаблоны, углублённые сценарии",
          "Год: 2 400–3 600 руб."], "Цель беты: 1 платящий из 10 активных", RED),
        ("B2B · сотрудники", "200 руб./чел./мес",
         ["Доступ на группу при оплате за год", "Кабинет администратора и отчётность",
          "Пилот на 20 сотрудниках и договор"], "Цель: 3–5 компаний на пилоте в год", GOLD_DARK),
        ("Образование · B2G", "120–300 тыс. руб./год",
         ["Лицензия на школу, колледж, вуз", "Факультативы по правовой грамотности",
          "Кастомный модуль — от 30 тыс. руб."], "Цель: 2–3 вуза в первом полугодии", SKY),
    ]
    x = 110
    for t, price, items, goal, c in cols:
        panel(img, (x, 288, x + 540, 646), fill=WHITE)
        d = painter(img)
        d.text((x + 34, 312), t.upper(), font=font(18, 900), fill=c)
        d.text((x + 34, 342), price, font=font(31, 900), fill=INK)
        d.line([(x + 34, 396), (x + 506, 396)], fill=RULE, width=2)
        yy = 416
        for it in items:
            d.ellipse((x + 36, yy + 8, x + 48, yy + 20), fill=c)
            for ln in wrap(it, font(17, 600), 420):
                d.text((x + 62, yy), ln, font=font(17, 600), fill=SUBTEXT)
                yy += 23
            yy += 12
        d.rounded_rectangle((x + 26, 540, x + 514, 622), radius=18, fill=PAPER_SOFT)
        draw_fit(d, (x + 46, 554), goal, 19, 900, c, 440, 56, spacing=2, min_size=13)
        x += 570

    panel(img, (110, 682, 1180, 946), fill=PAPER_SOFT, shadow=False)
    d = painter(img)
    d.text((146, 702), "СЦЕНАРИЙ ПЕРВОГО ГОДА (ГИПОТЕЗА)", font=font(18, 900), fill=RED)
    rows = [("1 000 подписчиков × 2 400 руб.", "2 400 000 руб."),
            ("1 компания · 100 сотрудников", "240 000 руб."),
            ("1 лицензия учебного заведения", "150 000 руб.")]
    yy = 742
    for a, b in rows:
        d.text((146, yy), a, font=font(19, 700), fill=INK)
        d.text((1140, yy), b, font=font(19, 900), fill=INK, anchor="ra")
        d.line([(146, yy + 34), (1140, yy + 34)], fill=RULE_STRONG, width=2)
        yy += 50
    d.text((146, 900), "ИТОГО ЗА ГОД", font=font(18, 900), fill=MUTED)
    d.text((1140, 890), "2 790 000 руб.", font=font(31, 900), fill=RED, anchor="ra")

    panel(img, (1220, 682, 1810, 946), fill=(44, 37, 32), shadow=False)
    d = painter(img)
    d.text((1252, 702), "UNIT-ЭКОНОМИКА ОДНОГО B2C", font=font(16, 900), fill=GOLD)
    for i, (a, b) in enumerate([("Выручка в год", "2 400 руб."), ("Серверы и эксплуатация", "около 15%"),
                                ("Юрпроверка контента", "грант"),
                                ("Точка окупаемости", "около 1 200 подписчиков")]):
        yy = 740 + i * 38
        d.text((1252, yy), a, font=font(16, 600), fill=(205, 195, 184))
        d.text((1778, yy), b, font=font(16, 900), fill=WHITE, anchor="ra")
    d.text((1252, 906), "Гипотезы проверяем на закрытой бете, а не выдаём за факт",
           font=font(13, 700), fill=GOLD)
    return img


# ---------------------------------------------------------------------------
# 13 — смета
# ---------------------------------------------------------------------------
def s13(painter=D._painter):
    img, _ = bg("Ресурсы", "980 000 руб. гранта: на что и почему", 13, painter=painter)
    d = painter(img)

    items = [
        ("Оплата труда команды", 530000, "3 человека · 6 месяцев с НДФЛ и взносами", RED),
        ("Юридическая экспертиза", 150000, "30 уроков и 90 карточек, внешние юристы", GOLD_DARK),
        ("Оборудование", 150000, "техника для разработки и тестовые устройства", SKY),
        ("Права на РИД (ноу-хау)", 70000, "лицензионный договор с УрФУ", GREEN_DARK),
        ("Материалы и ПО", 50000, "облако, домены, сертификаты, лицензии", MUTED),
        ("Прочие расходы", 30000, "пошлины Роспатента, бухгалтерия, юрсопровождение", LOCKED),
    ]
    total = sum(i[1] for i in items)

    x0, y0, wbar = 110, 292, 1700
    d.rounded_rectangle((x0, y0, x0 + wbar, y0 + 74), radius=37, fill=RULE)
    x = x0
    for t, v, s, c in items:
        w = wbar * v / total
        d.rounded_rectangle((x, y0, x + w - 4, y0 + 74), radius=37, fill=c)
        x += w
    d.text((x0, y0 + 90), "ИТОГО 980 000 руб. за 12 месяцев", font=font(18, 900), fill=INK)

    for i, (t, v, s, c) in enumerate(items):
        cx = 110 + (i % 2) * 860
        cy = 440 + (i // 2) * 152
        panel(img, (cx, cy, cx + 820, cy + 136), fill=WHITE)
        d = painter(img)
        d.rounded_rectangle((cx, cy, cx + 8, cy + 136), radius=4, fill=c)
        d.text((cx + 30, cy + 18), t, font=font(22, 900), fill=INK)
        draw_fit(d, (cx + 30, cy + 54), s, 15, 600, SUBTEXT, 640, 26, spacing=2, min_size=11)
        d.text((cx + 790, cy + 24), "{:,}".format(v).replace(",", " ") + " руб.",
               font=font(23, 900), fill=c, anchor="ra")
        d.text((cx + 790, cy + 62), "%d%%" % round(v / total * 100), font=font(16, 900), fill=MUTED, anchor="ra")
        d.rounded_rectangle((cx + 30, cy + 100, cx + 790, cy + 108), radius=4, fill=RULE)
        d.rounded_rectangle((cx + 30, cy + 100, cx + 30 + int(760 * v / total), cy + 108), radius=4, fill=c)

    draw_fit(d, (110, 916),
             "Грант закрывает разработку и проверку контента; выручка первого года — "
             "выход на самоокупаемость операционной части.", 18, 700, SUBTEXT, 1700, 48, min_size=14)
    return img


# ---------------------------------------------------------------------------
# 14 — команда и план
# ---------------------------------------------------------------------------
def s14(painter=D._painter):
    img, _ = bg("Команда и план", "Три роли, 12 месяцев, два этапа", 14, painter=painter)
    d = painter(img)

    team = [
        ("Иван Кайкы", "Руководитель проекта",
         "УрФУ, «Международный и корпоративный менеджмент», 4 курс. Продукт, методология, партнёры, IP.", RED),
        ("Константин Замураев", "Ведущий разработчик",
         "УрФУ, «Программная инженерия», 4 курс. Архитектура, backend, движок отбора, тесты.", GOLD_DARK),
        ("Фронтенд-разработчик", "React Native · Expo",
         "Студент старших курсов УрФУ. Экраны, анимации, интеграция с API.", SKY),
    ]
    x = 110
    for name, role, desc, c in team:
        panel(img, (x, 288, x + 540, 570), fill=WHITE)
        d = painter(img)
        d.ellipse((x + 34, 320, x + 98, 384), fill=c)
        d.text((x + 66, 352), name[0], font=font(28, 900), fill=WHITE, anchor="mm")
        d.text((x + 118, 322), name, font=font(20, 900), fill=INK)
        d.text((x + 118, 350), role, font=font(15, 900), fill=c)
        draw_fit(d, (x + 34, 412), desc, 18, 600, SUBTEXT, 470, 140, spacing=6, min_size=13)
        x += 570

    panel(img, (110, 606, 1810, 918), fill=PAPER_SOFT, shadow=False)
    d = painter(img)
    d.text((146, 626), "КАЛЕНДАРНЫЙ ПЛАН · 12 МЕСЯЦЕВ", font=font(18, 900), fill=RED)

    for m in range(0, 13):
        xx = 300 + m * 120
        d.line([(xx, 692), (xx, 706)], fill=RULE_STRONG, width=2)
        if m:
            d.text((xx, 710), str(m), font=font(13, 800), fill=MUTED, anchor="ma")
    d.line([(300, 698), (300 + 12 * 120, 698)], fill=RULE_STRONG, width=2)

    d.rounded_rectangle((300, 744, 300 + 2 * 120 - 8, 800), radius=18, fill=GOLD)
    d.text((316, 756), "Этап 1 · 2 мес", font=font(17, 900), fill=INK)
    d.text((316, 812), "ТЗ, архитектура,", font=font(14, 600), fill=SUBTEXT)
    d.text((316, 830), "модель данных", font=font(14, 600), fill=SUBTEXT)

    d.rounded_rectangle((300 + 2 * 120 + 8, 744, 300 + 10 * 120, 800), radius=18, fill=RED)
    d.text((300 + 2 * 120 + 26, 756), "Этап 2 · 10 мес", font=font(16, 900), fill=WHITE)
    d.text((300 + 2 * 120 + 26, 812),
           "сервер и клиент · юрпроверка базы кейсов · тестирование на фокус-группе", font=font(14, 600), fill=SUBTEXT)
    d.text((300 + 2 * 120 + 26, 830), "доработка по итогам · документация", font=font(14, 600), fill=SUBTEXT)

    d.rounded_rectangle((300, 860, 300 + 9 * 120, 890), radius=15, fill=GREEN)
    d.text((300 + 9 * 120 - 16, 866), "MVP собран, дальше — закрытая бета",
           font=font(14, 900), fill=WHITE, anchor="ra")
    return img


# ---------------------------------------------------------------------------
# 15 — итог
# ---------------------------------------------------------------------------
def s15(painter=D._painter):
    img = D.canvas()
    khokhloma_corner(img, -60, -60, 300, GOLD_DARK, opacity=55)
    d = painter(img)
    d.text((110, 120), "ИТОГ", font=font(24, 900), fill=RED)
    d.line([(112, 158), (112 + font(24, 900).getlength("ИТОГ"), 158)], fill=GOLD, width=5)
    head_bottom = draw_fit(d, (110, 196), "Правовая грамотность — это навык.\nЕго можно натренировать.",
                           70, 900, INK, 890, 260, spacing=6, min_size=52)

    points = [
        ("Проблема", "знание нормы не равно умению действовать в конфликте"),
        ("Решение", "кейс на 5 минут + разбор + алгоритм + шаблон"),
        ("MVP", "рабочее приложение и сервер, готовые к закрытой бете"),
        ("Дальше", "юрпроверка контента, бета, платежи, регистрация ПО"),
    ]
    y = max(head_bottom + 40, 500)
    for t, s in points:
        d.rounded_rectangle((110, y, 1010, y + 96), radius=22, fill=WHITE, outline=RULE, width=2)
        d.text((138, y + 14), t, font=font(19, 900), fill=RED)
        draw_fit(d, (138, y + 44), s, 18, 600, SUBTEXT, 840, 42, spacing=2, min_size=13)
        y += 108

    d.rounded_rectangle((110, 962, 700, 1010), radius=24, fill=WHITE, outline=RULE, width=2)
    d.text((134, 974), "«Лапа Закона» · LexBear · команда УрФУ · 2026", font=font(16, 800), fill=MUTED)

    ui.mascot(img, "strict", 1200, 172, 690)
    d = painter(img)
    d.rounded_rectangle((1080, 876, 1750, 952), radius=24, fill=(44, 37, 32))
    d.text((1108, 892), "Материалы носят информационно-образовательный", font=font(16, 700), fill=(220, 210, 198))
    d.text((1108, 918), "характер и не заменяют консультацию юриста", font=font(16, 700), fill=(220, 210, 198))
    return img


# как слайд подписан в углу и в заметках докладчика
PAGE_NO = {"s07b": "07б", "s07c": "07в"}

SLIDES = [s01, s02, s03, s04, s05, s06, s07, s07b, s07c, s08, s09, s10, s11, s12, s13, s14, s15]


def render(fn, painter=None):
    """Слайд целиком. painter позволяет подменить слой рисования (см. deck2pptx)."""
    return fn() if painter is None else fn(painter)


def build():
    os.makedirs(OUT, exist_ok=True)
    for i, fn in enumerate(SLIDES, start=1):
        img = fn()
        img.save(os.path.join(OUT, "slide-%02d.png" % i), "PNG")
    print("saved", len(SLIDES), "→", os.path.abspath(OUT))


if __name__ == "__main__":
    build()
