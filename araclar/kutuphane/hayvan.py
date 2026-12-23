"""Hayvanlar: motorun karakter ölçeğine uygun (insan ~3.4 birim boy) prosedürel hayvanlar.

Malzemeler (sahne shader'ında boyanır): TUY=65 (koyu tüy), BACAK=67 (gri-mavi bacak/boyun derisi),
BEYAZ=68 (göz akı), GAGA=69, PEMBE=64 (domuz). Hazır renk: 8 koyu. Boyama satırları: hayvan.PAINT_GLSL.

    from hayvan import emu
    emu(m, t, konum, yaw, kos=1.0, gaga=0.0, kizgin=0.0)
"""

from math import cos, pi, sin

import numpy as np

from engine.core import V, roll, rot, tilt

TUY, BACAK, KOYU, BEYAZ, GAGA, PEMBE = 65, 67, 8, 68, 69, 64


def _rod(m, a, b, r, k):
    m.rod(a, b, r, k, n=8)


def emu(m, t, p, yaw=0.0, kos=0.0, gaga=0.0, kizgin=0.0, faz=0.0, boyun_don=0.0, olcek=1.0):
    """Emu (Avustralya devekuşu), ~1.7 m.

    kos: 0 duruş .. 1 tam koşu (adım + gövde sallanması)
    gaga: 0..1 yere eğilip yem gagalama
    kizgin: 0..1 çatık kaşlar (komik 'meydan okuyan' bakış)
    boyun_don: başı yana çevirme (radyan)
    """
    R = rot(yaw)
    s = olcek
    ph = t * (7.5 if kos > 0.5 else 4.0) + faz
    bob = 0.12 * kos * abs(sin(ph))
    body = p + R @ V(0, (2.05 + bob) * s, 0)
    # gövde: kabarık tüy yumağı + sarkık kuyruk tüyleri
    lean = 0.25 * kos
    BR = R @ tilt(lean)
    m.ball(body, (0.62 * s, 0.6 * s, 0.85 * s), TUY, R=BR, n=18, m=12)
    for i, (x, y, z) in enumerate([(0, -0.15, -0.75), (-0.32, -0.25, -0.55), (0.32, -0.25, -0.55),
                                   (0, -0.42, -0.4), (-0.4, 0.05, -0.2), (0.4, 0.05, -0.2)]):
        w = 0.04 * sin(ph * 2 + i)
        m.ball(body + BR @ V(x * s, (y + w) * s, z * s), (0.3 * s, 0.34 * s, 0.32 * s), TUY, R=BR, n=10, m=8)
    # boyun: gövdenin önünden S kıvrımıyla başa
    g = gaga * (0.5 + 0.5 * abs(sin(t * 6 + faz)))
    neck0 = body + BR @ V(0, 0.35 * s, 0.6 * s)
    if g > 0.01:
        head = p + R @ V(0, (0.45 + 2.3 * (1 - g)) * s, (1.5 - 0.4 * (1 - g)) * s)
    else:
        head = body + R @ V(0, (1.25 - 0.1 * kos) * s, (0.95 + 0.35 * kos) * s)
    mid = (neck0 + head) / 2 + R @ V(0, 0, -0.18 * s)
    m.ball(neck0, (0.2 * s, 0.2 * s, 0.2 * s), TUY, n=10, m=8)
    m.ball(mid, (0.14 * s, 0.14 * s, 0.14 * s), BACAK, n=10, m=8)
    _rod(m, neck0, mid, 0.17 * s, TUY)
    _rod(m, mid, head, 0.13 * s, BACAK)
    HR = R @ rot(boyun_don)
    m.ball(head, (0.27 * s, 0.25 * s, 0.3 * s), TUY, R=HR, n=16, m=12)
    m.ball(head + HR @ V(0, -0.06 * s, 0.3 * s), (0.1 * s, 0.07 * s, 0.17 * s), GAGA, R=HR, n=12, m=8)
    for d in (-1, 1):
        e = head + HR @ V(d * 0.15 * s, 0.07 * s, 0.17 * s)
        m.ball(e, (0.11 * s, 0.12 * s, 0.07 * s), BEYAZ, R=HR, n=12, m=10)
        m.ball(e + HR @ V(-d * 0.01 * s, 0.0, 0.06 * s), (0.055 * s, 0.065 * s, 0.03 * s), KOYU, R=HR, n=10, m=8)
        if kizgin > 0.05:
            m.box(e + HR @ V(d * 0.01 * s, 0.13 * s, 0.04 * s), (0.17 * s, 0.035 * s, 0.04 * s), KOYU,
                  R=HR @ roll(d * 0.5 * kizgin))
    # bacaklar: kalça -> geriye kırılan 'diz' (ayak bileği) -> ayak, koşuda dönüşümlü adım
    for side in (-1, 1):
        q = ph + (0 if side < 0 else pi)
        swing = 0.75 * kos * sin(q)
        lift = 0.45 * kos * max(0.0, cos(q))
        hip = body + R @ V(side * 0.22 * s, -0.45 * s, 0.05 * s)
        foot = p + R @ V(side * 0.24 * s, lift * s, swing * s)
        knee = (hip + foot) / 2 + R @ V(0, 0.05 * s, -0.32 * s)
        _rod(m, hip, knee, 0.085 * s, BACAK)
        _rod(m, knee, foot + R @ V(0, 0.08 * s, 0), 0.06 * s, BACAK)
        for toe in (-0.35, 0, 0.35):
            m.ball(foot + R @ rot(toe) @ V(0, 0.05 * s, 0.17 * s), (0.05 * s, 0.04 * s, 0.17 * s), BACAK,
                   R=R @ rot(toe), n=8, m=6)
    return head


