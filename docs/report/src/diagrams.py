# -*- coding: utf-8 -*-
"""Схемы к отчёту «Лапа Закона».

Каждый рисунок строится функцией Fig из dkit.py: размеры блоков считаются по
реальным метрикам шрифта, поэтому текст не выходит за рамки, а блоки не
наезжают друг на друга. Номера рисунков в картинку не впечатываются —
нумерацию даёт подпись в DOCX.
"""
import os

import dkit as K
from dkit import ACCENT, ACCENT_BG, BLUE, BLUE_BG, DIM, FILL, FILL_D, FILL_M, GRID, LINE, INK

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.abspath(os.path.join(HERE, "..", "figures"))

W = 460.0          # ширина макета = 16,2 см в документе (1 ед. = 1 pt)


def out(f, name):
    return f.save(os.path.join(FIG, name))


# ---------------------------------------------------------------------------
# 1. Контекстная диаграмма
# ---------------------------------------------------------------------------
def fig_context():
    h = 268
    f = K.Fig(W, h)
    f.title("Контекстная диаграмма ИС «Лапа Закона»",
            "акторы — слева, внешние сервисы — справа (штриховые)")

    top, bot = 40, 202
    cx0, cx1 = 178, 300
    f.rect(cx0, top, cx1 - cx0, bot - top, fill=FILL_M, stroke=INK, sw=1.0, rx=4)
    f.text((cx0 + cx1) / 2, top + 44, "ИС «Лапа Закона»", 8.2, INK, "middle", True)
    f.text((cx0 + cx1) / 2, top + 62, "мобильный тренажёр\nправовой грамотности",
           7.0, INK, "middle")
    f.text((cx0 + cx1) / 2, top + 100, "не оказывает\nюридических консультаций",
           6.3, ACCENT, "middle")
    f.text((cx0 + cx1) / 2, top + 136, "REST/HTTPS, JSON", 6.3, BLUE, "middle")

    actors = [("Обучающийся\n18–25 лет", 64),
              ("Родитель-плательщик\n(для 10–18 лет)", 100),
              ("Преподаватель,\nорганизация", 136),
              ("Администратор контента,\nюрист-рецензент", 172)]
    for text, y in actors:
        f.box(6, y - 15, 140, 30, text, fs=6.8, fill=FILL)
        f.arrow([(146, y), (cx0, y)])

    services = [("ЮKassa · платежи", 58, "HTTPS"),
                ("Expo Push · push", 90, ""),
                ("Resend · письма", 122, ""),
                ("Amplitude · аналитика", 154, "API v2"),
                ("Sentry · ошибки", 186, "")]
    for text, y, proto in services:
        f.box(336, y - 11, 120, 22, text, fs=6.5, fill="white", dash=(4, 3))
        f.arrow([(cx1, y), (336, y)], dash=(4, 3))
        if proto:
            f.label(330, y - 9.0, proto, 5.7, BLUE, "end")

    f.text(6, 212, "Сплошная стрелка — запрос пользователя, штриховая — вызов внешнего "
                   "сервиса; основной поток — REST/HTTPS.", 6.4, LINE)
    f.text(6, 224, "Аналитика, push и письма работают «в фоне»: их отказ не ломает урок.",
           6.4, LINE)
    f.text(6, 238, "Внутренняя роль — администратор контента и юрист-рецензент "
                   "(веб-админка).", 6.4, ACCENT)
    return out(f, "fig-01-context.png")


# ---------------------------------------------------------------------------
# 2. Показатели AS-IS / TO-BE
# ---------------------------------------------------------------------------
def fig_metrics():
    h = 278
    f = K.Fig(W, h)
    f.title("Показатели процесса «получить правовой ответ»",
            "у каждого показателя своя шкала: сравниваются пары «до/после», а не величины между собой")

    data = [("Время до готового плана, мин", 240, 5, "в 48 раз быстрее"),
            ("Стоимость одного разбора, руб.", 3000, 25, "в 120 раз дешевле"),
            ("Число шагов процесса", 11, 6, "почти вдвое короче"),
            ("Ситуаций без плана действий, %", 70, 12, "в 5,8 раза реже")]

    pw, ph = 206, 86
    for i, (name, a_, b_, note) in enumerate(data):
        col, row = i % 2, i // 2
        x = 10 + col * (pw + 28)
        y = 46 + row * (ph + 36)
        f.text(x, y, name, 7.4, INK, "start", True)
        axis_x = x + 44
        span = pw - 44 - 40
        for k in range(5):
            gx = axis_x + span * k / 4
            f._seg(gx, y + 16, gx, y + ph - 12, "#edf0f1", 1)
        f._seg(axis_x, y + 16, axis_x, y + ph - 12, LINE, 1)
        for j, (lab, val, fillv, colr, bold) in enumerate(
                [("AS-IS", a_, "#c9d0d3", LINE, False), ("TO-BE", b_, ACCENT, ACCENT, True)]):
            by = y + 22 + j * 26
            f.text(axis_x - 5, by + 5, lab, 6.4, INK, "end")
            bw = max(1.8, span * val / max(a_, b_))
            f.rect(axis_x, by, bw, 13, fill=fillv, stroke=colr, sw=0.7)
            f.text(axis_x + max(bw + 4, 13), by + 4, "%d" % val, 6.6, colr, "start", bold)
        f.text(axis_x, y + ph - 8, note, 6.4, ACCENT, "start")
    f.text(10, h - 12, "AS-IS — оценки по наблюдениям за типовыми ситуациями; "
                       "TO-BE — прогноз, проверяемый на бете.", 6.6, LINE)
    return out(f, "fig-02-metrics.png")


