"""1962 Tanganika gülme salgını: Kashasha kız okulunda başlayan, okulu kapatan bulaşıcı gülme."""

import sys
from math import cos, pi, sin
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parents[1] / "katalog"))
import aksesuar as A  # noqa: E402
import varlik as VL  # noqa: E402

from engine.animation import walk  # noqa: E402
from engine.camera import Shot  # noqa: E402
from engine.characters import CharacterSpec, pose  # noqa: E402
from engine.core import V, ease, roll, rot, tilt  # noqa: E402
from engine.environments import terrain  # noqa: E402
from engine.scene import Scene  # noqa: E402

NK = "/home/claude/varliklar/kenney/kenney_natureKit_2.1"


def nk(name):
    return VL.yukle(next(p for p in VL.ara(NK, name) if p.stem == name))


M = {n: nk(n) for n in ["tree_palmDetailedTall", "tree_palmBend", "tree_plateau", "tree_palm"]}
VL.kaydet(*M.values())

_N = [0]


def ch(style, body, clothes, skin, hair="#140c08", hat="#2a2a30", expr="neutral"):
    _N[0] += 1
    return CharacterSpec(f"k{_N[0]}", style, skin, body, clothes, hair=hair, hat=hat, ratio=1.07,
                         band=(1.03, 1.11), expression=expr)


SKINS = ["#6a4028", "#5a3420", "#7a4a30", "#4e2c1a", "#845236", "#603a24"]
KIZ = [ch("plain", "#2f5fa8", "#f4f4f0", skin=s) for s in SKINS]
ogretmen = ch("plain", "#6a2a3a", "#f0e0d0", skin="#5a3420", expr="squint")
doktor = ch("plain", "#f4f4f4", "#e8e8f0", skin="#f2cfa8", hair="#6a6a6a", expr="squint")
KOYLU = [ch("plain", b, c, skin=s) for b, c, s in [("#d8661e", "#f0c040", "#5a3420"), ("#2a8a5a", "#f0e0a0", "#6a4028"),
                                                  ("#a02a2a", "#f0d0a0", "#4e2c1a")]]
CAST = (*KIZ, ogretmen, doktor, *KOYLU)

SCH = V(0.0, 0.0, 0.0)          # okul avlusu
CLS = V(300.0, 0.0, 0.0)        # sınıf içi
LAB = V(340.0, 0.0, 0.0)        # laboratuvar
KOY = V(-60.0, 0.0, 30.0)       # köy
DIRT, BOARD, TIN, MUD = 20, 230, 231, 232


def ground(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float)
    far = np.clip((-z - 30) / 40, 0, None)
    return 0.15 * np.sin(x * 0.17) * np.cos(z * 0.21) + 9 * far ** 1.2 * (0.6 + 0.4 * np.sin(x * 0.05 + 1))


def gy(x, z):
    return float(ground(x, z)) if x < 200 else 0.0


def G(p):
    return V(p[0], gy(p[0], p[2]), p[2])


def put(m, name, x, z, yaw=0.0, boy=1.0):
    VL.koy(m, M[name], V(x, gy(x, z), z), yaw=yaw, boy=boy)


def school_block(m, p, w, d=7.0):
    """Tek katlı beyaz badanalı okul binası, oluklu teneke çatı, verandalı."""
    m.box(p + V(0, 1.7, 0), (w, 3.4, d), 31)
    m.box(p + V(0, 0.15, d / 2 + 1.2), (w, 0.3, 2.4), 25)
    m.box(p + V(0, 3.85, 0.6), (w + 0.6, 0.15, d + 3.8), TIN, R=tilt(0.12))
    for x in np.arange(-w / 2 + 1.5, w / 2, 3.0):
        m.rod(p + V(x, 0.3, d / 2 + 2.2), p + V(x, 3.4, d / 2 + 2.2), 0.09, 44, n=6)
        m.box(p + V(x + 0.75, 1.9, d / 2 + 0.03), (1.1, 1.2, 0.05), 35)
    m.box(p + V(-w / 2 + 0.9, 1.1, d / 2 + 0.03), (1.0, 2.2, 0.06), 44)
    m.box(p + V(0, 3.0, d / 2 + 0.05), (3.6, 0.5, 0.05), 50)                 # okul tabelası


def hut(m, p, r=2.2):
    m.rod(p, p + V(0, 2.2, 0), r, MUD, n=18)
    m.ball(p + V(0, 2.6, 0), (r + 0.6, 1.6, r + 0.6), 59, n=18, m=8)
    m.ball(p + V(0, 3.8, 0), (0.5, 0.6, 0.5), 59, n=10, m=6)
    m.box(p + V(0, 0.9, r - 0.02), (0.8, 1.8, 0.1), 8)


