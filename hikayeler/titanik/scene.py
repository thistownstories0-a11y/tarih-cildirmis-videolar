"""Charles Joughin, Titanik'in baş fırıncısı (1912): içkisini içti, kıç tarafından suya 'asansörle' indi, yaşadı."""

import sys
from math import cos, pi, sin
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parents[1] / "katalog"))
import aksesuar as A  # noqa: E402

from engine.camera import Shot  # noqa: E402
from engine.characters import CharacterSpec, pose  # noqa: E402
from engine.core import V, ease, roll, rot, tilt  # noqa: E402
from engine.environments import terrain  # noqa: E402
from engine.scene import Scene  # noqa: E402

_N = [0]


def ch(style, body, clothes, skin="#f2cfa8", hair="#5a3a1a", hat="#2a2a30", expr="neutral"):
    _N[0] += 1
    return CharacterSpec(f"k{_N[0]}", style, skin, body, clothes, hair=hair, hat=hat, ratio=1.07,
                         band=(1.03, 1.11), expression=expr)


joughin = ch("plain", "#f2efe6", "#f2efe6", skin="#f6cfae", hair="#6a4a2a", expr="smile")
firinci = ch("plain", "#f2efe6", "#e8e4da", skin="#eab890", hair="#2a1a12")
subay = ch("plain", "#1e2a4a", "#e8e8e8", skin="#f4d0ac", hair="#8a8a8a", expr="determined")
beyefendi = ch("plain", "#1c1c22", "#f0f0f0", skin="#ffdcc4", hair="#3a2a1a")
hanim = ch("plain", "#7a2438", "#e8d0c0", skin="#ffd9b8", hair="#a0602a")
denizci = ch("plain", "#2a3550", "#2a3550", skin="#e8b890", hair="#2a1a12", expr="determined")
CAST = (joughin, firinci, subay, beyefendi, hanim, denizci)

HULL, BUFF, WIN, ICE, WATER = 210, 211, 34, 212, 20
GAL = V(300.0, 0.0, 0.0)


def ground(x, z):
    return np.zeros_like(np.asarray(x, float)) - 0.02 * np.asarray(z, float) * 0


def toque(m, head, H):
    A._lathe(m, head, H, [0.43, 0.44, 0.58, 0.55, 0.02], [0.4, 0.62, 0.9, 1.12, 1.18], 13)


# ------------------------------------------------------------ gemi
class Ship:
    def __init__(self, O, pitch):
        self.O, self.R = O, roll(-pitch)

    def w(self, p):
        return self.O + self.R @ p


def ship(m, O, pitch=0.0):
    S = Ship(O, pitch)
    R = S.R
    m.box(S.w(V(0, 3.0, 0)), (44, 4.0, 6.2), HULL, R=R)
    m.box(S.w(V(0, 0.4, 0)), (43, 1.4, 5.8), 32, R=R)
    m.box(S.w(V(22.6, 2.6, 0)), (3.4, 4.6, 4.4), HULL, R=R @ rot(pi / 4))      # pruva
    m.box(S.w(V(-22.4, 3.0, 0)), (2.6, 4.0, 5.2), HULL, R=R)
    m.box(S.w(V(0, 5.15, 0)), (44, 0.3, 6.1), 44, R=R)                         # güverte
    m.box(S.w(V(-1, 6.3, 0)), (26, 2.0, 5.0), 13, R=R)
    m.box(S.w(V(-1, 8.0, 0)), (18, 1.4, 4.0), 13, R=R)
    for x in (-10, -4, 2, 8):
        m.rod(S.w(V(x, 8.4, 0)), S.w(V(x - 0.6, 14.5, 0)), 0.95, BUFF, n=14)
        m.rod(S.w(V(x - 0.55, 14.0, 0)), S.w(V(x - 0.65, 15.0, 0)), 0.98, 8, n=14)
    for x in (-20, 17):
        m.rod(S.w(V(x, 5.3, 0)), S.w(V(x, 19, 0)), 0.12, 22, n=6)
    for x in np.arange(-20, 21, 1.4):
        for z in (-3.12, 3.12):
            m.box(S.w(V(x, 3.6, z)), (0.45, 0.32, 0.04), WIN, R=R)
            if -13 < x < 12:
                m.box(S.w(V(x, 6.5, z * 0.81)), (0.5, 0.55, 0.04), WIN, R=R)
    for x in (-12, -8, 4, 8):                                                  # filikalar
        for z in (-2.9, 2.9):
            m.ball(S.w(V(x, 7.9, z)), (1.5, 0.45, 0.6), 13, R=R, n=14, m=8)
    for x in np.arange(-21.5, 22, 1.0):                                         # küpeşte
        for z in (-3.0, 3.0):
            m.rod(S.w(V(x, 5.3, z)), S.w(V(x, 6.2, z)), 0.03, 13, n=4)
    for z in (-3.0, 3.0):
        m.rod(S.w(V(-21.5, 6.2, z)), S.w(V(21.5, 6.2, z)), 0.04, 13, n=4)
    return S


