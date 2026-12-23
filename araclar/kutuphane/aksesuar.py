import os
VARLIK = os.environ.get("VARLIK", "/home/claude/varliklar")
"""Dönem aksesuarları: pose() dönüşündeki (head, H) çiftine takılır.

Kafa yerel ekseni: +Y yukarı, +Z yüzün baktığı yön. Kafa tepesi ~0.52, çene ~-0.05.
Kullanım: head, H = pose(...); fes(m, head, H)
"""

from math import cos, pi, sin

import numpy as np

from engine.core import V, lathe, roll, rot, tilt

RED, NAVY, CREAM, WHITE, GOLD, DARK, BROWN, STEEL = 32, 35, 31, 13, 46, 8, 22, 63


def _at(head, H, x, y, z):
    return head + H @ V(x, y, z)


def _lathe(m, head, H, rad, ys, k, n=24, R=None):
    q = lathe(rad, ys, n)
    A = H if R is None else H @ R
    m.add(q @ A.T + head, k, 0.3)


def fes(m, head, H, color=RED):
    """Osmanlı fesi: kesik koni + siyah püskül."""
    _lathe(m, head, H, [0.33, 0.35, 0.30, 0.27, 0.01], [0.38, 0.40, 0.78, 0.80, 0.81], color)
    top = _at(head, H, 0, 0.81, 0)
    tip = _at(head, H, -0.18, 0.62, -0.12)
    m.rod(top, tip, 0.02, DARK, n=6)
    m.ball(tip, (0.05, 0.09, 0.05), DARK, n=8, m=6)


def sarik(m, head, H, color=WHITE, jewel=True):
    """Sarık: üst üste sarılmış kalın halkalar + ortada mücevher."""
    for i in range(5):
        y = 0.38 + i * 0.085
        r = 0.47 - i * 0.055
        m.ball(_at(head, H, 0, y, 0), (r, 0.075, r * 0.95), color, R=H @ roll(0.05 * (-1) ** i), n=20, m=8)
    m.ball(_at(head, H, 0, 0.80, 0), (0.14, 0.1, 0.14), color, R=H, n=12, m=8)
    if jewel:
        m.ball(_at(head, H, 0, 0.55, 0.43), (0.06, 0.07, 0.03), GOLD, R=H, n=10, m=8)
        m.rod(_at(head, H, 0, 0.6, 0.42), _at(head, H, 0.04, 0.85, 0.36), 0.015, CREAM, n=6)


def kavuk(m, head, H):
    """Padişah kavuğu: uzun beyaz silindir + bant."""
    _lathe(m, head, H, [0.37, 0.4, 0.42, 0.4, 0.3, 0.01], [0.36, 0.42, 0.9, 1.05, 1.12, 1.14], WHITE)
    m.ball(_at(head, H, 0, 0.47, 0), (0.43, 0.08, 0.42), RED, R=H, n=20, m=8)
    m.ball(_at(head, H, 0, 0.62, 0.41), (0.05, 0.08, 0.03), GOLD, R=H, n=10, m=8)


def tac(m, head, H):
    """Altın taç: halka + sivri dişler + toplar."""
    _lathe(m, head, H, [0.36, 0.37, 0.37, 0.36], [0.42, 0.42, 0.56, 0.56], GOLD, n=28)
    for i in range(7):
        a = i / 7 * 2 * pi
        b = _at(head, H, 0.36 * sin(a), 0.55, 0.36 * cos(a))
        t = _at(head, H, 0.36 * sin(a), 0.74, 0.36 * cos(a))
        m.rod(b, t, 0.035, GOLD, n=6)
        m.ball(t, 0.05, RED if i % 2 else NAVY, n=8, m=6)


def roma(m, head, H):
    """Roma miğferi: yarım küre + yanak koruma + kırmızı tepelik."""
    m.ball(_at(head, H, 0, 0.36, -0.02), (0.47, 0.32, 0.47), STEEL, R=H, n=20, m=12)
    for d in (-1, 1):
        m.box(_at(head, H, d * 0.42, 0.18, 0.12), (0.05, 0.3, 0.22), STEEL, R=H)
    for i in range(9):
        a = -1.2 + i * 0.3
        m.ball(_at(head, H, 0, 0.62 + 0.18 * cos(a), -0.32 * sin(a)), (0.06, 0.12, 0.06), RED, R=H, n=8, m=6)