# ---------------------------------------------------------------------------
# 3. BPMN AS-IS
# ---------------------------------------------------------------------------
def fig_bpmn_asis():
    h = 352
    f = K.Fig(480, h)
    f.title("Процесс «получить правовой ответ» — модель AS-IS (BPMN 2.0)",
            "три ветви: к юристу, самостоятельно, отложить; УМ-1…УМ-4 — узкие места")

    LX = 74
    for name, y, hh in (("Пользователь", 44, 74), ("Юрист", 118, 74), ("Интернет", 192, 92)):
        f.rect(0, y, 480, hh, fill="#f7f9fa" if name == "Юрист" else "white")
        f._seg(0, y, 480, y, LINE, 0.9)
        f._seg(LX, y, LX, y + hh, LINE, 0.9)
        f.text(LX - 10, y + hh / 2 - 4, name, 6.9, INK, "end", True)
    f._seg(0, 284, 480, 284, LINE, 0.9)

    def task(x, y, w, s, hh=32, fs=6.6):
        f.box(x, y, w, hh, s, fs=fs, fill=FILL)
        return x, x + w

    # пользователь
    f.event(84, 81, 5.2)
    f.text(100, 89, "возникла\nситуация", 6.2, INK, "end")
    t1s, t1e = task(104, 65, 84, "Сформулировать\nвопрос")
    f.arrow([(89, 81), (t1s, 81)])
    f.diamond(242, 81, 84, 52, "Как\nдействовать?", fs=6.4)
    f.arrow([(t1e, 81), (200, 81)])

    f.event(306, 81, 5.2, end=True)
    f.arrow([(284, 81), (301, 81)])
    f.text(306, 89, "решение\nотложено", 6.2, INK, "middle")

    # «к юристу»
    task(196, 126, 100, "Консультация 30–60 мин,\nот 3 000 руб.")
    f.arrow([(242, 107), (242, 126)])
    f.label(248, 117, "к юристу", 6.1, BLUE, "start")
    f.diamond(356, 148, 78, 46, "Ответ\nустроил?", fs=6.4)
    f.arrow([(296, 148), (317, 148)])

    # «да» → план действий
    t3s, t3e = task(330, 56, 100, "Составить план\nдействий")
    f.arrow([(356, 125), (356, 88)])
    f.label(362, 108, "да", 6.1, LINE, "start")
    f.event(452, 72, 5.2, end=True)
    f.arrow([(t3e, 72), (447, 72)])
    f.text(452, 82, "решение\nнайдено", 6.1, INK, "middle")

    # «сам» — вниз по свободному коридору x=186
    t2s, t2e = task(196, 196, 112, "Искать 3–5 статей,\nчитать и сравнивать")
    f.arrow([(200, 81), (188, 81), (188, 218), (t2s, 218)])
    f.label(184, 150, "сам", 6.1, BLUE, "end")

    # «нет» от «ответ устроил?» — в самостоятельный поиск
    f.arrow([(356, 171), (356, 181), (250, 181), (250, 196)])
    f.label(362, 180, "нет", 6.1, LINE, "start")

    # проверка найденного
    f.diamond(392, 218, 82, 46, "Ответы\nпротиворечат?", fs=6.4)
    f.arrow([(t2e, 218), (351, 218)])
    f.arrow([(392, 241), (392, 252), (252, 252), (252, 228)])
    f.label(330, 260, "да — цикл правок 20–40 мин", 6.1, ACCENT)

    # «нет» → план действий
    f.arrow([(433, 218), (470, 218), (470, 120), (410, 120), (410, 88)])
    f.label(438, 211, "нет", 6.1, LINE, "start")

    f.label(150, 213, "УМ-1", 6.0, ACCENT, "start")
    f.label(200, 120, "УМ-2", 6.0, ACCENT, "start")
    f.label(346, 49, "УМ-3", 6.0, ACCENT, "start")
    f.label(352, 192, "УМ-4", 6.0, ACCENT, "start")

    f.text(0, 294, "Сам: 3–5 часов в 4–7 заходов. К юристу: 3 000–5 000 руб. и 1–5 дней ожидания. "
                   "Отложено: вопрос остаётся нерешённым.", 6.6, LINE)
    f.text(0, 310, "УМ-1 поиск и перепроверка источников · УМ-2 платное разовое обращение · "
                   "УМ-3 нет плана · УМ-4 ответ не проверяется", 6.6, ACCENT)
    return out(f, "fig-03-bpmn-asis.png")