def desk(m, p):
    m.box(p + V(0, 0.75, 0), (1.3, 0.08, 0.7), 44)
    for dx in (-0.55, 0.55):
        m.rod(p + V(dx, 0, 0), p + V(dx, 0.75, 0), 0.04, 8, n=4)
    m.box(p + V(0, 0.45, 0.6), (0.9, 0.06, 0.4), 44)


def world(m):
    terrain(m, np.linspace(-110, 60, 170), np.r_[np.linspace(-130, -40, 18, endpoint=False), np.linspace(-40, 60, 110)],
            ground)
    # okul: üç blok bir avluyu çevreliyor
    school_block(m, G(V(0, 0, -10)), 22)
    for d in (-1, 1):
        blk = G(V(d * 15, 0, 0))
        m.box(blk + V(0, 1.7, 0), (7, 3.4, 16), 31)
        m.box(blk + V(0, 3.85, 0), (9, 0.15, 17), TIN, R=roll(-d * 0.12))
        for z in (-4, 0, 4):
            m.box(blk + V(-d * 3.52, 1.9, z), (0.05, 1.2, 1.2), 35)
    m.rod(G(V(0, 0, 2)), G(V(0, 0, 2)) + V(0, 8, 0), 0.06, 63, n=6)               # bayrak direği
    m.box(G(V(0, 0, 2)) + V(0.9, 7.3, 0), (1.8, 1.1, 0.04), 66)
    for x in (-7, 7):                                                             # kapı
        m.box(G(V(x * 0.5, 0, 12)) + V(0, 1.2, 0), (0.5, 2.4, 0.5), 31)
    for i, (x, z) in enumerate([(-24, -18), (-20, 14), (22, -16), (26, 12), (-30, 2), (30, -2), (10, 20), (-12, 24)]):
        put(m, ["tree_palmDetailedTall", "tree_palmBend", "tree_plateau", "tree_palm"][i % 4], x, z, yaw=i, boy=8 + i % 3)
    rng = np.random.default_rng(4)
    for i in range(30):
        x, z = float(rng.uniform(-100, 50)), float(rng.uniform(-60, 50))
        if (abs(x) < 34 and -24 < z < 26) or (-80 < x < -30 and 10 < z < 60):
            continue
        put(m, ["tree_plateau", "tree_palmDetailedTall", "tree_palmBend"][i % 3], x, z, yaw=i, boy=float(rng.uniform(7, 11)))
    # köy
    for i, (x, z) in enumerate([(-6, -6), (0, -9), (6, -6), (-9, 1), (9, 2), (-3, 6), (4, 8)]):
        hut(m, G(KOY + V(x, 0, z)))
    # sınıf içi
    m.box(CLS + V(0, -0.05, 0), (16, 0.1, 14), 25)
    m.box(CLS + V(0, 2.2, -6), (16, 4.4, 0.3), 31)
    for d in (-1, 1):
        m.box(CLS + V(d * 8, 2.2, 0), (0.3, 4.4, 14), 31)
    m.box(CLS + V(0, 2.2, -5.82), (6, 2.0, 0.06), BOARD)
    m.box(CLS + V(0, 2.2, 7), (16, 4.4, 0.3), 31)
    for x in (-4, 0, 4):
        m.box(CLS + V(x, 2.4, 6.82), (1.6, 1.4, 0.05), 35)
    m.box(CLS + V(-7.82, 2.4, -1), (0.06, 1.4, 1.6), 46)
    for r in range(3):
        for c in range(3):
            desk(m, CLS + V(-3 + 3 * c, 0, -2 + 2.4 * r))
    # laboratuvar
    m.box(LAB + V(0, -0.05, 0), (12, 0.1, 12), 25)
    m.box(LAB + V(0, 2.2, -5), (12, 4.4, 0.3), 13)
    m.box(LAB + V(0, 0.9, -2.5), (5, 0.1, 1.6), 13)
    for d in (-1, 1):
        m.box(LAB + V(d * 2.3, 0.45, -2.5), (0.15, 0.9, 1.5), 63)
    mic = LAB + V(0.6, 0.95, -2.6)
    m.box(mic + V(0, 0.05, 0), (0.6, 0.1, 0.5), 8)
    m.rod(mic + V(0, 0.1, -0.15), mic + V(0, 0.9, 0), 0.06, 8, n=6)
    m.rod(mic + V(0, 0.95, 0.05), mic + V(0, 0.45, 0.15), 0.08, 63, n=8)
    for i in range(5):
        m.rod(LAB + V(-1.8 + 0.3 * i, 0.95, -2.9), LAB + V(-1.8 + 0.3 * i, 1.35, -2.9), 0.07, 49, n=8)