def viking(m, head, H):
    """Viking miğferi: yarım küre + iki boynuz."""
    m.ball(_at(head, H, 0, 0.36, 0), (0.46, 0.3, 0.46), STEEL, R=H, n=20, m=12)
    for d in (-1, 1):
        prev = _at(head, H, d * 0.4, 0.42, 0)
        for j in range(1, 7):
            u = j / 6
            p = _at(head, H, d * (0.4 + 0.28 * u), 0.42 + 0.42 * u * u, -0.05 * u)
            m.rod(prev, p, 0.07 * (1 - 0.8 * u) + 0.012, CREAM, n=8)
            prev = p


def korsan(m, head, H):
    """Korsan üçgen şapka (tricorn)."""
    for i in range(3):
        a = i / 3 * 2 * pi + pi / 3
        m.ball(_at(head, H, 0.25 * sin(a), 0.5, 0.25 * cos(a)), (0.42, 0.06, 0.2), DARK,
               R=H @ rot(a), n=14, m=8)
    m.ball(_at(head, H, 0, 0.55, 0), (0.33, 0.2, 0.33), DARK, R=H, n=16, m=10)
    m.ball(_at(head, H, 0, 0.6, 0.31), (0.07, 0.07, 0.02), WHITE, R=H, n=8, m=6)


def silindir(m, head, H, color=DARK):
    """Silindir şapka (1800'ler)."""
    _lathe(m, head, H, [0.01, 0.55, 0.55, 0.32, 0.33, 0.3, 0.01], [0.38, 0.38, 0.41, 0.42, 0.9, 0.92, 0.92], color)
    _lathe(m, head, H, [0.335, 0.335], [0.44, 0.54], RED)


def migfer(m, head, H):
    """Dünya savaşı çelik miğferi."""
    m.ball(_at(head, H, 0, 0.38, 0), (0.5, 0.28, 0.5), STEEL, R=H, n=20, m=12)
    _lathe(m, head, H, [0.5, 0.6, 0.6], [0.36, 0.34, 0.33], STEEL)


def sakal(m, head, H, color=DARK, long=0.5):
    """Sakal: çeneden aşağı uzanan tombul kütle; long 0..1 uzunluk."""
    m.ball(_at(head, H, 0, -0.02 - 0.18 * long, 0.25), (0.3, 0.22 + 0.25 * long, 0.18), color, R=H, n=14, m=10)
    for d in (-1, 1):
        m.ball(_at(head, H, d * 0.26, 0.08, 0.2), (0.1, 0.18, 0.12), color, R=H, n=10, m=8)


def biyik(m, head, H, color=DARK, curl=True):
    """Bıyık: iki kıvrık yarım."""
    for d in (-1, 1):
        m.ball(_at(head, H, d * 0.11, 0.075, 0.43), (0.12, 0.04, 0.05), color, R=H @ roll(-d * 0.35), n=10, m=6)
        if curl:
            m.ball(_at(head, H, d * 0.23, 0.11, 0.41), (0.04, 0.04, 0.03), color, R=H, n=8, m=6)


def gozluk(m, head, H):
    """Yuvarlak gözlük."""
    for d in (-1, 1):
        c = _at(head, H, d * 0.14, 0.2, 0.44)
        q = lathe([0.085, 0.085], [0, 0.012], 18)[:, :, [0, 2, 1]]
        m.add(q @ (H @ tilt(0)).T + c, DARK, 0.2)
        m.ball(c, (0.08, 0.08, 0.01), 49, R=H, n=10, m=6)
    m.rod(_at(head, H, -0.06, 0.21, 0.45), _at(head, H, 0.06, 0.21, 0.45), 0.012, DARK, n=6)


def bone(m, head, H, color=RED):
    """Bere / takke (basit kubbe)."""
    m.ball(_at(head, H, 0, 0.42, 0), (0.42, 0.18, 0.42), color, R=H, n=18, m=10)