# ---------------------------------------------------------------------------
# 4. BPMN TO-BE
# ---------------------------------------------------------------------------
def fig_bpmn_tobe():
    h = 348
    f = K.Fig(480, h)
    f.title("Процесс «получить правовой ответ» — модель TO-BE (BPMN 2.0)",
            "дорожки приложения и сервера: контент приходит только проверенным")

    LX = 80
    for name, y, hh in (("Пользователь", 40, 66), ("Приложение", 106, 66),
                        ("Сервер", 172, 66), ("Редакция", 238, 64)):
        f.rect(0, y, 480, hh,
               fill="white" if name in ("Пользователь", "Сервер") else "#f7f9fa")
        f._seg(0, y, 480, y, LINE, 0.9)
        f._seg(LX, y, LX, y + hh, LINE, 0.9)
        f.text(LX - 9, y + hh / 2 - 4, name, 6.9, INK, "end", True)
    f._seg(0, 302, 480, 302, LINE, 0.9)

    yu, ya, ys, ye = 73, 139, 205, 270

    def task(x, y, w, s, fs=6.4):
        f.box(x, y - 15, w, 30, s, fs=fs, fill=FILL)
        return x, x + w

    # пользователь
    f.event(88, yu, 5.2)
    f.text(88, yu + 10, "есть\nситуация", 6.2, INK, "middle")
    t1s, t1e = task(104, yu, 108, "Открыть «Учёбу»,\nвзять карточку")
    f.arrow([(93, yu), (t1s, yu)])
    t2s, t2e = task(216, yu, 96, "Выбрать вариант\nответа")
    t3s, t3e = task(330, yu, 104, "Прочитать разбор,\nнорму и шаблон")
    f.event(452, yu, 5.2, end=True)
    f.arrow([(t3e, yu), (447, yu)])

    # приложение и сервер
    t4s, t4e = task(104, ya, 112, "GET /adaptive/next\nGET /lessons/{id}")
    t5s, t5e = task(302, ya, 122, "POST /attempts/{id}/actions")
    t6s, t6e = task(140, ys, 112, "Отбор кейса:\npriority = need × вес")
    t7s, t7e = task(302, ys, 122, "Сверка option_id\nс ключом")
    t8s, t8e = task(96, ye, 128, "Проверка карточки,\nreview_status = approved")
    t9s, t9e = task(260, ye, 120, "Пакет themes.json\npack_id@version")
    f.arrow([(t8e, ye), (t9s, ye)])

    # тап: пользователь → приложение
    f.arrow([(150, yu + 15), (150, ya - 15)])
    f.flabel(156, 95, "тап", 6.1, BLUE, "start", prefer=("l", "r"))

    # приложение → сервер: отбор
    f.arrow([(150, ya + 15), (150, ys - 15)])

    # сервер → приложение: карточка без ключа (вверх по своему коридору)
    f.arrow([(t6s, ys), (96, ys), (96, ya + 24), (104, ya + 24), (104, ya + 15)])
    f.flabel(99, 178, "карточка\nбез ключа", 5.8, BLUE, "start", prefer=("r", "b"))

    # приложение → пользователь: карточка с вариантами
    f.arrow([(198, ya - 15), (198, yu + 15)])
    f.label(204, 112, "карточка с вариантами", 5.8, BLUE, "start")
    # пользователь → приложение: ответ
    f.arrow([(312, yu + 15), (312, ya - 15)])
    f.label(318, 112, "ответ", 5.8, BLUE, "start")

    # приложение → сервер: сверка, назад результат
    f.arrow([(338, ya + 15), (338, ys - 15)])
    f.arrow([(402, ys - 15), (402, ya + 15)])
    f.flabel(346, 190, "сверка", 6.1, BLUE, "start", italic=True)

    # сервер → пользователь: разбор и награды
    f.arrow([(t5e, ya), (436, ya), (436, 100), (392, 100), (392, yu + 15)])
    f.flabel(434, 122, "разбор", 5.9, BLUE, "end")

    # пакет → отбор: только проверенное
    f.arrow([(320, ye - 15), (320, 222), (140, 222), (140, ys + 15)])
    f.flabel(152, 226, "только approved и не retired", 5.9, ACCENT, "start", prefer=("b",))

    f.text(330, 46, "3–5 минут вместо 3–5 часов", 6.6, ACCENT)
    f.text(456, yu + 14, "ответ и план\nполучены", 6.0, INK, "middle")

    f.text(0, 314, "Результат тот же — разбор и план действий, — но без поиска: карточку выбирает "
                   "сервер по слабой теме.", 6.6, LINE)
    f.text(0, 330, "УМ-1 и УМ-3 закрыты разбором и шаблоном в карточке; УМ-2 — подпиской; "
                   "УМ-4 — сверкой с ключом.", 6.6, ACCENT)
    return out(f, "fig-06-bpmn-tobe.png")