_m = [None]


def dress(hh, *acc):
    head, H = hh
    for a in acc:
        a(_m[0], head, H)


def girl(m, t, i, p, yaw, laugh=0.0, **kw):
    """laugh: 0 normal, 1 kahkaha (başı sallanır, eller karında)."""
    if laugh > 0.3:
        ph = 9 * t + i * 1.3
        kw.setdefault("nod", -0.18 + 0.14 * sin(ph))
        kw.setdefault("lean", 0.12 * sin(ph * 0.5))
        kw.setdefault("hands", (p + rot(yaw) @ V(-0.35, 1.35 + 0.08 * sin(ph), 0.4),
                                p + rot(yaw) @ V(0.35, 1.35 + 0.08 * sin(ph + 1), 0.4)))
        kw.setdefault("expression", "smile")
    hh = pose(m, t, KIZ[i % 6], p, yaw=yaw, id=f"g{i}", **kw)
    dress(hh, A.okul_basortusu if i % 2 else (lambda m_, h, H: A.bone(m_, h, H, color=13)))
    if laugh > 0.3 and int(t * 3 + i) % 3 == 0:
        m.box(hh[0] + rot(yaw) @ V(0.5, 0.7, 0.2), (0.9, 0.38, 0.04), 51, R=rot(yaw))              # "HA HA" baloncuğu
    return hh


def teacher(m, t, p, yaw, **kw):
    hh = pose(m, t, ogretmen, p, yaw=yaw, id="ogr", **kw)
    dress(hh, lambda m_, h, H: A.bas_ortusu(m_, h, H, color=13), A.gozluk)


# ------------------------------------------------------------ sahneler
def s_kanca(m, t):
    for i in range(6):
        k = ease(0.2 + 0.15 * i, 1.4 + 0.15 * i, t)
        p = G(V(-4 + 1.6 * i, 0, -4 + 6 * k + (i % 2)))
        girl(m, t, i, p, 0.2 * (2.5 - i), laugh=1.0)
    gate = ease(1.4, 2.3, t)
    for d in (-1, 1):
        m.box(G(V(d * (1.75 - 0.0), 0, 12)) + V(-d * 1.6 * gate, 1.0, 0), (3.0 * max(gate, 0.05), 1.1, 0.08), 44)
    m.box(G(V(0, 0, 12.1)) + V(0, 2.3, 0.0), (0.05, 0.6, 2.2), 37, R=rot(pi / 2)) if gate > 0.9 else None


def s_tanganika(m, t):
    for i in range(3):
        girl(m, t, i, G(V(-2 + 2 * i, 0, 4)), 0.0)


def s_sinif(m, t):
    teacher(m, t, CLS + V(-4.2, 0, -4.4), 0.0 if t < 7.8 else pi * 0.0, expression="neutral" if t < 8.4 else "surprised",
            hands=(CLS + V(-4.6, 2.4, -5.2), None) if t < 8.0 else None, turn=0.5 if t > 8.0 else 0.0)
    for r in range(3):
        for c in range(3):
            i = r * 3 + c
            starter = i in (1, 4, 5)
            lt = ease(6.9 + 0.4 * (i % 3), 7.5 + 0.4 * (i % 3), t) if starter else 0.0
            girl(m, t, i, CLS + V(-3 + 3 * c, 0, -0.8 + 2.4 * r), pi, laugh=lt,
                 expression="smile" if lt > 0.3 else ("surprised" if t > 8.3 else "neutral"))


def s_yayil(m, t):
    k = ease(9.9, 12.0, t)
    for r in range(3):
        for c in range(3):
            i = r * 3 + c
            girl(m, t, i, CLS + V(-3 + 3 * c, 0, -0.8 + 2.4 * r), pi, laugh=1.0 if i <= int(k * 9) else 0.0,
                 expression="surprised")


def s_95(m, t):
    rng = np.random.default_rng(1)
    for i in range(22):
        x, z = float(rng.uniform(-9, 9)), float(rng.uniform(-6, 7))
        girl(m, t, i, G(V(x, 0, z)), float(rng.uniform(-0.6, 0.6)), laugh=1.0)


