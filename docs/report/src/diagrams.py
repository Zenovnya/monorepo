# -*- coding: utf-8 -*-
"""Диаграммы к отчёту по ЛР «Лапа Закона».

Стиль — нейтральный технический: тонкие линии, серая заливка, один акцент.
Нотации: BPMN 2.0 (AS-IS / TO-BE), UML Use Case, UML Component (C4-подобная
компонентная схема), UML Sequence, ERD (нотация «вороньи лапки»), контекстная
диаграмма.

Все размеры — в дюймах (1 единица оси = 1 дюйм), чтобы кегль на рисунке
совпадал с кеглем в документе после вставки в натуральную величину.
"""
import os
import textwrap

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import (  # noqa: E402
    Circle, Ellipse, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle,
)

INK = "#1f2428"
LINE = "#5b656c"
GRID = "#b9c0c4"
FILL_BG = "#f4f6f7"
FILL_L = "#e8ecee"
FILL_M = "#dfe4e6"
FILL_D = "#cfd6d9"
ACCENT = "#8c3232"
ACCENT_BG = "#f3e7e7"
BLUE = "#2f5266"
BLUE_BG = "#e7eef2"

FIG = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figures"))


# ---------------------------------------------------------------------------
# примитивы
# ---------------------------------------------------------------------------
def canvas(w, h):
    fig = plt.figure(figsize=(w, h), dpi=260)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    ax.set_aspect("equal")
    return fig, ax


def save(fig, name):
    os.makedirs(FIG, exist_ok=True)
    path = os.path.join(FIG, name)
    fig.savefig(path, dpi=260, facecolor="white")
    plt.close(fig)
    return path


def box(ax, x, y, w, h, text="", fc=FILL_L, ec=LINE, lw=0.9, fs=8, weight="normal",
        radius=0.06, color=INK, align="center", pad=0.07, style="round", zorder=2):
    """Прямоугольник с текстом; (x, y) — левый нижний угол."""
    if style == "round":
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=%s" % radius,
                           fc=fc, ec=ec, lw=lw, zorder=zorder)
    else:
        p = Rectangle((x, y), w, h, fc=fc, ec=ec, lw=lw, zorder=zorder)
    ax.add_patch(p)
    if text:
        wrap = max(8, int(w / (fs / 74.0)))
        t = "\n".join(textwrap.wrap(text, wrap, break_long_words=False))
        if align == "center":
            ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fs,
                    color=color, weight=weight, zorder=zorder + 1, linespacing=1.35)
        else:
            ax.text(x + pad, y + h / 2, t, ha="left", va="center", fontsize=fs,
                    color=color, weight=weight, zorder=zorder + 1, linespacing=1.35)
    return p


def lane(ax, x, y, w, h, label, fc=FILL_BG):
    ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=LINE, lw=0.8, zorder=1))
    ax.add_patch(Rectangle((x, y), 1.0, h, fc=FILL_M, ec=LINE, lw=0.8, zorder=1.5))
    fs = 7.2
    while fs > 4.6 and len(label) * fs * 0.0072 > h - 0.12:
        fs -= 0.4
    ax.text(x + 0.5, y + h / 2, label, ha="center", va="center", fontsize=fs,
            color=INK, rotation=90, zorder=2, weight="bold")


def arrow(ax, p0, p1, points=None, color=LINE, lw=0.9, style="-|>", ls="-",
          rad=0.0, head=7, zorder=3):
    pts = [p0] + list(points or []) + [p1]
    for a, b in zip(pts, pts[1:]):
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-" if (a, b) != (pts[-2], pts[-1]) else style,
                                     mutation_scale=head, lw=lw, color=color, ls=ls,
                                     shrinkA=0, shrinkB=0, zorder=zorder,
                                     connectionstyle="arc3,rad=%s" % rad))


def polyline(ax, pts, color=LINE, lw=0.9, ls="-", zorder=3):
    for a, b in zip(pts, pts[1:]):
        ax.plot([a[0], b[0]], [a[1], b[1]], color=color, lw=lw, ls=ls, zorder=zorder,
                solid_capstyle="butt")


def event(ax, cx, cy, r, label="", kind="start", fs=7, label_dy=None, ha="center"):
    """Событие BPMN: тонкий круг — старт, жирный — конец."""
    lw = 0.9 if kind == "start" else 2.4
    ax.add_patch(Circle((cx, cy), r, fc="white", ec=INK, lw=lw, zorder=3))
    if kind == "intermediate":
        ax.add_patch(Circle((cx, cy), r * 0.72, fc="none", ec=INK, lw=0.8, zorder=3))
    if label:
        dy = label_dy if label_dy is not None else -r - 0.12
        ax.text(cx, cy + dy, label, ha=ha, va="top" if dy < 0 else "bottom", fontsize=fs,
                color=INK, zorder=4, linespacing=1.3)


def diamond(ax, cx, cy, w, h, label, fs=7):
    pts = [(cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2), (cx - w / 2, cy)]
    ax.add_patch(Polygon(pts, closed=True, fc="white", ec=INK, lw=0.9, zorder=3))
    ax.text(cx, cy, "\n".join(textwrap.wrap(label, max(6, int(w / 0.045)))), ha="center",
            va="center", fontsize=fs, color=INK, zorder=4, linespacing=1.25)


def tag(ax, x, y, text, fs=6.5, color=BLUE, ha="left", va="center", bg="white"):
    ax.text(x, y, text, fontsize=fs, color=color, ha=ha, va=va, zorder=5,
            bbox=dict(boxstyle="round,pad=0.18", fc=bg, ec="none"))