KATALOG = {
    "fes": fes, "sarik": sarik, "kavuk": kavuk, "tac": tac, "roma": roma, "viking": viking,
    "korsan": korsan, "silindir": silindir, "migfer": migfer, "bone": bone,
}


def yeniceri(m, head, H):
    """Yeniçeri börkü: uzun beyaz börk, arkaya düşen kuyruk, önde altın kaşıklık."""
    _lathe(m, head, H, [0.38, 0.4, 0.36, 0.3], [0.36, 0.44, 0.9, 1.0], WHITE)
    for j in range(6):
        u = j / 5
        m.ball(_at(head, H, 0, 0.95 - 0.55 * u * u, -0.25 - 0.35 * u), (0.22 - 0.05 * u, 0.12, 0.2), WHITE,
               R=H, n=12, m=8)
    m.box(_at(head, H, 0, 0.62, 0.38), (0.12, 0.3, 0.05), GOLD, R=H)
    m.ball(_at(head, H, 0, 0.42, 0), (0.42, 0.06, 0.42), GOLD, R=H, n=20, m=6)


def firavun(m, head, H):
    """Firavun nemes başlığı: çizgili mavi-altın başlık, omuza inen kanatlar."""
    m.ball(_at(head, H, 0, 0.34, -0.02), (0.5, 0.3, 0.5), GOLD, R=H, n=20, m=12)
    for i in range(5):
        m.ball(_at(head, H, 0, 0.42 - i * 0.03, -0.02), (0.505, 0.03, 0.505), NAVY, R=H, n=20, m=6)
    for d in (-1, 1):
        m.box(_at(head, H, d * 0.42, -0.05, 0.05), (0.14, 0.62, 0.3), GOLD, R=H @ roll(d * 0.12))
        for i in range(4):
            m.box(_at(head, H, d * 0.43, 0.15 - i * 0.14, 0.05), (0.15, 0.03, 0.31), NAVY, R=H @ roll(d * 0.12))
    m.ball(_at(head, H, 0, 0.62, 0.42), (0.05, 0.1, 0.05), GOLD, R=H, n=8, m=6)


def kovboy(m, head, H, color=BROWN):
    """Kovboy şapkası: geniş kalkık kenar + yuvarlak tepe."""
    m.ball(_at(head, H, 0, 0.42, 0), (0.78, 0.05, 0.62), color, R=H, n=24, m=8)
    for d in (-1, 1):
        m.ball(_at(head, H, d * 0.62, 0.5, 0), (0.18, 0.12, 0.5), color, R=H @ roll(d * 0.7), n=12, m=8)
    m.ball(_at(head, H, 0, 0.62, 0), (0.36, 0.24, 0.32), color, R=H, n=18, m=10)
    m.ball(_at(head, H, 0, 0.5, 0), (0.37, 0.05, 0.33), DARK, R=H, n=18, m=6)


def kesis(m, head, H, color=BROWN):
    """Keşiş/rahip kapüşonu: başı saran kukuleta."""
    m.ball(_at(head, H, 0, 0.3, -0.12), (0.58, 0.55, 0.56), color, R=H, n=20, m=12)
    m.ball(_at(head, H, 0, 0.62, -0.32), (0.2, 0.25, 0.2), color, R=H @ tilt(-0.6), n=12, m=8)


def sovalye(m, head, H):
    """Şövalye miğferi: kapalı kova miğfer + göz yarığı + tüy."""
    _lathe(m, head, H, [0.5, 0.52, 0.5, 0.4, 0.01], [-0.1, 0.2, 0.5, 0.65, 0.7], STEEL)
    m.box(_at(head, H, 0, 0.25, 0.5), (0.6, 0.05, 0.04), DARK, R=H)
    m.box(_at(head, H, 0, 0.1, 0.49), (0.05, 0.3, 0.05), STEEL, R=H)
    for j in range(5):
        m.ball(_at(head, H, 0.05 * j, 0.75 + 0.1 * j, -0.05 * j), (0.08, 0.14, 0.06), RED, R=H, n=8, m=6)