def s_ders(m, t):
    p = CLS + V(1.5, 0, -4.4)
    up = ease(16.6, 17.2, t)
    teacher(m, t, p, 0.0, expression="squint" if t < 16.6 else "surprised",
            hands=(p + V(-0.4, 1.6 + 1.2 * up, 0.4), p + V(0.4, 1.6 + 1.2 * up, 0.4)))
    m.box(p + V(0.5, 1.7 - 0.6 * up, 0.55), (0.6, 0.08, 0.45), 32)
    for c in range(3):
        girl(m, t, c, CLS + V(-3 + 3 * c, 0, -0.8), pi, laugh=1.0)


def s_kapan(m, t):
    k = ease(17.7, 18.6, t)
    for d in (-1, 1):
        m.box(G(V(d * 1.75, 0, 12)) + V(-d * 1.6 * k, 1.0, 0), (3.0 * max(k, 0.05), 1.1, 0.08), 44)
    m.box(G(V(0, 0, 12.1)) + V(0, 2.3, 0.0), (0.05, 0.6, 2.2), 37, R=rot(pi / 2))
    for i in range(3):
        girl(m, t, i, G(V(-2 + 2 * i, 0, 15 + 0.6 * i)), 0.0, laugh=1.0)


def s_koy(m, t):
    yaw = -2.2
    for i in range(3):
        start = G(KOY + V(14 + 1.2 * i, 0, 8 + 0.8 * i))
        o = start - rot(yaw) @ V(0, 0, 19.03 * 2.0 * 0.8)
        hh = walk(m, t, KIZ[i], o, yaw, stride=0.8, cadence=2.0, id=f"w{i}", expression="smile",
                  nod=-0.15 + 0.12 * sin(9 * t + i))
        dress(hh, A.okul_basortusu)
    k = ease(21.0, 22.4, t)
    for j, (x, z, yw) in enumerate([(5, 4, 0.9), (-1, 3, 0.4), (8, 0, 1.2)]):
        p = G(KOY + V(x, 0, z))
        pose(m, t, KOYLU[j], p, yaw=yw, id=f"v{j}", expression="smile" if k > 0.4 + 0.2 * j else "surprised",
             nod=(-0.15 + 0.14 * sin(9 * t + j)) if k > 0.4 + 0.2 * j else 0.0)


def s_doktor(m, t):
    p = LAB + V(-0.2, 0, -1.4)
    shrug = ease(24.4, 24.9, t)
    hh = pose(m, t, doktor, p, yaw=0.0 if t > 24.2 else pi + 0.3, id="dr",
              expression="squint" if t < 24.4 else "surprised",
              hands=(p + V(-0.7, 1.4 + 0.9 * shrug, 0.3), p + V(0.7, 1.4 + 0.9 * shrug, 0.3)) if t > 24.2 else
              (p + V(0.6, 1.1, -0.9), p + V(0.9, 1.1, -0.9)), nod=0.3 if t < 24.2 else 0.0)
    dress(hh, A.gozluk)


def s_final(m, t):
    p = G(V(0.5, 0, 2.0))
    girl(m, t, 3, p, 0.0, laugh=1.0 if t < 27.4 else 0.0, expression="smile" if t < 27.4 else "squint",
         hands=None if t > 27.4 else None)
    for i in (0, 4):
        girl(m, t, i, G(V(-2.2 + 0.9 * i, 0, 0.0)), 0.3, laugh=1.0)


def animate(m, t):
    _m[0] = m
    for lim, f in ((2.71, s_kanca), (5.42, s_tanganika), (9.92, s_sinif), (12.19, s_yayil), (15.89, s_95),
                   (17.66, s_ders), (19.03, s_kapan), (23.0, s_koy), (25.56, s_doktor)):
        if t < lim:
            f(m, t)
            return
    s_final(m, t)


SHADER = """void deform(inout vec3 P,inout vec3 N){}
void paint(inout vec3 col,int k,vec3 P,vec3 n,float nl,float a,float grit){
    float lit=.45+.6*nl;
    if(k==20){vec3 dirt=mix(vec3(.62,.36,.2),vec3(.72,.46,.26),noise(P.xz*.5));vec3 gr=mix(vec3(.38,.5,.22),vec3(.5,.58,.26),noise(P.xz*.2));
      col=mix(dirt,gr,smoothstep(.45,.7,noise(P.xz*.05)+.25*step(30.,length(P.xz))))*lit;}
    if(k==230)col=vec3(.1,.22,.16)*lit+vec3(.5)*step(.93,noise(P.xy*vec2(6.,14.)));
    if(k==231)col=mix(vec3(.55,.56,.58),vec3(.66,.6,.52),noise(P.xz*.3))*(.6+.35*step(.5,fract(P.x*4.)))*lit;
    if(k==232)col=mix(vec3(.55,.34,.2),vec3(.64,.42,.26),noise(P.xy*2.+P.z))*lit;
    """ + VL.paint_glsl() + """
}
"""