def note(ax, x, y, w, text, fs=6.8, ec=GRID, fc="#fbfbfb"):
    """BPMN text annotation."""
    t = "\n".join(textwrap.wrap(text, int(w / 0.052)))
    h = 0.14 + 0.115 * t.count("\n")
    ax.add_patch(Rectangle((x, y - h), w, h, fc=fc, ec=ec, lw=0.7, ls=(0, (3, 2)), zorder=3))
    ax.text(x + 0.06, y - 0.07, t, ha="left", va="top", fontsize=fs, color="#3c444a",
            zorder=4, linespacing=1.3)
    return h


def title(ax, w, text, sub=None):
    ytop = ax.get_ylim()[1]
    ax.text(0.12, ytop - 0.10, text, ha="left", va="top", fontsize=9.5,
            weight="bold", color=INK)
    if sub:
        ax.text(0.12, ytop - 0.34, sub, ha="left", va="top", fontsize=7,
                color=LINE)


def legend_swim(ax, x, y):
    tag(ax, x, y, "— — —  информационный поток      ▭ задача      ◇ шлюз      ○ событие",
        fs=6.4, color=LINE)


# ---------------------------------------------------------------------------
# 1. Контекстная диаграмма (внешние связи)
# ---------------------------------------------------------------------------
def fig_context():
    w, h = 6.5, 4.9
    fig, ax = canvas(w, h)
    title(ax, w, "Рисунок 1 — Контекстная диаграмма ИС «Лапа Закона»",
          "акторы — прямоугольники со скруглением, внешние сервисы — штриховые")

    cx, cy, cw, ch = 2.28, 1.86, 2.05, 1.0
    box(ax, cx, cy, cw, ch, "ИС «Лапа Закона»\nмобильный тренажёр\nправовой грамотности",
        fc=FILL_M, fs=7.6, weight="bold", lw=1.2)

    left = [("Обучающийся\n(18–25 лет, не юрист)", 3.86),
            ("Родитель / плательщик", 2.86),
            ("Преподаватель,\nорганизация", 1.86)]
    for text, y in left:
        box(ax, 0.2, y - 0.22, 1.5, 0.62, text, fc=FILL_L, fs=6.4)
        arrow(ax, (1.7, y + 0.09), (cx, y + 0.09), style="-|>")

    right = [("ЮKassa\n(платежи)", 3.96), ("Expo Push\n(уведомления)", 3.15),
             ("Resend\n(письма, сброс пароля)", 2.34), ("Sentry\n(логи ошибок)", 1.53)]
    for text, y in right:
        box(ax, w - 1.6, y - 0.22, 1.42, 0.62, text, fc="white", ec=LINE, style="square")
        ax.patches[-1].set_linestyle((0, (3, 2)))
        arrow(ax, (cx + cw, y + 0.09), (w - 1.6, y + 0.09), style="-|>")

    box(ax, cx - 0.1, 0.72, cw + 0.2, 0.6,
        "Администратор контента\nи юрист-рецензент (веб-админка /admin/ui)",
        fc=ACCENT_BG, fs=6.4)
    arrow(ax, (cx + cw / 2, 1.32), (cx + cw / 2, cy), style="-|>")

    ax.text(0.2, 0.34, "Основной поток — REST/HTTPS (JSON);  push, e-mail и платежи — исходящие "
                       "интеграции по сети.", fontsize=6.3, color=LINE, va="top")
    return save(fig, "fig-01-context.png")


# ---------------------------------------------------------------------------
# 2. BPMN AS-IS
# ---------------------------------------------------------------------------
def fig_bpmn_asis():
    w, h = 10.4, 5.4
    fig, ax = canvas(w, h)
    title(ax, w, "Рисунок 3 — Модель процесса «получить правовой ответ» (AS-IS, BPMN 2.0)",
          "участники: пользователь, юрист, интернет-источники; УМ-1…УМ-3 — узкие места")

    lane(ax, 0.12, 3.30, w - 0.36, 1.15, "Пользователь", fc="#fafbfb")
    lane(ax, 0.12, 2.15, w - 0.36, 1.15, "Юрист", fc=FILL_BG)
    lane(ax, 0.12, 1.00, w - 0.36, 1.15, "Интернет", fc="#fafbfb")

    y1, y2, y3 = 3.88, 2.72, 1.58

    event(ax, 0.95, y1, 0.11, "", "start")
    ax.text(0.95, y1 - 0.21, "возникла\nситуация", ha="center", va="top", fontsize=6.4)
    box(ax, 1.35, y1 - 0.28, 1.35, 0.56, "Сформулировать\nвопрос", fs=6.6)
    diamond(ax, 3.35, y1, 1.3, 0.66, "Есть, у кого\nспросить?", fs=5.8)

    box(ax, 4.45, y2 - 0.3, 1.8, 0.6, "Консультация 30–60 мин,\nот 3 000 руб.", fs=6.6)
    diamond(ax, 7.0, y2, 1.2, 0.66, "Ответ\nустроил?", fs=5.8)

    box(ax, 6.55, y3 - 0.3, 1.65, 0.6, "Искать 3–5 статей,\nчитать и сравнивать", fs=6.6)
    diamond(ax, 9.0, y3, 1.3, 0.7, "Ответы\nпротиворечат?", fs=5.6)

    box(ax, 8.45, y1 - 0.29, 1.3, 0.58, "Составить план\nдействий", fs=6.6)
    event(ax, 9.97, y1, 0.11, "", "end")
    ax.text(9.97, y1 - 0.21, "решение\nнайдено", ha="center", va="top", fontsize=6.4)

    # поток
    arrow(ax, (1.06, y1), (1.35, y1))
    arrow(ax, (2.70, y1), (2.72, y1))
    tag(ax, 3.43, y1 + 0.18, "да", fs=6.2)
    polyline(ax, [(4.00, y1), (4.22, y1), (4.22, y2)])
    arrow(ax, (4.22, y2), (4.45, y2))
    tag(ax, 3.43, 3.06, "нет — ищу сам", fs=6.2)
    polyline(ax, [(3.35, y1 - 0.33), (3.35, y3), (6.55, y3)])
    arrow(ax, (6.53, y3), (6.55, y3))

    arrow(ax, (6.25, y2), (6.40, y2))
    tag(ax, 7.08, 2.02, "нет", fs=6.2)
    arrow(ax, (7.0, y2 - 0.33), (7.0, y3 + 0.3))
    polyline(ax, [(7.60, y2), (7.85, y2), (7.85, y1)])
    arrow(ax, (7.85, y1), (8.43, y1))
    tag(ax, 7.66, 2.85, "да", fs=6.2)

    arrow(ax, (8.20, y3), (8.33, y3))
    polyline(ax, [(9.0, y3 - 0.35), (9.0, 1.13), (7.45, 1.13)])
    arrow(ax, (7.45, 1.13), (7.45, y3 - 0.3))
    tag(ax, 10.14, 1.13, "да — цикл правок 20–40 мин", fs=6.0, color=ACCENT, ha="right")
    arrow(ax, (9.0, y3 + 0.35), (9.0, y1 - 0.29))
    tag(ax, 9.08, 2.35, "нет", fs=6.2)

    arrow(ax, (9.75, y1), (9.85, y1))

    for x, y, t in ((1.45, y1 - 0.52, "УМ-1"), (4.5, y2 + 0.36, "УМ-2"), (8.45, y1 - 0.52, "УМ-3")):
        tag(ax, x, y, t, fs=6.2, color=ACCENT)

    ax.text(0.12, 0.72,
            "Сценарий «нашёл сам»: 3–5 часов в 4–7 заходов, в 0,7–1,5 % случаев ответа так и нет.  "
            "Сценарий «пошёл к юристу»: 3 000–5 000 руб. за консультацию и 1–5 дней ожидания.",
            fontsize=6.6, color="#3c444a", va="top")
    ax.text(0.12, 0.46,
            "УМ-1 — поиск и перепроверка источников; УМ-2 — платное разовое обращение; "
            "УМ-3 — знание статьи не превращается в план действий.",
            fontsize=6.6, color=ACCENT, va="top")
    return save(fig, "fig-03-bpmn-asis.png")