def emu_surusu(m, t, merkez, yaw, adet=30, kos=1.0, hiz=0.0, yayilim=(14.0, 10.0), seed=0, kizgin=0.0):
    """Koşan/otlayan emu sürüsü. hiz: saniyede ileri gidiş (birim)."""
    rng = np.random.default_rng(seed)
    R = rot(yaw)
    for i in range(adet):
        x = rng.uniform(-yayilim[0] / 2, yayilim[0] / 2)
        z = rng.uniform(-yayilim[1] / 2, yayilim[1] / 2)
        f = rng.uniform(0, 6.28)
        sp = hiz * rng.uniform(0.85, 1.15)
        p = merkez + R @ V(x, 0, z + sp * t)
        emu(m, t, p, yaw + rng.uniform(-0.15, 0.15), kos=kos, faz=f, gaga=0.0 if kos > 0.2 else float(i % 3 == 0),
            kizgin=kizgin, olcek=rng.uniform(0.9, 1.08))


def domuz(m, t, p, yaw=0.0, kos=0.0, kok=0.0, sok=0.0, faz=0.0, olcek=1.0):
    """Çiftlik domuzu (pembe), insan diz-bel boyu.

    kos: yürüme/koşma; kok: burnuyla toprağı eşeleme; sok: 0..1 şaşkınlık (gözler büyür, kulaklar dikilir),
    sok>1.5 ise yana devrilmiş 'bayılmış' poz (çizgi film X gözler).
    """
    R = rot(yaw)
    s = olcek
    ph = t * (9.0 if kos > 0.5 else 5.0) + faz
    if sok > 1.5:   # devrilmiş
        R = R @ roll(1.45)
    bob = 0.06 * kos * abs(sin(ph))
    body = p + R @ V(0, (0.95 + bob) * s, 0)
    m.ball(body, (0.62 * s, 0.55 * s, 0.85 * s), PEMBE, R=R, n=18, m=12)
    root = 0.12 * kok * abs(sin(t * 7 + faz))
    head = body + R @ V(0, (0.12 - 0.35 * kok - root) * s, 0.82 * s)
    m.ball(head, (0.42 * s, 0.4 * s, 0.4 * s), PEMBE, R=R, n=16, m=12)
    sn = head + R @ V(0, -0.06 * s, 0.38 * s)
    m.rod(sn - R @ V(0, 0, 0.08 * s), sn + R @ V(0, 0, 0.1 * s), 0.17 * s, PEMBE, n=14)
    for d in (-1, 1):
        m.ball(sn + R @ V(d * 0.06 * s, 0, 0.11 * s), (0.03 * s, 0.05 * s, 0.02 * s), KOYU, R=R, n=8, m=6)
        up_ = 0.25 + 0.6 * min(sok, 1.0)
        m.ball(head + R @ V(d * 0.26 * s, 0.32 * s, -0.02 * s), (0.13 * s, 0.2 * s, 0.05 * s), PEMBE,
               R=R @ roll(-d * (0.5 - 0.3 * up_)) @ tilt(0.6 - up_), n=10, m=6)
        e = head + R @ V(d * 0.16 * s, 0.14 * s, 0.32 * s)
        if sok > 1.5:
            for a in (0.7, -0.7):
                m.box(e, (0.13 * s, 0.025 * s, 0.03 * s), KOYU, R=R @ roll(a))
        else:
            big = 1.0 + 0.5 * min(sok, 1.0)
            m.ball(e, (0.08 * s * big, 0.09 * s * big, 0.05 * s), BEYAZ, R=R, n=10, m=8)
            m.ball(e + R @ V(0, 0, 0.04 * s), (0.04 * s, 0.05 * s, 0.03 * s), KOYU, R=R, n=8, m=6)
    tail = body + R @ V(0, 0.25 * s, -0.85 * s)
    for i in range(5):
        a = i * 1.3 + 2 * t * (0.5 + kos)
        m.ball(tail + R @ V(0.06 * cos(a) * s, 0.04 * i * s, -0.05 * i * s), (0.04 * s,) * 3, PEMBE, n=8, m=6)
    for fx, fz, k in ((-1, 1, 0), (1, 1, pi), (-1, -1, pi), (1, -1, 0)):
        q = ph + k
        sw = 0.25 * kos * sin(q)
        lift = 0.18 * kos * max(0.0, cos(q))
        top = body + R @ V(fx * 0.3 * s, -0.35 * s, fz * 0.45 * s)
        foot = p + R @ V(fx * 0.3 * s, lift * s, (fz * 0.45 + sw) * s)
        if sok > 1.5:
            foot = top + R @ V(fx * 0.1 * s, -0.25 * s, 0)
        m.rod(top, foot, 0.11 * s, PEMBE, n=8)
        m.ball(foot, (0.11 * s, 0.07 * s, 0.12 * s), KOYU, R=R, n=8, m=6)
    return head