def kep(m, head, H, color=NAVY):
    """Asker/subay kepi: düz tepe + siperlik + altın bant."""
    _lathe(m, head, H, [0.4, 0.42, 0.5, 0.01], [0.38, 0.5, 0.58, 0.62], color)
    m.ball(_at(head, H, 0, 0.42, 0.3), (0.34, 0.03, 0.24), DARK, R=H @ tilt(0.15), n=16, m=6)
    m.ball(_at(head, H, 0, 0.44, 0), (0.42, 0.04, 0.42), GOLD, R=H, n=20, m=6)


def bas_ortusu(m, head, H, color=RED):
    """Köylü kadın başörtüsü / yazma."""
    m.ball(_at(head, H, 0, 0.28, -0.04), (0.52, 0.42, 0.5), color, R=H, n=20, m=12)
    m.ball(_at(head, H, 0, -0.05, -0.32), (0.18, 0.12, 0.12), color, R=H, n=10, m=8)


KATALOG.update({"yeniceri": yeniceri, "firavun": firavun, "kovboy": kovboy, "kesis": kesis,
                "sovalye": sovalye, "kep": kep, "bas_ortusu": bas_ortusu})

# Hikâyeye göre hazır kostüm önerileri: (karakter stili, aksesuarlar)
DONEM = {
    "osmanli": [("curl", ["fes", "biyik"]), ("plain", ["sarik", "sakal"]), ("plain", ["yeniceri", "biyik"]),
                ("plain", ["kavuk", "sakal"]), ("swept", ["bas_ortusu"])],
    "antik": [("plain", ["roma"]), ("plain", ["firavun"]), ("plain", ["tac", "sakal"])],
    "ortacag": [("plain", ["sovalye"]), ("plain", ["kesis"]), ("plain", ["tac", "sakal"]), ("knit", [])],
    "kuzey": [("fur", ["viking", "sakal"])],
    "1800ler": [("bowler", ["biyik"]), ("plain", ["silindir", "biyik", "gozluk"]), ("brim", []), ("plain", ["kovboy", "biyik"])],
    "savas": [("gunner", []), ("plain", ["migfer"]), ("plain", ["kep", "biyik"])],
    "deniz": [("scarf", []), ("plain", ["korsan", "biyik"]), ("knit", [])],
    "modern": [("driver", []), ("waiter", []), ("baker", []), ("mayor", []), ("owner", []), ("skier", [])],
}
YASAK_SADE = ("guest", "plain")  # aksesuarsız kullanılamaz


def sivri_migfer(m, head, H, color=DARK):
    """Prusya/Alman sivri miğferi (Pickelhaube, 1870-1916): siyah deri kubbe, altın sivri uç ve kartal plakası."""
    m.ball(_at(head, H, 0, 0.4, 0), (0.47, 0.34, 0.5), color, R=H, n=20, m=12)
    m.ball(_at(head, H, 0, 0.36, 0.34), (0.36, 0.03, 0.2), color, R=H @ tilt(0.2), n=16, m=6)   # ön siperlik
    _lathe(m, head, H, [0.1, 0.09, 0.05, 0.005], [0.7, 0.76, 0.9, 1.02], GOLD)                 # sivri uç
    m.ball(_at(head, H, 0, 0.5, 0.42), (0.14, 0.13, 0.04), GOLD, R=H @ tilt(-0.5), n=12, m=8)   # kartal plaka


def yuzbasi(m, head, H):
    """Alman yüzbaşı kasketi (1900'ler): koyu yeşil-gri, kırmızı bant, siyah siperlik."""
    _lathe(m, head, H, [0.4, 0.43, 0.53, 0.01], [0.38, 0.5, 0.6, 0.64], DARK)
    _lathe(m, head, H, [0.415, 0.425], [0.42, 0.5], RED)
    m.ball(_at(head, H, 0, 0.42, 0.32), (0.32, 0.03, 0.22), DARK, R=H @ tilt(0.2), n=16, m=6)
    m.ball(_at(head, H, 0, 0.55, 0.42), (0.05, 0.05, 0.02), GOLD, R=H, n=8, m=6)