# ---------------------------------------------------------------------------
# 5. UML Use Case
# ---------------------------------------------------------------------------
def fig_usecase():
    h = 448
    f = K.Fig(W, h)
    f.title("Диаграмма вариантов использования (UML Use Case)",
            "акторы — человечки, прецеденты — эллипсы; включение и расширение — штриховые стрелки")

    bx0, by0, bx1, by1 = 112, 46, 384, 372
    f.rect(bx0, by0, bx1 - bx0, by1 - by0, fill="white", stroke=LINE, sw=1.0)
    f.text(bx0 + 10, by0 + 8, "ИС «Лапа Закона»", 7.8, INK, "start", True)

    def stick(x, y, label):
        r = 5.0
        f.d.ellipse([f._s(x - r), f._s(y - r), f._s(x + r), f._s(y + r)],
                    outline=INK, width=2)
        f._seg(x, y + r, x, y + r + 15, INK, 1)
        f._seg(x - 9, y + r + 5, x + 9, y + r + 5, INK, 1)
        f._seg(x, y + r + 15, x - 7, y + r + 26, INK, 1)
        f._seg(x, y + r + 15, x + 7, y + r + 26, INK, 1)
        f.label(x, y + r + 36, label, 6.2, INK, "middle", bold=True)

    def uc(cx, cy, s, w=104, hh=26, fill=FILL, dash=None, fs=6.4):
        f.ellipse(cx, cy, w, hh, s, fs=fs, fill=fill, dash=dash)
        return cx - w / 2, cx + w / 2

    L, R = 180, 330
    rows = [("Пройти онбординг", 78), ("Пройти урок", 110), ("Решить кейс", 142),
            ("Пройти диагностику", 174), ("Смотреть прогресс", 206),
            ("Управлять жизнями", 238), ("Оформить подписку", 270),
            ("Войти, сбросить пароль", 302)]
    for name, y in rows:
        uc(L, y, name)

    uc(R, 142, "Получить разбор", fill=ACCENT_BG)
    uc(R, 110, "Проверить и\nподписать карточку", hh=30, fill="#f8f1f1")
    uc(R, 206, "Отправить рассылку", fill="#f8f1f1")
    uc(R, 270, "Оплатить подписку", fill="white", dash=(4, 3))

    stick(56, 176, "Обучающийся")
    stick(428, 96, "Администратор\nконтента, юрист")
    stick(428, 270, "ЮKassa")

    for name, y in rows:
        f.arrow([(70, 176), (L - 52, y)], color=LINE, sw=0.7, head=False, check=False)
    f.arrow([(410, 110), (R + 52, 110)], color=LINE, sw=0.6, head=False, check=False)
    f.arrow([(410, 206), (R + 52, 206)], color=LINE, sw=0.6, head=False, check=False)
    f.arrow([(410, 270), (R + 52, 270)], color=LINE, sw=0.6, head=False, check=False)

    # include
    f.arrow([(L + 52, 142), (R - 52, 142)], dash=(4, 3), sw=0.8, check=False)
    f.label((L + R) / 2, 136, "«include»", 5.9, LINE)
    f.arrow([(L + 52, 270), (R - 52, 270)], dash=(4, 3), sw=0.8, check=False)
    f.label((L + R) / 2, 264, "«include»", 5.9, LINE)

    # extend: обход слева, подпись повёрнута
    f.arrow([(L - 52, 270), (96, 270), (96, 110), (L - 52, 110)], dash=(4, 3), sw=0.8,
            check=False)
    f.text_rot(90, 190, "«extend»", 5.9, LINE)

    notes = ["Сплошная линия — ассоциация актора с прецедентом.",
             "«Решить кейс» обязательно включает «Получить разбор».",
             "«Оформить подписку» дополняет «Пройти урок», когда кончились жизни,",
             "и обязательно включает «Оплатить подписку»."]
    for i, s_ in enumerate(notes):
        f.text(6, 388 + i * 11, s_, 6.4, LINE)
    f.text(6, 438, "Розовым — прецеденты редакции контента; пунктирный эллипс — внешняя система.",
           6.4, ACCENT)
    return out(f, "fig-07-usecase.png")