SHOTS = [
    Shot("kanca", 0, [
        (-0.2, (1.5, 3.6, 18.0), (0.0, 2.0, 4.0), 46),
        (2.8, (1.5, 3.8, 20.0), (0.0, 2.0, 6.0), 50, 0),
    ], light="noon", shadow=((0, 0, 6), 16), sd=0.3),
    Shot("tanganika", 2.71, [
        (2.6, (-40.0, 26.0, 60.0), (0.0, 2.0, -4.0), 52),
        (5.5, (-30.0, 20.0, 50.0), (0.0, 2.0, -4.0), 48, 0),
    ], light="noon", shadow=((0, 0, 0), 50), sd=0.3),
    Shot("sinif", 5.42, [
        (5.3, (303.6, 3.6, -5.2), (299.6, 1.6, 1.6), 56),
        (7.5, (301.8, 3.0, -4.6), (300.0, 1.8, 1.0), 50, 0),
        (9.95, (302.6, 3.4, -5.0), (299.0, 1.8, 1.0), 54, 0),
    ], light="noon", shadow=((300, 0, -1), 10), sd=0.3),
    Shot("yayil", 9.92, [
        (9.8, (305.0, 4.4, -4.8), (300.0, 1.6, 1.6), 54),
        (12.3, (295.0, 4.4, -4.8), (300.0, 1.6, 1.6), 54, 0),
    ], light="noon", shadow=((300, 0, 0), 10), sd=0.3),
    Shot("95", 12.19, [
        (12.1, (0.0, 14.0, 22.0), (0.0, 1.0, 0.0), 50),
        (16.0, (0.0, 6.0, 14.0), (0.0, 1.6, 0.0), 52, 0),
    ], light="noon", shadow=((0, 0, 0), 18), sd=0.3),
    Shot("ders", 15.89, [
        (15.8, (300.6, 3.8, 1.6), (301.5, 2.2, -4.4), 48),
        (17.7, (300.7, 3.6, 1.0), (301.5, 2.4, -4.4), 44, 0),
    ], light="noon", shadow=((299, 0, -3), 8), sd=0.3),
    Shot("kapan", 17.66, [
        (17.6, (0.0, 3.0, 23.0), (0.0, 1.8, 12.0), 52),
        (19.1, (0.0, 3.2, 24.0), (0.0, 1.8, 12.0), 52, 0),
    ], light="aksam", shadow=((0, 0, 12), 10), sd=0.3),
    Shot("koy", 19.03, [
        (18.9, (-36.0, 5.0, 50.0), (-48.0, 1.8, 36.0), 54),
        (23.1, (-40.0, 4.6, 48.0), (-52.0, 1.8, 33.0), 52, 0),
    ], light="aksam", shadow=((-56, 0, 34), 20), sd=0.3),
    Shot("doktor", 23.0, [
        (22.9, (341.6, 2.6, 2.6), (339.9, 2.0, -1.8), 46),
        (25.6, (341.0, 2.6, 2.0), (339.8, 2.2, -1.4), 40, 0),
    ], light="noon", shadow=((340, 0, -2), 8), sd=0.3),
    Shot("final", 25.56, [
        (25.5, (0.6, 2.7, 6.4), (0.4, 2.3, 2.0), 40),
        (28.7, (0.6, 2.6, 5.2), (0.5, 2.4, 2.0), 34, 0),
    ], light="aksam", shadow=((0, 0, 2), 8), sd=0.3),
]

scene = Scene(length=28.7, fps=30, shots=SHOTS, world=world, animate=animate, cast=CAST, shader=SHADER,
              signs=("KAPALI", "KASHASHA OKULU", "HA HA HA"),
              cues=[(0.1, "chime"), (1.8, "thump"), (2.71, "wind"), (5.42, "click"), (6.98, "chime"),
                    (9.92, "pass"), (12.19, "chime"), (17.0, "thump"), (18.5, "thump"), (19.03, "step"),
                    (23.25, "click"), (24.5, "chime"), (25.56, "chime")])
