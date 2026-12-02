# -*- coding: utf-8 -*-
"""Мини-движок схем: координаты и размеры считаются по реальным метрикам шрифта.

Идея: единица = 1 pt, рендер с увеличением S. Ширина строки измеряется тем же
шрифтом, которым она будет нарисована, поэтому:
  * текст не выходит за рамку (перенос считается по замеру);
  * высота блока выводится из числа строк;
  * два блока, поставленные подряд по одной оси, не могут пересечься.
"""
import os

from PIL import Image, ImageDraw, ImageFont

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
F = {
    "": os.path.join(FONT_DIR, "DejaVuSans.ttf"),
    "b": os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"),
    "i": os.path.join(FONT_DIR, "DejaVuSans.ttf"),
    "bi": os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"),
}

INK = "#1f2428"
LINE = "#5b656c"
DIM = "#8a9499"
GRID = "#c3cacd"
BG = "#f7f9fa"
FILL = "#e9edef"
FILL_M = "#dfe4e6"
FILL_D = "#cdd5d8"
ACCENT = "#8c3232"
ACCENT_BG = "#f4e8e8"
BLUE = "#2f5266"
BLUE_BG = "#e8eff3"
WHITE = "#ffffff"

LH = 1.33          # межстрочный интервал
S = 4.0            # масштаб рендера (pt -> px)