# ---------------------------------------------------------------------------
# 3. BPMN TO-BE
# ---------------------------------------------------------------------------
def fig_bpmn_tobe():
    w, h = 10.4, 5.6
    fig, ax = canvas(w, h)
    title(ax, w, "Рисунок 4 — Модель процесса «получить правовой ответ» (TO-BE, BPMN 2.0)",
          "новые дорожки: приложение и сервер; редакция поставляет проверенный пакет")

    lane(ax, 0.12, 3.88, w - 0.36, 1.10, "Пользователь", fc="#fafbfb")
    lane(ax, 0.12, 2.86, w - 0.36, 1.02, "Приложение", fc=FILL_BG)
    lane(ax, 0.12, 1.84, w - 0.36, 1.02, "Сервер", fc="#fafbfb")
    lane(ax, 0.12, 0.82, w - 0.36, 1.02, "Редакция", fc=FILL_BG)

    ya, yb, yc, yd = 4.43, 3.37, 2.35, 1.33

    event(ax, 0.95, ya, 0.1, "", "start")
    ax.text(0.95, ya - 0.19, "ситуация", ha="center", va="top", fontsize=6.4)
    box(ax, 1.3, ya - 0.26, 1.3, 0.52, "Открыть «Учёбу»,\nвзять карточку", fs=6.4)
    box(ax, 3.0, ya - 0.26, 1.3, 0.52, "Выбрать вариант\nответа", fs=6.4)
    box(ax, 7.85, ya - 0.26, 1.45, 0.52, "Прочитать разбор,\nнорму и шаблон", fs=6.4)
    event(ax, 9.95, ya, 0.1, "", "end")
    ax.text(9.95, ya - 0.19, "ответ и план\nполучены", ha="center", va="top", fontsize=6.4)

    box(ax, 4.55, yb - 0.24, 1.55, 0.48, "GET /adaptive/next\nGET /lessons/{id}", fs=6.0)
    box(ax, 7.85, yb - 0.24, 1.45, 0.48, "POST /attempts/{id}\n/actions", fs=6.0)

    box(ax, 4.55, yc - 0.24, 1.55, 0.48, "Отбор кейса:\npriority = need × вес", fs=6.0)
    box(ax, 7.85, yc - 0.24, 1.45, 0.48, "Сверка option_id\nс ключом", fs=6.0)

    box(ax, 2.5, yd - 0.24, 1.95, 0.48, "Проверка карточки\nreview_status = approved", fs=6.0)
    box(ax, 5.3, yd - 0.24, 1.65, 0.48, "Пакет themes.json\npack_id@version", fs=6.0)

    # пользователь → приложение
    arrow(ax, (1.05, ya), (1.3, ya))
    arrow(ax, (2.6, ya), (3.0, ya))
    polyline(ax, [(3.65, ya - 0.26), (3.65, yb + 0.24)])
    arrow(ax, (3.65, yb + 0.24), (3.65, yb + 0.23))
    arrow(ax, (3.65, yb), (4.55, yb))
    tag(ax, 3.72, yb + 0.3, "запрос", fs=6.1, color=LINE)

    # приложение ↔ сервер
    polyline(ax, [(5.3, yb - 0.24), (5.3, yc + 0.24)])
    arrow(ax, (5.3, yc + 0.24), (5.3, yc + 0.23))
    polyline(ax, [(5.75, yc + 0.24), (5.75, yb - 0.24)])
    arrow(ax, (5.75, yb - 0.24), (5.75, yb - 0.23))
    tag(ax, 5.82, 2.86, "карточка без ключа", fs=6.0, color=LINE)

    # ответ → сверка → разбор
    polyline(ax, [(7.85, yb), (7.5, yb), (7.5, yc + 0.24)])
    arrow(ax, (7.5, yc + 0.24), (7.5, yc + 0.23))
    tag(ax, 7.58, yb + 0.14, "ответ", fs=6.1, color=LINE)
    polyline(ax, [(8.6, yc + 0.24), (8.6, yb - 0.24)])
    arrow(ax, (8.6, yb - 0.24), (8.6, yb - 0.23))
    polyline(ax, [(8.6, yb + 0.24), (8.6, ya - 0.26)])
    arrow(ax, (8.6, ya - 0.26), (8.6, ya - 0.25))
    tag(ax, 8.68, yb + 0.3, "разбор, награды", fs=6.0, color=LINE)

    arrow(ax, (9.3, ya), (9.85, ya))

    # пакет → отбор
    polyline(ax, [(5.85, yd + 0.24), (5.85, yc - 0.24)])
    arrow(ax, (5.85, yc - 0.24), (5.85, yc - 0.23))
    tag(ax, 5.92, yd + 0.34, "только approved и не retired", fs=5.9, color=ACCENT)
    arrow(ax, (4.45, yd), (5.3, yd))

    tag(ax, 9.8, ya - 0.46, "3–5 мин вместо 3–5 часов", fs=6.3, color=ACCENT, ha="center")

    ax.text(0.12, 0.6,
            "Результат тот же — разбор и план действий, — но без поиска: карточку выбирает сервер "
            "по слабой теме, а клиент не может назначить себе засчитываемую попытку.",
            fontsize=6.6, color="#3c444a", va="top")
    ax.text(0.12, 0.34,
            "УМ-1 и УМ-3 закрыты разбором и шаблоном в той же карточке; УМ-2 — подпиской вместо "
            "разовой консультации; проверка контента стоит до публикации (гейт на импорте и на выдаче).",
            fontsize=6.6, color=ACCENT, va="top")
    return save(fig, "fig-06-bpmn-tobe.png")