# ---------------------------------------------------------------------------
# 6. Компонентная архитектура
# ---------------------------------------------------------------------------
def fig_arch():
    h = 486
    WW = 476
    f = K.Fig(WW, h)
    f.title("Компонентная архитектура решения (UML Component)",
            "слои: клиенты → API → доменные модули → хранилища; внешние вызовы — из модулей")

    # клиенты
    f.box(6, 44, 196, 40, "Мобильное приложение (Expo / React Native)\nэкраны, кэш запросов, сессия",
          fs=6.8, fill=BLUE_BG)
    f.box(210, 44, 118, 40, "Веб-админка\n(статические файлы)", fs=6.8, fill="white")
    f.box(336, 44, 118, 40, "Внешние клиенты\nAPI", fs=6.8, fill="white")

    # API
    f.box(6, 104, 448, 40,
          "API-слой FastAPI: 48 эндпоинтов, Pydantic-схемы, OpenAPI\n"
          "middleware: GZip → CORS → rate-limit (300/мин) → Sentry",
          fs=6.8, fill=FILL_M, sw=1.0)
    for x in (104, 269, 395):
        f.arrow([(x, 84), (x, 104)])

    # модули
    mx, my, mw, mh = 6, 162, 448, 122
    f.rect(mx, my, mw, mh, fill="#fbfcfc", stroke=LINE)
    f.text(mx + 8, my + 7, "Доменные модули (12) — владеют своими таблицами и роутами",
           6.8, INK, "start", True)
    mods = ["auth", "user", "adaptive", "content", "progress", "gamification",
            "notifications", "payments", "mascot", "admin", "analytics", "storage"]
    cw, gap = 68, 6
    for i, m in enumerate(mods):
        col, row = i % 6, i // 6
        f.box(mx + 8 + col * (cw + gap), my + 20 + row * 26, cw, 21, m, fs=6.4,
              fill=ACCENT_BG if m in ("adaptive", "content") else FILL)
    f.box(mx + 8, my + 78, mw - 16, 34,
          "Движок отбора (внутри adaptive):  need = (2 + errors) / (4 + n),  "
          "priority = need × вес темы", fs=6.6, fill=ACCENT_BG)
    f.arrow([(230, 144), (230, 162)])

    # хранилища
    sy = 316
    stores = [("PostgreSQL 15+\n19 таблиц, миграции Alembic", 6, 130, 46),
              ("Redis\nкэш, rate-limit", 146, 92, 46),
              ("Пакет\nthemes.json", 248, 92, 46),
              ("S3-\nхранилище", 350, 104, 46)]
    for text, x, w, hh in stores:
        f.box(x, sy, w, hh, text, fs=6.6, fill=FILL_D)
    for x, lab in ((70, "SQL"), (192, "кэш"), (294, "пак"), (402, "файлы")):
        f.arrow([(x, 284), (x, sy)])
        f.label(x + 4, 300, lab, 6.0, LINE, "start")

    # внешние сервисы
    ey = 396
    f.rect(6, ey, 448, 44, fill="white", stroke=LINE, dash=(4, 3))
    f.text(14, ey + 6, "Внешние сервисы (адаптеры внутри модулей)", 6.6, INK, "start", True)
    ext = [("ЮKassa", 8), ("Expo Push", 96), ("Resend", 184), ("Amplitude", 272),
           ("Sentry", 366)]
    for name, x in ext:
        f.box(x, ey + 20, 84, 18, name, fs=6.2, fill="white")
    f.text_rot(460, 352, "REST/HTTPS", 5.0, LINE)
    f.arrow([(468, 284), (468, ey)], dash=(4, 3), sw=0.8)

    f.text(6, 452, "Сплошная стрелка — вызов внутри процесса, штриховая — сетевой вызов "
                   "внешнего сервиса.", 6.4, LINE)
    f.text(6, 466, "Движок отбора — часть модуля adaptive, а не отдельный сервис.", 6.4, ACCENT)
    return out(f, "fig-09-arch.png")


