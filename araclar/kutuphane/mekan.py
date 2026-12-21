import os
VARLIK = os.environ.get("VARLIK", "/home/claude/varliklar")
"""Hazır mekânlar. Her fonksiyon world(m) içinde, verilen merkez o etrafında kurar.

Zemin rengi için ZEMIN sözlüğünden bir GLSL parçası seçip sahnenin shader'ına koy:
    shader = zemin_shader("cimen")  # cimen, kum, tas, kar, toprak
"""

from math import cos, pi, sin

import numpy as np

from engine.core import V, lathe, rot
from engine.environments import house, lantern, pine, tower

WHITE, CREAM, RED, NAVY, GOLD, WOOD, BARK, LEAF, WATER, STONE = 13, 31, 32, 35, 46, 44, 22, 23, 49, 25


def _arch_row(m, o, n, w, h, k=CREAM, R=np.eye(3)):
    """Kemerli dükkân/revak sırası."""
    for i in range(n):
        c = o + R @ V((i - (n - 1) / 2) * w, 0, 0)
        m.box(c + R @ V(0, h / 2, 0), (w * 0.95, h, 2.4), k, R=R)
        m.box(c + R @ V(0, h * 0.35, 1.22), (w * 0.55, h * 0.6, 0.06), 37 if i % 3 == 0 else WOOD, R=R)
        m.ball(c + R @ V(0, h * 0.68, 1.22), (w * 0.28, w * 0.28, 0.07), k, R=R, n=14, m=8)
        m.box(c + R @ V(0, h * 0.82, 1.9), (w * 0.9, 0.06, 1.4), RED if i % 2 else 36, R=R @ np.array(
            [[1, 0, 0], [0, cos(0.3), -sin(0.3)], [0, sin(0.3), cos(0.3)]]))


def minare(m, o, h=18):
    m.rod(o, o + V(0, h, 0), 0.9, CREAM, n=16)
    m.add(lathe([1.25, 1.25, 1.0], [h * 0.7, h * 0.72, h * 0.74], 18) + o, CREAM, 0.3)
    m.shape(o + V(0, h, 0), [1.0, 0.01], [0, 3.2], NAVY, n=16)


def kubbe(m, o, r=6, k=NAVY):
    m.box(o + V(0, r * 0.6, 0), (r * 2.2, r * 1.2, r * 2.2), CREAM)
    m.ball(o + V(0, r * 1.2, 0), (r, r * 0.85, r), k, n=24, m=14)
    m.rod(o + V(0, r * 2.0, 0), o + V(0, r * 2.4, 0), 0.12, GOLD, n=8)


def carsi(m, o):
    """Osmanlı çarşısı: iki yanda kemerli dükkânlar, ortada sokak, arkada cami kubbesi ve minare."""
    for side in (-1, 1):
        _arch_row(m, o + V(side * 6, 0, -10), 5, 4, 5.5, R=rot(-side * pi / 2) if False else np.eye(3))
    _arch_row(m, o + V(-7, 0, -8), 4, 4, 5.5, R=rot(pi / 2))
    _arch_row(m, o + V(7, 0, -8), 4, 4, 5.5, R=rot(-pi / 2))
    kubbe(m, o + V(0, 0, -34), 7)
    minare(m, o + V(11, 0, -32), 22)
    minare(m, o + V(-11, 0, -32), 22)
    for z in (-2, -10, -18):
        lantern(m, o + V(-4.5, 2.6, z))
        lantern(m, o + V(4.5, 2.6, z))


def kale(m, o):
    """Orta çağ kalesi: sur, köşe kuleleri, kapı, bayraklar."""
    for x in (-14, 14):
        m.rod(o + V(x, 0, -20), o + V(x, 14, -20), 3.2, STONE, n=16)
        m.shape(o + V(x, 14, -20), [3.8, 0.01], [0, 5], RED, n=16)
        m.rod(o + V(x, 19, -20), o + V(x, 23, -20), 0.06, BARK, n=6)
        m.box(o + V(x + 0.8, 22.4, -20), (1.5, 0.9, 0.04), NAVY)
    m.box(o + V(0, 5, -20), (28, 10, 2.5), STONE)
    for i in range(14):
        m.box(o + V(-13 + i * 2, 10.6, -20), (1.0, 1.2, 2.6), STONE)
    m.box(o + V(0, 2.8, -18.7), (5, 5.6, 0.2), WOOD)
    m.ball(o + V(0, 5.6, -18.7), (2.5, 2.5, 0.2), WOOD, n=16, m=8)
    m.rod(o + V(0, 0, -30), o + V(0, 20, -30), 4, STONE, n=16)
    m.shape(o + V(0, 20, -30), [4.6, 0.01], [0, 6], NAVY, n=16)