# ---------------------------------------------------------------------------
# 4. Use case
# ---------------------------------------------------------------------------
def fig_usecase():
    w, h = 6.5, 7.0
    fig, ax = canvas(w, h)
    title(ax, w, "Рисунок 5 — Диаграмма вариантов использования (UML Use Case)",
          "акторы — стикмены, прецеденты — эллипсы, <<include>> и <<extend>> — штриховые стрелки")

    ax.add_patch(Rectangle((1.55, 0.52), 3.80, 5.83, fc="#fcfcfc", ec=LINE, lw=1.0, zorder=1))
    ax.text(3.45, 6.18, "ИС «Лапа Закона»", ha="center", fontsize=8, color=INK, weight="bold")

    def actor(x, y, name):
        ax.add_patch(Circle((x, y + 0.26), 0.075, fc="white", ec=INK, lw=0.9, zorder=4))
        ax.plot([x, x], [y + 0.185, y - 0.02], color=INK, lw=0.9, zorder=4)
        ax.plot([x - 0.11, x + 0.11], [y + 0.13, y + 0.13], color=INK, lw=0.9, zorder=4)
        ax.plot([x - 0.09, x, x + 0.09], [y - 0.16, y - 0.02, y - 0.16], color=INK, lw=0.9, zorder=4)
        ax.text(x, y - 0.2, name, ha="center", va="top", fontsize=7, color=INK,
                weight="bold", linespacing=1.25)

    def uc(cx, cy, text, ww=1.35, hh=0.44, fc=FILL_L, ls="-", fs=6.3):
        ax.add_patch(Ellipse((cx, cy), ww, hh, fc=fc, ec=LINE, lw=0.9, ls=ls, zorder=2))
        ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, color=INK, zorder=3,
                linespacing=1.2)

    left = [(6.00, "Пройти онбординг"), (5.30, "Пройти урок"), (4.60, "Решить кейс"),
            (3.90, "Пройти диагностику"), (3.20, "Смотреть прогресс"),
            (2.50, "Управлять жизнями\nи гемами"), (1.80, "Оформить подписку"),
            (1.05, "Войти, сбросить пароль,\nудалить аккаунт")]
    for y, text in left:
        uc(2.44, y, text, 1.35, 0.46 if "\n" in text else 0.40)

    right = [(5.30, "Получить разбор", "-", ACCENT_BG),
             (4.10, "Проверить и подписать\nкарточку", "-", WHITE_ACC := "#f7f1f1"),
             (3.35, "Отправить рассылку", "-", "#f7f1f1"),
             (2.10, "Оплатить подписку", (0, (3, 2)), "white")]
    for y, text, ls, fc in right:
        uc(4.42, y, text, 1.30, 0.48 if "\n" in text else 0.40, fc=fc, ls=ls)

    actor(0.62, 3.60, "Обучающийся")
    actor(6.02, 3.80, "Администратор\nконтента")
    actor(6.02, 2.05, "ЮKassa")

    for y, _ in left:
        arrow(ax, (0.95, 3.62), (1.77, y), style="-", lw=0.7)
    arrow(ax, (5.85, 4.36), (5.07, 4.10), style="-", lw=0.7)
    arrow(ax, (5.75, 4.24), (5.07, 3.36), style="-", lw=0.7)
    arrow(ax, (5.85, 2.05), (5.07, 2.10), style="-", lw=0.7)

    # include / extend
    arrow(ax, (3.12, 4.60), (3.77, 5.24), style="-|>", lw=0.7, ls=(0, (3, 2)))
    tag(ax, 3.16, 5.02, "<<include>>", fs=6.0, color=LINE)
    arrow(ax, (3.12, 1.85), (3.77, 2.05), style="-|>", lw=0.7, ls=(0, (3, 2)))
    tag(ax, 3.12, 1.68, "<<extend>>", fs=6.0, color=LINE)

    ax.text(0.22, 0.42,
            "Сплошная линия — ассоциация актора с прецедентом.\n"
            "«Решить кейс» обязательно включает «Получить разбор» (<<include>>).\n"
            "«Оформить подписку» дополняет «Оплатить подписку» (<<extend>>).\n"
            "Розовым — прецеденты редакции контента и юриста.",
            fontsize=6.2, color=LINE, va="top", linespacing=1.5)
    return save(fig, "fig-07-usecase.png")