class Fig:
    def __init__(self, w, h, scale=S, name=""):
        self.w, self.h = float(w), float(h)
        self.s = scale
        self.name = name
        self.img = Image.new("RGB", (int(w * scale), int(h * scale)), "white")
        self.d = ImageDraw.Draw(self.img)
        self._fc = {}
        self.tboxes = []      # (x0, y0, x1, y1, text) — для проверки наложений
        self.frames = []      # (x0, y0, x1, y1, name) — рамки задач: линии не должны их резать
        self._frame_guard = []  # рамка, внутри которой сейчас рисуется текст
        self.problems = []

    # ---------- метрики ----------
    def font(self, fs, bold=False, italic=False):
        key = (round(fs, 1), bold, italic)
        if key not in self._fc:
            name = ("b" if bold else "") + ("i" if italic else "")
            self._fc[key] = ImageFont.truetype(F[name], int(round(fs * self.s)))
        return self._fc[key]

    def tw(self, text, fs, bold=False, italic=False):
        """Ширина строки в pt."""
        return self.d.textlength(text, font=self.font(fs, bold, italic)) / self.s

    def wrap(self, text, fs, maxw, bold=False):
        out = []
        for par in str(text).split("\n"):
            if self.tw(par, fs, bold) <= maxw:
                out.append(par)
                continue
            cur = ""
            for word in par.split(" "):
                cand = word if not cur else cur + " " + word
                if self.tw(cand, fs, bold) <= maxw or not cur:
                    cur = cand
                else:
                    out.append(cur)
                    cur = word
            if cur:
                out.append(cur)
        return out

    def nlines(self, text, fs, maxw, bold=False):
        return len(self.wrap(text, fs, maxw, bold))

    # ---------- примитивы ----------
    def _s(self, v):
        return v * self.s

    def rect(self, x, y, w, h, fill=None, stroke=LINE, sw=0.8, rx=0, dash=None):
        box = [self._s(x), self._s(y), self._s(x + w), self._s(y + h)]
        if fill:
            if rx:
                self.d.rounded_rectangle(box, radius=self._s(rx), fill=fill)
            else:
                self.d.rectangle(box, fill=fill)
        if stroke and sw:
            wd = max(1, int(round(sw * self.s)))
            if dash:
                self._dash_box(x, y, w, h, stroke, wd, dash)
            elif rx:
                self.d.rounded_rectangle(box, radius=self._s(rx), outline=stroke, width=wd)
            else:
                self.d.rectangle(box, outline=stroke, width=wd)

    def _seg(self, x1, y1, x2, y2, color, wd, dash=None):
        wd = max(1, int(round(wd)))
        if not dash:
            self.d.line([self._s(x1), self._s(y1), self._s(x2), self._s(y2)],
                        fill=color, width=wd)
            return
        import math
        L = math.hypot(x2 - x1, y2 - y1)
        if L == 0:
            return
        ux, uy = (x2 - x1) / L, (y2 - y1) / L
        t, on = 0.0, True
        while t < L:
            seg = dash[0] if on else dash[1]
            seg = min(seg, L - t)
            if on:
                self.d.line([self._s(x1 + ux * t), self._s(y1 + uy * t),
                             self._s(x1 + ux * (t + seg)), self._s(y1 + uy * (t + seg))],
                            fill=color, width=wd)
            t += seg
            on = not on

    def _dash_box(self, x, y, w, h, c, wd, dash):
        self._seg(x, y, x + w, y, c, wd, dash)
        self._seg(x + w, y, x + w, y + h, c, wd, dash)
        self._seg(x + w, y + h, x, y + h, c, wd, dash)
        self._seg(x, y + h, x, y, c, wd, dash)

    def text_rot(self, x, y, s, fs=7.6, color=INK, anchor="middle", bold=False):
        """Текст, повёрнутый на 90° против часовой (читается снизу вверх)."""
        f = self.font(fs, bold)
        w = int(self.tw(s, fs, bold) * self.s) + 4
        h = int(fs * self.s * 1.5) + 4
        tmp = Image.new("RGBA", (w, h), (255, 255, 255, 0))
        ImageDraw.Draw(tmp).text((2, h / 2), s, font=f, fill=color, anchor="lm")
        rot = tmp.rotate(90, expand=True)
        px, py = int(x * self.s), int(y * self.s)
        if anchor == "middle":
            px -= rot.width // 2
            py -= rot.height // 2
        self.img.paste(rot, (px, py), rot)
        self.tboxes.append((x - rot.width / 2 / self.s, y - rot.height / 2 / self.s,
                            x + rot.width / 2 / self.s, y + rot.height / 2 / self.s, s, None))

    def text(self, x, y, s, fs=7.6, color=INK, anchor="start", bold=False, italic=False,
             lh=LH, track=True):
        """y — верх первой строки."""
        f = self.font(fs, bold, italic)
        for i, ln in enumerate(s.split("\n")):
            yy = y + i * fs * lh
            self.d.text((self._s(x), self._s(yy)), ln, font=f, fill=color,
                        anchor={"start": "la", "middle": "ma", "end": "ra"}[anchor])
            if track and ln.strip():
                wt = self.tw(ln, fs, bold, italic)
                x0 = x - wt / 2 if anchor == "middle" else (x - wt if anchor == "end" else x)
                self.tboxes.append((x0, yy, x0 + wt, yy + fs * 1.16, ln,
                                    self._frame_guard.pop() if self._frame_guard else None))

    # ---------- проверка геометрии ----------
    def _check_seg(self, a, b):
        """Отрезок не должен проходить сквозь рамку задачи (кроме касания края)."""
        import math
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L < 4:
            return
        ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        p0 = (a[0] + ux * 0.6, a[1] + uy * 0.6)
        p1 = (b[0] - ux * 0.6, b[1] - uy * 0.6)
        for x0, y0, x1, y1, name in self.frames:
            if _seg_hits_rect(p0, p1, x0, y0, x1, y1):
                self.problems.append("линия режет блок: %r" % name)
    def audit(self):
        """Возвращает список нарушений: выход за холст и наложение текстов."""
        bad = []
        for x0, y0, x1, y1, t, _own in self.tboxes:
            if x0 < -0.5 or x1 > self.w + 0.5 or y0 < -0.5 or y1 > self.h + 0.5:
                bad.append("за холстом: %r (%.0f..%.0f / %.0f..%.0f)" % (t, x0, x1, y0, y1))
        for x0, y0, x1, y1, t, owner in self.tboxes:
            for fx0, fy0, fx1, fy1, name in self.frames:
                if owner and (abs(owner[0] - fx0) < 0.1 and abs(owner[1] - fy0) < 0.1):
                    continue        # текст принадлежит этому блоку
                ox = min(x1, fx1) - max(x0, fx0)
                oy = min(y1, fy1) - max(y0, fy0)
                if ox > 1.0 and oy > 1.0:
                    bad.append("текст на блоке: %r / %r" % (t, name))
        n = len(self.tboxes)
        for i in range(n):
            a = self.tboxes[i]
            for j in range(i + 1, n):
                b = self.tboxes[j]
                ox = min(a[2], b[2]) - max(a[0], b[0])
                oy = min(a[3], b[3]) - max(a[1], b[1])
                if ox > 1.0 and oy > 1.0:
                    sa = (a[2] - a[0]) * (a[3] - a[1])
                    sb = (b[2] - b[0]) * (b[3] - b[1])
                    if ox * oy > 0.18 * min(sa, sb):
                        bad.append("наложение текстов: %r и %r" % (a[4], b[4]))
        bad = bad + self.problems
        return bad

    def box(self, x, y, w, h, s="", fs=7.6, fill=FILL, stroke=LINE, sw=0.8, rx=3,
            bold=False, color=INK, dash=None, padx=6, lh=LH, frame=True):
        self.rect(x, y, w, h, fill=fill, stroke=stroke, sw=sw, rx=rx, dash=dash)
        if frame:
            self.frames.append((x, y, x + w, y + h, s.replace("\n", " ")[:28]))
        if s:
            lines = self.wrap(s, fs, w - 2 * padx, bold)
            th = len(lines) * fs * lh
            self._frame_guard.extend([(x, y, x + w, y + h)] * len(lines))
            self.text(x + w / 2, y + (h - th) / 2, "\n".join(lines), fs, color, "middle",
                      bold, lh=lh)

    def hbox(self, x, y, w, s, fs=7.6, fill=FILL, padx=6, pady=5, bold=False, **kw):
        """Блок, высота которого вычисляется по тексту; возвращает высоту."""
        h = self.nlines(s, fs, w - 2 * padx, bold) * fs * LH + 2 * pady
        self.box(x, y, w, h, s, fs=fs, fill=fill, padx=padx, bold=bold, **kw)
        return h

    def arrow(self, pts, color=LINE, sw=0.9, dash=None, head=True, hs=7.0, check=True):
        for a, b in zip(pts, pts[1:]):
            self._seg(a[0], a[1], b[0], b[1], color, sw * self.s, dash)
            if check:
                self._check_seg(a, b)
        if head:
            import math
            a, b = pts[-2], pts[-1]
            ang = math.atan2(b[1] - a[1], b[0] - a[0])
            L, wd = hs, hs * 0.42
            p1 = (b[0] - L * math.cos(ang) + wd * math.sin(ang),
                  b[1] - L * math.sin(ang) - wd * math.cos(ang))
            p2 = (b[0] - L * math.cos(ang) - wd * math.sin(ang),
                  b[1] - L * math.sin(ang) + wd * math.cos(ang))
            self.d.polygon([(self._s(b[0]), self._s(b[1])), (self._s(p1[0]), self._s(p1[1])),
                            (self._s(p2[0]), self._s(p2[1]))], fill=color)

    def label(self, x, y, s, fs=6.8, color=LINE, anchor="middle", bg="white", bold=False,
              italic=False):
        """Подпись с белой подложкой: перекрывает линию под собой, а не наоборот."""
        lines = str(s).split("\n")
        w = max(self.tw(ln, fs, bold, italic) for ln in lines) + 4
        h = len(lines) * fs * LH + 1
        bx = x - w / 2 if anchor == "middle" else (x - 2 if anchor == "start" else x - w + 2)
        self.rect(bx, y - h / 2, w, h, fill=bg, stroke=None)
        self.text(x, y - h / 2 + 2, s, fs, color, anchor, bold, italic)

    def text_rect(self, x, y, s, fs, anchor="start", bold=False, italic=False):
        lines = str(s).split("\n")
        w = max(self.tw(ln, fs, bold, italic) for ln in lines)
        h = len(lines) * fs * LH
        x0 = x - w / 2 if anchor == "middle" else (x - w if anchor == "end" else x)
        return (x0, y, x0 + w, y + h)

    def free(self, x, y, s, fs=6.4, anchor="start", bold=False, italic=False,
             prefer=("r", "rt", "rb", "l", "t", "b"), step=5.0, tries=10):
        """Ближайшая к (x, y) точка без наложения на рамки и уже нарисованный текст."""
        def hits(x0, y0, x1, y1):
            for fx0, fy0, fx1, fy1, _n in self.frames:
                if min(x1, fx1) - max(x0, fx0) > 0.5 and min(y1, fy1) - max(y0, fy0) > 0.5:
                    return True
            for tx0, ty0, tx1, ty1, _t, _o in self.tboxes:
                if min(x1, tx1) - max(x0, tx0) > 0.5 and min(y1, ty1) - max(y0, ty0) > 0.5:
                    return True
            return x0 < 0 or y0 < 0 or x1 > self.w or y1 > self.h

        for k in range(tries):
            for d in prefer:
                dx = {"l": -1, "r": 1}.get(d[0], 0) * k * step
                dy = {"t": -1, "b": 1}.get(d[-1] if len(d) > 1 else "", 0) * k * step
                box = self.text_rect(x + dx, y + dy, s, fs, anchor, bold, italic)
                if not hits(*box):
                    return x + dx, y + dy, box
        return x, y, self.text_rect(x, y, s, fs, anchor, bold, italic)

    def flabel(self, x, y, s, fs=6.4, color=BLUE, anchor="start", bg="white", italic=False,
               bold=False, prefer=("r", "rt", "rb", "l", "t", "b")):
        xx, yy, box = self.free(x, y, s, fs, anchor, bold, italic, prefer)
        self.rect(box[0] - 1.5, box[1] - 0.5, box[2] - box[0] + 3, box[3] - box[1] + 1,
                  fill=bg, stroke=None)
        self.text(xx, yy, s, fs, color, anchor, bold, italic)

    def plain(self, x, y, w, h, s="", fs=7.6, fill=FILL, stroke=LINE, sw=0.8, rx=3,
              bold=False, color=INK, padx=6, lh=LH):
        """Блок без регистрации рамки: заголовки дорожек, полосы, контейнеры."""
        self.box(x, y, w, h, s, fs=fs, fill=fill, stroke=stroke, sw=sw, rx=rx, bold=bold,
                 color=color, padx=padx, lh=lh, frame=False)

    def dot(self, x, y, r=2.0, fill="white", stroke=LINE, sw=0.8):
        self.d.ellipse([self._s(x - r), self._s(y - r), self._s(x + r), self._s(y + r)],
                       fill=fill, outline=stroke, width=max(1, int(round(sw * self.s))))

    def ellipse(self, cx, cy, w, h, s="", fs=7.4, fill=FILL, stroke=LINE, sw=0.8,
                dash=None, color=INK):
        box = [self._s(cx - w / 2), self._s(cy - h / 2), self._s(cx + w / 2), self._s(cy + h / 2)]
        self.d.ellipse(box, fill=fill, outline=None if dash else stroke,
                       width=max(1, int(round(sw * self.s))))
        if dash:
            # пунктирный эллипс — приближаем ломаной по точкам
            import math
            n = 120
            pts = []
            for i in range(n + 1):
                a = 2 * math.pi * i / n
                pts.append((cx + w / 2 * math.cos(a), cy + h / 2 * math.sin(a)))
            for a, b in zip(pts, pts[1:]):
                self._seg(a[0], a[1], b[0], b[1], stroke, max(1, int(round(sw * self.s))),
                          (3, 2))
        if s:
            lines = self.wrap(s, fs, w * 0.78)
            th = len(lines) * fs * LH
            self.text(cx, cy - th / 2, "\n".join(lines), fs, color, "middle")

    def diamond(self, cx, cy, w, h, s="", fs=7.2, fill=FILL, stroke=LINE, sw=0.8):
        pts = [(cx, cy - h / 2), (cx + w / 2, cy), (cx, cy + h / 2), (cx - w / 2, cy)]
        self.d.polygon([(self._s(p[0]), self._s(p[1])) for p in pts], fill=fill,
                       outline=stroke, width=max(1, int(round(sw * self.s))))
        lines = self.wrap(s, fs, w * 0.52)
        th = len(lines) * fs * LH
        self.text(cx, cy - th / 2, "\n".join(lines), fs, INK, "middle")

    def event(self, cx, cy, r=5.0, s="", end=False, fs=6.8, ty=None):
        self.d.ellipse([self._s(cx - r), self._s(cy - r), self._s(cx + r), self._s(cy + r)],
                       fill="white", outline=INK,
                       width=max(1, int(round((2.2 if end else 0.9) * self.s))))
        if s:
            yy = ty if ty is not None else cy + r + 2
            self.text(cx, yy, s, fs, INK, "middle")

    def title(self, s, sub=None, fs=11.0):
        self.text(4, 4, s, fs, INK, "start", True)
        if sub:
            self.text(4, 4 + fs * 1.45, sub, 7.2, LINE)

    def footer(self, x, y, lines, fs=7.0, color=LINE, lh=1.45):
        for i, ln in enumerate(lines):
            self.text(x, y + i * fs * lh, ln, fs, color if i == 0 else ACCENT)

    def save(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.img.save(path, dpi=(72 * self.s, 72 * self.s))
        bad = self.audit()
        if bad:
            print("  !! %s: %d проблем(ы)" % (os.path.basename(path), len(bad)))
            for m in bad[:12]:
                print("     -", m)
        return path


def _seg_hits_rect(p0, p1, x0, y0, x1, y1, eps=0.8):
    """Пересечение отрезка с внутренностью прямоугольника (Liang–Barsky)."""
    x0, y0, x1, y1 = x0 + eps, y0 + eps, x1 - eps, y1 - eps
    if x1 <= x0 or y1 <= y0:
        return False
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, p0[0] - x0), (dx, x1 - p0[0]), (-dy, p0[1] - y0), (dy, y1 - p0[1])):
        if abs(p) < 1e-9:
            if q < 0:
                return False
            continue
        t = q / p
        if p < 0:
            t0 = max(t0, t)
        else:
            t1 = min(t1, t)
        if t0 > t1:
            return False
    return t1 - t0 > 1e-3
