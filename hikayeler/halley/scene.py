"""1910 Halley paniği: kuyruğunda zehirli gaz var denen kuyruklu yıldız, gaz maskeleri ve 'kuyruklu yıldız hapları'."""

import sys
from math import cos, pi, sin
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parents[1] / "katalog"))
import aksesuar as A  # noqa: E402

from engine.animation import walk  # noqa: E402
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


hapci = ch("plain", "#6a3a22", "#e8d8b0", skin="#f6d0ae", hair="#2a1a12", expr="smile")      # hap satıcısı
gazeteci = ch("plain", "#5a5a48", "#c8b890", skin="#ffd9b8", hair="#c8803a", expr="surprised")   # gazete çocuğu
HALK = [ch("plain", b, c, skin=s, hair=h) for b, c, s, h in [
    ("#2a2a34", "#f0f0f0", "#f2cfa8", "#3a2a1a"),
    ("#6a2a4a", "#f0e0d8", "#ffd9b8", "#8a4a2a"),
    ("#3a4a3a", "#e8e0c8", "#eab890", "#1a1410"),
    ("#2a3a5a", "#f4e8e0", "#ffdcc4", "#c8a060"),
    ("#4a3020", "#e0d0b0", "#f0c8a0", "#6a4a2a"),
    ("#5a2020", "#f0e8e0", "#f6d6b8", "#2a1a12"),
]]
CAST = (hapci, gazeteci, *HALK)
HATS = [A.silindir, A.genis_sapka, A.hasir_sapka, lambda m, h, H: A.genis_sapka(m, h, H, color=32, flower=13),
        lambda m, h, H: A.kovboy(m, h, H, color=8), lambda m, h, H: A.genis_sapka(m, h, H, color=66, flower=46)]

COMET, GAS, BRICK, COBBLE = 220, 221, 222, 20


def ground(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float)
    return 0.02 * np.sin(x * 0.9) * np.sin(z * 0.8) + np.clip(-z - 40, 0, None) * 0.3