# ---------------------------------------------------------------------------
# 5. Компонентная архитектура
# ---------------------------------------------------------------------------
def fig_arch():
    w, h = 6.5, 6.6
    fig, ax = canvas(w, h)
    title(ax, w, "Рисунок 6 — Компонентная архитектура (UML Component)",
          "один backend по доменным модулям; клиент тонкий — вся логика на сервере")

    # 1. клиенты
    box(ax, 0.22, 5.42, 3.05, 0.62,
        "Мобильное приложение (Expo / React Native)\niOS + Android: экраны, кэш запросов, сессия",
        fc=BLUE_BG, fs=6.4, style="square")
    box(ax, 3.42, 5.42, 1.55, 0.62, "Веб-админка\n(статические файлы)", fc="white", fs=6.4, style="square")
    box(ax, 5.12, 5.42, 1.15, 0.62, "Внешние\nклиенты API", fc="white", fs=6.4, style="square")

    # 2. API
    box(ax, 0.22, 4.25, 6.05, 0.78,
        "API-слой FastAPI: 48 эндпоинтов, схемы Pydantic, схема OpenAPI\n"
        "middleware: GZip → CORS → rate-limit (300/мин) → Sentry",
        fc=FILL_M, fs=6.6, style="square", lw=1.1)
    for x in (1.74, 4.19, 5.69):
        arrow(ax, (x, 5.42), (x, 5.03), style="-|>")

    # 3. модули
    ax.add_patch(Rectangle((0.22, 2.85), 6.05, 1.12, fc="#fbfbfb", ec=LINE, lw=0.9, zorder=1.5))
    ax.text(0.31, 3.87, "Доменные модули (12)", fontsize=6.6, color=INK, weight="bold", va="top")
    mods = ["auth", "user", "adaptive", "content", "progress", "gamification",
            "notifications", "payments", "mascot", "admin", "analytics", "storage"]
    for i, m in enumerate(mods):
        col, row = i % 6, i // 6
        box(ax, 0.32 + col * 0.985, 3.0 + (1 - row) * 0.42, 0.92, 0.33, m, fc=FILL_L, fs=6.0)
    arrow(ax, (3.24, 4.25), (3.24, 3.97), style="-|>")

    # 4. сквозные механизмы
    box(ax, 0.22, 1.95, 2.95, 0.62, "Движок отбора кейсов\nneed, priority, окно 5 ответов",
        fc=ACCENT_BG, fs=6.4, style="square")
    box(ax, 3.3, 1.95, 1.35, 0.62, "Кэш Redis\n(graceful off)", fc=FILL_L, fs=6.4, style="square")
    box(ax, 4.79, 1.95, 1.48, 0.62, "Файл контента\nthemes.json", fc=FILL_L, fs=6.4, style="square")
    arrow(ax, (1.7, 2.85), (1.7, 2.57), style="-|>")
    arrow(ax, (5.1, 2.85), (5.1, 2.57), style="-|>")
    arrow(ax, (3.17, 2.26), (3.3, 2.26), style="-|>", lw=0.8, ls=(0, (3, 2)))

    # 5. хранилища
    box(ax, 0.22, 1.05, 3.0, 0.62, "PostgreSQL 15+\n19 таблиц, 26 миграций", fc=FILL_D, fs=6.4, style="square")
    box(ax, 3.35, 1.05, 1.35, 0.62, "Пакет themes.json\nна диске (v1.0)", fc=FILL_D, fs=6.0, style="square")
    box(ax, 4.84, 1.05, 1.43, 0.62, "S3-совместимое\nхранилище", fc=FILL_D, fs=6.4, style="square")
    for x in (1.72, 4.02, 5.55):
        arrow(ax, (x, 1.95), (x, 1.67), style="-|>")

    # 6. внешние сервисы
    ext = [("ЮKassa\nREST + webhook", 0.22), ("Expo Push API", 1.75),
           ("Resend (e-mail)", 3.28), ("Sentry", 4.81)]
    for text, x in ext:
        box(ax, x, 0.3, 1.42, 0.58, text, fc="white", fs=6.2, style="square")
        arrow(ax, (x + 0.71, 1.05), (x + 0.71, 0.88), style="<|-|>", lw=0.7, ls=(0, (3, 2)))

    ax.text(0.22, 0.06, "Сплошная стрелка — вызов внутри системы, штриховая — интеграция по сети",
            fontsize=6.1, color=LINE)
    return save(fig, "fig-09-arch.png")