def iceberg(m, p, s=1.0):
    rng = np.random.default_rng(3)
    for i in range(14):
        o = V(*rng.uniform([-4, -1, -3], [4, 7, 3])) * s
        o[1] = abs(o[1]) * (1 - abs(o[0]) / (5 * s))
        m.ball(p + o, tuple(rng.uniform(1.6, 3.2, 3) * s), ICE, R=rot(i), n=10, m=6)


def chunks(m, c, n=14, r=9):
    rng = np.random.default_rng(8)
    for i in range(n):
        a, d = rng.uniform(0, 2 * pi), rng.uniform(2, r)
        m.box(c + V(d * cos(a), 0.05, d * sin(a)), tuple(rng.uniform([0.3, 0.2, 0.3], [1.2, 0.4, 0.9])), ICE, R=rot(a))


def lifeboat(m, p, yaw=0.0):
    R = rot(yaw)
    m.ball(p + V(0, 0.35, 0), (0.95, 0.45, 2.8), 13, R=R, n=16, m=8)
    m.box(p + V(0, 0.75, 0), (1.7, 0.08, 5.2), 44, R=R)


def world(m):
    terrain(m, np.linspace(-160, 160, 90), np.linspace(-160, 60, 70), ground)
    # mutfak / fırın (GAL), yanında Joughin'in kamarası
    m.box(GAL + V(0, 0.05, 0), (18, 0.1, 14), 25)
    m.box(GAL + V(0, 3, -6), (18, 6, 0.3), 31)
    m.box(GAL + V(-8.5, 3, 0), (0.3, 6, 14), 31)
    for x in (-6, -3, 0):
        m.box(GAL + V(x, 1.2, -5.2), (2.4, 2.4, 1.4), 63)
        m.box(GAL + V(x, 1.0, -4.48), (1.4, 0.9, 0.05), 46)
    m.box(GAL + V(-2, 0.95, -1.5), (6, 0.15, 1.6), 44)
    for i in range(16):
        m.ball(GAL + V(-4.6 + 0.65 * (i % 8), 1.12, -1.9 + 0.7 * (i // 8)), (0.28, 0.14, 0.14), 56, n=10, m=6)
    for d in (-1, 1):
        m.box(GAL + V(-2 + d * 2.7, 0.45, -1.5), (0.15, 0.9, 1.4), 44)
    # kamara
    C = GAL + V(7, 0, 0)
    m.box(C + V(3.6, 3, 0), (0.3, 6, 14), 44)
    m.ball(C + V(0.5, 2.8, -5.83), (0.55, 0.55, 0.05), WIN, n=16, m=6)
    m.ball(C + V(0.5, 2.8, -5.86), (0.68, 0.68, 0.05), 48, n=16, m=6)
    m.box(C + V(2.4, 0.5, -3.5), (2.0, 1.0, 4.0), 44)
    m.box(C + V(2.4, 1.05, -3.5), (1.8, 0.2, 3.8), 13)
    m.box(C + V(0.2, 0.9, -1.8), (1.2, 0.08, 1.0), 44)
    m.rod(C + V(0.2, 0.5, -1.8), C + V(0.2, 0.9, -1.8), 0.08, 44, n=6)


def bottle(m, hand, up=0.0):
    a = hand + V(0, -0.15, 0.05)
    b = a + V(0.15 * up, 0.55, 0.15 * up)
    m.rod(a, b, 0.09, 23, n=8)
    m.rod(b, b + (b - a) * 0.35, 0.035, 23, n=6)


_m = [None]


def dress(hh, *acc):
    head, H = hh
    for a in acc:
        a(_m[0], head, H)


def jo(m, t, p, yaw, drink=0.0, **kw):
    if drink > 0:
        mouth = p + rot(yaw) @ V(0.15, 2.95, 0.55)
        hand = (p + rot(yaw) @ V(0.5, 1.6, 0.45)) * (1 - drink) + mouth * drink
        kw["hands"] = (None, hand)
    hh = pose(m, t, joughin, p, yaw=yaw, id="jo", **kw)
    dress(hh, toque)
    if drink > 0:
        bottle(m, kw["hands"][1], drink)
    return hh


def water_body(p):
    return p - V(0, 2.25, 0)


def breath(m, t, head, i=0):
    ph = (t * 0.8) % 1
    m.air.emit(head + V(0, -0.2, 0.6 + ph * 0.8), 0.25 + 0.5 * ph, 0.35 * (1 - ph), 2, i)


# ------------------------------------------------------------ sahneler
O0 = V(0, -1.0, 0)


def stern_pos(t, a, drop):
    S = Ship(O0 + V(0, -drop, 0), a)
    return S, S.w(V(-20.3, 5.3, 0))


def s_kanca(m, t):
    S = ship(m, O0 + V(0, -3.0, 0), 0.32)
    p = S.w(V(-19.6, 5.3, 0.8))
    jo(m, t, p, 0.5, drink=0.5 + 0.5 * sin(3 * t) if t < 3.0 else 0.2, expression="smile")


def s_hayatta(m, t):
    c = V(-90, 0, 0)
    chunks(m, c)
    hh = jo(m, t, water_body(c), 0.3, expression="smile", hands=(c + V(-0.9, 0.2, 0.3), c + V(0.9, 0.2, 0.3)))
    breath(m, t, hh[0])
    lifeboat(m, c + V(3.5, 0, -3.5), 0.9)
    for i, (spec, x) in enumerate([(denizci, 3.0), (hanim, 4.0)]):
        q = c + V(x, 0.4, -3.5 - (x - 3) * 1.2)
        pose(m, t, spec, q, yaw=-0.8, id=f"b{i}", expression="surprised", hands=(q + V(-0.6, 1.8, 0.4), None))


def s_1912(m, t):
    ship(m, O0 + V(4 * (t - 5.35), 0, 0), 0.0)


def s_buz(m, t):
    k = ease(6.9, 8.3, t)
    S = ship(m, O0 + V(-12 + 5 * k, 0, 0), 0.0)
    iceberg(m, V(19, 0, 6.5), 1.2)
    if t > 7.9:
        for i in range(10):
            m.air.emit(V(18 + i * 0.3, 1 + i * 0.4, 4.0), 0.5 + 0.2 * i, 0.5, 1, i)


def s_firinci(m, t):
    p = GAL + V(-2, 0, 0.2)
    jo(m, t, p, pi + 0.0 if t < 9.6 else 0.0, expression="smile",
       hands=(p + V(-0.5, 1.2, -0.9), p + V(0.5, 1.2 + 0.2 * sin(6 * t), -0.9)) if t < 9.6 else None, nod=0.05)
    q = GAL + V(-5.5, 0, -3.6)
    hh = pose(m, t, firinci, q, yaw=pi, id="f2", hands=(q + V(-0.4, 1.1, -0.8), q + V(0.4, 1.1, -0.8)))
    dress(hh, toque)


def s_ekmek(m, t):
    S = ship(m, O0, 0.03)
    k = (t - 10.78) / 2.0
    p = S.w(V(-6 + 5 * k, 7.0 + 0.7, 1.4))
    hh = jo(m, t, p, pi / 2, expression="determined",
            hands=(p + V(0.55, 1.6, -0.35), p + V(0.55, 1.6, 0.35)))
    for i in range(4):
        m.ball(p + V(0.65, 1.75 + 0.22 * i, (i % 2 - 0.5) * 0.3), (0.28, 0.12, 0.14), 56, n=10, m=6)
    for i, (spec, x, z) in enumerate([(subay, 0.5, -1.0), (beyefendi, 2.2, 1.0), (hanim, 3.2, 0.2)]):
        q = S.w(V(x, 7.7, z))
        hh = pose(m, t, spec, q, yaw=-pi / 2 + 0.3, id=f"e{i}", expression="surprised" if i else "determined")
        if spec is beyefendi:
            dress(hh, A.silindir)
        if spec is subay:
            dress(hh, A.kep)


def s_icki(m, t):
    C = GAL + V(7, 0, 0)
    p = C + V(0.9, 0, -1.2)
    jo(m, t, p, 0.42, drink=ease(13.0, 13.6, t) * (0.7 + 0.3 * sin(4 * t)), expression="smile", nod=-0.1)


def s_tirman(m, t):
    a = 0.3 + 0.5 * ease(15.37, 17.69, t)
    S = ship(m, O0 + V(0, -4.0 - 3 * ease(15.37, 17.69, t), 0), a)
    k = ease(15.6, 17.5, t)
    p = S.w(V(-10 - 9.3 * k, 5.3, 1.2))
    jo(m, t, p, -pi / 2, expression="determined", hands=(p + V(-0.4, 2.6, -0.6), p + V(0.4, 2.2, -0.6)))
    for i in range(3):
        q = S.w(V(-6 - 3 * i, 5.3, -1.5))
        pose(m, t, [beyefendi, hanim, denizci][i], q, yaw=-pi / 2 - 0.3, id=f"t{i}", expression="surprised",
             hands=(q + V(-0.5, 2.5, 0), q + V(0.5, 2.5, 0)))


def s_asansor(m, t):
    k = ease(17.69, 21.0, t)
    a = 1.35
    S = Ship(O0, a)
    # kıç direği dik; kıç noktası 26 m yukarıdan su seviyesine iner
    top = S.w(V(-20.3, 5.3, 0))
    drop = (top[1] - 0.2) * k
    S = ship(m, O0 + V(0, -drop, 0), a)
    p = S.w(V(-20.0, 5.3, 0.4))
    p = V(p[0], max(p[1], -1.2), p[2])
    hh = jo(m, t, p, 0.5, expression="smile", hands=(p + V(0.4, 1.4, 0.4), p + V(-0.3, 1.0, 0.4)))
    if k > 0.9:
        for i in range(8):
            m.air.emit(V(-4 + 0.5 * i, 0.3, 0.6), 0.6 + 0.2 * i, 0.4 * (1 - (k - 0.9) * 5), 2, i)


def s_yuzme(m, t):
    c = V(-40, 0, 0)
    chunks(m, c, 20, 12)
    sway = 0.2 * sin(1.3 * t)
    hh = jo(m, t, water_body(c) + V(sway, 0, 0), 0.4, expression="determined",
            hands=(c + V(-0.9 + sway, 0.15, 0.4), c + V(0.9 + sway, 0.15, 0.4)))
    breath(m, t, hh[0])


def s_sabah(m, t):
    c = V(-90, 0, 0)
    chunks(m, c)
    k = ease(25.4, 27.2, t)
    lifeboat(m, c + V(1.6, 0, -1.2), 0.9)
    q = c + V(1.0, 0.4, -0.6)
    pose(m, t, denizci, q, yaw=-1.4, id="d0", expression="determined",
         hands=(c + V(-0.2, 0.9 + 0.5 * k, 0.3), c + V(0.1, 0.9 + 0.5 * k, 0.5)))
    q2 = c + V(2.2, 0.4, -2.4)
    pose(m, t, hanim, q2, yaw=-1.0, id="d1", expression="surprised")
    p = water_body(c) + V(0, 2.25 * k, 0) + V(0.6 * k, 0.4 * k, -0.6 * k)
    hh = jo(m, t, p, 0.6, expression="smile", hands=(q + V(0.5, 1.6, 0.6), c + V(-0.8, 0.2 + 0.8 * k, 0.3)))
    breath(m, t, hh[0], 2)


def s_final(m, t):
    c = V(-90, 0, 0)
    chunks(m, c)
    lifeboat(m, c + V(1.6, 0, -1.2), 0.9)
    p = c + V(1.4, 0.4, -1.4)
    hh = jo(m, t, p, 0.5, expression="smile" if t < 29.0 else "determined", nod=0.05)
    m.ball(p + V(0, 1.55, 0), (0.66, 0.72, 0.56), 59, n=14, m=8)                  # battaniye
    breath(m, t, hh[0], 3)


def animate(m, t):
    _m[0] = m
    for lim, f in ((3.45, s_kanca), (5.35, s_hayatta), (6.91, s_1912), (8.92, s_buz), (10.78, s_firinci),
                   (12.74, s_ekmek), (15.37, s_icki), (17.69, s_tirman), (21.17, s_asansor), (25.10, s_yuzme),
                   (27.64, s_sabah)):
        if t < lim:
            f(m, t)
            return
    s_final(m, t)


SHADER = """void deform(inout vec3 P,inout vec3 N){}
void paint(inout vec3 col,int k,vec3 P,vec3 n,float nl,float a,float grit){
    float lit=.45+.6*nl;
    if(k==20){float w=noise(P.xz*.35)+.5*noise(P.xz*1.3);col=mix(vec3(.03,.08,.16),vec3(.1,.22,.34),w*.6)*lit+vec3(.15,.2,.25)*step(1.15,w);}
    if(k==210)col=vec3(.07,.07,.08)*lit;
    if(k==211)col=vec3(.86,.68,.36)*lit;
    if(k==212)col=mix(vec3(.82,.92,1.),vec3(.95,.98,1.),noise(P.xy*2.+P.z))*(.55+.5*nl);
    if(k==59)col=vec3(.55,.42,.32)*lit;
}
"""

SHOTS = [
    Shot("kanca", 0, [
        (-0.2, (-13.6, 9.0, 6.4), (-16.9, 8.6, 0.8), 38),
        (3.5, (-12.8, 9.6, 8.6), (-16.9, 8.4, 0.8), 46, 0),
    ], light="night", shadow=((-17, 4, 0), 10), sd=0.3),
    Shot("hayatta", 3.45, [
        (3.3, (-87.0, 2.6, 6.0), (-89.4, 0.6, -0.6), 44),
        (5.4, (-87.5, 2.3, 5.0), (-89.4, 0.6, -0.6), 40, 0),
    ], light="dawn", shadow=((-89, 0, -1), 10), sd=0.3),
    Shot("1912", 5.35, [
        (5.2, (48.0, 14.0, 40.0), (8.0, 5.0, 0.0), 46),
        (7.0, (46.0, 12.0, 36.0), (10.0, 5.0, 0.0), 46, 0),
    ], light="night", shadow=((6, 0, 0), 40), sd=0.3),
    Shot("buz", 6.91, [
        (6.8, (44.0, 9.0, 36.0), (14.0, 5.0, 3.0), 50),
        (9.0, (42.0, 8.0, 32.0), (16.0, 4.0, 3.0), 50, 0),
    ], light="night", shadow=((15, 0, 3), 26), sd=0.3),
    Shot("firinci", 8.92, [
        (8.8, (302.0, 2.6, 5.6), (298.5, 1.8, -1.0), 48),
        (10.9, (301.2, 2.6, 4.4), (298.2, 2.0, -0.5), 42, 0),
    ], light="dawn", shadow=((298, 0, -1), 10), sd=0.3),
    Shot("ekmek", 10.78, [
        (10.7, (6.0, 10.6, 9.0), (-2.0, 8.4, 1.0), 50),
        (12.8, (7.0, 10.4, 8.0), (0.0, 8.4, 1.0), 50, 0),
    ], light="night", shadow=((-1, 7, 0), 10), sd=0.3),
    Shot("icki", 12.74, [
        (12.6, (309.6, 2.4, 2.6), (307.6, 2.2, -1.4), 44),
        (15.4, (309.2, 2.5, 1.8), (307.8, 2.3, -1.3), 38, 0),
    ], light="dawn", shadow=((307, 0, -1), 6), sd=0.3),
    Shot("tirman", 15.37, [
        (15.3, (-2.0, 9.0, 16.0), (-12.0, 6.0, 0.0), 56),
        (17.7, (-8.0, 14.0, 17.0), (-16.0, 12.0, 0.0), 58, 0),
    ], light="night", shadow=((-14, 6, 0), 20), sd=0.3),
    Shot("asansor", 17.69, [
        (17.6, (6.0, 21.5, 10.0), (0.8, 20.6, 0.4), 50),
        (19.4, (6.0, 12.0, 10.0), (0.8, 10.6, 0.4), 52, 0),
        (21.2, (6.0, 3.0, 10.0), (0.8, 1.0, 0.4), 50, 0),
    ], light="night", shadow=((-8, 10, 0), 30), sd=0.32),
    Shot("yuzme", 21.17, [
        (21.0, (-40.0, 9.0, 4.0), (-40.0, 0.0, -0.2), 46),
        (25.2, (-39.0, 5.0, 4.0), (-40.0, 0.4, 0.0), 40, 0),
    ], light="night", shadow=((-40, 0, 0), 14), sd=0.3),
    Shot("sabah", 25.10, [
        (25.0, (-85.5, 3.0, 6.0), (-89.0, 0.8, -0.8), 48),
        (27.7, (-86.0, 3.2, 6.5), (-89.0, 1.0, -0.8), 50, 0),
    ], light="dawn", shadow=((-89, 0, -1), 10), sd=0.3),
    Shot("final", 27.64, [
        (27.5, (-87.0, 2.6, 2.6), (-88.6, 2.4, -1.4), 38),
        (30.1, (-87.2, 2.8, 3.4), (-88.6, 2.4, -1.4), 42, 0),
    ], light="dawn", shadow=((-89, 0, -1), 8), sd=0.3),
]

scene = Scene(length=30.0, fps=30, shots=SHOTS, world=world, animate=animate, cast=CAST, shader=SHADER,
              cues=[(0.1, "chime"), (3.45, "wind"), (5.35, "wind"), (7.91, "crack"), (8.0, "rumble"),
                    (8.92, "chime"), (13.99, "click"), (15.37, "rumble"), (17.69, "wind"), (21.17, "wind"),
                    (25.10, "chime"), (27.64, "chime")])