def townhouse(m, p, w, floors, k=BRICK, seed=0, face=1):
    """Edwardian sıra ev: tuğla cephe, pencere sıraları, korniş, baca, kepenkli pencereler."""
    rng = np.random.default_rng(seed)
    h = 3.2 * floors
    m.box(p + V(0, h / 2, -3 * face), (w, h, 6), k)
    m.box(p + V(0, h + 0.2, -3 * face + 0.15 * face), (w + 0.3, 0.4, 6.3), 31)
    m.box(p + V(0, h + 1.3, -3 * face), (w, 2.0, 4.0), 63, R=tilt(0.0))
    m.box(p + V(w * 0.3, h + 2.6, -4 * face), (0.7, 1.8, 0.7), k)
    for f in range(floors):
        for i in range(max(1, int(w // 2.2))):
            x = -w / 2 + 1.1 + i * (w - 2.2) / max(1, int(w // 2.2) - 1) if int(w // 2.2) > 1 else 0
            lit = rng.random() < 0.6
            m.box(p + V(x, 1.7 + 3.2 * f, 0.03 * face), (0.9, 1.5, 0.05), 34 if lit else 35)
            m.box(p + V(x, 0.9 + 3.2 * f, 0.08 * face), (1.1, 0.12, 0.15), 31)
    m.box(p + V(-w * 0.25, 1.2, 0.04 * face), (1.2, 2.4, 0.06), 44)


def gaslamp(m, p):
    m.rod(p, p + V(0, 3.6, 0), 0.07, 8, n=6)
    m.box(p + V(0, 3.85, 0), (0.42, 0.55, 0.42), 46)
    m.box(p + V(0, 4.17, 0), (0.55, 0.1, 0.55), 8)


def comet(m, head, toward, n=40, s=1.0):
    """Parlak baş + uzun, gaz renkli kuyruk."""
    m.ball(head, (2.2 * s, 2.2 * s, 2.2 * s), COMET, n=16, m=10)
    d = toward / np.linalg.norm(toward)
    side = np.cross(d, V(0, 0, 1))
    side /= np.linalg.norm(side)
    for i in range(n):
        u = (i + 1) / n
        c = head + d * (u * 70 * s) + side * (sin(i * 1.7) * u * 6 * s)
        r = (2.0 + u * 6.0) * s
        m.ball(c, (r, r, r * 0.6), COMET if i < n * 0.25 else GAS, n=10, m=6)


def stall(m, p):
    m.box(p + V(0, 0.55, 0), (3.2, 1.1, 1.2), 44)
    for d in (-1, 1):
        m.rod(p + V(d * 1.5, 1.1, -0.5), p + V(d * 1.5, 3.2, -0.5), 0.06, 44, n=6)
    m.box(p + V(0, 3.3, -0.2), (3.6, 0.15, 1.8), 32, R=tilt(0.25))
    m.box(p + V(0, 2.5, -0.55), (2.8, 0.8, 0.06), 50)                     # HAP!
    for i in range(12):
        m.box(p + V(-1.2 + 0.22 * i, 1.2, 0.1 + 0.25 * (i % 2)), (0.16, 0.16, 0.16), 46 if i % 3 else 13)


def world(m):
    terrain(m, np.linspace(-60, 60, 120), np.r_[np.linspace(-120, -40, 16, endpoint=False), np.linspace(-40, 30, 90)],
            ground)
    # karşılıklı iki sıra ev, sokak x ekseninde
    x = -40.0
    i = 0
    while x < 40:
        w = 6 + 3 * ((i * 7) % 3)
        townhouse(m, V(x + w / 2, 0, -6), w, 3 + (i % 2), seed=i, k=BRICK if i % 3 else 31)
        x += w + 0.2
        i += 1
    x = -40.0
    while x < 40:
        w = 6 + 3 * ((i * 5) % 3)
        p = V(x + w / 2, 0, 14)
        m.box(p + V(0, 5, 3), (w, 10, 6), BRICK if i % 2 else 38)
        for f in range(3):
            for j in range(int(w // 2.2)):
                m.box(p + V(-w / 2 + 1.1 + j * 2.2, 1.7 + 3.2 * f, -0.03), (0.9, 1.5, 0.05), 34 if (i + j + f) % 3 else 35)
        x += w + 0.2
        i += 1
    for x in range(-36, 40, 9):
        gaslamp(m, V(x, 0, -5.2))
        gaslamp(m, V(x + 4.5, 0, 12.8))
    stall(m, V(4, 0, -3.6))
    m.box(V(-4.0, 6.8, -5.95), (5.0, 1.2, 0.08), 51)                        # duvar afişi: DUNYA BITIYOR!
    # arka planda kilise kulesi ve çatılar
    for x in (-25, 12, 30):
        m.box(V(x, 9, -30), (8, 18, 8), 38)
        m.box(V(x, 20, -30), (4, 6, 4), 38)
        m.rod(V(x, 23, -30), V(x, 30, -30), 0.9, 63, n=8)


_m = [None]


def dress(hh, *acc):
    head, H = hh
    for a in acc:
        a(_m[0], head, H)


def folk(m, t, i, p, yaw, mask=False, **kw):
    hh = pose(m, t, HALK[i % 6], p, yaw=yaw, id=f"h{i}", **kw)
    if mask:
        dress(hh, A.gaz_maskesi)
    dress(hh, HATS[i % 6])
    if i % 6 in (0, 4):
        dress(hh, lambda m_, h, H: A.biyik(m_, h, H, color=8))
    return hh


def runner(m, t, i, start, yaw, t0, cad=2.6, stride=1.1, mask=False):
    o = start - rot(yaw) @ V(0, 0, t0 * cad * stride)
    hh = walk(m, t, HALK[i % 6], o, yaw, stride=stride, cadence=cad, running=True, id=f"r{i}", expression="surprised")
    dress(hh, *( [A.gaz_maskesi] if mask else []), HATS[i % 6])


SKY_COMET = V(-8, 52, -30)


def s_kanca(m, t):
    comet(m, SKY_COMET, V(-1, 0.3, -0.5), s=0.7)
    p = V(1.0, 0, 0.0)
    gulp = ease(2.6, 3.2, t)
    hh = folk(m, t, 0, p, 0.3, expression="surprised" if t < 2.6 else "squint", nod=-0.35 * gulp,
              hands=(None, p + rot(0.3) @ V(0.25, 2.2 + 0.6 * gulp, 0.6)))
    m.box(p + rot(0.3) @ V(0.25, 2.2 + 0.6 * gulp, 0.7), (0.1, 0.1, 0.1), 46)
    for j, (x, z, yw) in enumerate([(-1.8, -1.5, 0.6), (3.0, -1.2, -0.4), (-3.6, -3.0, 0.2)]):
        folk(m, t, j + 1, V(x, 0, z), yw, expression="surprised", nod=-0.3,
             hands=(V(x, 0, z) + V(-0.3, 2.3, 0.6), None) if j == 1 else None)
    pose(m, t, hapci, V(4.3, 0, -2.4), yaw=0.2, id="hapci", expression="smile",
         hands=(V(4.3, 0, -2.4) + V(-0.5, 2.6, 0.5), V(4.3, 0, -2.4) + V(0.5, 2.6, 0.5)))


def s_1910(m, t):
    comet(m, SKY_COMET, V(-1, 0.3, -0.5), s=0.7)
    for j in range(4):
        folk(m, t, j, V(-6 + 4 * j, 0, -1 + (j % 2)), 0.2 * (j - 1.5), expression="neutral", nod=-0.25)


def s_yildiz(m, t):
    k = ease(5.85, 10.2, t)
    comet(m, V(10 - 8 * k, 62 - 6 * k, -40 + 10 * k), V(1, 0.35, -0.5), n=50, s=0.9)


def s_gazete(m, t):
    p = V(-1.0, 0, -1.2)
    wave = sin(9 * t)
    pose(m, t, gazeteci, p, yaw=0.0, id="gz", expression="surprised",
         hands=(p + V(-0.6, 1.95 + 0.1 * wave, 0.6), p + V(0.6, 1.95 + 0.1 * wave, 0.6)))
    m.box(p + V(0, 1.95 + 0.1 * wave, 0.7), (0.04, 1.0, 1.4), 37, R=rot(pi / 2))     # gazete
    for j, (x, z, yw) in enumerate([(-3.0, 1.2, 2.4), (1.6, 1.6, -2.6), (2.8, -0.2, -1.6)]):
        folk(m, t, j + 2, V(x, 0, z), yw, expression="surprised" if t > 12.0 else "neutral")


def s_panik(m, t):
    for j in range(6):
        runner(m, t, j, V(-14 + 3 * j, 0, -2 + 1.6 * (j % 3)), pi / 2 if j % 2 else -pi / 2, t, cad=2.8,
               stride=1.2)


def s_maske(m, t):
    for j in range(5):
        p = V(-4 + 2.0 * j, 0, -1.5 + 0.8 * (j % 2))
        put_on = ease(15.8 + 0.2 * j, 16.4 + 0.2 * j, t)
        folk(m, t, j, p, 0.15 * (2 - j), mask=put_on > 0.5, expression="surprised",
             hands=(p + V(-0.35, 2.7, 0.5), p + V(0.35, 2.7, 0.5)) if 0.1 < put_on < 0.9 else None)


def s_pencere(m, t):
    p = V(-2.6, 0, -5.4)
    k = ease(17.8, 18.7, t)
    folk(m, t, 3, p + V(0, 3.2, 0.6), 0.0, expression="squint", hands=(p + V(-0.9 + 0.5 * k, 5.0, 0.8),
                                                                     p + V(0.9 - 0.5 * k, 5.0, 0.8)))
    for d in (-1, 1):
        m.box(p + V(d * (0.95 - 0.45 * k), 4.9, 0.25), (0.9, 1.6, 0.06), 66, R=rot(d * (1.2 - 1.2 * k)))
    m.box(p + V(0, 3.2, 0.3), (2.2, 0.15, 0.8), 31)


def s_hap(m, t):
    p = V(4.3, 0, -2.4)
    pose(m, t, hapci, p, yaw=0.15, id="hapci", expression="smile",
         hands=(p + V(-0.5, 2.8 + 0.2 * sin(8 * t), 0.5), p + V(0.6, 2.2, 0.6)))
    m.box(p + V(0.6, 2.3, 0.75), (0.35, 0.22, 0.22), 46)
    for j, (x, z, yw) in enumerate([(2.2, -0.2, 2.6), (3.6, 0.8, 3.1), (6.0, 0.2, -2.6), (1.2, 1.4, 2.4)]):
        folk(m, t, j + 1, V(x, 0, z), yw, mask=j == 2, expression="surprised",
             hands=(V(x, 0, z) + rot(yw) @ V(0.3, 2.2, 0.6), None) if j % 2 == 0 else None)


def s_gece(m, t):
    k = ease(22.0, 24.4, t)
    comet(m, V(-14 + 24 * k, 48, -28), V(-1, 0.25, -0.4), n=50, s=1.0)
    for i in range(30):
        u = i / 30
        m.air.emit(V(-30 + 60 * u, 14 + 4 * sin(i), -20 + 10 * cos(i * 1.3)), 6, 0.18 * k, 3, i)
    for j in range(4):
        p = V(-3 + 2 * j, 0, -1 + 0.5 * (j % 2))
        folk(m, t, j, p, 0.2 * (1.5 - j), mask=True, nod=-0.35, expression="surprised")


def s_olmadi(m, t):
    p = V(-2.6, 0, -5.4)
    folk(m, t, 3, p + V(0, 3.2, 0.6), 0.0, expression="smile", hands=(p + V(-1.2, 5.3, 0.8), p + V(1.2, 5.3, 0.8)))
    for d in (-1, 1):
        m.box(p + V(d * 0.95, 4.9, 0.25), (0.9, 1.6, 0.06), 66, R=rot(d * 1.2))
    m.box(p + V(0, 3.2, 0.3), (2.2, 0.15, 0.8), 31)
    for j in range(3):
        folk(m, t, j, V(-5 + 3 * j, 0, -2.0 + j * 0.6), 0.3, expression="neutral", turn=0.4 * sin(2 * t + j))


def s_final(m, t):
    p = V(1.0, 0, 0.0)
    hh = folk(m, t, 0, p, 0.0, expression="squint" if t < 28.2 else "smile",
              hands=(None, p + V(0.35, 2.1, 0.6)))
    m.box(p + V(0.35, 2.15, 0.75), (0.45, 0.28, 0.28), 46)
    m.box(p + V(0.35, 2.31, 0.75), (0.47, 0.05, 0.3), 32)


def animate(m, t):
    _m[0] = m
    for lim, f in ((3.9, s_kanca), (5.5, s_1910), (10.4, s_yildiz), (14.37, s_gazete), (15.6, s_panik),
                   (17.55, s_maske), (19.0, s_pencere), (21.77, s_hap), (24.76, s_gece), (26.9, s_olmadi)):
        if t < lim:
            f(m, t)
            return
    s_final(m, t)


SHADER = """void deform(inout vec3 P,inout vec3 N){}
void paint(inout vec3 col,int k,vec3 P,vec3 n,float nl,float a,float grit){
    float lit=.45+.6*nl;
    if(k==20){vec2 c=fract(P.xz*1.6);float e=step(.08,c.x)*step(.08,c.y);col=mix(vec3(.2,.19,.18),vec3(.42,.4,.37)+.06*noise(P.xz*3.),e)*lit;}
    if(k==220)col=vec3(5.,4.6,3.2);
    if(k==221)col=mix(vec3(.7,3.6,.9),vec3(.5,3.0,1.6),noise(P.xy*.1));
    if(k==222){vec2 b=vec2(P.x+.25*step(.5,fract(P.y*2.5))+P.z,P.y);vec2 c=fract(b*vec2(2.,4.));col=mix(vec3(.3,.18,.14),vec3(.6,.3,.22)+.1*noise(P.xy*4.),step(.07,c.x)*step(.1,c.y))*lit;}
}
"""

SHOTS = [
    Shot("kanca", 0, [
        (-0.2, (2.6, 1.4, 5.4), (0.8, 2.8, 0.0), 46),
        (2.4, (2.4, 1.6, 4.8), (0.8, 2.9, 0.0), 42, 0),
        (2.7, (5.0, 2.8, 8.5), (-6.0, 44.0, -26.0), 64, 0),
        (3.95, (5.0, 2.6, 8.0), (-8.0, 46.0, -28.0), 66, 0),
    ], light="night", shadow=((0, 0, -1), 12), sd=0.3, rush=((2.4, 2.7),)),
    Shot("1910", 3.9, [
        (3.8, (2.0, 4.0, 12.0), (-5.0, 30.0, -24.0), 66),
        (5.6, (1.0, 3.6, 11.0), (-6.0, 32.0, -26.0), 66, 0),
    ], light="night", shadow=((0, 0, -1), 20), sd=0.3),
    Shot("yildiz", 5.5, [
        (5.4, (0.0, 3.0, 8.0), (10.0, 58.0, -38.0), 60),
        (10.5, (-1.0, 3.0, 8.0), (4.0, 54.0, -30.0), 62, 0),
    ], light="night", shadow=((0, 0, -1), 20), sd=0.3),
    Shot("gazete", 10.4, [
        (10.3, (0.0, 2.8, 6.0), (-0.8, 2.4, -1.0), 44),
        (12.0, (-0.6, 2.7, 4.8), (-0.9, 2.4, -1.0), 40, 0),
        (14.4, (-0.8, 2.6, 4.2), (-1.0, 2.4, -1.0), 36, 0),
    ], light="night", shadow=((-1, 0, -1), 10), sd=0.3),
    Shot("panik", 14.37, [
        (14.3, (-2.0, 4.0, 13.0), (-2.0, 1.6, -1.0), 54),
        (15.7, (-1.0, 3.6, 12.0), (-1.0, 1.6, -1.0), 54, 0),
    ], light="night", shadow=((-2, 0, -1), 14), sd=0.3),
    Shot("maske", 15.6, [
        (15.5, (0.0, 3.0, 8.0), (0.0, 2.4, -1.0), 50),
        (17.6, (0.0, 2.9, 7.0), (0.0, 2.4, -1.0), 48, 0),
    ], light="night", shadow=((0, 0, -1), 10), sd=0.3),
    Shot("pencere", 17.55, [
        (17.5, (-1.6, 4.8, 1.6), (-2.6, 5.0, -5.0), 46),
        (19.1, (-1.8, 4.9, 1.0), (-2.6, 5.0, -5.0), 42, 0),
    ], light="night", shadow=((-2.6, 3, -5), 8), sd=0.3),
    Shot("hap", 19.0, [
        (18.9, (7.4, 3.8, 6.0), (4.3, 2.4, -2.2), 50),
        (21.8, (7.0, 3.6, 5.0), (4.3, 2.4, -2.2), 46, 0),
    ], light="night", shadow=((4, 0, -2), 10), sd=0.3),
    Shot("gece", 21.77, [
        (21.7, (0.0, 1.6, 9.0), (-8.0, 30.0, -24.0), 66),
        (24.8, (0.0, 1.8, 10.0), (4.0, 30.0, -24.0), 66, 0),
    ], light="night", shadow=((0, 0, -1), 14), sd=0.3),
    Shot("olmadi", 24.76, [
        (24.7, (0.0, 4.0, 9.0), (-2.4, 4.4, -5.0), 52),
        (27.0, (-1.0, 4.6, 5.5), (-2.6, 4.9, -5.0), 46, 0),
    ], light="dawn", shadow=((-2, 0, -3), 12), sd=0.3),
    Shot("final", 26.9, [
        (26.8, (1.2, 2.7, 4.2), (1.0, 2.4, 0.0), 40),
        (28.9, (1.1, 2.6, 3.4), (1.0, 2.4, 0.0), 36, 0),
    ], light="dawn", shadow=((1, 0, 0), 8), sd=0.3),
]

scene = Scene(length=28.9, fps=30, shots=SHOTS, world=world, animate=animate, cast=CAST, shader=SHADER,
              signs=("DUNYA BITIYOR!", "HAP!", "DUNYA BITIYOR!"),
              cues=[(0.1, "chime"), (3.0, "click"), (4.22, "chime"), (5.85, "rumble"), (10.67, "pass"),
                    (14.6, "step"), (14.9, "step"), (15.2, "step"), (16.0, "click"), (18.4, "thump"), (19.14, "chime"),
                    (22.06, "wind"), (25.6, "chime"), (27.23, "click")])