# ---------------------------------------------------------------------------
# 7. UML Sequence
# ---------------------------------------------------------------------------
def fig_sequence():
    h = 424
    f = K.Fig(W, h)
    f.title("Диаграмма последовательности: решение кейса (UML)",
            "ключ и разбор остаются на сервере до ответа пользователя")

    lifes = [("Пользователь", 2, 76), ("Экран урока", 84, 158), ("API /adaptive", 168, 262),
             ("Движок отбора", 272, 366), ("PostgreSQL", 374, 460)]
    x = {name: (x0 + x1) / 2 for name, x0, x1 in lifes}
    top, hh, bot = 40, 24, 380
    for name, x0, x1 in lifes:
        f.plain(x0, top, x1 - x0, hh, name, fs=6.6, fill=FILL)
        f._seg(x[name], top + hh, x[name], bot, LINE, 0.8, (4, 3))

    def msg(y, a_, b_, text, back=False, fs=6.1):
        if back:
            f.arrow([(x[a_], y), (x[b_], y)], sw=0.9, dash=(4, 3))
        else:
            f.arrow([(x[a_], y), (x[b_], y)], sw=0.9)
        f.text((x[a_] + x[b_]) / 2, y - 9.5, text, fs, INK, "middle")

    msg(80, "Пользователь", "Экран урока", "открыть карточку")
    msg(98, "Экран урока", "API /adaptive", "GET /adaptive/next")
    msg(116, "API /adaptive", "Движок отбора", "engine.choose()")
    msg(134, "Движок отбора", "PostgreSQL", "SELECT состояние, seq")
    msg(152, "PostgreSQL", "Движок отбора", "ok", back=True)
    msg(170, "Движок отбора", "API /adaptive", "item без ключа", back=True)
    msg(188, "API /adaptive", "PostgreSQL", "INSERT adaptive_attempts")
    msg(206, "API /adaptive", "Экран урока", "карточка без ключа", back=True)
    msg(224, "Экран урока", "Пользователь", "показать варианты", back=True)

    # opt-фрагмент
    f.rect(4, 234, W - 8, 32, fill="#fbfcfc", stroke=GRID, sw=0.8)
    f.text(10, 236, "opt  [пользователь выбрал вариант]", 5.8, LINE, "start", True)
    f.arrow([(x["Пользователь"], 254), (x["Экран урока"], 254)], sw=0.9)
    f.text((x["Пользователь"] + x["Экран урока"]) / 2, 244, "тап по варианту", 5.9, INK,
           "middle")

    msg(288, "Экран урока", "API /adaptive", "POST /attempts/{id}/actions")
    msg(306, "API /adaptive", "Движок отбора", "сверка option_id с ключом")
    msg(324, "Движок отбора", "API /adaptive", "correct, counted, reason", back=True)
    msg(342, "API /adaptive", "PostgreSQL", "UPDATE attempt, INSERT observation")
    msg(360, "API /adaptive", "Экран урока", "ключ, разбор, награды", back=True)

    f.text(4, 390, "Клиент получает разбор тем же ответом; наблюдение пишется только при "
                   "засчитанной попытке.", 6.2, LINE)
    f.text(4, 404, "Отозванная карточка закрывает попытку без зачёта; при исчерпанных "
                   "жизнях — 409 {code: no_lives}.", 6.2, ACCENT)
    return out(f, "fig-11-sequence.png")