KATALOG.update({"sivri_migfer": sivri_migfer, "yuzbasi": yuzbasi})
DONEM["alman1900"] = [("plain", ["sivri_migfer", "biyik"]), ("plain", ["yuzbasi", "biyik"]),
                      ("plain", ["silindir", "biyik", "gozluk"]), ("bowler", ["biyik"])]


def avustralya(m, head, H, color=66):
    """Avustralya 'slouch hat' (1900-1945): geniş haki kenar, sol kenarı yukarı iğneli, koyu bant."""
    m.ball(_at(head, H, 0.08, 0.42, 0), (0.8, 0.05, 0.66), color, R=H, n=24, m=8)
    m.ball(_at(head, H, -0.6, 0.6, 0), (0.12, 0.26, 0.5), color, R=H @ roll(-1.2), n=12, m=8)   # iğneli kenar
    m.ball(_at(head, H, 0, 0.64, 0), (0.37, 0.26, 0.34), color, R=H, n=18, m=10)
    m.ball(_at(head, H, 0, 0.5, 0), (0.38, 0.06, 0.35), BROWN, R=H, n=18, m=6)
    m.ball(_at(head, H, -0.62, 0.66, 0.05), (0.07, 0.07, 0.03), GOLD, R=H, n=8, m=6)              # güneş rozeti


KATALOG["avustralya"] = avustralya
DONEM["avustralya1930"] = [("plain", ["avustralya", "biyik"]), ("plain", ["avustralya"]), ("brim", [])]


def shako(m, head, H, color=DARK, plume=RED):
    """İngiliz piyade/deniz piyadesi şakosu (1850'ler): uzun silindirik, ön siperlik, tepede ponpon."""
    _lathe(m, head, H, [0.42, 0.44, 0.47, 0.01], [0.38, 0.6, 0.98, 1.0], color)
    _lathe(m, head, H, [0.43, 0.44], [0.42, 0.5], GOLD)
    m.ball(_at(head, H, 0, 0.42, 0.34), (0.32, 0.03, 0.2), color, R=H @ tilt(0.25), n=16, m=6)
    m.ball(_at(head, H, 0, 0.75, 0.44), (0.12, 0.14, 0.04), GOLD, R=H, n=10, m=8)
    m.ball(_at(head, H, 0, 1.08, 0.0), (0.12, 0.12, 0.12), plume, R=H, n=10, m=8)


def kepi(m, head, H, color=NAVY):
    """1850-60'lar Amerikan ordu kepi: öne eğik yumuşak tepe, düz siperlik."""
    _lathe(m, head, H, [0.42, 0.43, 0.38, 0.01], [0.38, 0.5, 0.72, 0.76], color)
    m.ball(_at(head, H, 0, 0.7, -0.08), (0.36, 0.12, 0.3), color, R=H @ tilt(-0.35), n=14, m=8)
    m.ball(_at(head, H, 0, 0.4, 0.34), (0.3, 0.03, 0.2), DARK, R=H @ tilt(0.25), n=14, m=6)
    m.ball(_at(head, H, 0, 0.56, 0.42), (0.07, 0.06, 0.02), GOLD, R=H, n=8, m=6)


def bikorn(m, head, H, color=DARK):
    """Amiral/subay iki köşeli şapkası (bicorne), yanlamasına; altın şerit ve kokart."""
    m.ball(_at(head, H, 0, 0.62, 0), (0.85, 0.3, 0.2), color, R=H, n=20, m=10)
    m.ball(_at(head, H, 0, 0.5, 0), (0.45, 0.1, 0.38), color, R=H, n=16, m=6)
    m.ball(_at(head, H, 0, 0.62, 0.17), (0.8, 0.05, 0.04), GOLD, R=H, n=16, m=4)
    m.ball(_at(head, H, 0.2, 0.68, 0.2), (0.08, 0.08, 0.03), GOLD, R=H, n=10, m=6)


KATALOG.update({"shako": shako, "kepi": kepi, "bikorn": bikorn})
DONEM["1850ler"] = [("plain", ["shako", "biyik"]), ("plain", ["kepi", "sakal"]), ("plain", ["bikorn", "biyik"]),
                    ("brim", ["sakal"])]