# ---------------------------------------------------------------------------
# 6. ERD
# ---------------------------------------------------------------------------
def fig_er():
    w, h = 10.9, 6.9
    fig, ax = canvas(w, h)
    title(ax, w, "Рисунок 7 — ER-диаграмма базы данных (нотация «вороньи лапки»)",
          "19 таблиц; у 18 внешних ключей на users ON DELETE CASCADE; контент в БД не хранится")

    HF, LH = 0.25, 0.155

    def table(x, ytop, tw, name, fields, fc=FILL_M, badge=""):
        hh = HF + LH * len(fields)
        ax.add_patch(Rectangle((x, ytop - hh), tw, hh, fc="white", ec=LINE, lw=0.8, zorder=3))
        ax.add_patch(Rectangle((x, ytop - HF), tw, HF, fc=fc, ec=LINE, lw=0.8, zorder=4))
        ax.text(x + 0.07, ytop - HF / 2, name, fontsize=6.3, color=INK, weight="bold",
                va="center", zorder=5)
        if badge:
            ax.text(x + tw - 0.06, ytop - HF / 2, badge, fontsize=5.2, color=ACCENT,
                    va="center", ha="right", zorder=5)
        for i, f in enumerate(fields):
            ax.text(x + 0.07, ytop - HF - LH / 2 - i * LH, f, fontsize=5.3, color="#3c444a",
                    va="center", zorder=5)
        return {"x": x, "w": tw, "y": ytop - hh, "mid": ytop - hh / 2,
                "top": ytop, "right": x + tw}

    def one(cx, cy):
        ax.add_patch(Circle((cx, cy), 0.035, fc="white", ec=LINE, lw=0.8, zorder=6))

    def many(cx, cy, left=True):
        sgn = -1 if left else 1
        for dy in (-0.06, 0, 0.06):
            ax.plot([cx, cx + sgn * 0.09], [cy, cy + dy], color=LINE, lw=0.8, zorder=6)

    def hline(x0, x1, y, lw=0.8):
        ax.plot([x0, x1], [y, y], color=LINE, lw=lw, zorder=5)

    def vline(x, y0, y1, lw=0.8):
        ax.plot([x, x], [y0, y1], color=LINE, lw=lw, zorder=5)

    TOP = 5.72

    # --- A: аутентификация
    ax.text(0.2, 5.86, "Аутентификация и профиль", fontsize=6.4, weight="bold", color=INK)
    a = [table(0.2, TOP, 1.95, "refresh_tokens",
               ["id UUID PK", "user_id UUID FK", "expires_at TIMESTAMPTZ"]),
         table(0.2, 4.92, 1.95, "password_reset_tokens",
               ["id UUID PK", "user_id UUID FK", "token_hash, expires_at"]),
         table(0.2, 4.12, 1.95, "user_achievements",
               ["id UUID PK", "user_id UUID FK", "code, unlocked_at"])]

    # --- B: корень + адаптивное обучение
    users = table(2.42, TOP, 2.4, "users",
                  ["id UUID PK", "email VARCHAR UNIQUE", "username, hashed_password",
                   "xp, level, streak, gems", "lives, lives_updated_at",
                   "daily_goal, league, onboarded", "bear_outfit JSONB", "created_at"],
                  fc=FILL_D, badge="корень дерева")
    ax.text(4.3, users["y"] - 0.22, "Адаптивное обучение", fontsize=6.4, weight="bold",
            color=INK, va="top")
    b1 = table(2.42, 3.84, 2.4, "adaptive_states",
               ["user_id UUID PK/FK UNIQUE", "seq INTEGER", "open_attempt_id VARCHAR",
                "release_key, weights JSONB"])
    b2 = table(2.42, 2.87, 2.4, "adaptive_observations",
               ["id UUID PK", "user_id UUID FK", "attempt_id VARCHAR UNIQUE",
                "topic_id, item_id, correct, voided"])
    b3 = table(2.42, 1.82, 2.4, "mascot_phrases", ["id UUID PK", "trigger, weight INTEGER"],
               badge="справочник")

    # --- C: журналы и связки
    c1 = table(5.12, 3.92, 2.45, "adaptive_attempts",
               ["id VARCHAR 'a{seq}' PK", "user_id UUID FK", "item_id, lesson_id, topic_id",
                "mode, origin, status, counted", "selected_option_id, correct"])
    c2 = table(5.12, 2.72, 2.45, "adaptive_seen_families",
               ["user_id UUID FK", "family_id VARCHAR", "UNIQUE (user_id, family_id)"])
    c3 = table(5.12, 1.92, 2.45, "adaptive_topic_priorities",
               ["user_id UUID FK", "topic_id VARCHAR", "n, errors, need, priority, state"])
    c4 = table(5.12, 1.14, 2.45, "user_shown_phrases",
               ["user_id UUID FK", "phrase_id UUID FK → mascot_phrases"])

    # --- D: геймификация, деньги, уведомления
    ax.text(8.0, 5.86, "Геймификация, деньги, уведомления", fontsize=6.4, weight="bold",
            color=INK, va="top", linespacing=1.3)
    d = []
    specs = [("daily_xp", ["user_id FK · day", "xp INTEGER"]),
             ("subscriptions", ["user_id FK", "plan, status"]),
             ("payment_history", ["user_id FK", "amount, status"]),
             ("notifications", ["user_id FK", "type, read_at"]),
             ("push_tokens", ["user_id FK", "token UNIQUE"]),
             ("notification_settings", ["user_id FK UNIQUE"]),
             ("notification_deliveries", ["user_id FK", "UNIQUE (user_id, type, day)"]),
             ("user_mascot_state", ["user_id FK", "last_phrase_id FK"])]
    for i, (name, fields) in enumerate(specs):
        d.append(table(8.0, TOP - i * 0.60, 2.0, name, fields))

    # --- связи
    one(2.3, users["mid"])
    hline(2.3, users["x"], users["mid"])
    for t in a:
        hline(2.3, t["right"], t["mid"])
        many(t["right"], t["mid"], left=False)
    vline(2.3, a[0]["mid"], a[-1]["mid"])

    # users → adaptive_states (вниз)
    one_x = users["x"] + 0.55
    vline(one_x, users["y"], b1["top"])
    many(one_x, b1["top"], left=True)

    # ствол к колонке C между колонками B и C
    spine_x = 4.95
    hline(users["right"], spine_x, users["y"] + 0.02)
    vline(spine_x, users["y"] + 0.02, c4["mid"])
    for t in (c1, c2, c3, c4):
        hline(spine_x, t["x"], t["mid"])
        many(t["x"], t["mid"], left=False)

    # users → колонка D: шина над таблицами
    hline(users["right"], 7.86, 5.55)
    vline(7.86, 5.55, d[-1]["mid"])
    for t in d:
        hline(7.86, t["x"], t["mid"])
        many(t["x"], t["mid"], left=False)

    # mascot_phrases → user_shown_phrases
    one(b3["right"], b3["mid"])
    hline(b3["right"], 5.04, b3["mid"])
    vline(5.04, b3["mid"], c4["mid"])
    hline(5.04, c4["x"], c4["mid"])

    ax.text(0.2, 0.42,
            "○ — сторона «один»;  «воронья лапка» — сторона «многие» (внешний ключ user_id). "
            "Удаление пользователя каскадно уносит все его строки.",
            fontsize=6.1, color=LINE, va="top")
    ax.text(0.2, 0.2,
            "Контент (6 тем, 30 уроков, 90 карточек, 72 нормы) в базе не хранится: пакет "
            "themes.json версионируется целиком как pack_id@version.",
            fontsize=6.1, color=ACCENT, va="top")
    return save(fig, "fig-10-er.png")