KREM, KAHVE = 57, 56   # köpek kremi, ayı kahvesi (shader: PAINT_GLSL)


def kopek(m, t, p, yaw=0.0, kos=0.0, otur=0.0, kuyruk=1.0, bas=0.0, renk=KREM, faz=0.0, olcek=1.0):
    """Akita tipi köpek: dik üçgen kulaklar, sırtına kıvrık kuyruk. otur=1 oturur; bas>0 başını kaldırır."""
    from math import atan2
    R = rot(yaw)
    s = olcek
    o = otur
    ph = t * (8.0 if kos > 0.5 else 4.5) + faz
    bob = 0.05 * kos * abs(sin(ph))
    hip = p + R @ V(0, (1.0 * (1 - o) + 0.5 * o + bob) * s, (-0.45 * (1 - o) - 0.25 * o) * s)
    chest = p + R @ V(0, (1.05 * (1 - o) + 1.2 * o + bob) * s, (0.45 * (1 - o) + 0.3 * o) * s)
    d = chest - hip
    ang = atan2(float(d[1]), float(np.hypot(d[0], d[2])))
    BR = R @ tilt(-ang)
    m.ball((hip + chest) / 2, (0.38 * s, 0.4 * s, 0.62 * s), renk, R=BR, n=16, m=12)
    m.ball(chest + BR @ V(0, -0.12 * s, 0.12 * s), (0.28 * s, 0.3 * s, 0.25 * s), BEYAZ, R=BR, n=12, m=8)
    HR = R @ tilt(-bas)
    head = chest + R @ V(0, 0.5 * s, 0.28 * s)
    m.rod(chest, head, 0.22 * s, renk, n=10)
    m.ball(head, (0.32 * s, 0.29 * s, 0.3 * s), renk, R=HR, n=16, m=12)
    m.ball(head + HR @ V(0, -0.08 * s, 0.28 * s), (0.15 * s, 0.13 * s, 0.17 * s), BEYAZ, R=HR, n=12, m=8)
    m.ball(head + HR @ V(0, -0.03 * s, 0.44 * s), (0.07 * s, 0.06 * s, 0.05 * s), KOYU, R=HR, n=8, m=6)
    for dd in (-1, 1):
        m.ball(head + HR @ V(dd * 0.18 * s, 0.3 * s, -0.04 * s), (0.08 * s, 0.15 * s, 0.05 * s), renk,
               R=HR @ roll(-dd * 0.3), n=10, m=6)
        e = head + HR @ V(dd * 0.12 * s, 0.07 * s, 0.25 * s)
        m.ball(e, (0.055 * s, 0.06 * s, 0.04 * s), KOYU, R=HR, n=8, m=6)
        m.ball(e + HR @ V(dd * 0.01 * s, 0.022 * s, 0.03 * s), (0.018 * s,) * 3, BEYAZ, n=6, m=4)
    tail = hip + R @ V(0, 0.32 * s, -0.12 * s)
    w = 0.25 * kuyruk * sin(t * 9 + faz)
    for k in range(6):
        a = k / 5 * 3.0
        m.ball(tail + R @ V((0.1 * sin(a) + w * k / 5) * s, 0.2 * sin(a) * s, -0.18 * cos(a) * s),
               (0.11 * s,) * 3, renk, n=8, m=6)
    for dd in (-1, 1):
        q = ph + (0 if dd < 0 else pi)
        sw = 0.3 * kos * sin(q)
        lift = 0.2 * kos * max(0.0, cos(q))
        top = chest + R @ V(dd * 0.17 * s, -0.25 * s, 0.05 * s)
        foot = p + R @ V(dd * 0.17 * s, lift * s, (0.45 + sw) * s)
        m.rod(top, foot, 0.08 * s, renk, n=8)
        m.ball(foot, (0.09 * s, 0.06 * s, 0.11 * s), BEYAZ, R=R, n=8, m=6)
        if o > 0.5:
            m.ball(hip + R @ V(dd * 0.24 * s, -0.12 * s, 0.1 * s), (0.17 * s, 0.24 * s, 0.32 * s), renk, R=R, n=10, m=8)
            m.ball(p + R @ V(dd * 0.24 * s, 0.05 * s, 0.25 * s), (0.09 * s, 0.06 * s, 0.13 * s), BEYAZ, R=R, n=8, m=6)
        else:
            top2 = hip + R @ V(dd * 0.18 * s, -0.2 * s, 0)
            foot2 = p + R @ V(dd * 0.18 * s, 0.2 * kos * max(0.0, cos(q + pi)) * s, (-0.45 - 0.3 * kos * sin(q)) * s)
            m.rod(top2, foot2, 0.09 * s, renk, n=8)
            m.ball(foot2, (0.09 * s, 0.06 * s, 0.11 * s), BEYAZ, R=R, n=8, m=6)
    return head