def col(m, o, rng=None):
    """Çöl: piramitler, palmiyeler, kum tepeleri (zemin: kum)."""
    for x, z, s in [(-12, -50, 20), (14, -66, 26), (34, -44, 13)]:
        m.shape(o + V(x, 0, z), [s, s * 0.66, s * 0.33, 0.01], [0, s * 0.33, s * 0.66, s], 47, n=4)
    for i in range(7):
        b = o + V(-14 + i * 4.2, 0, -8 - (i % 3) * 4)
        top = b + V(0.6 * sin(i), 5.5 + i % 3, 0)
        prev = b
        for j in range(1, 6):
            u = j / 5
            p = b + (top - b) * u + V(0.4 * sin(u * 3) * sin(i), 0, 0)
            m.rod(prev, p, 0.22 - 0.08 * u, BARK, n=8)
            prev = p
        for j in range(7):
            a = j / 7 * 2 * pi
            m.ball(top + V(1.5 * cos(a), -0.45, 1.5 * sin(a)), (1.7, 0.14, 0.45), LEAF,
                   R=rot(-a) @ np.array([[cos(0.35), -sin(0.35), 0], [sin(0.35), cos(0.35), 0], [0, 0, 1]]), n=10, m=6)
    for i in range(4):  # çadırlar
        c = o + V(18 + i * 5, 0, -14 - i * 2)
        m.shape(c, [2.4, 0.01], [0, 2.6], 36 if i % 2 else CREAM, n=4)


def liman(m, o):
    """Liman: deniz, iskele, yelkenli, kıyı evleri."""
    m.box(o + V(0, -0.5, -50), (140, 0.2, 80), WATER)
    m.box(o + V(0, 0.2, -12), (4, 0.4, 16), WOOD)
    for z in range(-18, -4, 3):
        for x in (-2, 2):
            m.rod(o + V(x, -1.5, z), o + V(x, 0.4, z), 0.15, BARK, n=8)
    hull = o + V(7, -0.2, -24)
    m.shape(hull, [0.01, 2.6, 3.0, 2.8], [0, 0.8, 1.8, 2.6], WOOD, n=20, depth=0.35)
    m.box(hull + V(0, 2.6, 0), (2.2, 0.15, 8.6), WOOD)
    for z, h in ((-2.5, 10), (2.0, 8)):
        m.rod(hull + V(0, 2.6, z), hull + V(0, 2.6 + h, z), 0.12, BARK, n=8)
        m.box(hull + V(0, 2.6 + h * 0.6, z + 0.2), (0.05, h * 0.55, 3.4), CREAM)
    for i in range(5):
        side = -1 if i % 2 else 1
        house(m, o + V(side * (11 + i * 2.5), 0, -4 - i * 3), w=5.5, h=4 + i % 3, c=0.2 * i)


def koy(m, o):
    for i, (x, z) in enumerate([(-8, -10), (6, -12), (-14, -22), (10, -24), (0, -30)]):
        house(m, o + V(x, 0, z), w=6 + i % 2, h=5 + i % 3, c=i * 0.3, shop=i == 1)
    tower(m, o + V(-2, 6, -40))
    for x in (-4, 4):
        lantern(m, o + V(x, 2.4, -6))


def orman(m, o, n=60, alan=50):
    r = np.random.default_rng(3)
    for i in range(n):
        x, z = r.uniform(-alan, alan), r.uniform(-alan * 1.5, -6)
        if abs(x) < 4:
            continue
        pine(m, o + V(x, -0.1, z), r.uniform(5, 12), phase=i)


ZEMIN = {
    "cimen": "vec3(.24,.5,.18)", "kum": "vec3(.93,.77,.47)", "tas": "vec3(.7,.66,.58)",
    "kar": "vec3(.92,.95,1.)", "toprak": "vec3(.47,.37,.25)",
}


def zemin_shader(tur="cimen", yol=False, ekstra=""):
    """Zemin (materyal 20) rengini ayarlayan paint() shader'ı döndürür."""
    base = ZEMIN[tur]
    road = ("base=mix(base,vec3(.55,.5,.42)*(.9+.2*noise(P.xz*.8)),1.-smoothstep(3.,3.8,abs(P.x)));"
            if yol else "")
    return f"""void deform(inout vec3 P,inout vec3 N){{}}
void paint(inout vec3 col,int k,vec3 P,vec3 n,float nl,float a,float grit){{
    float lit=.45+.6*nl;
    if(k==20){{
        vec3 base={base}*(.86+.28*noise(P.xz*.09));
        {road}
        col=base*lit;
    }}
    if(k==63)col=vec3(.62,.64,.68)*(.45+.65*nl)+.25*pow(sat(nl),8.);
    {ekstra}
}}
"""