# ---------------------------------------------------------------------------
# 7. Sequence
# ---------------------------------------------------------------------------
def fig_sequence():
    w, h = 6.5, 6.6
    fig, ax = canvas(w, h)
    title(ax, w, "Рисунок 8 — Диаграмма последовательности: решение кейса (UML)",
          "сервер сверяет ответ с ключом и сам решает, засчитывать ли попытку")

    lifelines = [("Пользователь", 0.62), ("Экран урока", 1.78),
                 ("API /adaptive", 3.05), ("Движок, пакет", 4.42), ("PostgreSQL", 5.78)]
    top = 5.7
    for name, x in lifelines:
        box(ax, x - 0.52, top, 1.04, 0.46, name, fc=FILL_L, fs=6.4)
        ax.plot([x, x], [top, 0.66], color=LINE, lw=0.7, ls=(0, (4, 3)), zorder=1)

    def msg(y, x0, x1, text, ls="-", fs=6.0, color=INK, dy=0.05):
        arrow(ax, (x0, y), (x1, y), style="-|>", lw=0.8, ls=ls)
        ax.text((x0 + x1) / 2, y + dy, text, ha="center", va="bottom", fontsize=fs,
                color=color, zorder=6)

    msg(5.12, 0.62, 1.78, "выбрать карточку")
    msg(4.78, 1.78, 3.05, "POST /attempts {item_id, mode: check}")
    msg(4.44, 3.05, 4.42, "engine.choose()")
    msg(4.10, 4.42, 5.78, "SELECT состояние, seq")
    msg(3.76, 5.78, 4.42, "ok", ls=(0, (3, 2)))
    msg(3.42, 4.42, 3.05, "item без ключа и разбора", ls=(0, (3, 2)))
    msg(3.08, 3.05, 5.78, "INSERT adaptive_attempts")
    msg(2.74, 3.05, 1.78, "карточка без ключа", ls=(0, (3, 2)))
    msg(2.40, 1.78, 0.62, "показать вариант ответа", ls=(0, (3, 2)))

    ax.add_patch(Rectangle((0.5, 1.28), 5.82, 0.92, fc="#fbfbfb", ec=GRID, lw=0.6, zorder=0))
    ax.text(0.54, 2.18, "alt", fontsize=5.8, color=LINE, va="top", weight="bold")
    ax.text(2.9, 2.18, "[пользователь выбрал вариант]", fontsize=5.6, color=LINE, va="top")
    msg(1.92, 0.62, 1.78, "тап по варианту")
    msg(1.58, 1.78, 3.05, "POST /attempts/{id}/actions {option_id}")
    msg(1.34, 3.05, 4.42, "сверка option_id с ключом", fs=5.8)

    msg(0.98, 4.42, 3.05, "correct, counted, reason", ls=(0, (3, 2)))
    msg(0.66, 3.05, 5.78, "UPDATE attempt, INSERT observation")

    ax.text(0.12, 0.30,
            "Ответ «ключ, разбор, нормы, награды» уходит клиенту тем же вызовом; "
            "отозванная карточка закрывает попытку без зачёта,\n"
            "а при исчерпанных жизнях сервер отвечает 409 {code: no_lives} и урок не начинается.",
            fontsize=6.0, color=LINE, va="top", linespacing=1.5)
    return save(fig, "fig-11-sequence.png")