# ---------------------------------------------------------------------------
# 8. ERD
# ---------------------------------------------------------------------------
def fig_er():
    h = 314
    f = K.Fig(W, h)
    f.title("ER-диаграмма базы данных (нотация «вороньи лапки»)",
            "19 таблиц; ключ почти у всех — users.id, контент тем в БД не хранится")

    rh, hh = 9.0, 12.0

    def table(x, y, w, name, fields, head=FILL_M):
        hgt = hh + rh * len(fields)
        f.rect(x, y, w, hgt, fill="white", stroke=LINE, sw=0.8)
        f.rect(x, y, w, hh, fill=head, stroke=LINE, sw=0.8)
        f.text(x + 3, y + 2.4, name, 6.2, INK, "start", True)
        for i, fl in enumerate(fields):
            f.text(x + 3, y + hh + 0.8 + i * rh, fl, 5.4, "#3c444a")
        return {"x": x, "y": y, "w": w, "r": x + w, "b": y + hgt, "cy": y + hgt / 2}

    def crow(x, y, toward, size=5.6):
        if toward in ("left", "right"):
            vx = x + (size if toward == "right" else -size)
            for dy in (-3.4, 0, 3.4):
                f._seg(vx, y, x, y + dy, LINE, 0.7)
        else:
            vy = y + (size if toward == "down" else -size)
            for dx in (-3.4, 0, 3.4):
                f._seg(x + dx, y, x, vy, LINE, 0.7)

    A, Aw = 2, 88
    B, Bw = 98, 106
    C, Cw = 212, 104
    D, Dw = 326, 132

    users = table(B, 34, Bw, "users",
                  ["id UUID PK", "email UNIQUE", "hashed_password", "username, avatar_url",
                   "xp, level, streak, gems", "lives, lives_updated_at", "daily_goal, onboarded"],
                  head=FILL_D)
    users["b"] = 34 + hh + rh * 7
    users["cy"] = 34 + (users["b"] - 34) / 2

    a1 = table(A, 34, Aw, "mascot_phrases", ["id UUID PK", "trigger, weight"])
    a2 = table(A, 72, Aw, "user_shown_phrases", ["user_id FK", "phrase_id FK"])
    a3 = table(A, 108, Aw, "user_mascot_state", ["user_id FK UNIQUE", "last_phrase_id FK"])
    a4 = table(A, 144, Aw, "refresh_tokens", ["id UUID PK", "user_id FK"])
    a5 = table(A, 180, Aw, "password_reset_tokens", ["id UUID PK", "user_id FK"])
    a6 = table(A, 216, Aw, "user_achievements", ["id UUID PK", "user_id FK"])
    colA = [a2, a3, a4, a5, a6]

    c1 = table(C, 34, Cw, "adaptive_states", ["user_id PK/FK", "seq, open_attempt_id"])
    c2 = table(C, 72, Cw, "adaptive_attempts", ["id VARCHAR PK", "user_id FK", "item_id, mode"])
    c3 = table(C, 116, Cw, "adaptive_observations", ["id UUID PK", "attempt_id UNIQUE",
                                                     "topic_id, correct"])
    c4 = table(C, 160, Cw, "adaptive_seen_families", ["user_id FK, family_id"])
    c5 = table(C, 196, Cw, "adaptive_topic_priorities", ["user_id FK, topic_id",
                                                         "need, priority"])
    colC = [c1, c2, c3, c4, c5]

    d1 = table(D, 34, Dw, "daily_xp", ["user_id FK, day, xp"])
    d2 = table(D, 66, Dw, "subscriptions", ["user_id FK", "plan, status"])
    d3 = table(D, 104, Dw, "payment_history", ["user_id FK", "amount, status"])
    d4 = table(D, 136, Dw, "notifications", ["user_id FK", "type, read_at"])
    d5 = table(D, 168, Dw, "notification_settings", ["user_id FK UNIQUE"])
    d6 = table(D, 194, Dw, "notification_deliveries", ["user_id, type, day"])
    d7 = table(D, 226, Dw, "push_tokens", ["user_id FK", "token"])
    colD = [d1, d2, d3, d4, d5, d6, d7]

    # левая шина: users -> mascot/auth
    LX = 93
    f.dot(users["x"], users["cy"], 1.5)
    f._seg(users["x"], users["cy"], LX, users["cy"], LINE, 0.7)
    f._seg(LX, a1["cy"], LX, a6["cy"], LINE, 0.7)
    for t in colA:
        f._seg(LX, t["cy"], t["r"], t["cy"], LINE, 0.7)
        crow(t["r"], t["cy"], "right")

    # mascot_phrases -> свои потомки (пунктиром, ближе к колонке)
    MX = 96.5
    f._seg(a1["r"], a1["cy"], MX, a1["cy"], DIM, 0.7)
    f._seg(MX, a1["cy"], MX, a3["cy"], DIM, 0.7, (2, 2))
    for t in (a2, a3):
        f._seg(MX, t["cy"], t["r"], t["cy"], DIM, 0.7, (2, 2))

    # правая шина: users -> adaptive
    RX = 209
    f.dot(users["r"], users["cy"], 1.5)
    f._seg(users["r"], users["cy"], RX, users["cy"], LINE, 0.7)
    f._seg(RX, c1["cy"], RX, c5["cy"], LINE, 0.7)
    for t in colC:
        f._seg(RX, t["cy"], t["x"], t["cy"], LINE, 0.7)
        crow(t["x"], t["cy"], "left")

    # нижняя шина: users -> остальные (правее adaptive)
    DX = 322
    f._seg(users["x"] + 46, users["b"], users["x"] + 46, 262, LINE, 0.7)
    f._seg(users["x"] + 46, 262, DX, 262, LINE, 0.7)
    f._seg(DX, 262, DX, d1["cy"], LINE, 0.7)
    for t in colD:
        f._seg(DX, t["cy"], t["x"], t["cy"], LINE, 0.7)
        crow(t["x"], t["cy"], "left")

    f.text(2, 278, "○ — сторона «один», «воронья лапка» — сторона «многие»; 17 внешних ключей "
                   "на users удаляют строки каскадно,", 6.2, LINE)
    f.text(2, 290, "у user_mascot_state.last_phrase_id — ON DELETE SET NULL; "
                   "пунктир — связь с mascot_phrases.", 6.2, LINE)
    f.text(2, 302, "Контент (6 тем, 30 уроков, 90 карточек, 72 нормы) лежит не в таблицах, "
                   "а в пакете themes.json.", 6.2, ACCENT)
    return out(f, "fig-10-er.png")