def brodie(m, head, H, color=66):
    """İngiliz/Polonya Brodie miğferi (II. Dünya Savaşı): yayvan tabak kenar, alçak kubbe."""
    m.ball(_at(head, H, 0, 0.5, 0), (0.75, 0.05, 0.72), color, R=H, n=24, m=8)
    m.ball(_at(head, H, 0, 0.52, 0), (0.42, 0.24, 0.42), color, R=H, n=18, m=10)
    m.rod(_at(head, H, -0.38, 0.45, 0.05), _at(head, H, -0.36, -0.1, 0.18), 0.015, DARK, n=4)


def bere_kep(m, head, H, color=66):
    """WWII subay kasketi (haki), kahverengi siperlik, kartal rozet."""
    _lathe(m, head, H, [0.4, 0.43, 0.55, 0.01], [0.38, 0.5, 0.6, 0.63], color)
    m.ball(_at(head, H, 0, 0.42, 0.32), (0.32, 0.03, 0.22), BROWN, R=H @ tilt(0.2), n=16, m=6)
    m.ball(_at(head, H, 0, 0.55, 0.42), (0.06, 0.07, 0.02), 13, R=H, n=8, m=6)


KATALOG.update({"brodie": brodie, "bere_kep": bere_kep})
DONEM["polonya1940"] = [("plain", ["brodie"]), ("plain", ["bere_kep", "biyik"])]


def usanka(m, head, H, color=BROWN, fur=CREAM):
    """Sovyet kürk şapka (uşanka): yuvarlak tepe, yukarı bağlı kulaklıklar, önde kırmızı yıldız."""
    m.ball(_at(head, H, 0, 0.5, 0), (0.5, 0.3, 0.5), color, R=H, n=18, m=10)
    _lathe(m, head, H, [0.5, 0.52, 0.5], [0.3, 0.42, 0.52], fur)
    for d in (-1, 1):
        m.ball(_at(head, H, d * 0.45, 0.55, 0), (0.12, 0.2, 0.3), fur, R=H, n=10, m=8)
    m.ball(_at(head, H, 0, 0.45, 0.52), (0.08, 0.08, 0.03), RED, R=H, n=5, m=4)


def sovyet_kep(m, head, H, color=66):
    """Sovyet subay kasketi: haki tepe, kırmızı bant, siyah siperlik, kırmızı yıldız."""
    _lathe(m, head, H, [0.4, 0.43, 0.56, 0.01], [0.38, 0.5, 0.6, 0.64], color)
    _lathe(m, head, H, [0.415, 0.43], [0.42, 0.5], RED)
    m.ball(_at(head, H, 0, 0.42, 0.32), (0.32, 0.03, 0.22), DARK, R=H @ tilt(0.2), n=16, m=6)
    m.ball(_at(head, H, 0, 0.47, 0.43), (0.07, 0.07, 0.02), RED, R=H, n=5, m=4)


KATALOG.update({"usanka": usanka, "sovyet_kep": sovyet_kep})
DONEM["sovyet1980"] = [("plain", ["sovyet_kep", "biyik"]), ("plain", ["usanka"]), ("plain", ["gozluk"])]


def gaz_maskesi(m, head, H, color=STEEL):
    """1910'lar gaz maskesi: yüzü kaplayan deri maske, iki yuvarlak cam, öne çıkan filtre."""
    m.ball(_at(head, H, 0, -0.05, 0.3), (0.5, 0.45, 0.32), DARK, R=H, n=18, m=10)
    for d in (-1, 1):
        m.ball(_at(head, H, d * 0.2, 0.08, 0.58), (0.13, 0.13, 0.05), 34, R=H, n=12, m=6)
        m.ball(_at(head, H, d * 0.2, 0.08, 0.565), (0.16, 0.16, 0.05), 48, R=H, n=12, m=6)
    m.ball(_at(head, H, 0, -0.32, 0.62), (0.17, 0.17, 0.22), color, R=H, n=12, m=8)


