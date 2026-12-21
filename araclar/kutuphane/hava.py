import os
VARLIK = os.environ.get("VARLIK", "/home/claude/varliklar")
"""Hava efektleri: her kare animate() içinde çağrılır.

Işık ön ayarları (Shot light=...): dawn, noon, dusk, night, alpine, firtina (kapalı/fırtınalı),
col (sıcak çöl güneşi), aksam (alçak turuncu güneş).
"""

from math import sin

import numpy as np

from engine.core import V


def yagmur(m, eye, t, yogunluk=900, span=18, egim=0.25):
    """Yağmur: her damla kısa bir çizgi (3 nokta) halinde hızla düşer."""
    a, b, c, d = np.random.default_rng(77).random((4, yogunluk))
    pos = np.stack((a * span + t * egim * 9, b * span - t * 11.0, c * span), 1)
    base = eye + (pos - eye) % span - span * 0.5
    for k in range(5):
        m.air.emit(base + V(egim * 0.05 * k, 0.07 * k, 0), 0.022, 0.55 * (0.5 + 0.5 * d), 0, d)


def sis(m, merkez, t, genislik=40, yogunluk=60, yukseklik=1.2):
    """Yerde sürünen sis/pus bulutları."""
    a, b, c = np.random.default_rng(5).random((3, yogunluk))
    p = np.stack(((a - 0.5) * genislik + 0.6 * t, yukseklik * (0.4 + b), (c - 0.5) * genislik), 1)
    m.air.emit(merkez + p, 2.5 + 2 * b, 0.2, 2, a)


def kar(m, eye, t, yogunluk=620):
    m.air.snow(eye, t, count=yogunluk, span=16)


def kum_firtinasi(m, eye, t, yogunluk=260, span=22):
    """Yatay savrulan kum/toz bulutları (ışık 'col' veya 'aksam' ile sıcak görünür)."""
    a, b, c, d = np.random.default_rng(9).random((4, yogunluk))
    pos = np.stack((a * span + t * 7.5, b * span * 0.35 + 0.3 * np.sin(t + 6 * a), c * span), 1)
    base = eye + (pos - eye) % span - span * 0.5
    base[:, 1] = np.abs(base[:, 1]) * 0.5 + (eye[1] - 2.5)
    m.air.emit(base, 0.6 + 1.6 * d, 0.32 * (0.4 + d), 3, d)


def simsek(m, t, anlar, konum):
    """Şimşek: verilen anlarda (saniye) kısa, titrek ışık patlaması."""
    f = 0.0
    for t0 in anlar:
        dt = t - t0
        if 0 <= dt < 0.35:
            f = max(f, 7.0 * np.exp(-dt * 9) * (0.6 + 0.4 * abs(sin(80 * dt))))
    m.uniforms.update(flash=float(f), burst=konum)


def yaprak(m, eye, t, yogunluk=80, span=14):
    """Rüzgârda uçuşan yaprak/kül (küçük koyu parçacıklar)."""
    a, b, c, d = np.random.default_rng(31).random((4, yogunluk))
    pos = np.stack((a * span + t * 3, b * span - t * 0.8 + 0.4 * np.sin(4 * t + 9 * a), c * span), 1)
    m.air.emit(eye + (pos - eye) % span - span * 0.5, 0.03 + 0.03 * d, 0.6, 0, d)
