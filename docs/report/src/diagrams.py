# -*- coding: utf-8 -*-
"""Диаграммы к отчёту по ЛР «Лапа Закона».

Стиль — нейтральный технический: тонкие линии, серая заливка, один акцент.
Нотации: контекстная схема, BPMN 2.0 (AS-IS / TO-BE), UML Use Case,
UML Component, UML Sequence, UML Deployment, ERD («вороньи лапки»).

Правила, которых придерживается файл:
* номера рисунков НЕ впечатываются в картинку — нумерацию даёт подпись в DOCX,
  иначе номера в подписи и на схеме расходятся;
* подписи элементов переносятся только по явным переводам строки, чтобы слова
  не рвались посередине («Сформулировать / вопрос», а не «Сформулироват/ь»);
* ни одна линия не проходит сквозь текст или другую таблицу.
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

CHAR_PER_INCH = 0.0072      # доля дюйма на символ при кегле 1 pt (DejaVu)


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


def fit_lines(text, width, fs):
    """Перенос только длинных строк; явные \\n сохраняются."""
    limit = max(6, int(width / (fs * CHAR_PER_INCH)))
    out = []
    for ln in str(text).split("\n"):
        if len(ln) <= limit:
            out.append(ln)
        else:
            out.extend(textwrap.wrap(ln, limit, break_long_words=False))
    return "\n".join(out)


def box(ax, x, y, w, h, text="", fc=FILL_L, ec=LINE, lw=0.9, fs=8, weight="normal",
        radius=0.06, color=INK, align="center", pad=0.07, style="round", zorder=2,
        va="center"):
    """Прямоугольник с текстом; (x, y) — левый нижний угол."""
    if style == "round":
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=%s" % radius,
                           fc=fc, ec=ec, lw=lw, zorder=zorder)
    else:
        p = Rectangle((x, y), w, h, fc=fc, ec=ec, lw=lw, zorder=zorder)
    ax.add_patch(p)
    if text:
        t = fit_lines(text, w - 2 * pad, fs)
        if align == "center":
            ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fs,
                    color=color, weight=weight, zorder=zorder + 1, linespacing=1.35)
        else:
            yy = y + h / 2 if va == "center" else y + h - pad
            ax.text(x + pad, yy, t, ha="left", va="center" if va == "center" else "top",
                    fontsize=fs, color=color, weight=weight, zorder=zorder + 1, linespacing=1.35)
    return p


def lane(ax, x, y, w, h, label, fc=FILL_BG):
    ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=LINE, lw=0.8, zorder=1))
    ax.add_patch(Rectangle((x, y), 1.0, h, fc=FILL_M, ec=LINE, lw=0.8, zorder=1.5))
    fs = 7.2
    while fs > 4.6 and len(label) * fs * CHAR_PER_INCH > h - 0.12:
        fs -= 0.4
    ax.text(x + 0.5, y + h / 2, label, ha="center", va="center", fontsize=fs,
            color=INK, rotation=90, zorder=2, weight="bold")


def arrow(ax, p0, p1, points=None, color=LINE, lw=0.9, style="-|>", ls="-",
          head=7, zorder=3):
    pts = [p0] + list(points or []) + [p1]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        last = i == len(pts) - 2
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle=style if last else "-",
                                     mutation_scale=head, lw=lw, color=color, ls=ls,
                                     shrinkA=0, shrinkB=0, zorder=zorder))


def polyline(ax, pts, color=LINE, lw=0.9, ls="-", zorder=3):
    for a, b in zip(pts, pts[1:]):
        ax.plot([a[0], b[0]], [a[1], b[1]], color=color, lw=lw, ls=ls, zorder=zorder,
                solid_capstyle="butt")


def chain(ax, pts, color=LINE, lw=0.9, ls="-", style="-|>", head=7, zorder=3):
    """Ломаная, у последнего сегмента — стрелка."""
    polyline(ax, pts[:-1], color=color, lw=lw, ls=ls, zorder=zorder)
    ax.add_patch(FancyArrowPatch(pts[-2], pts[-1], arrowstyle=style, mutation_scale=head,
                                 lw=lw, color=color, ls=ls, shrinkA=0, shrinkB=0,
                                 zorder=zorder))


def event(ax, cx, cy, r, label="", kind="start", fs=6.4, dy=None):
    lw = 0.9 if kind == "start" else 2.4
    ax.add_patch(Circle((cx, cy), r, fc="white", ec=INK, lw=lw, zorder=3))
    if label:
        d = dy if dy is not None else -r - 0.06
        ax.text(cx, cy + d, label, ha="center", va="top" if d < 0 else "bottom",
                fontsize=fs, color=INK, zorder=4, linespacing=1.3)


def diamond(ax, cx, cy, w, h, label, fs=5.9):
    pts = [(cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2), (cx - w / 2, cy)]
    ax.add_patch(Polygon(pts, closed=True, fc="white", ec=INK, lw=0.9, zorder=3))
    ax.text(cx, cy, fit_lines(label, w * 0.52, fs), ha="center", va="center",
            fontsize=fs, color=INK, zorder=4, linespacing=1.25)


def tag(ax, x, y, text, fs=6.2, color=BLUE, ha="left", va="center", bg="white"):
    ax.text(x, y, text, fontsize=fs, color=color, ha=ha, va=va, zorder=6,
            bbox=dict(boxstyle="round,pad=0.16", fc=bg, ec="none"))


def title(ax, text, sub=None):
    h = ax.get_ylim()[1]
    ax.text(0.12, h - 0.10, text, ha="left", va="top", fontsize=9.2, weight="bold", color=INK)
    if sub:
        ax.text(0.12, h - 0.32, sub, ha="left", va="top", fontsize=6.8, color=LINE)


def footer(ax, lines, y=0.16, color="#3c444a", fs=6.3):
    for i, ln in enumerate(lines):
        ax.text(0.12, y + (len(lines) - 1 - i) * 0.19, ln, ha="left", va="bottom",
                fontsize=fs, color=color if i == 0 else ACCENT)


# ---------------------------------------------------------------------------
# 1. Контекстная диаграмма
# ---------------------------------------------------------------------------
def fig_context():
    w, h = 6.8, 5.5
    fig, ax = canvas(w, h)
    title(ax, "Контекстная диаграмма ИС «Лапа Закона»",
          "акторы — скруглённые блоки, внешние сервисы — штриховые")

    cx, cy, cw, ch = 2.35, 2.42, 2.0, 1.05
    box(ax, cx, cy, cw, ch, "ИС «Лапа Закона»\nмобильный тренажёр\nправовой грамотности",
        fc=FILL_M, fs=7.4, weight="bold", lw=1.2)

    left = [("Обучающийся\n(18–25 лет)", 4.06),
            ("Родитель / плательщик", 3.06),
            ("Преподаватель,\nорганизация", 2.06),
            ("Администратор контента,\nюрист-рецензент", 1.06)]
    for text, y in left:
        box(ax, 0.2, y - 0.24, 1.45, 0.62, text, fc=FILL_L, fs=6.3)
        arrow(ax, (1.65, y + 0.07), (cx, y + 0.07), style="-|>")

    right = [("ЮKassa\nплатежи", 4.34), ("Expo Push\nуведомления", 3.62),
             ("Resend\nписьма", 2.90), ("Amplitude\nаналитика", 2.18),
             ("Sentry\nошибки", 1.46)]
    for text, y in right:
        box(ax, w - 1.55, y - 0.22, 1.4, 0.58, text, fc="white", fs=6.2, style="square")
        ax.patches[-1].set_linestyle((0, (3, 2)))
        arrow(ax, (cx + cw, y + 0.07), (w - 1.55, y + 0.07), style="-|>", lw=0.8,
              ls=(0, (3, 2)))

    footer(ax, ["Основной поток — REST/HTTPS (JSON) от клиента к API; "
                "обмен с сервисами — по сети.",
                "Amplitude, Sentry и push работают «в фоне»: их ошибка не ломает урок."], y=0.14)
    return save(fig, "fig-01-context.png")


# ---------------------------------------------------------------------------
# 2. Показатели AS-IS / TO-BE (малые кратные, у каждого своя шкала)
# ---------------------------------------------------------------------------
def fig_metrics():
    w, h = 6.6, 4.05
    data = [("Время до готового плана, мин", 240, 5, "в 48 раз быстрее"),
            ("Стоимость одного разбора, руб.", 3000, 25, "в 120 раз дешевле"),
            ("Число шагов процесса", 11, 6, "почти вдвое короче"),
            ("Ситуаций без плана действий, %", 70, 12, "в 5,8 раза реже")]
    fig, axes = plt.subplots(2, 2, figsize=(w, h), dpi=260)
    fig.subplots_adjust(left=0.17, right=0.97, top=0.76, bottom=0.13, wspace=0.62, hspace=0.52)
    for ax, (name, a, b, note) in zip(axes.ravel(), data):
        ax.barh([1], [a], height=0.50, color="#c9cfd2", edgecolor=LINE, lw=0.7)
        ax.barh([0], [b], height=0.50, color=ACCENT, edgecolor=LINE, lw=0.7)
        ax.set_yticks([1, 0])
        ax.set_yticklabels(["AS-IS", "TO-BE"], fontsize=6.4)
        ax.set_ylim(-0.44, 1.95)
        ax.set_xlim(0, a * 1.30)
        ax.tick_params(axis="x", labelsize=5.6, length=2)
        ax.grid(axis="x", color="#eef1f2", lw=0.6)
        ax.set_axisbelow(True)
        for s_ in ("top", "right"):
            ax.spines[s_].set_visible(False)
        for s_ in ("left", "bottom"):
            ax.spines[s_].set_color(LINE)
            ax.spines[s_].set_linewidth(0.7)
        ax.text(a, 1, " %s" % a, va="center", fontsize=6.2, color="#3c444a")
        ax.text(b, 0, " %s" % b, va="center", fontsize=6.4, color=ACCENT, weight="bold")
        ax.text(a * 0.02, 1.72, note, fontsize=5.9, color=ACCENT, style="italic",
                va="center", ha="left")
        ax.set_title(name, fontsize=6.9, loc="left", color=INK, pad=4,
                     x=-0.30, y=1.02)
    fig.text(0.02, 0.955, "Показатели процесса «получить правовой ответ»: как есть и как будет",
             fontsize=9.2, weight="bold", color=INK)
    fig.text(0.02, 0.905, "у каждого показателя своя шкала — сравниваются пары «до/после», "
                          "а не абсолютные величины между собой",
             fontsize=6.8, color=LINE)
    path = os.path.join(FIG, "fig-02-metrics.png")
    os.makedirs(FIG, exist_ok=True)
    fig.savefig(path, dpi=260, facecolor="white")
    plt.close(fig)
    return path


# ---------------------------------------------------------------------------
# 3. BPMN AS-IS
# ---------------------------------------------------------------------------
def fig_bpmn_asis():
    w, h = 11.4, 5.35
    fig, ax = canvas(w, h)
    title(ax, "Процесс «получить правовой ответ» — модель AS-IS (BPMN 2.0)",
          "три ветви: обратиться к юристу, искать самостоятельно, отложить; "
          "красным — узкие места УМ-1…УМ-4")

    lane(ax, 0.12, 3.72, w - 0.36, 1.16, "Пользователь", fc="#fafbfb")
    lane(ax, 0.12, 2.52, w - 0.36, 1.20, "Юрист", fc=FILL_BG)
    lane(ax, 0.12, 1.32, w - 0.36, 1.20, "Интернет", fc="#fafbfb")

    # --- дорожка «Пользователь»
    event(ax, 1.30, 4.30, 0.11, "")
    ax.text(1.46, 4.30, "возникла\nситуация", fontsize=5.9, color=INK, va="center",
            ha="left", linespacing=1.25)
    box(ax, 2.15, 4.02, 1.40, 0.56, "Сформулировать\nвопрос", fs=6.5)
    arrow(ax, (1.41, 4.30), (2.15, 4.30))

    diamond(ax, 4.55, 4.30, 1.60, 0.94, "Как\nдействовать?")
    arrow(ax, (3.55, 4.30), (3.75, 4.30))

    # «отложить» — правая ветвь
    event(ax, 5.92, 4.30, 0.11, "")
    arrow(ax, (5.25, 4.30), (5.81, 4.30))
    tag(ax, 5.31, 4.45, "отложить", fs=5.9, color=BLUE, ha="left")
    ax.text(5.92, 4.14, "решение\nотложено", fontsize=5.9, color=INK, va="top",
            ha="center", linespacing=1.25)

    # --- «к юристу»: от нижней вершины шлюза строго в задачу
    box(ax, 3.40, 2.72, 1.80, 0.64, "Консультация 30–60 мин,\nот 3 000 руб.", fs=6.3)
    chain(ax, [(4.55, 3.83), (4.55, 3.36)])
    tag(ax, 4.63, 3.60, "к юристу", fs=5.9, color=BLUE, ha="left")
    diamond(ax, 6.85, 3.04, 1.50, 0.86, "Ответ\nустроил?")
    arrow(ax, (5.20, 3.04), (6.10, 3.04))

    # --- «сам»: выход с левой грани шлюза, спуск в дорожку «Интернет»
    box(ax, 3.45, 1.68, 2.10, 0.66, "Искать 3–5 статей,\nчитать и сравнивать", fs=6.3)
    chain(ax, [(4.36, 3.95), (2.95, 3.95), (2.95, 2.01), (3.45, 2.01)])
    tag(ax, 3.02, 3.44, "сам", fs=5.9, color=BLUE, ha="left")

    # --- проверка найденного
    diamond(ax, 6.90, 1.98, 1.55, 0.88, "Ответы\nпротиворечат?")
    arrow(ax, (5.55, 1.98), (6.13, 1.98))

    # да — цикл правок
    chain(ax, [(6.90, 1.54), (6.90, 1.44), (4.60, 1.44), (4.60, 1.68)])
    tag(ax, 4.68, 1.56, "да — цикл правок 20–40 мин", fs=5.7, color=ACCENT, ha="left")

    # --- план действий и конец
    box(ax, 8.60, 4.02, 1.55, 0.56, "Составить план\nдействий", fs=6.3)
    event(ax, 10.55, 4.30, 0.11, "")
    arrow(ax, (10.15, 4.30), (10.44, 4.30))
    ax.text(10.55, 4.16, "решение\nнайдено", fontsize=5.9, color=INK, va="top",
            ha="center", linespacing=1.25)

    # «ответ устроил?» да → план
    chain(ax, [(6.85, 3.47), (6.85, 4.44), (8.60, 4.44)])
    tag(ax, 6.93, 4.54, "да", fs=5.9, ha="left")
    # «ответ устроил?» нет → искать самому
    chain(ax, [(6.85, 2.61), (6.85, 2.40), (5.30, 2.40), (5.30, 2.34)])
    tag(ax, 6.94, 2.34, "нет", fs=5.9, ha="left")
    # «ответы противоречат?» нет → план
    chain(ax, [(7.68, 1.98), (8.80, 1.98), (8.80, 4.02)])
    tag(ax, 7.78, 2.12, "нет", fs=5.9, ha="left")

    for x, y, t, ha in ((3.52, 1.54, "УМ-1", "left"), (3.50, 2.58, "УМ-2", "left"),
                        (8.66, 4.66, "УМ-3", "left"), (5.72, 2.14, "УМ-4", "center")):
        tag(ax, x, y, t, fs=5.8, color=ACCENT, ha=ha)

    footer(ax, ["Сам: 3–5 часов в 4–7 заходов. К юристу: 3 000–5 000 руб. и 1–5 дней ожидания. "
                "Отложено: вопрос остаётся нерешённым.",
                "УМ-1 поиск и перепроверка источников · УМ-2 платное разовое обращение · "
                "УМ-3 норма не превращается в план · УМ-4 ответ никак не проверяется"], y=0.62)
    return save(fig, "fig-03-bpmn-asis.png")


# ---------------------------------------------------------------------------
# 4. BPMN TO-BE
# ---------------------------------------------------------------------------
def fig_bpmn_tobe():
    w, h = 11.4, 5.9
    fig, ax = canvas(w, h)
    title(ax, "Процесс «получить правовой ответ» — модель TO-BE (BPMN 2.0)",
          "новые дорожки: приложение и сервер; контент приходит только проверенным")

    lane(ax, 0.12, 4.02, w - 0.36, 1.10, "Пользователь", fc="#fafbfb")
    lane(ax, 0.12, 2.96, w - 0.36, 1.06, "Приложение", fc=FILL_BG)
    lane(ax, 0.12, 1.90, w - 0.36, 1.06, "Сервер", fc="#fafbfb")
    lane(ax, 0.12, 0.84, w - 0.36, 1.06, "Редакция", fc=FILL_BG)

    ya, yb, yc, yd = 4.57, 3.49, 2.43, 1.37

    # --- события
    event(ax, 0.98, ya, 0.10, "")
    ax.text(0.84, 4.24, "ситуация", fontsize=6.0, color=INK, va="center", ha="left")
    event(ax, 10.62, ya, 0.10, "", "end")
    ax.text(10.62, 4.26, "ответ и план\nполучены", ha="center", va="top", fontsize=6.0,
            linespacing=1.2)

    # --- задачи
    box(ax, 1.30, ya - 0.27, 1.50, 0.54, "Открыть «Учёбу»,\nвзять карточку", fs=6.4)
    box(ax, 3.10, yb - 0.26, 1.80, 0.52, "GET /adaptive/next\nGET /lessons/{id}", fs=5.9)
    box(ax, 3.10, yc - 0.26, 1.80, 0.52, "Отбор кейса:\npriority = need × вес", fs=5.9)
    box(ax, 5.95, ya - 0.27, 1.30, 0.54, "Выбрать вариант\nответа", fs=6.4)
    box(ax, 7.25, yb - 0.26, 1.75, 0.52, "POST /attempts/{id}/actions", fs=5.9)
    box(ax, 7.25, yc - 0.26, 1.75, 0.52, "Сверка option_id\nс ключом", fs=5.9)
    box(ax, 8.60, ya - 0.27, 1.45, 0.54, "Прочитать разбор,\nнорму и шаблон", fs=6.4)
    box(ax, 2.30, yd - 0.26, 2.05, 0.52, "Проверка карточки,\nreview_status = approved", fs=5.9)
    box(ax, 5.30, yd - 0.26, 1.80, 0.52, "Пакет themes.json\npack_id@version", fs=5.9)

    # --- потоки
    arrow(ax, (1.08, ya), (1.30, ya))
    arrow(ax, (4.40, yd), (5.30, yd))

    # пользователь → приложение: взять карточку
    chain(ax, [(2.62, ya - 0.27), (2.62, yb), (3.10, yb)])
    tag(ax, 2.70, 4.20, "тап", fs=5.9, color=BLUE, ha="left")

    # приложение → сервер: отбор (вниз)
    chain(ax, [(4.15, yb - 0.26), (4.15, yc + 0.26)])
    # сервер → приложение: карточка без ключа (вверх, слева)
    chain(ax, [(3.10, yc), (2.86, yc), (2.86, yb - 0.26), (3.45, yb - 0.26)])
    tag(ax, 2.94, 2.82, "карточка без ключа", fs=5.7, color=BLUE, ha="left")

    # приложение → пользователь: показать карточку с вариантами
    chain(ax, [(5.20, yb + 0.26), (5.20, 4.22), (6.55, 4.22), (6.55, ya - 0.27)])

    # пользователь → приложение: отправить ответ
    chain(ax, [(7.25, ya), (7.62, ya), (7.62, yb + 0.26)])
    tag(ax, 7.70, 4.62, "ответ", fs=5.9, color=BLUE, ha="left")

    # приложение → сервер: сверка, и обратно результат
    chain(ax, [(7.70, yb - 0.26), (7.70, yc + 0.26)])
    chain(ax, [(8.55, yc + 0.26), (8.55, yb - 0.26)])
    tag(ax, 7.78, 3.08, "сверка", fs=5.7, color=BLUE, ha="left")

    # приложение → пользователь: разбор и награды
    chain(ax, [(9.00, yb + 0.26), (9.00, 4.22), (10.10, 4.22), (10.10, ya - 0.27)])
    tag(ax, 9.08, 3.86, "разбор, награды", fs=5.7, color=BLUE, ha="left")

    # пакет → отбор: только проверенные карточки
    polyline(ax, [(6.20, yd + 0.26), (6.20, 2.26), (5.12, 2.26), (5.12, yc)])
    arrow(ax, (5.12, yc), (4.90, yc))
    tag(ax, 6.28, 1.80, "только approved и не retired", fs=5.7, color=ACCENT, ha="left")

    # к финалу
    arrow(ax, (10.05, ya), (10.52, ya))
    tag(ax, 8.95, 4.98, "3–5 минут вместо 3–5 часов", fs=6.1, color=ACCENT, ha="center")

    footer(ax, ["Результат тот же — разбор и план действий, — но без поиска: карточку выбирает "
                "сервер по слабой теме, клиент не может назначить себе засчитываемую попытку.",
                "УМ-1 и УМ-3 закрыты разбором и шаблоном в той же карточке; УМ-2 — подпиской "
                "вместо разовой консультации; УМ-4 — сверкой с ключом."], y=0.36)
    return save(fig, "fig-06-bpmn-tobe.png")


# ---------------------------------------------------------------------------
# 5. UML Use Case
# ---------------------------------------------------------------------------
def fig_usecase():
    w, h = 7.4, 6.85
    fig, ax = canvas(w, h)
    title(ax, "Диаграмма вариантов использования (UML Use Case)",
          "акторы — стикмены, прецеденты — эллипсы; включение и расширение — штриховые стрелки")

    x0, y0, x1, y1 = 1.95, 1.40, 6.30, 6.02
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="#fcfcfc", ec=LINE, lw=1.0, zorder=1))
    ax.text(4.42, 5.66, "ИС «Лапа Закона»", ha="left", va="center",
            fontsize=7.6, color=INK, weight="bold", zorder=6)

    def actor(x, y, name):
        ax.add_patch(Circle((x, y + 0.26), 0.075, fc="white", ec=INK, lw=0.9, zorder=6))
        ax.plot([x, x], [y + 0.185, y - 0.02], color=INK, lw=0.9, zorder=6)
        ax.plot([x - 0.11, x + 0.11], [y + 0.13, y + 0.13], color=INK, lw=0.9, zorder=6)
        ax.plot([x - 0.09, x, x + 0.09], [y - 0.16, y - 0.02, y - 0.16], color=INK,
                lw=0.9, zorder=6)
        ax.text(x, y - 0.20, name, ha="center", va="top", fontsize=6.6, color=INK,
                weight="bold", linespacing=1.25, zorder=8,
                bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none"))

    def uc(cx, cy, text, ww=1.60, hh=0.44, fc=FILL_L, ls="-", fs=6.2):
        ax.add_patch(Ellipse((cx, cy), ww, hh, fc=fc, ec=LINE, lw=0.9, ls=ls, zorder=2))
        ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, color=INK,
                zorder=3, linespacing=1.2)
        return {"cx": cx, "cy": cy, "l": cx - ww / 2, "r": cx + ww / 2,
                "b": cy - hh / 2, "t": cy + hh / 2}

    LX, RX = 3.35, 5.55
    learner = [(5.58, "Пройти онбординг"), (5.04, "Пройти урок"), (4.50, "Решить кейс"),
               (3.96, "Пройти диагностику"), (3.42, "Смотреть прогресс"),
               (2.88, "Управлять жизнями и гемами"), (2.34, "Оформить подписку"),
               (1.80, "Войти, сбросить пароль")]
    has = {}
    for y, text in learner:
        has[text] = uc(LX, y, text, 1.62, 0.44)

    разбор = uc(RX, 4.50, "Получить разбор", 1.38, 0.40, fc=ACCENT_BG)
    проверка = uc(RX, 5.04, "Проверить и подписать\nкарточку", 1.38, 0.50, fc="#f7f1f1")
    рассылка = uc(RX, 3.42, "Отправить рассылку", 1.38, 0.40, fc="#f7f1f1")
    оплата = uc(RX, 2.34, "Оплатить подписку", 1.38, 0.40, fc="white", ls=(0, (3, 2)))

    actor(0.62, 3.70, "Обучающийся")
    actor(6.86, 5.04, "Администратор\nконтента, юрист")
    actor(6.86, 2.34, "ЮKassa")

    for y, text in learner:
        arrow(ax, (0.95, 3.70), (has[text]["l"], y), style="-", lw=0.7)

    # ассоциации внутренних акторов
    arrow(ax, (6.72, 5.04), (проверка["r"], 5.04), style="-", lw=0.7)
    arrow(ax, (6.72, 3.42), (рассылка["r"], 3.42), style="-", lw=0.7)
    arrow(ax, (6.72, 2.34), (оплата["r"], 2.34), style="-", lw=0.7)

    # <<include>>: горизонтально между колонками, подписи над линиями
    arrow(ax, (has["Решить кейс"]["r"], 4.50), (разбор["l"], 4.50), style="-|>", lw=0.7,
          ls=(0, (3, 2)))
    tag(ax, (has["Решить кейс"]["r"] + разбор["l"]) / 2, 4.60, "<<include>>", fs=5.8,
        color=LINE, ha="center")
    arrow(ax, (has["Оформить подписку"]["r"], 2.34), (оплата["l"], 2.34), style="-|>",
          lw=0.7, ls=(0, (3, 2)))
    tag(ax, (has["Оформить подписку"]["r"] + оплата["l"]) / 2, 2.44, "<<include>>", fs=5.8,
        color=LINE, ha="center")

    # <<extend>>: подписка дополняет урок — обход слева, в коридоре у границы системы
    chain(ax, [(has["Оформить подписку"]["l"], 2.34), (2.18, 2.34), (2.18, 5.04),
               (has["Пройти урок"]["l"], 5.04)], ls=(0, (3, 2)), lw=0.7)
    tag(ax, 2.26, 3.62, "<<extend>>", fs=5.8, color=LINE, ha="left")

    ax.text(0.16, 1.20, "Сплошная линия — ассоциация актора с прецедентом.",
            fontsize=6.1, color=LINE, va="top")
    ax.text(0.16, 1.04, "«Решить кейс» обязательно включает «Получить разбор» (<<include>>).",
            fontsize=6.1, color=LINE, va="top")
    ax.text(0.16, 0.88, "«Оформить подписку» дополняет «Пройти урок», когда кончились жизни "
                        "(<<extend>>),",
            fontsize=6.1, color=LINE, va="top")
    ax.text(0.16, 0.72, "и обязательно включает «Оплатить подписку» (<<include>>).",
            fontsize=6.1, color=LINE, va="top")
    ax.text(0.16, 0.54, "Розовым — прецеденты редакции контента и юриста.",
            fontsize=6.1, color=ACCENT, va="top")
    return save(fig, "fig-07-usecase.png")


# ---------------------------------------------------------------------------
# 6. Компонентная архитектура
# ---------------------------------------------------------------------------
def fig_arch():
    w, h = 7.2, 7.5
    fig, ax = canvas(w, h)
    title(ax, "Компонентная архитектура решения (UML Component)",
          "слои: клиенты → API → доменные модули → хранилища; внешние вызовы — из модулей")

    # 1. клиенты
    box(ax, 0.25, 6.10, 3.45, 0.58,
        "Мобильное приложение (Expo / React Native)\nэкраны, кэш запросов, сессия",
        fc=BLUE_BG, fs=6.3, style="square")
    box(ax, 3.82, 6.10, 1.28, 0.58, "Веб-админка\n(статические файлы)", fc="white",
        fs=6.3, style="square")
    box(ax, 5.22, 6.10, 1.28, 0.58, "Внешние\nклиенты API", fc="white", fs=6.3, style="square")

    # 2. API
    box(ax, 0.25, 4.98, 6.25, 0.70,
        "API-слой FastAPI: 48 эндпоинтов, Pydantic-схемы, схема OpenAPI\n"
        "middleware: GZip → CORS → rate-limit (300/мин) → Sentry",
        fc=FILL_M, fs=6.2, style="square", lw=1.1)
    for x in (1.95, 4.46, 5.86):
        arrow(ax, (x, 6.10), (x, 5.68), style="-|>")

    # 3. доменные модули (12) + движок отбора внутри adaptive
    ax.add_patch(Rectangle((0.25, 2.92), 5.55, 1.98, fc="#fbfbfb", ec=LINE, lw=0.9,
                           zorder=1.5))
    ax.text(0.35, 4.82, "Доменные модули (12) — свои таблицы и роуты", fontsize=6.1,
            color=INK, weight="bold", va="top")
    mods = ["auth", "user", "adaptive", "content", "progress", "gamification",
            "notifications", "payments", "mascot", "admin", "analytics", "storage"]
    for i, m in enumerate(mods):
        col, row = i % 6, i // 6
        fc = ACCENT_BG if m in ("adaptive", "content") else FILL_L
        box(ax, 0.35 + col * 0.905, 4.32 - row * 0.42, 0.85, 0.30, m, fc=fc, fs=5.7)
    box(ax, 0.35, 3.32, 5.35, 0.40,
        "Движок отбора (внутри adaptive):  need = (2 + errors) / (4 + n),  "
        "priority = need × вес темы", fc=ACCENT_BG, fs=5.8, style="square", lw=0.9)
    arrow(ax, (3.10, 4.98), (3.10, 4.90), style="-|>")

    # 4. хранилища
    box(ax, 0.25, 1.92, 2.20, 0.60, "PostgreSQL 15+\n19 таблиц, миграции Alembic",
        fc=FILL_D, fs=6.2, style="square")
    box(ax, 2.62, 1.92, 1.35, 0.60, "Redis\nкэш, rate-limit", fc=FILL_D, fs=6.1,
        style="square")
    box(ax, 4.14, 1.92, 1.20, 0.60, "Пакет\nthemes.json", fc=FILL_D, fs=6.1, style="square")
    box(ax, 5.52, 1.92, 1.00, 0.60, "S3-\nхранилище", fc=FILL_D, fs=6.1, style="square")

    arrow(ax, (1.35, 2.92), (1.35, 2.52), style="-|>")
    tag(ax, 1.42, 2.72, "SQL", fs=5.4, color=LINE, ha="left")
    arrow(ax, (3.29, 2.92), (3.29, 2.52), style="-|>")
    tag(ax, 3.36, 2.72, "кэш", fs=5.4, color=LINE, ha="left")
    arrow(ax, (4.74, 2.92), (4.74, 2.52), style="-|>")
    tag(ax, 4.81, 2.72, "пак", fs=5.4, color=LINE, ha="left")
    arrow(ax, (5.72, 2.92), (5.72, 2.52), style="-|>")
    tag(ax, 5.79, 2.72, "файлы", fs=5.4, color=LINE, ha="left")

    # 5. внешние сервисы — вызываются модулями, а не базой
    ax.add_patch(Rectangle((0.25, 0.80), 6.25, 0.66, fc="white", ec=LINE, lw=0.8,
                           ls=(0, (4, 3)), zorder=1.5))
    ax.text(0.35, 1.38, "Внешние сервисы (адаптеры внутри модулей)", fontsize=6.1,
            color=INK, weight="bold", va="top")
    ext = [("ЮKassa\npayments", 0.35), ("Expo Push\nnotifications", 1.58),
           ("Resend\nnotifications", 2.81), ("Amplitude\nanalytics", 4.04),
           ("Sentry\nAPI-слой", 5.27)]
    for text, x in ext:
        box(ax, x, 0.88, 1.14, 0.34, text, fc="white", fs=5.6, style="square")
    chain(ax, [(6.95, 2.92), (6.95, 1.06), (6.46, 1.06)], ls=(0, (3, 2)), lw=0.7)
    tag(ax, 6.90, 1.64, "REST/HTTPS", fs=5.5, color=LINE, ha="right")

    footer(ax, ["Сплошная стрелка — вызов внутри процесса; штриховая — сетевой вызов "
                "внешнего сервиса.",
                "Движок отбора — часть модуля adaptive, а не отдельный сервис."], y=0.08)
    return save(fig, "fig-09-arch.png")


# ---------------------------------------------------------------------------
# 7. UML Sequence
# ---------------------------------------------------------------------------
def fig_sequence():
    w, h = 7.0, 7.3
    fig, ax = canvas(w, h)
    title(ax, "Диаграмма последовательности: решение кейса (UML)",
          "ключ и разбор остаются на сервере до ответа пользователя")

    lifes = [("Пользователь", 0.62), ("Экран урока", 1.92),
             ("API /adaptive", 3.20), ("Движок отбора", 4.54), ("PostgreSQL", 6.02)]
    top, endl = 6.24, 0.58
    for name, x in lifes:
        box(ax, x - 0.58, top, 1.16, 0.42, name, fc=FILL_L, fs=6.2)
        ax.plot([x, x], [top, endl], color=LINE, lw=0.7, ls=(0, (4, 3)), zorder=1)

    def msg(y, x0, x1, text, ls="-", fs=5.9, color=INK, dy=0.05):
        arrow(ax, (x0, y), (x1, y), style="-|>", lw=0.8, ls=ls)
        ax.text((x0 + x1) / 2, y + dy, text, ha="center", va="bottom", fontsize=fs,
                color=color, zorder=6,
                bbox=dict(boxstyle="round,pad=0.10", fc="white", ec="none"))

    msg(5.60, 0.62, 1.92, "открыть карточку")
    msg(5.26, 1.92, 3.20, "GET /adaptive/next")
    msg(4.92, 3.20, 4.54, "engine.choose()")
    msg(4.58, 4.54, 6.02, "SELECT состояние, seq")
    msg(4.24, 6.02, 4.54, "ok", ls=(0, (3, 2)))
    msg(3.90, 4.54, 3.20, "item без ключа", ls=(0, (3, 2)))
    msg(3.56, 3.20, 6.02, "INSERT adaptive_attempts")
    msg(3.22, 3.20, 1.92, "карточка без ключа", ls=(0, (3, 2)))
    msg(2.88, 1.92, 0.62, "показать варианты", ls=(0, (3, 2)))

    ax.add_patch(Rectangle((0.50, 0.66), 6.10, 2.06, fc="#fbfbfb", ec=GRID, lw=0.7, zorder=0))
    ax.text(0.56, 2.64, "opt", fontsize=5.9, color=LINE, va="top", weight="bold", zorder=1)
    ax.text(3.60, 2.64, "[пользователь выбрал вариант]", fontsize=5.6, color=LINE,
            va="top", zorder=1)
    msg(2.34, 0.62, 1.92, "тап по варианту")
    msg(2.00, 1.92, 3.20, "POST /attempts/{id}/actions {option_id}")
    msg(1.66, 3.20, 4.54, "сверка option_id с ключом", fs=5.7)
    msg(1.32, 4.54, 3.20, "correct, counted, reason", ls=(0, (3, 2)))
    msg(1.00, 3.20, 6.02, "UPDATE attempt, INSERT observation")
    msg(0.78, 3.20, 1.92, "ключ, разбор, нормы, награды", ls=(0, (3, 2)))

    ax.text(0.12, 0.42, "Клиент получает разбор тем же ответом; наблюдение пишется только при "
                        "засчитанной попытке.",
            fontsize=5.9, color=LINE, va="top")
    ax.text(0.12, 0.24, "Отозванная карточка закрывает попытку без зачёта; при исчерпанных "
                        "жизнях — 409 {code: no_lives}.",
            fontsize=5.9, color=ACCENT, va="top")
    return save(fig, "fig-11-sequence.png")


# ---------------------------------------------------------------------------
# 8. ERD
# ---------------------------------------------------------------------------
def fig_er():
    w, h = 11.0, 7.4
    fig, ax = canvas(w, h)
    title(ax, "ER-диаграмма базы данных (нотация «вороньи лапки»)",
          "19 таблиц; 18 внешних ключей на users с ON DELETE CASCADE; контент в БД не хранится")

    HF, LH = 0.26, 0.16

    def table(x, ytop, tw, name, fields, fc=FILL_M, badge=""):
        hh = HF + LH * len(fields)
        ax.add_patch(Rectangle((x, ytop - hh), tw, hh, fc="white", ec=LINE, lw=0.8, zorder=3))
        ax.add_patch(Rectangle((x, ytop - HF), tw, HF, fc=fc, ec=LINE, lw=0.8, zorder=4))
        ax.text(x + 0.07, ytop - HF / 2, name, fontsize=6.2, color=INK, weight="bold",
                va="center", zorder=5)
        if badge:
            ax.text(x + tw - 0.06, ytop - HF / 2, badge, fontsize=5.1, color=ACCENT,
                    va="center", ha="right", zorder=5)
        for i, f in enumerate(fields):
            ax.text(x + 0.07, ytop - HF - LH / 2 - i * LH, f, fontsize=5.2, color="#3c444a",
                    va="center", zorder=5)
        return {"x": x, "w": tw, "right": x + tw, "top": ytop, "bottom": ytop - hh,
                "mid": ytop - hh / 2}

    def one(cx, cy):
        ax.add_patch(Circle((cx, cy), 0.038, fc="white", ec=LINE, lw=0.8, zorder=7))

    def crow(x, y, toward, tip=0.10, spread=0.055):
        """Лапка: «пальцы» стоят на границе таблицы, вершина смотрит в сторону линии."""
        if toward in ("left", "right"):
            vx = x + (tip if toward == "right" else -tip)
            for dy in (-spread, 0.0, spread):
                ax.plot([vx, x], [y, y + dy], color=LINE, lw=0.8, zorder=7)
        else:
            vy = y + (tip if toward == "up" else -tip)
            for dx in (-spread, 0.0, spread):
                ax.plot([x + dx, x], [vy, y], color=LINE, lw=0.8, zorder=7)

    def hbus(x0, x1, y):
        ax.plot([x0, x1], [y, y], color=LINE, lw=0.8, zorder=5)

    def vbus(x, y0, y1):
        ax.plot([x, x], [y0, y1], color=LINE, lw=0.8, zorder=5)

    TOP = 6.72

    ax.text(0.2, TOP + 0.14, "Аутентификация и профиль", fontsize=6.2, weight="bold", color=INK)
    a = [table(0.2, TOP, 1.95, "refresh_tokens",
               ["id UUID PK", "user_id UUID FK", "expires_at TIMESTAMPTZ"]),
         table(0.2, TOP - 0.98, 1.95, "password_reset_tokens",
               ["id UUID PK", "user_id UUID FK", "token_hash, expires_at"]),
         table(0.2, TOP - 1.96, 1.95, "user_achievements",
               ["id UUID PK", "user_id UUID FK", "code, unlocked_at"])]

    users = table(2.55, TOP, 2.35, "users",
                  ["id UUID PK", "email VARCHAR UNIQUE", "username, hashed_password",
                   "xp, level, streak, gems", "lives, lives_updated_at",
                   "daily_goal, league, onboarded", "bear_outfit JSONB", "created_at"],
                  fc=FILL_D, badge="корень дерева")

    ax.text(5.35, TOP + 0.14, "Адаптивное обучение и маскот", fontsize=6.2, weight="bold",
            color=INK)
    c1 = table(5.35, TOP, 2.45, "adaptive_attempts",
               ["id VARCHAR 'a{seq}' PK", "user_id UUID FK", "item_id, lesson_id, topic_id",
                "mode, origin, status, counted", "selected_option_id, correct"])
    c2 = table(5.35, TOP - 1.18, 2.45, "adaptive_seen_families",
               ["user_id UUID FK", "family_id VARCHAR", "UNIQUE (user_id, family_id)"])
    c3 = table(5.35, TOP - 2.06, 2.45, "adaptive_topic_priorities",
               ["user_id UUID FK", "topic_id VARCHAR", "n, errors, need, priority, state"])
    c4 = table(5.35, TOP - 2.94, 2.45, "user_shown_phrases",
               ["user_id UUID FK", "phrase_id UUID FK"])

    b1 = table(2.55, TOP - 1.84, 2.35, "adaptive_states",
               ["user_id UUID PK/FK UNIQUE", "seq INTEGER", "open_attempt_id VARCHAR",
                "release_key, weights JSONB"])
    b2 = table(2.55, TOP - 2.88, 2.35, "adaptive_observations",
               ["id UUID PK", "user_id UUID FK", "attempt_id VARCHAR UNIQUE",
                "topic_id, item_id, correct, voided"])
    b3 = table(2.55, TOP - 3.82, 2.35, "mascot_phrases",
               ["id UUID PK", "trigger, weight INTEGER"], badge="справочник")

    ax.text(8.15, TOP + 0.14, "Геймификация, деньги, уведомления", fontsize=6.2,
            weight="bold", color=INK)
    specs = [("daily_xp", ["user_id FK · day", "xp INTEGER"]),
             ("subscriptions", ["user_id FK", "plan, status"]),
             ("payment_history", ["user_id FK", "amount, status"]),
             ("notifications", ["user_id FK", "type, read_at"]),
             ("push_tokens", ["user_id FK", "token UNIQUE"]),
             ("notification_settings", ["user_id FK UNIQUE"]),
             ("notification_deliveries", ["user_id FK", "UNIQUE (user_id, type, day)"]),
             ("user_mascot_state", ["user_id FK", "last_phrase_id FK"])]
    d = [table(8.15, TOP - i * 0.62, 2.15, name, fields) for i, (name, fields) in enumerate(specs)]

    # users → колонка A: шина в зазоре 2.15…2.55
    one(2.47, users["mid"])
    hbus(2.55, 2.35, users["mid"])
    vbus(2.35, a[0]["mid"], a[-1]["mid"])
    for t in a:
        hbus(2.35, t["right"] + 0.10, t["mid"])
        crow(t["right"], t["mid"], "right")

    # users → adaptive_states: короткий спуск по центру
    one(3.0, users["bottom"] - 0.08)
    vbus(3.0, users["bottom"], b1["top"])
    crow(3.0, b1["top"], "up")

    # users → колонка C: шина в зазоре 4.90…5.35
    one(4.98, users["mid"])
    hbus(users["right"], 5.08, users["mid"])
    vbus(5.08, users["mid"], c4["mid"])
    for t in (c1, c2, c3, c4):
        hbus(5.08, t["x"] - 0.10, t["mid"])
        crow(t["x"], t["mid"], "left")

    # users → колонка D: подъём над заголовками и спуск по правому полю
    one(4.86, users["top"] + 0.09)
    vbus(4.86, users["top"], TOP + 0.36)
    hbus(4.86, 10.62, TOP + 0.36)
    vbus(10.62, TOP + 0.36, d[-1]["mid"])
    for t in d:
        hbus(10.62, t["right"] + 0.10, t["mid"])
        crow(t["right"], t["mid"], "right")

    # mascot_phrases → user_shown_phrases: под колонкой C, без выхода в чужие полосы
    one(b3["right"] + 0.09, b3["mid"])
    hbus(b3["right"], 6.60, b3["mid"])
    vbus(6.60, b3["mid"], c4["bottom"])
    crow(6.60, c4["bottom"], "down")

    footer(ax, ["○ — сторона «один»; «воронья лапка» — сторона «многие» (внешний ключ user_id). "
                "Удаление пользователя каскадно уносит все его строки.",
                "Контент (6 тем, 30 уроков, 90 карточек, 72 нормы) в базе не хранится: пакет "
                "themes.json версионируется целиком как pack_id@version."], y=1.24)
    return save(fig, "fig-10-er.png")


# ---------------------------------------------------------------------------
# 9. UML Deployment
# ---------------------------------------------------------------------------
def fig_deploy():
    w, h = 9.2, 5.55
    fig, ax = canvas(w, h)
    title(ax, "Диаграмма развёртывания (UML Deployment)",
          "узлы — трёхмерные блоки с артефактами внутри; гибридное размещение: облако и устройства")

    def node(x, y, ww, hh, name, artifacts, fc=FILL_BG):
        dx, dy = 0.11, 0.09
        ax.add_patch(Polygon([(x, y), (x + ww, y), (x + ww + dx, y + dy), (x + dx, y + dy)],
                             closed=True, fc=FILL_M, ec=LINE, lw=0.8, zorder=2))
        ax.add_patch(Polygon([(x + ww, y), (x + ww + dx, y + dy), (x + ww + dx, y + hh + dy),
                              (x + ww, y + hh)], closed=True, fc=FILL_D, ec=LINE, lw=0.8,
                             zorder=2))
        ax.add_patch(Rectangle((x, y), ww, hh, fc=fc, ec=LINE, lw=0.9, zorder=3))
        ax.text(x + 0.08, y + hh - 0.13, name, fontsize=6.0, weight="bold", color=INK,
                va="center", zorder=4)
        ax.text(x + 0.08, y + hh - 0.32, artifacts, fontsize=5.3, color="#3c444a",
                va="top", zorder=4, linespacing=1.4)

    phone = (0.25, 3.25, 1.90, 0.75)
    stores = (0.25, 2.05, 1.90, 0.75)
    cron = (0.25, 0.95, 1.90, 0.70)
    host = (2.95, 2.95, 2.35, 1.40)
    db = (2.95, 1.35, 2.35, 0.78)
    redis = (6.15, 3.45, 1.55, 0.65)
    s3 = (6.15, 2.45, 1.55, 0.65)
    ext = (6.15, 0.95, 1.55, 1.15)

    node(*phone, "«device» Смартфон", "приложение Expo\nJS-бандл, локальный кэш", fc=BLUE_BG)
    node(*stores, "«node» Магазины\nприложений", "App Store, Google Play\nсборки EAS", fc="white")
    node(*cron, "«node» Планировщик", "cron вне приложения:\nрассылка напоминаний", fc="white")
    node(*host, "«node» Облачный хост",
         "контейнер uvicorn:\nAPI FastAPI (48 ручек)\nстатика /admin/ui\nпакет themes.json",
         fc=FILL_BG)
    node(*db, "«node» Managed\nPostgreSQL 15", "19 таблиц, миграции Alembic", fc=FILL_D)
    node(*redis, "«node» Redis", "кэш, rate-limit,\nсчётчики", fc=FILL_L)
    node(*s3, "«node» S3", "файлы, аватары", fc=FILL_L)
    node(*ext, "«node»\nВнешние сервисы", "ЮKassa · Expo Push\nResend · Sentry\nAmplitude",
         fc="white")

    def link(p0, p1, label="", ls="-", both=False, lx=None, ly=None, ha="center"):
        ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="<|-|>" if both else "-|>",
                                     mutation_scale=6, lw=0.8, color=LINE, ls=ls,
                                     shrinkA=0, shrinkB=0, zorder=5))
        if label:
            ax.text(lx if lx is not None else (p0[0] + p1[0]) / 2,
                    ly if ly is not None else (p0[1] + p1[1]) / 2 + 0.09,
                    label, fontsize=5.3, color=LINE, ha=ha, va="center", zorder=6,
                    bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none"))

    # смартфон → облачный хост
    link((2.26, 3.63), (2.95, 3.63), "HTTPS", ly=3.80)
    # магазин приложений → смартфон
    link((1.20, 3.25), (1.20, 2.80), "установка сборки", ls=(0, (3, 2)), lx=1.28, ly=3.03,
         ha="left")
    # хост ⇄ Redis / S3
    link((5.30, 3.72), (6.15, 3.72), "TCP 6379", both=True, ly=3.89)
    link((5.24, 3.28), (6.15, 2.86), "S3 API", lx=5.62, ly=3.10, ha="right")
    # хост → внешние сервисы
    link((5.20, 3.02), (6.18, 2.14), "HTTPS,\nвебхуки", ls=(0, (3, 2)), both=True,
         lx=5.58, ly=2.44, ha="right")
    # хост → БД
    link((4.12, 2.95), (4.12, 2.13), "asyncpg 5432", lx=4.21, ly=2.56, ha="left")
    # планировщик → dispatch-эндпоинт
    chain(ax, [(2.15, 1.30), (2.58, 1.30), (2.58, 3.34), (2.95, 3.34)],
          ls=(0, (3, 2)), lw=0.8)
    ax.add_patch(FancyArrowPatch((2.58, 3.34), (2.95, 3.34), arrowstyle="-|>",
                                 mutation_scale=6, lw=0.8, color=LINE, ls=(0, (3, 2)),
                                 shrinkA=0, shrinkB=0, zorder=5))
    ax.text(2.68, 1.10, "POST /admin/…/dispatch", fontsize=5.3, color=LINE, ha="left",
            va="center", zorder=6, bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none"))

    footer(ax, ["Планировщик живёт вне приложения и вызывает dispatch-эндпоинт; "
                "идемпотентность даёт уникальный индекс",
                "(user_id, type, day) в notification_deliveries — отдельной очереди в решении нет."],
           y=0.58)
    return save(fig, "fig-12-deploy.png")


def main():
    for fn in (fig_context, fig_metrics, fig_bpmn_asis, fig_bpmn_tobe, fig_usecase,
               fig_arch, fig_er, fig_sequence, fig_deploy):
        print("saved", fn())


if __name__ == "__main__":
    main()
