#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Meshtastic x Mazowsze — mono logo 50x28.

Geometria znaku Meshtastic (/A) zostala przeliczona z oficjalnego SVG
(dashboard-icons, 512x512) na kanwe 50x28:
  mark bbox w 512-box: x 73.30..439.08, y 159.59..352.69
  skala: 0.12575 (fit szerokosc 46), offset (2, 1.86)
Motywy mazowieckie (orzel / syrenka / byk) sa wpisane w mase litery "A".
"""
import math, os, re
from PIL import Image, ImageDraw

W, H = 50, 28
SS = 16                      # supersampling
HERE = os.path.dirname(os.path.abspath(__file__))

# ---------- prymitywy ----------

def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)

def cubic(p0, p1, p2, p3, n=28):
    pts = []
    for i in range(n + 1):
        t = i / n
        a = lerp(p0, p1, t); b = lerp(p1, p2, t); c = lerp(p2, p3, t)
        d = lerp(a, b, t);   e = lerp(b, c, t)
        pts.append(lerp(d, e, t))
    return pts

def circle(c, r, n=48):
    return [(c[0] + r * math.cos(2 * math.pi * i / n),
             c[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n)]

def thick(center, w0, w1):
    """offset polilinii o szer. linearnie zbieznej (w0 u podstawy, w1 na koncu)"""
    n = len(center)
    L, R = [], []
    for i, p in enumerate(center):
        if i == 0:
            d = (center[1][0] - p[0], center[1][1] - p[1])
        elif i == n - 1:
            d = (p[0] - center[-2][0], p[1] - center[-2][1])
        else:
            d = (center[i + 1][0] - center[i - 1][0], center[i + 1][1] - center[i - 1][1])
        len_ = math.hypot(*d) or 1.0
        nx, ny = -d[1] / len_, d[0] / len_
        w = (w0 + (w1 - w0) * (i / (n - 1))) / 2.0
        L.append((p[0] + nx * w, p[1] + ny * w))
        R.append((p[0] - nx * w, p[1] - ny * w))
    return L + R[::-1]

def rect(x1, y1, x2, y2):
    """prostokat: x1<x2, y1=gora, y2=dol"""
    return S([(x1, y1), (x2, y1), (x2, y2), (x1, y2)])

def area(p):
    s = 0.0
    for i in range(len(p)):
        x1, y1 = p[i]; x2, y2 = p[(i + 1) % len(p)]
        s += x1 * y2 - x2 * y1
    return s / 2.0

def S(pts, holes=()):
    """ksztalt: outline + opcjonalne dziury (niezero: dziury w przeciwnym kierunku)"""
    return {'pts': pts, 'holes': list(holes)}

# ---------- oficialna geometria znaku (50x28) ----------

SLASH = [(17.27, 1.86), (20.03, 3.74), (4.76, 26.13), (2.00, 24.26)]

def caret_pts():
    # luk wierzcholka: srodek (32.215, 4.09), r 1.66, czyparcie w gore
    pts = []
    for i in range(25):
        x = 30.84 + (33.59 - 30.84) * i / 24.0
        y = 4.09 - math.sqrt(max(1.66 ** 2 - (x - 32.215) ** 2, 0.0))
        pts.append((x, y))
    pts += [(47.99, 24.21), (45.25, 26.08), (32.22, 7.04),
            (19.21, 26.11), (16.47, 24.25)]
    return pts

CARET = caret_pts()

# ---------- ORZEL (herb Mazowsza: orzel bez korony) ----------
# skrzydla = nogi A; glowa z dziobem nad szczytem, ogon 3-piorowy w rozdziale

ORZEL = [
    S(SLASH),
    S(CARET),
    # glowa zamykajaca luk wierzcholka
    S(circle((32.22, 5.10), 2.70)),
    # masywny dziob w lewo (dexter), haczykowaty
    S([(29.80, 3.60), (26.10, 4.10), (25.20, 5.20), (27.40, 5.40),
       (28.10, 6.60), (30.30, 6.40)]),
    # oko
    S(circle((31.30, 4.30), 0.70, 24)),
    # tulow w rozdziale miedzy nogami (zwiezany)
    S([(30.40, 7.30), (34.00, 7.30), (33.50, 12.00), (33.30, 16.00),
       (33.20, 20.60), (31.20, 20.60), (31.10, 16.00), (30.90, 12.00)]),
    # ogon: wachlarz z wcieciem (2 stopki)
    S([(29.80, 20.20), (34.60, 20.20), (35.20, 25.20), (29.20, 25.20)],
      holes=[[(31.60, 23.60), (33.00, 25.60), (33.00, 23.60)]])
]

# ---------- BYK / TUR (Puszcza Kampinoska, siła Mazowsza) ----------

BYK = [
    S(SLASH),
    S(CARET),
    # luki rogow: wychodza z bokow glowy, czubki do gory i do srodka
    S(thick(cubic((30.10, 13.60), (27.80, 12.60), (26.30, 10.20), (27.20, 7.60)), 2.00, 1.10)),
    S(thick(cubic((34.90, 13.60), (37.20, 12.60), (38.70, 10.20), (37.80, 7.60)), 2.00, 1.10)),
    # czaszka: szerokie czolo, zwężony kuf
    S([(29.30, 12.20), (29.10, 16.20), (29.40, 20.00), (30.10, 23.40),
       (30.90, 25.40), (31.60, 26.10), (33.40, 26.10), (34.10, 25.40),
       (34.90, 23.40), (35.60, 20.00), (35.90, 16.20), (35.70, 12.20)],
      holes=[circle((31.30, 15.30), 0.85, 28), circle((33.70, 15.30), 0.85, 28)]),
]

# ---------- SYRENKA (Warszawa - stolica Mazowsza) ----------
# klasyczna poza z herbu Warszawy (jak w znaku Wikipedia 15): profil w lewo,
# szabla uniesiona sztychem w gore-prawo, okragla tarcza, ogon esowaty
# z wachlarzem plert w gore-prawo

SYRENKA = [
    S(SLASH),
    # szabla: zakrzywiony brzeszczot od reki w gore-prawo
    S(thick(cubic((26.2, 6.4), (28.4, 3.6), (31.0, 2.2), (34.4, 1.2)), 1.3, 0.7)),
    # jelec przy dloni
    S(thick([(25.6, 7.2), (27.2, 5.4)], 1.0, 1.0)),
    # ramie podniesione (dlon -> bark)
    S(thick([(26.2, 6.9), (28.0, 8.8), (29.7, 10.6)], 1.7, 1.7)),
    # glowa (profil w lewo)
    S(circle((31.2, 8.6), 1.9, 36)),
    # tulow (barki -> biodra)
    S([(29.8, 10.8), (33.0, 10.8), (32.6, 15.6), (30.2, 15.6)]),
    # ramie z tarcza
    S(thick([(32.6, 12.0), (35.0, 13.6)], 1.5, 1.5)),
    S(circle((37.2, 14.4), 2.7, 40)),
    # ogon: luk C otwarty w gore-prawo
    S(thick(cubic((31.4, 15.4), (29.0, 19.4), (30.6, 23.2), (34.0, 23.4)), 4.0, 2.2)),
    # wachlarz plert w gore-prawo
    S([(33.0, 22.2), (38.6, 17.2), (37.4, 22.4), (40.2, 25.8), (32.8, 25.4)]),
]

# ---------- PKIN (Palac Kultury i Nauki) ----------
# schodkowa sylwetka palacu w rozdziale nog A; iglica przebija wierzcholek

PKIN = [
    S(SLASH),
    S(CARET),
    # iglica (wystaje nad wierzcholkiem luku)
    rect(31.8, 0.6, 32.6, 5.4),
    # korona (szersza od iglicy, zrasta sie z brzuchem wierzcholka)
    rect(30.8, 5.4, 33.6, 7.2),
    # wieza gorna
    rect(30.9, 7.2, 33.5, 11.4),
    # wieza srodkowa (widoczne zstepy po bokach)
    rect(30.0, 11.4, 34.4, 16.2),
    # baza
    rect(28.0, 16.2, 36.4, 20.2),
    # podium (u stop laczy sie z nogami litery)
    rect(26.4, 20.2, 38.0, 24.4),
    # skrzydla boczne
    rect(22.8, 22.6, 26.4, 24.4),
    rect(38.0, 22.6, 41.6, 24.4),
]

# ---------- PANORAMA WARSZAWY ----------
# skyline u stop znaku: PKiN w srodku ze spajem, wiezowce i stadion narodowy

def ellipse(cx, cy, rx, ry, n=40):
    return [(cx + rx * math.cos(2 * math.pi * i / n),
             cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]

def panorama():
    yb = 25.8  # linia grundowa
    return [
        S(SLASH),
        S(CARET),
        # lewy brzeg: kosciol z wieza + wiezowce
        rect(3.0, 21.0, 6.4, yb),
        rect(4.3, 18.2, 5.1, 21.0),     # wieza kosciola
        S([(4.7, 15.6), (3.9, 18.4), (5.5, 18.4)]),  # spire
        rect(8.0, 23.0, 11.6, yb),
        rect(12.4, 21.2, 16.4, yb),
        # wieza Varso z antena (miedzy kosciolami a palacem)
        rect(21.6, 19.5, 25.0, yb),
        rect(23.1, 17.2, 23.5, 19.5),
        # PKiN w srodku (wchodzi w rozdzial nog A)
        rect(31.8, 7.6, 32.6, 11.6),    # iglica
        rect(30.5, 11.6, 33.9, 15.4),
        rect(29.0, 15.4, 35.4, 20.6),
        rect(25.8, 20.6, 37.6, yb),
        # stadion narodowy (elipsa z majdanem, wewnatrz litery)
        S(ellipse(39.2, 24.2, 1.7, 1.4, 36),
          holes=[ellipse(39.2, 24.2, 0.7, 0.55, 24)]),
    ]

PANORAMA = panorama()

# pas panoramy BEZ PKiN (do kompozycji, gdzie palac stoi osobno nad nim)
def skyline_side():
    yb = 25.8
    return [
        rect(3.0, 21.0, 6.4, yb),
        rect(4.3, 18.2, 5.1, 21.0),     # wieza kosciola
        S([(4.7, 15.6), (3.9, 18.4), (5.5, 18.4)]),  # spire
        rect(8.0, 23.0, 11.6, yb),
        rect(12.4, 21.2, 16.4, yb),
        # wieza Varso z antena
        rect(20.6, 19.5, 24.0, yb),
        rect(22.1, 17.0, 22.5, 19.5),
        # bloki srodkowe
        rect(26.0, 22.4, 29.6, yb),
        rect(31.0, 23.2, 34.4, yb),
        # stadion narodowy
        S(ellipse(38.0, 24.2, 2.2, 1.6, 36),
          holes=[ellipse(38.0, 24.2, 1.0, 0.7, 24)]),
    ]

SKYLINE_SIDE = skyline_side()

# ---------- ZESTAW: wszystko oddzielnie, ale na jednym rysunku ----------

PKIN_ONLY = PKIN[2:]        # sama sylwetka palacu (bez znaku)
SYRENKA_ONLY = SYRENKA[1:]  # sama syrenka (bez znaku)
SKYLINE = PANORAMA[2:]      # sama panorama (bez znaku)

# trzy elementy w rzedzie: PKiN | znak Meshtastic | syrenka
# (rozstaw liczony automatycznie: wspolna linia podstawy, równe odstepy)
ZESTAW_ROW = [
    (PKIN_ONLY,            57.0),   # Palac Kultury i Nauki (lewo)
    ([S(SLASH), S(CARET)], 42.0),   # znak Meshtastic (srodek)
    (SYRENKA_ONLY,         52.0),   # Syrenka warszawska (prawo)
]
ZESTAW_W, ZESTAW_H = 340, 86
ZESTAW_BASELINE, ZESTAW_GAP = 62.5, 28
ZESTAW_CAPTION = 'MESHTASTIC MAZOWSZE'

# mini-panorama do lockupu 50x28 (wlasne wspolrzedne, podstawa y=18)
def mini_skyline():
    return [
        # wieza Varso z antena
        rect(0.4, 6.0, 4.0, 18.0),
        rect(1.9, 3.0, 2.5, 6.0),
        # kosciol z wieza
        rect(6.0, 13.6, 9.2, 18.0),
        rect(7.1, 11.4, 7.9, 13.6),
        # PKiN
        rect(12.6, 1.6, 13.4, 6.2),
        rect(11.9, 6.2, 14.1, 8.0),
        rect(11.5, 8.0, 14.5, 12.4),
        rect(10.1, 12.4, 15.9, 18.0),
        # blok
        rect(17.6, 14.4, 20.8, 18.0),
        # stadion
        S(ellipse(23.4, 16.0, 2.4, 1.8, 36),
          holes=[ellipse(23.4, 16.0, 1.1, 0.8, 24)]),
    ]

MINI = mini_skyline()

LOCKUP_ITEMS = [                               # wersja 50x28: logo + panorama
    ([S(SLASH), S(CARET)], 0.52, 1.0, 8.9),
    (MINI,                 0.86, 27.8, 6.8),
]
LOCKUP_W, LOCKUP_H = 50, 28


def norm(shape):
    """normalizuje kierunek: outline area>0, dziury area<0"""
    pts = shape['pts'][:]
    if area(pts) < 0:
        pts.reverse()
    holes = []
    for h in shape['holes']:
        h = h[:]
        if area(h) > 0:
            h.reverse()
        holes.append(h)
    return pts, holes

def render_gray(shapes):
    img = Image.new('L', (W * SS, H * SS), 0)
    d = ImageDraw.Draw(img)
    for sh in shapes:
        pts, _ = norm(sh)
        d.polygon([(x * SS, y * SS) for x, y in pts], fill=255)
    for sh in shapes:
        _, holes = norm(sh)
        for hpts in holes:
            d.polygon([(x * SS, y * SS) for x, y in hpts], fill=0)
    return img.resize((W, H), Image.LANCZOS)

def save_set(name, gray):
    W2, H2 = gray.size
    # mono 1-bit
    b = gray.point(lambda p: 255 if p >= 128 else 0).convert('1')
    b.save(f'{HERE}/{name}.png')
    w = gray.point(lambda p: 0 if p >= 128 else 255).convert('1')
    w.save(f'{HERE}/{name}-white.png')
    # RGBA antyalias
    for tag, col in (('black', 0), ('white', 255)):
        rgba = Image.new('RGBA', (W2, H2), (0, 0, 0, 0))
        rgba.putdata([(col, col, col, int(round(v))) for v in gray.getdata()])
        rgba.save(f'{HERE}/{name}-{tag}-alpha.png')

def svg_path(sh):
    pts, holes = norm(sh)
    def sub(p):
        return 'M ' + ' L '.join(f'{x:.2f} {y:.2f}' for x, y in p) + ' Z'
    return sub(pts) + ' ' + ' '.join(sub(h) for h in holes)

def save_svg(name, shapes):
    body = ''.join(f'<path d="{svg_path(sh)}"/>' for sh in shapes)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
           f'viewBox="0 0 {W} {H}"><g fill="#000">{body}</g></svg>')
    with open(f'{HERE}/{name}.svg', 'w') as f:
        f.write(svg)

def render_gray_tf(items, W2, H2):
    """items: [(ksztalty, skala, dx, dy), ...]"""
    img = Image.new('L', (W2 * SS, H2 * SS), 0)
    d = ImageDraw.Draw(img)
    for shapes, sc, dx, dy in items:
        for sh in shapes:
            pts, _ = norm(sh)
            d.polygon([((x * sc + dx) * SS, (y * sc + dy) * SS) for x, y in pts], fill=255)
    for shapes, sc, dx, dy in items:
        for sh in shapes:
            _, holes = norm(sh)
            for hpts in holes:
                d.polygon([((x * sc + dx) * SS, (y * sc + dy) * SS) for x, y in hpts], fill=0)
    return img.resize((W2, H2), Image.LANCZOS)

def add_caption(gray, text):
    from PIL import ImageFont
    W2, H2 = gray.size
    img = gray.copy()
    d = ImageDraw.Draw(img)
    f = ImageFont.load_default(13)
    bb = d.textbbox((0, 0), text, font=f)
    d.text(((W2 - (bb[2] - bb[0])) / 2 - bb[0], H2 - 17), text, fill=255, font=f)
    return img

def bbox_shapes(shapes):
    xs, ys = [], []
    for sh in shapes:
        pts, holes = norm(sh)
        for p in pts:
            xs.append(p[0]); ys.append(p[1])
        for h in holes:
            for q in h:
                xs.append(q[0]); ys.append(q[1])
    return min(xs), min(ys), max(xs), max(ys)

def row_layout(entries, canvas_w, baseline, gap):
    """entries: [(ksztalty, wysokosc_docelowa), ...]; rowna odstepy,
    wspolna linia podstawy, wycentrowane na kanwie"""
    metas = []
    for shapes, th in entries:
        x1, y1, x2, y2 = bbox_shapes(shapes)
        sc = th / (y2 - y1)
        metas.append((shapes, sc, x1, y2, (x2 - x1) * sc))
    total = sum(m[4] for m in metas) + gap * (len(metas) - 1)
    cur = (canvas_w - total) / 2
    out = []
    for shapes, sc, x1, y2, w in metas:
        out.append((shapes, sc, cur - x1 * sc, baseline - y2 * sc))
        cur += w + gap
    return out

def save_svg_tf(name, items, W2, H2):
    def path_for(sh, sc, dx, dy):
        pts, holes = norm(sh)
        def sub(p):
            return 'M ' + ' L '.join(f'{x * sc + dx:.2f} {y * sc + dy:.2f}' for x, y in p) + ' Z'
        return sub(pts) + ' ' + ' '.join(sub(h) for h in holes)
    body = ''.join(f'<path d="{path_for(sh, sc, dx, dy)}"/>'
                   for shapes, sc, dx, dy in items for sh in shapes)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W2}" height="{H2}" '
           f'viewBox="0 0 {W2} {H2}"><g fill="#000">{body}</g></svg>')
    with open(f'{HERE}/{name}.svg', 'w') as f:
        f.write(svg)

DESIGNS = {
    'meshtastic-mono': [S(SLASH), S(CARET)],
    'meshtastic-mazowsze-orzel': ORZEL,
    'meshtastic-mazowsze-byk': BYK,
    'meshtastic-mazowsze-syrenka': SYRENKA,
    'meshtastic-mazowsze-pkin': PKIN,
    'meshtastic-mazowsze-panorama': PANORAMA,
}

if __name__ == '__main__':
    grays = {}
    for name, shapes in DESIGNS.items():
        g = render_gray(shapes)
        grays[name] = g
        save_set(name, g)
        save_svg(name, shapes)
        print('ok', name)

    # arkusz podgladowy: rzedami AA i 1-bit, x8
    Z = 8
    gap = 12
    col_w, col_h = W * Z, H * Z
    sheet = Image.new('RGB', ((col_w + gap) * len(DESIGNS) + gap,
                              (col_h + gap) * 2 + gap + 20), '#ffffff')
    from PIL import ImageFont
    try:
        font = ImageFont.load_default(12)
    except Exception:
        font = None
    d = ImageDraw.Draw(sheet)
    for i, (name, g) in enumerate(grays.items()):
        x = gap + i * (col_w + gap)
        d.text((x, 4), name.replace('meshtastic', 'M'), fill='#333333', font=font)
        aa = g.resize((col_w, col_h), Image.NEAREST)
        sheet.paste(aa.convert('RGB'), (x, 20))
        one = g.point(lambda p: 255 if p >= 128 else 0).convert('1')
        sheet.paste(one.convert('RGB').resize((col_w, col_h), Image.NEAREST),
                    (x, 20 + col_h + gap))
    sheet.save(f'{HERE}/preview.png')
    print('ok preview.png')

    # eksport XBM (1 = piksel znaku) na potrzeby firmware / e-ink
    # --- OEM boot screen: PKiN + syrenka (bez znaku; podpis niesie
    #     USERPREFS_OEM_TEXT z userPrefs.jsonc) ---
    OEM_ROW = [
        (PKIN_ONLY,    25.0),   # Palac Kultury i Nauki (lewo, wyzszy)
        (SYRENKA_ONLY, 21.0),   # Syrenka warszawska (prawo)
    ]
    OEM_ITEMS = row_layout(OEM_ROW, W, H - 1.8, 5.0)
    go = render_gray_tf(OEM_ITEMS, W, H)
    save_set('meshtastic-mazowsze-pkin-syrenka', go)
    save_svg_tf('meshtastic-mazowsze-pkin-syrenka', OEM_ITEMS, W, H)
    print('ok meshtastic-mazowsze-pkin-syrenka')

    ZESTAW_ITEMS = row_layout(ZESTAW_ROW, ZESTAW_W, ZESTAW_BASELINE, ZESTAW_GAP)
    gz = add_caption(render_gray_tf(ZESTAW_ITEMS, ZESTAW_W, ZESTAW_H), ZESTAW_CAPTION)
    save_set('meshtastic-mazowsze-zestaw', gz)
    save_svg_tf('meshtastic-mazowsze-zestaw', ZESTAW_ITEMS, ZESTAW_W, ZESTAW_H)
    print('ok meshtastic-mazowsze-zestaw')

    gl = render_gray_tf(LOCKUP_ITEMS, LOCKUP_W, LOCKUP_H)
    save_set('meshtastic-mazowsze-lockup', gl)
    save_svg_tf('meshtastic-mazowsze-lockup', LOCKUP_ITEMS, LOCKUP_W, LOCKUP_H)
    print('ok meshtastic-mazowsze-lockup')

    # podglad kompozycji na bialym tle (czarny znak, jak druk)
    Z2 = 2
    pz = gz.point(lambda p: 0 if p >= 128 else 255).resize(
        (ZESTAW_W * Z2, ZESTAW_H * Z2), Image.NEAREST).convert('RGB')
    L2 = 5
    pl = gl.point(lambda p: 0 if p >= 128 else 255).resize(
        (LOCKUP_W * L2, LOCKUP_H * L2), Image.NEAREST).convert('RGB')
    sheet2 = Image.new('RGB', (pz.width + 20, pz.height + pl.height + 30), '#ffffff')
    sheet2.paste(pz, (10, 10))
    sheet2.paste(pl, (10, pz.height + 20))
    sheet2.save(f'{HERE}/preview-zestaw.png')
    print('ok preview-zestaw.png')

    ALL_NAMES = list(DESIGNS) + ['meshtastic-mazowsze-zestaw', 'meshtastic-mazowsze-lockup',
                                 'meshtastic-mazowsze-pkin-syrenka']
    for name in ALL_NAMES:
        base = Image.open(f'{HERE}/{name}.png')   # znak biay na czarnym (1 = piksel znaku)
        base.point(lambda p: 1 if p >= 128 else 0).convert('1')\
            .save(f'{HERE}/{name}.xbm')
    print('ok xbm')

    # gotowe ciagi USERPREFS_OEM_IMAGE_DATA dla userPrefs.jsonc
    with open(f'{HERE}/oem-image-data.txt', 'w') as f:
        f.write('// Gotowe ciagi USERPREFS_OEM_IMAGE_DATA dla userPrefs.jsonc\n')
        f.write('// XBM, 1 = piksel znaku (znak swieci na OLED/e-ink); 50x28 = 196 bajtow\n')
        f.write('// (zestaw = kompozycja 340x86, 3698 B - raczej za duza na boot screen)\n\n')
        for name in ALL_NAMES:
            src = open(f'{HERE}/{name}.xbm').read()
            b = re.findall(r'0x[0-9a-fA-F]{2}', src)
            data = '{ ' + ', '.join('0x' + x[2:].upper() for x in b) + ' }'
            f.write(f'// ---- {name} ({len(b)} B) ----\n"{data}",\n\n')
    print('ok oem-image-data.txt')