def genis_sapka(m, head, H, color=NAVY, flower=RED):
    """Edwardian dönem geniş kenarlı kadın şapkası, üstünde çiçek."""
    m.ball(_at(head, H, 0, 0.42, 0), (0.95, 0.06, 0.95), color, R=H, n=24, m=6)
    m.ball(_at(head, H, 0, 0.6, 0), (0.45, 0.24, 0.45), color, R=H, n=18, m=8)
    for i in range(3):
        m.ball(_at(head, H, 0.3 + 0.1 * i, 0.7, 0.2 - 0.12 * i), (0.13, 0.11, 0.13), flower, R=H, n=8, m=6)


def hasir_sapka(m, head, H, color=57, band=DARK):
    """Hasır 'boater' şapka: düz tepe, düz kenar, koyu bant."""
    m.ball(_at(head, H, 0, 0.42, 0), (0.72, 0.04, 0.72), color, R=H, n=22, m=4)
    _lathe(m, head, H, [0.46, 0.46, 0.0], [0.42, 0.66, 0.67], color)
    _lathe(m, head, H, [0.47, 0.47], [0.45, 0.55], band)


def okul_basortusu(m, head, H, color=WHITE):
    """Okul üniformasıyla takılan sade beyaz başörtüsü (arkadan bağlı)."""
    m.ball(_at(head, H, 0, 0.18, -0.06), (0.55, 0.55, 0.55), color, R=H, n=18, m=10)
    m.ball(_at(head, H, 0, -0.1, -0.45), (0.2, 0.25, 0.14), color, R=H, n=10, m=6)


KATALOG.update({"gaz_maskesi": gaz_maskesi, "genis_sapka": genis_sapka, "hasir_sapka": hasir_sapka,
                "okul_basortusu": okul_basortusu})
DONEM["1910lar"] = [("plain", ["hasir_sapka", "biyik"]), ("plain", ["genis_sapka"]), ("plain", ["silindir", "sakal"])]


def tricorn(m, head, H, color=DARK, trim=GOLD):
    """1700'ler üç köşeli şapka (tricorne): yuvarlak tepe, üç yandan kalkık kenar, sırma kenar."""
    m.ball(_at(head, H, 0, 0.56, 0), (0.44, 0.3, 0.44), color, R=H, n=18, m=10)
    for i in range(3):
        a = i * 2 * pi / 3
        R = H @ rot(a)
        m.box(_at(head, H, 0.5 * sin(a), 0.56, 0.5 * cos(a)), (0.98, 0.34, 0.05), color, R=R @ tilt(-0.75))
        m.rod(_at(head, H, 0.62 * sin(a) - 0.45 * cos(a), 0.68, 0.62 * cos(a) + 0.45 * sin(a)),
              _at(head, H, 0.62 * sin(a) + 0.45 * cos(a), 0.68, 0.62 * cos(a) - 0.45 * sin(a)), 0.025, trim, n=4)


def peruk(m, head, H, color=WHITE):
    """1700'ler beyaz peruk: yanlarda bukleler, arkada kurdeleli at kuyruğu."""
    for d in (-1, 1):
        for k in range(2):
            m.ball(_at(head, H, d * 0.5, 0.1 - 0.2 * k, -0.05), (0.13, 0.12, 0.2), color, R=H, n=10, m=6)
    m.ball(_at(head, H, 0, -0.15, -0.55), (0.12, 0.3, 0.12), color, R=H, n=8, m=6)
    m.ball(_at(head, H, 0, 0.08, -0.5), (0.12, 0.08, 0.06), DARK, R=H, n=8, m=4)


def madenci_kask(m, head, H, color=DARK):
    """1700'ler sonu madenci başlığı: keçe kep, önünde mum lambası."""
    _lathe(m, head, H, [0.46, 0.47, 0.4, 0.01], [0.4, 0.55, 0.72, 0.76], color)
    m.ball(_at(head, H, 0, 0.5, 0.48), (0.08, 0.12, 0.08), CREAM, R=H, n=8, m=6)
    m.ball(_at(head, H, 0, 0.66, 0.5), (0.05, 0.08, 0.05), GOLD, R=H, n=6, m=4)


KATALOG.update({"tricorn": tricorn, "peruk": peruk, "madenci_kask": madenci_kask})
DONEM["1790lar"] = [("plain", ["tricorn", "peruk"]), ("plain", ["tricorn"]), ("plain", ["madenci_kask"])]