# ---------------------------------------------------------------------------
# 8б. Диаграмма развёртывания
# ---------------------------------------------------------------------------
def fig_deploy():
    w, h = 6.5, 4.5
    fig, ax = canvas(w, h)
    title(ax, w, "Рисунок 9 — Диаграмма развёртывания (UML Deployment)",
          "узлы — трёхмерные блоки, артефакты — подписи внутри; гибридное размещение")

    def node(x, y, ww, hh, name, artifacts, fc=FILL_BG):
        # «трёхмерный» блок
        dx, dy = 0.12, 0.1
        ax.add_patch(Polygon([(x, y), (x + ww, y), (x + ww + dx, y + dy),
                              (x + dx, y + dy)], closed=True, fc=FILL_M, ec=LINE, lw=0.8, zorder=2))
        ax.add_patch(Polygon([(x + ww, y), (x + ww + dx, y + dy), (x + ww + dx, y + hh + dy),
                              (x + ww, y + hh)], closed=True, fc=FILL_D, ec=LINE, lw=0.8, zorder=2))
        ax.add_patch(Rectangle((x, y), ww, hh, fc=fc, ec=LINE, lw=0.9, zorder=3))
        ax.text(x + 0.07, y + hh - 0.13, name, fontsize=6.2, weight="bold", color=INK,
                va="center", zorder=4)
        ax.text(x + 0.07, y + hh - 0.32, artifacts, fontsize=5.5, color="#3c444a",
                va="top", zorder=4, linespacing=1.35)

    node(0.2, 2.62, 1.95, 1.05, "«device» Смартфон",
         "мобильное приложение\n(Expo, JS-бандл)\nлокальный кэш запросов", fc=BLUE_BG)
    node(0.2, 1.32, 1.95, 0.95, "«device» Магазин\nприложений",
         "сборки EAS, OTA-обновления", fc="white")
    node(2.55, 2.05, 2.05, 1.62, "«node» Облачный хост",
         "контейнер uvicorn:\nAPI FastAPI (48 ручек)\nстатика /admin/ui\nпакет themes.json", fc=FILL_BG)
    node(2.55, 0.55, 2.05, 0.95, "«node» Managed\nPostgreSQL 15",
         "19 таблиц, миграции Alembic", fc=FILL_D)
    node(4.95, 2.9, 1.35, 0.78, "«node» Redis",
         "кэш, rate-limit", fc=FILL_L)
    node(4.95, 1.95, 1.35, 0.78, "«node» S3", "файлы, аватары", fc=FILL_L)
    node(4.95, 0.55, 1.35, 1.2, "«node»\nВнешние сервисы",
         "ЮKassa\nExpo Push\nResend\nSentry", fc="white")

    def link(p0, p1, label="", ls="-", rad=0.0):
        arrow(ax, p0, p1, style="-|>", lw=0.8, ls=ls, rad=rad, head=6)
        if label:
            ax.text((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 + 0.07, label, fontsize=5.6,
                    color=LINE, ha="center", zorder=6,
                    bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none"))

    link((2.15, 3.2), (2.55, 3.2), "HTTPS 443")
    link((1.18, 2.62), (1.18, 2.27), "сборка/обновление", ls=(0, (3, 2)))
    link((4.6, 2.55), (4.95, 3.05), "TCP 6379")
    link((4.6, 2.3), (4.95, 2.3), "S3 API")
    link((4.6, 2.1), (4.95, 1.4), "HTTPS\nвебхуки", ls=(0, (3, 2)))
    link((3.6, 2.05), (3.6, 1.5), "asyncpg 5432")

    ax.text(0.2, 0.36,
            "Планировщик рассылки запускается извне (cron) и вызывает "
            "POST /admin/content/notifications/dispatch; идемпотентность даёт\n"
            "уникальный индекс (user_id, type, day) в notification_deliveries — "
            "отдельного узла-очереди в решении нет.",
            fontsize=5.9, color=LINE, va="top", linespacing=1.5)
    return save(fig, "fig-12-deploy.png")


# ---------------------------------------------------------------------------
# 9. Сравнение показателей AS-IS / TO-BE
# ---------------------------------------------------------------------------
def fig_metrics():
    w, h = 6.5, 3.5
    fig, ax = plt.subplots(figsize=(w, h), dpi=260)
    fig.subplots_adjust(left=0.40, right=0.96, top=0.86, bottom=0.13)

    labels = ["Время до ответа,\nмин", "Стоимость одного\nразбора, руб.",
              "Число шагов\nв процессе", "Доля ситуаций\nбез плана, %"]
    asis = [240, 3000, 11, 70]
    tobe = [5, 25, 6, 12]
    y = range(len(labels))
    bar_h = 0.34
    ax.barh([i + bar_h / 2 for i in y], asis, height=bar_h, color="#c9cfd2",
            edgecolor="#5b656c", linewidth=0.7, label="AS-IS")
    ax.barh([i - bar_h / 2 for i in y], tobe, height=bar_h, color="#8c3232",
            edgecolor="#5b656c", linewidth=0.7, label="TO-BE")
    ax.set_yticks(list(y))
    ax.set_yticklabels(labels, fontsize=7)
    ax.invert_yaxis()
    ax.tick_params(axis="x", labelsize=7)
    ax.set_xscale("symlog", linthresh=10)
    ax.set_xlim(0, 5000)
    ax.set_xticks([0, 10, 100, 1000, 5000])
    ax.set_xticklabels(["0", "10", "100", "1000", "5000"])
    ax.grid(axis="x", color="#e2e6e8", lw=0.6)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for spine in ("left", "bottom"):
        ax.spines[spine].set_color("#5b656c")
    for i, (a, b) in enumerate(zip(asis, tobe)):
        ax.text(a * 1.25 + 0.6, i + bar_h / 2, "%d" % a, va="center", fontsize=6.4, color="#3c444a")
        ax.text(b * 1.35 + 0.6, i - bar_h / 2, "%d" % b, va="center", fontsize=6.4,
                color="#8c3232", weight="bold")
    ax.legend(fontsize=7, frameon=False, loc="lower right", bbox_to_anchor=(1.0, 0.02))
    ax.set_title("Рисунок 2 — Показатели процесса AS-IS и TO-BE",
                 fontsize=8.5, loc="left", pad=10, color=INK)
    return save(fig, "fig-02-metrics.png")


def main():
    paths = [fig_context(), fig_metrics(), fig_bpmn_asis(), fig_bpmn_tobe(), fig_usecase(),
             fig_arch(), fig_er(), fig_sequence(), fig_deploy()]
    for p in paths:
        print("saved", p)


if __name__ == "__main__":
    main()
