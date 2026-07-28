#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Генератор векторной графики для лендинга D-STUDIO.

Рисует «эскизные» интерьерные сцены: перспективная сетка помещения и
контурная мебель тонкими линиями, один светло-красный акцент на сцену.
Стиль архитектурного наброска — читается на тёмном фоне и честно выглядит
как иллюстрация, а не как подделка под фотографию.

Запуск:  python3 tools/gen_art.py
Вывод:   img/work-1..6.svg, img/hero.svg
"""

import os

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "img")

ACCENT = "#ff4d4d"
INK = "rgba(255,255,255,.30)"      # основной контур
INK_SOFT = "rgba(255,255,255,.14)"  # перспективные линии
INK_FAINT = "rgba(255,255,255,.07)"  # сетка пола
WARM = "#ffd9b0"


# ---------- примитивы ----------

def p(d, stroke=INK, w=2, fill="none", o=1.0, cap="round"):
    return (f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" '
            f'opacity="{o}" stroke-linecap="{cap}" stroke-linejoin="round"/>')


def ln(x1, y1, x2, y2, stroke=INK, w=2, o=1.0):
    return p(f"M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}", stroke, w, o=o)


def box(x, y, w, h, stroke=INK, sw=2, r=0, fill="none", o=1.0):
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{o}"/>')


def ellipse(cx, cy, rx, ry, stroke=INK, sw=2, fill="none", o=1.0):
    return (f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{o}"/>')


def quad(pts, stroke=INK, sw=2, fill="none", o=1.0):
    s = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    return (f'<polygon points="{s}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{sw}" opacity="{o}"/>')


def glow(cx, cy, rx, ry, o=.5):
    """мягкое световое пятно — радиальный градиент, а не плоская заливка"""
    return (f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" '
            f'fill="url(#glow)" opacity="{o}"/>')


def lerp(a, b, t):
    return a + (b - a) * t


def pt(a, b, t):
    return (lerp(a[0], b[0], t), lerp(a[1], b[1], t))


# ---------- мебель (контуром) ----------

def sofa(x, y, w, h, accent=False):
    """y — уровень пола, x — левый край, h — высота спинки."""
    seat = h * 0.46
    s = [box(x, y - h, w, h - seat, INK, 2.4, 10),                       # спинка
         box(x - 14, y - seat, w + 28, seat - 16, INK, 2.4, 10),          # сиденье
         ln(x + w * 0.5, y - seat, x + w * 0.5, y - h + 8, INK_SOFT, 2),
         ln(x - 6, y - 16, x - 6, y, INK, 2.4),
         ln(x + w + 6, y - 16, x + w + 6, y, INK, 2.4)]
    # подушка-акцент
    px, py, pw, ph = x + w * 0.08, y - h + 14, w * 0.17, (h - seat) * 0.62
    s.append(box(px, py, pw, ph, ACCENT if accent else INK, 2.6, 6,
                 fill=f"{ACCENT}22" if accent else "none"))
    s.append(box(x + w * 0.74, py + 4, pw, ph, INK_SOFT, 2, 6))
    return "".join(s)


def low_table(cx, y, w, h=52):
    return (box(cx - w / 2, y - h, w, h * 0.34, INK, 2.4, 5) +
            ln(cx - w * 0.38, y - h + h * 0.34, cx - w * 0.38, y, INK, 2.2) +
            ln(cx + w * 0.38, y - h + h * 0.34, cx + w * 0.38, y, INK, 2.2) +
            ellipse(cx, y + 6, w * 0.62, 12, INK_FAINT, 2))


def rug(cx, y, rx):
    return (ellipse(cx, y, rx, rx * 0.24, INK_SOFT, 2) +
            ellipse(cx, y, rx * 0.8, rx * 0.19, INK_FAINT, 2))


def floor_lamp(x, y, h=330, shade=44, accent=False):
    top = y - h
    col = ACCENT if accent else INK
    return (ellipse(x, y, 30, 8, INK, 2) +
            ln(x, y - 6, x, top + shade * 0.75, INK, 2.4) +
            quad([(x - shade, top + shade * 0.75), (x + shade, top + shade * 0.75),
                  (x + shade * 0.6, top), (x - shade * 0.6, top)],
                 col, 2.6, fill=f"{ACCENT}22" if accent else "none") +
            glow(x, top + shade * 2.4, shade * 2.6, shade * 1.8, .55))


def pendant(x, ceil_y, drop, r=26, accent=False):
    col = ACCENT if accent else INK
    return (ln(x, ceil_y, x, ceil_y + drop - r, INK_SOFT, 2) +
            quad([(x - r, ceil_y + drop), (x + r, ceil_y + drop),
                  (x + r * .45, ceil_y + drop - r), (x - r * .45, ceil_y + drop - r)],
                 col, 2.6, fill=f"{ACCENT}22" if accent else "none") +
            glow(x, ceil_y + drop + 70, r * 2.6, 74, .5))


def plant(x, y, s=1.0):
    out = [quad([(x - 26 * s, y - 46 * s), (x + 26 * s, y - 46 * s),
                 (x + 19 * s, y), (x - 19 * s, y)], INK, 2.4)]
    for dx, dy, cx, cy in [(-58, -132, -92, -52), (6, -164, -26, -78),
                           (62, -122, 82, -46), (-20, -104, -60, -26)]:
        out.append(p(f"M{x} {y - 46 * s} q{cx * s:.0f} {cy * s:.0f} {dx * s:.0f} {dy * s:.0f}",
                     INK, 2.2 * s))
    return "".join(out)


def wall_frame(x, y, w, h, accent=False):
    col = ACCENT if accent else INK
    return (box(x, y, w, h, col, 2.6, 2, fill=f"{ACCENT}18" if accent else "none") +
            (ln(x + 10, y + h - 18, x + w * 0.45, y + h * 0.4, INK_SOFT, 2) +
             ln(x + w * 0.45, y + h * 0.4, x + w - 10, y + h - 18, INK_SOFT, 2)
             if not accent else ""))


def shelving(x, y, w, h, cols=4, rows=3, accent_cell=(0, 1), accent=True):
    out = [box(x, y - h, w, h, INK, 2.4, 2)]
    for c in range(1, cols):
        out.append(ln(x + w * c / cols, y - h, x + w * c / cols, y, INK_SOFT, 2))
    for r in range(1, rows):
        out.append(ln(x, y - h * r / rows, x + w, y - h * r / rows, INK_SOFT, 2))
    if accent:
        ar, ac = accent_cell
        cw, ch = w / cols, h / rows
        out.append(box(x + ac * cw + 8, y - (ar + 1) * ch + 8, cw - 16, ch - 16,
                       ACCENT, 2.6, 2, fill=f"{ACCENT}22"))
    return "".join(out)


def bed(x, y, w=520, accent=False):
    hb = 250
    return (box(x, y - hb, w * 0.16, hb, INK, 2.4, 6) +                    # изголовье
            box(x, y - 116, w, 92, INK, 2.4, 10) +                          # матрас
            box(x + w * 0.22, y - 142, w * 0.24, 34, INK_SOFT, 2.2, 8) +    # подушки
            box(x + w * 0.50, y - 142, w * 0.24, 34, INK_SOFT, 2.2, 8) +
            box(x + w * 0.62, y - 118, w * 0.38, 56,
                ACCENT if accent else INK_SOFT, 2.6, 6,
                fill=f"{ACCENT}1f" if accent else "none") +
            ln(x + 12, y - 24, x + 12, y, INK, 2.2) +
            ln(x + w - 12, y - 24, x + w - 12, y, INK, 2.2))


def island(cx, y, w=420, accent=False):
    out = [box(cx - w / 2, y - 148, w, 148, INK, 2.4, 4),
           box(cx - w / 2 - 12, y - 164, w + 24, 18, INK, 2.6, 3,
               fill=f"{ACCENT}18" if accent else "none")]
    for i in range(1, 4):
        out.append(ln(cx - w / 2 + w * i / 4, y - 142, cx - w / 2 + w * i / 4, y - 8,
                      INK_SOFT, 2))
    return "".join(out)


def cabinets(x, y, w, h=120, n=4):
    out = [box(x, y, w, h, INK, 2.4, 3)]
    for i in range(1, n):
        out.append(ln(x + w * i / n, y + 6, x + w * i / n, y + h - 6, INK_SOFT, 2))
    return "".join(out)


def chair(x, y, w=92, back=126, accent=False):
    col = ACCENT if accent else INK
    return (box(x, y - back, w * 0.2, back - 34, col, 2.6, 6,
                fill=f"{ACCENT}1f" if accent else "none") +
            box(x, y - 46, w, 18, INK, 2.4, 5) +
            ln(x + 10, y - 30, x + 6, y, INK, 2.2) +
            ln(x + w - 10, y - 30, x + w - 6, y, INK, 2.2))


def desk(cx, y, w=420):
    return (box(cx - w / 2, y - 150, w, 16, INK, 2.6, 3) +
            ln(cx - w / 2 + 14, y - 134, cx - w / 2 + 14, y, INK, 2.4) +
            ln(cx + w / 2 - 14, y - 134, cx + w / 2 - 14, y, INK, 2.4) +
            box(cx + w * 0.12, y - 132, w * 0.32, 92, INK_SOFT, 2.2, 3))


# ---------- сцена ----------

def scene(w, h, furniture, title, window_side="right", vp=None):
    """Перспективная «коробка» комнаты + контурная мебель."""
    vpx, vpy = vp or (w * 0.5, h * 0.47)
    # задняя стена
    bx1, bx2 = w * 0.24, w * 0.78
    by1, by2 = h * 0.22, h * 0.72
    floor_y = by2

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
           f'width="{w}" height="{h}" role="img" aria-label="{title}">',
           '<defs>',
           '<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">'
           '<stop offset="0" stop-color="#1a1e21"/>'
           '<stop offset="1" stop-color="#0f1113"/></linearGradient>',
           f'<radialGradient id="glow" cx="50%" cy="50%" r="50%">'
           f'<stop offset="0" stop-color="{WARM}" stop-opacity=".30"/>'
           f'<stop offset="1" stop-color="{WARM}" stop-opacity="0"/></radialGradient>',
           '</defs>',
           f'<rect width="{w}" height="{h}" fill="url(#bg)"/>']

    # угловые линии перспективы
    for (cx, cy), (tx, ty) in [((0, 0), (bx1, by1)), ((w, 0), (bx2, by1)),
                               ((0, h), (bx1, by2)), ((w, h), (bx2, by2))]:
        out.append(ln(cx, cy, tx, ty, INK_SOFT, 2))
    out.append(box(bx1, by1, bx2 - bx1, by2 - by1, INK_SOFT, 2))

    # сетка пола: линии в точку схода + линии глубины
    for i in range(-4, 13):
        x0 = w * (i / 8.0) - w * 0.25
        t = (h - floor_y) / (h - vpy) if h != vpy else 0
        out.append(ln(x0, h, lerp(x0, vpx, t), floor_y, INK_FAINT, 2))
    for k in (0.28, 0.55, 0.8):
        y = lerp(floor_y, h, k)
        s = (y - floor_y) / (h - floor_y)
        out.append(ln(lerp(bx1, 0, s), y, lerp(bx2, w, s), y, INK_FAINT, 2))

    # окно на боковой стене (в перспективе) + тёплое свечение
    if window_side == "right":
        A, B = (bx2, by1), (w, 0)
        D, C = (bx2, by2), (w, h)
    else:
        A, B = (bx1, by1), (0, 0)
        D, C = (bx1, by2), (0, h)
    u1, u2, v1, v2 = 0.18, 0.72, 0.12, 0.66
    corners = []
    for u, v in ((u1, v1), (u2, v1), (u2, v2), (u1, v2)):
        top, bot = pt(A, B, u), pt(D, C, u)
        corners.append(pt(top, bot, v))
    out.append(quad(corners, INK, 2.4, fill=WARM, o=.10))
    mtop, mbot = pt(A, B, (u1 + u2) / 2), pt(D, C, (u1 + u2) / 2)
    out.append(ln(*pt(mtop, mbot, v1), *pt(mtop, mbot, v2), INK_SOFT, 2))
    gx = sum(c[0] for c in corners) / 4
    gy = sum(c[1] for c in corners) / 4
    out.append(f'<ellipse cx="{gx:.0f}" cy="{gy:.0f}" rx="{w*0.34:.0f}" '
               f'ry="{h*0.36:.0f}" fill="url(#glow)"/>')

    out.append(furniture(floor_y, by1))
    out.append('</svg>')
    return "".join(out)


W, H = 1200, 900


def work1(y, ceil):  # гостиная
    return (rug(560, y + 96, 300) + sofa(300, y + 40, 420, 210, accent=True) +
            low_table(660, y + 84, 240) + floor_lamp(950, y + 40, 330, 44) +
            plant(170, y + 40, .95) + wall_frame(300, 240, 170, 210))


def work2(y, ceil):  # кухня-столовая
    return (cabinets(150, ceil + 40, 380, 120, 4) + island(560, y + 60, 420) +
            pendant(440, ceil - 40, 220, 24) + pendant(560, ceil - 40, 190, 24, accent=True) +
            pendant(680, ceil - 40, 220, 24) +
            chair(880, y + 60, 92, 126) + plant(1060, y + 60, .8))


def work3(y, ceil):  # спальня
    return (rug(600, y + 110, 300) + bed(320, y + 46, 520, accent=True) +
            box(210, y - 44, 96, 90, INK, 2.4, 4) +
            box(880, y - 44, 96, 90, INK, 2.4, 4) +
            floor_lamp(1040, y + 46, 300, 38) + wall_frame(430, 250, 300, 170))


def work4(y, ceil):  # кабинет
    return (shelving(180, y + 40, 360, 320, 4, 3, (2, 1)) +
            desk(820, y + 46, 400) + chair(760, y + 46, 104, 150, accent=True) +
            floor_lamp(1080, y + 46, 320, 38) + plant(600, y + 46, .75))


def work5(y, ceil):  # квартира-студия
    return (rug(480, y + 104, 260) + sofa(260, y + 46, 360, 200) +
            low_table(660, y + 96, 190) + island(960, y + 56, 300, accent=True) +
            pendant(960, ceil - 30, 230, 24) + wall_frame(330, 250, 220, 150, accent=True))


def work6(y, ceil):  # детская
    return (rug(640, y + 108, 280) + bed(300, y + 46, 420) +
            shelving(820, y + 46, 300, 220, 3, 2, (1, 1)) +
            chair(880, y + 46, 96, 130) + plant(1080, y + 46, .8) +
            floor_lamp(190, y + 46, 280, 36, accent=True))


SCENES = [
    (work1, "right", "Гостиная"),
    (work2, "left", "Кухня-столовая"),
    (work3, "right", "Спальня"),
    (work4, "right", "Кабинет"),
    (work5, "left", "Квартира-студия"),
    (work6, "right", "Детская"),
]


def hero():
    w, h = 1920, 1080

    def f(y, ceil):
        return (rug(880, y + 120, 380) + sofa(560, y + 60, 520, 250, accent=True) +
                low_table(1180, y + 116, 280, 64) + floor_lamp(1450, y + 60, 400, 52) +
                plant(440, y + 60, 1.15) + wall_frame(560, 300, 220, 260) +
                shelving(120, y + 60, 260, 300, 3, 3, (1, 0), accent=False) +
                pendant(1000, ceil - 60, 300, 30))

    return scene(w, h, f, "Интерьер гостиной, эскиз", window_side="right")


def main():
    os.makedirs(OUT, exist_ok=True)
    for i, (fn, side, title) in enumerate(SCENES, 1):
        with open(os.path.join(OUT, f"work-{i}.svg"), "w", encoding="utf-8") as fh:
            fh.write(scene(W, H, fn, title, window_side=side))
    with open(os.path.join(OUT, "hero.svg"), "w", encoding="utf-8") as fh:
        fh.write(hero())
    print("готово:", sorted(f for f in os.listdir(OUT) if f.endswith(".svg")))


if __name__ == "__main__":
    main()