# ---------------------------------------------------------------------------
# 9. UML Deployment
# ---------------------------------------------------------------------------
def fig_deploy():
    h = 300
    f = K.Fig(W, h)
    f.title("Диаграмма развёртывания (UML Deployment)",
            "узлы — трёхмерные блоки с артефактами; гибридное размещение: облако и устройства")

    def node(x, y, w, hh, name, art, fill=FILL):
        d = 5
        sw = max(1, int(round(0.8 * f.s)))

        def P(pts):
            return [(f._s(a_), f._s(b_)) for a_, b_ in pts]

        f.d.polygon(P([(x + d, y), (x + w + d, y), (x + w, y - d), (x, y - d)]),
                    fill=FILL_M, outline=LINE, width=sw)
        f.d.polygon(P([(x + w, y), (x + w + d, y), (x + w + d, y + hh - d),
                       (x + w, y + hh)]), fill=FILL_D, outline=LINE, width=sw)
        f.rect(x, y, w, hh, fill=fill, stroke=LINE, sw=0.9)
        f.text(x + 4, y + 3, name, 6.4, INK, "start", True)
        f.text(x + 4, y + 13, art, 5.9, "#3c444a")

    node(4, 62, 108, 46, "«device» Смартфон", "приложение Expo\nJS-бандл, кэш в памяти",
         fill=BLUE_BG)
    node(4, 128, 108, 34, "«node» Магазины", "App Store, Google Play")
    node(4, 210, 108, 44, "«node» Планировщик", "cron вне приложения:\nвызов dispatch")
    node(132, 62, 160, 46, "«node» Облачный хост",
         "контейнер uvicorn:\nAPI FastAPI (48 ручек)", fill=FILL_D)
    node(132, 132, 160, 40, "«node» Managed PostgreSQL", "19 таблиц, миграции Alembic",
         fill=FILL_M)
    node(324, 62, 126, 34, "«node» Redis", "кэш, rate-limit")
    node(324, 112, 126, 34, "«node» S3", "файлы, аватары")
    node(324, 166, 126, 62, "«node» Внешние сервисы",
         "ЮKassa, Expo Push\nResend, Sentry\nAmplitude")

    f.arrow([(112, 76), (132, 76)])
    f.label(122, 48, "HTTPS", 5.6, LINE, "middle")
    f._seg(122, 54, 122, 62, LINE, 0.5, (2, 2))
    f.arrow([(58, 128), (58, 108)], dash=(4, 3), sw=0.8)
    f.text(64, 114, "загрузка", 5.6, LINE)

    f.arrow([(297, 76), (324, 76)])
    f.label(310, 63, "6379", 5.6, LINE, "middle")
    f.arrow([(292, 90), (302, 90), (302, 126), (324, 126)])
    f.text_rot(310, 110, "S3 API", 5.4, LINE)
    f.arrow([(292, 98), (316, 98), (316, 190), (324, 190)], dash=(4, 3), sw=0.8)
    f.text_rot(309, 162, "вебхуки", 5.4, LINE)

    f.arrow([(212, 108), (212, 132)])
    f.text(217, 112, "asyncpg, 5432", 5.6, LINE)

    f.arrow([(58, 210), (58, 180), (120, 180), (120, 100), (132, 100)], dash=(4, 3), sw=0.8)
    f.text(64, 170, "POST /dispatch", 5.4, LINE)

    f.text(4, 268, "Планировщик живёт вне приложения и вызывает dispatch-эндпоинт по HTTPS; "
                   "идемпотентность даёт", 6.2, LINE)
    f.text(4, 281, "уникальный индекс (user_id, type, day) в notification_deliveries — "
                   "отдельной очереди в решении нет.", 6.2, ACCENT)
    return out(f, "fig-12-deploy.png")


if __name__ == "__main__":
    for fn in (fig_context, fig_metrics, fig_bpmn_asis, fig_bpmn_tobe, fig_usecase, fig_arch,
               fig_sequence, fig_er, fig_deploy):
        print("saved", fn())