def ayi(m, t, p, yaw=0.0, kos=0.0, ayakta=0.0, kucak=0.0, ag=0.0, faz=0.0, olcek=1.0):
    """Boz ayı (Suriye boz ayısı, açık kahve). ayakta=1 iki ayak üstünde; kucak=1 kollar önde bir şey taşır;
    ag: ağız açıklığı (gülme/kükreme). Dönüş: (kafa, kucak_noktası)."""
    R = rot(yaw)
    s = olcek
    ph = t * (6.0 if kos > 0.5 else 3.5) + faz
    st = ayakta
    hip = p + R @ V(0, (1.2 + 0.9 * st) * s, -0.2 * s * (1 - st))
    BR = R @ tilt(1.35 * (1 - st) * -1 + 0.0)
    BR = R @ tilt(-(1 - st) * 1.3)
    chest = hip + BR @ V(0, 1.1 * s, 0)
    m.ball((hip + chest) / 2, (0.75 * s, 0.95 * s, 0.68 * s), KAHVE, R=BR, n=18, m=12)
    m.ball(chest + BR @ V(0, -0.2 * s, 0.35 * s), (0.45 * s, 0.4 * s, 0.25 * s), KREM, R=BR, n=12, m=8)
    head = chest + R @ V(0, 0.55 * s, 0.25 * s + 0.4 * s * (1 - st))
    m.ball(head, (0.48 * s, 0.44 * s, 0.45 * s), KAHVE, R=R, n=16, m=12)
    m.ball(head + R @ V(0, -0.1 * s, 0.4 * s), (0.22 * s, 0.18 * s, 0.22 * s), KREM, R=R, n=12, m=8)
    m.ball(head + R @ V(0, -0.02 * s, 0.6 * s), (0.09 * s, 0.07 * s, 0.06 * s), KOYU, R=R, n=8, m=6)
    if ag > 0.05:
        m.ball(head + R @ V(0, -0.25 * s, 0.45 * s), (0.14 * s, 0.08 * s * (0.5 + ag), 0.06 * s), KOYU, R=R, n=10, m=6)
    for d in (-1, 1):
        m.ball(head + R @ V(d * 0.33 * s, 0.38 * s, -0.05 * s), (0.14 * s, 0.14 * s, 0.08 * s), KAHVE, R=R, n=10, m=8)
        e = head + R @ V(d * 0.17 * s, 0.12 * s, 0.38 * s)
        m.ball(e, (0.07 * s, 0.075 * s, 0.04 * s), KOYU, R=R, n=8, m=6)
        m.ball(e + R @ V(d * 0.015 * s, 0.03 * s, 0.03 * s), (0.022 * s,) * 3, BEYAZ, n=6, m=4)
    carry = chest + R @ V(0, -0.1 * s, 0.85 * s)
    for d in (-1, 1):   # kollar
        q = ph + (0 if d < 0 else pi)
        sh = chest + BR @ V(d * 0.6 * s, -0.15 * s, 0.1 * s)
        if kucak > 0.5:
            hand = carry + R @ V(d * 0.5 * s, 0, 0)
        elif st > 0.5:
            hand = sh + R @ V(d * 0.25 * s, -0.9 * s, 0.35 * s)
        else:
            hand = p + R @ V(d * 0.45 * s, 0.15 * s * kos * max(0, cos(q)), (0.9 + 0.35 * kos * sin(q)) * s)
        m.rod(sh, hand, 0.22 * s, KAHVE, n=10)
        m.ball(hand, (0.22 * s, 0.16 * s, 0.25 * s), KAHVE, R=R, n=10, m=8)
    for d in (-1, 1):   # bacaklar
        q = ph + (pi if d < 0 else 0)
        top = hip + R @ V(d * 0.4 * s, -0.1 * s, 0)
        foot = p + R @ V(d * 0.45 * s, 0.12 * s * kos * max(0, cos(q)), (-0.4 + 0.35 * kos * sin(q)) * s * (1 - st))
        m.rod(top, foot + V(0, 0.15 * s, 0), 0.26 * s, KAHVE, n=10)
        m.ball(foot + V(0, 0.12 * s, 0.1 * s), (0.25 * s, 0.15 * s, 0.35 * s), KAHVE, R=R, n=10, m=8)
    return head, carry


PAINT_GLSL = """
    if(k==65)col=mix(vec3(.26,.2,.16),vec3(.42,.35,.28),noise(P.xz*6.+P.y*7.))*(.45+.6*nl)+.05*grit;
    if(k==67)col=vec3(.42,.5,.62)*(.45+.6*nl);
    if(k==68)col=vec3(.98,.97,.94)*(.75+.3*nl);
    if(k==69)col=vec3(.3,.26,.22)*(.5+.6*nl);
    if(k==64)col=vec3(.98,.68,.7)*(.5+.55*nl);
    if(k==57)col=mix(vec3(.93,.78,.55),vec3(.98,.88,.7),noise(P.xz*5.+P.y*4.))*(.5+.55*nl);
    if(k==56)col=mix(vec3(.5,.34,.2),vec3(.62,.44,.27),noise(P.xz*5.+P.y*6.))*(.45+.6*nl)+.04*grit;
"""
