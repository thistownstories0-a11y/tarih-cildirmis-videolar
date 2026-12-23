"""Timothy Dexter (1790'lar): tropik adalara yatak ısıtıcısı, Newcastle'a kömür. Sahne sınırları words.json'dan."""

import json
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

WORDS = json.load(open(Path(__file__).parent / "words.json"))


def T(prefix, nth=0):
    hits = [w["s"] for w in WORDS if w["w"].strip("'\".,!?:").startswith(prefix)]
    return hits[nth]


B1, B2, B3 = T("1790"), T("Herkes"), T("Biri")
B4 = [w["s"] for w in WORDS if w["w"].strip(".,!") == "Dexter"][0]
B5, B6, B7, B8, B9 = T("Adalarda"), T("Sonra"), T("madenciler"), T("Kendi"), T("Sence")
END = WORDS[-1]["e"] + 0.35
NK = "/home/claude/varliklar/kenney/kenney_natureKit_2.1"


def nk(name):
    return VL.yukle(next(p for p in VL.ara(NK, name) if p.stem == name))


M = {n: nk(n) for n in ["tree_palmDetailedTall", "tree_palmBend", "tree_palm"]}
VL.kaydet(*M.values())

_N = [0]


def ch(style, body, clothes, skin="#f2cfa8", hair="#5a3a1a", hat="#2a2a30", expr="neutral"):
    _N[0] += 1
    return CharacterSpec(f"k{_N[0]}", style, skin, body, clothes, hair=hair, hat=hat, ratio=1.07,
                         band=(1.03, 1.11), expression=expr)


dexter = ch("plain", "#5a1e2e", "#f0e6c8", skin="#f6d2b0", hair="#e8e8e8", expr="smile")
TUC = [ch("plain", b, c, skin=s, hair=h) for b, c, s, h in [("#1e2a4a", "#f0f0e8", "#f2cfa8", "#8a6a4a"),
                                                         ("#3a4a2a", "#f0e8d8", "#ffd9b8", "#3a2a1a"),
                                                         ("#4a2a1a", "#f0e0c8", "#eab890", "#c8a060")]]
ADA = [ch("plain", b, c, skin=s) for b, c, s in [("#e8e0c8", "#c8a060", "#6a4028"), ("#d8661e", "#f0e0a0", "#5a3420"),
                                                 ("#f0f0e0", "#2a6a9a", "#7a4a30")]]
MAD = [ch("plain", "#3a3632", "#5a5048", skin=s, hair="#2a1a12", expr="determined") for s in
       ["#e8c8a8", "#f0d0b0", "#d8b090"]]
CAST = (dexter, *TUC, *ADA, *MAD)

ISL, NEW = V(300.0, 0, 0), V(-300.0, 0, 0)
WATER_Y = -0.6
COPPER, COAL, HULLW, SAIL = 240, 241, 242, 243


def ground(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float)
    wharf = np.where(z > 3.0, -1.2, 0.0)                         # liman: z>3 su
    isl = 0.4 * np.sin(x * 0.2) * np.cos(z * 0.3) + 6 * np.clip((-z - 20) / 30, 0, None) ** 1.3
    new = 0.3 * np.sin(x * 0.3) + 4.0 * np.exp(-(((x + 306) / 5) ** 2) - ((z + 8) / 4) ** 2) \
        + 3.0 * np.exp(-(((x + 294) / 4) ** 2) - ((z + 10) / 4) ** 2) + 12 * np.clip((-z - 25) / 30, 0, None)
    return np.where(x > 200, isl, np.where(x < -200, new, wharf))


def gy(x, z):
    return float(ground(x, z))


def G(p):
    return V(p[0], gy(p[0], p[2]), p[2])


def put(m, name, x, z, yaw=0.0, boy=1.0):
    VL.koy(m, M[name], V(x, gy(x, z), z), yaw=yaw, boy=boy)


def warming_pan(m, p, yaw=0.0, up=0.0):
    """Bakır yatak ısıtıcısı: kapaklı yuvarlak tava + uzun sap."""
    R = rot(yaw) @ tilt(up)
    m.ball(p, (0.42, 0.1, 0.42), COPPER, R=R, n=16, m=6)
    m.rod(p + R @ V(0, 0, 0.4), p + R @ V(0, 0, 1.9), 0.04, 44, n=6)


def brig(m, p, yaw=0.0, bob=0.0):
    R = rot(yaw) @ roll(0.03 * bob)
    m.box(p + R @ V(0, 0.4, 0), (3.6, 1.8, 12), HULLW, R=R)
    m.box(p + R @ V(0, 1.35, 0), (3.4, 0.12, 11.6), 44, R=R)
    m.box(p + R @ V(0, 1.1, 6.6), (2.4, 1.4, 2.0), HULLW, R=R @ rot(pi / 4))
    for z in (-3.0, 2.5):
        m.rod(p + R @ V(0, 1.4, z), p + R @ V(0, 12, z), 0.14, 44, n=8)
        for h, w in ((4.6, 5.0), (8.0, 4.0), (10.8, 3.0)):
            m.rod(p + R @ V(-w / 2, h + 1.2, z), p + R @ V(w / 2, h + 1.2, z), 0.06, 44, n=4)
            m.box(p + R @ V(0, h, z + 0.12), (w * 0.95, 2.4, 0.06), SAIL, R=R)
    m.rod(p + R @ V(0, 1.6, 6.0), p + R @ V(0, 3.4, 10.0), 0.08, 44, n=6)


def warehouse(m, p, w, h, k=44):
    m.box(p + V(0, h / 2, 0), (w, h, 6), k)
    m.box(p + V(0, h + 0.8, 0), (w + 0.4, 1.6, 6.4), 63, R=tilt(0.0))
    m.box(p + V(0, 1.3, 3.02), (2.0, 2.6, 0.06), 22)
    for x in np.linspace(-w / 2 + 1.2, w / 2 - 1.2, max(2, int(w // 3))):
        m.box(p + V(x, h * 0.7, 3.02), (0.8, 1.0, 0.05), 34)


def cauldron(m, p):
    m.ball(p + V(0, 0.8, 0), (1.1, 0.7, 1.1), 61, n=18, m=10)
    m.ball(p + V(0, 1.38, 0), (0.95, 0.06, 0.95), 57, n=18, m=4)
    m.box(p + V(0, 0.25, 0), (1.8, 0.5, 1.8), 38)


def world(m):
    terrain(m, np.r_[np.linspace(-360, -240, 70), np.linspace(-60, 60, 110), np.linspace(240, 360, 70)],
            np.r_[np.linspace(-120, -40, 16, endpoint=False), np.linspace(-40, 50, 110)], ground)
    # liman (Newburyport): iskele, depolar, gemi
    m.box(V(0, -0.05, 6.0), (6.0, 0.2, 6.0), 44)
    for x in (-2.6, 2.6):
        for z in (4.0, 8.5):
            m.rod(V(x, -1.4, z), V(x, 0.3, z), 0.16, 22, n=6)
    for i, x in enumerate((-22, -13, -4, 5, 14, 23)):
        warehouse(m, V(x, 0, -8), 8.0, 4.0 + 1.6 * (i % 3), k=44 if i % 2 else 31)
    for i in range(12):
        m.box(V(-4 + (i % 4) * 1.0, 0.4 + 0.8 * (i // 8), -1.6 - 0.9 * ((i // 4) % 2)), (0.9, 0.8, 0.8), 22)
    # ada (Karayipler): şeker kamışı, kazanlar, palmiyeler
    for i, (x, z) in enumerate([(-10, -8), (-6, -14), (6, -12), (11, -6), (-14, 2), (14, 3), (0, -18), (-18, -10)]):
        put(m, ["tree_palmDetailedTall", "tree_palmBend", "tree_palm"][i % 3], ISL[0] + x, z, yaw=i, boy=9 + i % 3)
    for r in range(6):
        for c in range(14):
            x, z = ISL[0] - 22 + 1.0 * c, -4 - 1.1 * r
            m.rod(G(V(x, 0, z)), G(V(x, 0, z)) + V(0.1, 2.6, 0), 0.06, 23, n=4)
    for x in (-1.5, 2.5):
        cauldron(m, G(ISL + V(x, 0, -2.0)))
    m.box(G(ISL + V(0.5, 0, -6.5)) + V(0, 2.0, 0), (9, 4.0, 4), 31)
    m.box(G(ISL + V(0.5, 0, -6.5)) + V(0, 4.4, 0), (9.6, 0.8, 4.6), 59)
    m.rod(G(ISL + V(4.0, 0, -7.0)), G(ISL + V(4.0, 0, -7.0)) + V(0, 8, 0), 0.6, 38, n=10)
    # Newcastle: kömür yığınları, kuyu kulesi, tuğla bacalar, iskeledeki kömür gemisi
    for x in (-8, 6, 14):
        m.box(G(NEW + V(x, 0, -14)) + V(0, 4, 0), (5, 8, 5), 38)
        m.rod(G(NEW + V(x, 0, -14)) + V(1, 8, 0), G(NEW + V(x, 0, -14)) + V(1, 16, 0), 0.5, 38, n=8)
    hd = G(NEW + V(-2, 0, -5))
    for d in (-1, 1):
        m.rod(hd + V(d * 1.4, 0, 0), hd + V(0, 7, 0), 0.12, 22, n=6)
    m.ball(hd + V(0, 7, 0), (0.9, 0.9, 0.15), 22, n=16, m=6)
    m.box(G(NEW + V(2.5, 0, -1.0)) + V(0, 2.2, 0), (2.4, 0.9, 0.06), 50)          # GREV! tabelası
    m.rod(G(NEW + V(2.5, 0, -1.0)), G(NEW + V(2.5, 0, -1.0)) + V(0, 1.8, 0), 0.05, 44, n=4)


_m = [None]


def dress(hh, *acc):
    head, H = hh
    for a in acc:
        a(_m[0], head, H)


def dex(m, t, p, yaw, **kw):
    hh = pose(m, t, dexter, p, yaw=yaw, id="dex", **kw)
    dress(hh, A.peruk, A.tricorn)
    return hh


def tuccar(m, t, i, p, yaw, laugh=False, **kw):
    if laugh:
        ph = 8 * t + i
        kw.setdefault("nod", -0.15 + 0.12 * sin(ph))
        kw.setdefault("hands", (p + rot(yaw) @ V(-0.4, 1.4 + 0.1 * sin(ph), 0.4), p + rot(yaw) @ V(0.5, 2.7, 0.3)))
        kw.setdefault("expression", "smile")
    hh = pose(m, t, TUC[i % 3], p, yaw=yaw, id=f"t{i}", **kw)
    dress(hh, A.tricorn if i != 1 else A.silindir)


# ------------------------------------------------------------ sahneler
def s_kanca(m, t):
    p = G(ISL + V(0.8, 0, 0.4))
    swing = sin(5 * t)
    hh = dex(m, t, p, 0.2, expression="smile",
             hands=(p + V(-0.5, 1.8 + 0.3 * swing, 0.6), p + V(0.6, 2.4, 0.5)))
    warming_pan(m, p + V(-0.5, 1.8 + 0.3 * swing, 0.9), pi, 0.6)
    for k in range(8):
        a = k * 0.8 + t * 2
        m.box(p + V(1.2 + 0.5 * cos(a), 1.5 + 0.35 * ((t * 1.5 + k * 0.13) % 1) * 3, 0.5 * sin(a)), (0.3, 0.04, 0.16), 46)
    for j, q in enumerate([V(-2.2, 0, -0.8), V(3.0, 0, -1.0)]):
        qq = G(ISL + q)
        pose(m, t, ADA[j], qq, yaw=0.5 * (1 if j == 0 else -1), id=f"a{j}", expression="smile",
             hands=(qq + V(-0.4, 2.0, 0.4), qq + V(0.4, 2.0, 0.4)))
        warming_pan(m, qq + V(0, 2.0, 0.7), pi, 0.4)


def s_amerika(m, t):
    brig(m, V(0, WATER_Y, 14), pi / 2, sin(t))
    for i in range(3):
        tuccar(m, t, i, G(V(-6 + 3 * i, 0, -1.5)), 0.2)


def s_dalga(m, t):
    p = G(V(0.0, 0, 1.0))
    dex(m, t, p, 0.0, expression="neutral", hands=(None, p + V(0.6, 2.6, 0.4)))
    for i, (x, z, yw) in enumerate([(-2.4, -0.6, 0.9), (2.6, -0.4, -1.0), (-1.2, -2.2, 0.4)]):
        tuccar(m, t, i, G(V(x, 0, z)), yw, laugh=True)


def s_saka(m, t):
    p = G(V(0.0, 0, 1.0))
    q = G(V(1.6, 0, 0.4))
    tuccar(m, t, 0, q, -1.6, expression="smile", hands=(q + V(-0.6, 2.6, 0.0), None),
           nod=0.12 * sin(6 * t))
    dex(m, t, p, 1.4, expression="squint" if t < (B3 + B4) / 2 else "smile",
        hands=(p + V(0.2, 2.7, 0.5), None) if t > (B3 + B4) / 2 else None)


def s_gonder(m, t):
    k = (t - B4) / max(0.5, B5 - B4)
    brig(m, V(-6 * k, WATER_Y, 14), pi / 2, sin(2 * t))
    for i in range(8):
        warming_pan(m, V(-6 * k - 1.2 + 0.4 * i, WATER_Y + 1.5 + 0.15 * (i % 2), 14), 0.0, 0.2)
    p = G(V(1.5, 0, 2.0))
    dex(m, t, p, 2.6, expression="smile", hands=(p + V(-0.4, 2.8, 0.3), p + V(0.4, 2.8, 0.3)))


def s_ada(m, t):
    for j, x in enumerate((-1.5, 2.5)):
        c = G(ISL + V(x, 0, -2.0))
        for i in range(4):
            m.air.emit(c + V(0.3 * sin(i + t), 1.6 + 0.8 * ((t * 0.7 + i / 4) % 1) * 2.5, 0.3 * cos(i)), 0.6, 0.35, 2,
                       i + 4 * j)
        q = c + V(0.0, 0, 1.6)
        st = sin(4 * t + j)
        pose(m, t, ADA[j], q, yaw=pi, id=f"a{j}", expression="smile",
             hands=(q + V(-0.3, 1.9 + 0.3 * st, -0.6), q + V(0.3, 2.0 + 0.3 * st, -0.5)))
        warming_pan(m, c + V(0, 1.5 + 0.3 * max(st, 0), 0.0), pi, -0.4)
    q = G(ISL + V(5.5, 0, 0.5))
    pose(m, t, ADA[2], q, yaw=-1.2, id="a2", expression="surprised",
         hands=(q + V(-0.5, 2.0, 0.3), q + V(0.1, 2.0, 0.6)))
    warming_pan(m, q + V(-0.3, 2.0, 0.6), -2.2, 0.3)


def s_newcastle(m, t):
    for i in range(3):
        q = G(NEW + V(-2.2 + 2.0 * i, 0, 0.6 + 0.4 * (i % 2)))
        hh = pose(m, t, MAD[i], q, yaw=0.15 * (1 - i), id=f"m{i}",
                  expression="squint" if t < B7 else "determined",
                  hands=((q + V(-0.4, 2.8, 0.3), q + V(0.4, 2.8, 0.3)) if t >= B7 else None))
        dress(hh, A.madenci_kask)
    k = (t - B6) / max(0.5, B8 - B6)
    brig(m, V(-300 + 26 - 10 * k, WATER_Y - 30, 12), pi / 2) if False else None
    for i in range(6):
        m.air.emit(G(NEW + V(-8 + 14 * (i % 3) / 1.0, 0, -14)) + V(1, 16 + 2 * ((t + i / 6) % 1) * 3, 0), 2.0, 0.4, 3, i)


def s_kar(m, t):
    p = G(V(0.0, 0, 1.0))
    dex(m, t, p, 0.0, expression="smile", hands=(p + V(-0.6, 1.7, 0.6), p + V(0.6, 1.7, 0.6)))
    for i in range(10):
        a = i * 0.63
        m.ball(p + V(0.9 * cos(a), 0.2 + 0.1 * (i % 3), 0.7 + 0.5 * sin(a)), (0.32, 0.28, 0.32), 48, n=10, m=6)
    for k in range(6):
        h = ((t * 0.8 + k / 6) % 1)
        m.box(p + V(-1.6 + 0.6 * k, 4.5 - 4.0 * h, 0.6 + 0.3 * sin(k)), (0.34, 0.04, 0.16), 46, R=rot(k + t))


def s_final(m, t):
    p = G(V(0.0, 0, 1.0))
    dex(m, t, p, 0.0, expression="smile" if t < END - 1.0 else "squint",
        hands=(p + V(-0.4, 2.5, 0.4), None), turn=0.2 * sin(2 * t))
    warming_pan(m, p + V(-0.4, 2.5, 0.7), pi, 1.2)


def animate(m, t):
    _m[0] = m
    for lim, f in ((B1, s_kanca), ((B1 + B2) / 2 + 0.6, s_amerika), (B3, s_dalga), (B4, s_saka), (B5, s_gonder),
                   (B6, s_ada), (B8, s_newcastle), (B9, s_kar)):
        if t < lim:
            f(m, t)
            return
    s_final(m, t)


SHADER = """void deform(inout vec3 P,inout vec3 N){}
void paint(inout vec3 col,int k,vec3 P,vec3 n,float nl,float a,float grit){
    float lit=.45+.6*nl;
    if(k==20){
      vec3 base=P.x>200.?mix(vec3(.86,.76,.52),vec3(.4,.58,.28),smoothstep(-2.,-8.,P.z)):
                (P.x<-200.?mix(vec3(.2,.19,.18),vec3(.34,.32,.28),noise(P.xz*.4)):mix(vec3(.45,.36,.26),vec3(.5,.42,.3),noise(P.xz*.5)));
      if(P.y<-.4)base=mix(vec3(.08,.22,.34),vec3(.16,.34,.46),noise(P.xz*.3));
      col=base*lit;}
    if(k==240)col=mix(vec3(.85,.45,.22),vec3(1.,.62,.32),nl)*(.6+.5*nl);
    if(k==242)col=vec3(.32,.2,.12)*lit+vec3(.15,.1,.0)*step(.5,fract(P.y*2.5));
    if(k==243)col=vec3(.95,.92,.84)*(.85+.15*nl);
    """ + VL.paint_glsl() + """
}
"""

SHOTS = [
    Shot("kanca", 0, [
        (-0.2, (301.4, 2.8, 5.2), (300.7, 2.4, 0.4), 40),
        (B1 + 0.1, (302.6, 3.2, 7.4), (300.6, 2.6, 0.0), 50, 0),
    ], light="noon", shadow=((300, 0, 0), 10), sd=0.3),
    Shot("amerika", B1, [
        (B1 - 0.1, (14.0, 6.0, 24.0), (0.0, 4.0, 6.0), 56),
        ((B1 + B2) / 2 + 0.7, (12.0, 5.0, 20.0), (-2.0, 3.6, 4.0), 54, 0),
    ], light="dawn", shadow=((0, 0, 4), 22), sd=0.3),
    Shot("dalga", (B1 + B2) / 2 + 0.6, [
        ((B1 + B2) / 2 + 0.5, (0.4, 3.0, 8.0), (0.0, 2.2, 0.0), 48),
        (B3 + 0.1, (0.3, 2.9, 6.6), (0.0, 2.3, 0.0), 44, 0),
    ], light="dawn", shadow=((0, 0, 0), 10), sd=0.3),
    Shot("saka", B3, [
        (B3 - 0.1, (3.6, 2.8, 4.6), (0.6, 2.4, 0.6), 44),
        (B4 + 0.1, (3.2, 2.8, 4.0), (0.6, 2.5, 0.6), 40, 0),
    ], light="dawn", shadow=((1, 0, 1), 8), sd=0.3),
    Shot("gonder", B4, [
        (B4 - 0.1, (9.0, 5.0, 26.0), (-2.0, 3.0, 8.0), 56),
        (B5 + 0.1, (6.0, 4.6, 24.0), (-4.0, 3.0, 8.0), 54, 0),
    ], light="noon", shadow=((-2, 0, 8), 20), sd=0.3),
    Shot("ada", B5, [
        (B5 - 0.1, (304.0, 4.0, 8.0), (301.0, 1.8, -1.6), 52),
        (B6 + 0.1, (302.0, 3.6, 7.0), (301.0, 2.0, -1.6), 48, 0),
    ], light="noon", shadow=((301, 0, -1), 12), sd=0.3),
    Shot("newcastle", B6, [
        (B6 - 0.1, (-296.0, 6.0, 12.0), (-300.0, 4.0, -8.0), 56),
        (B8 + 0.1, (-299.0, 3.2, 7.0), (-300.0, 2.4, 0.0), 48, 0),
    ], light="firtina", shadow=((-300, 0, -2), 16), sd=0.3),
    Shot("kar", B8, [
        (B8 - 0.1, (0.6, 3.4, 8.0), (0.0, 2.0, 1.0), 50),
        (B9 + 0.1, (0.4, 3.0, 6.4), (0.0, 2.2, 1.0), 44, 0),
    ], light="aksam", shadow=((0, 0, 1), 10), sd=0.3),
    Shot("final", B9, [
        (B9 - 0.1, (0.3, 2.8, 5.2), (0.0, 2.5, 1.0), 40),
        (END + 0.1, (0.3, 2.7, 4.4), (0.0, 2.5, 1.0), 36, 0),
    ], light="aksam", shadow=((0, 0, 1), 8), sd=0.3),
]

scene = Scene(length=END, fps=30, shots=SHOTS, world=world, animate=animate, cast=CAST, shader=SHADER,
              signs=("", "GREV!", ""),
              cues=[(0.1, "chime"), (B1, "wind"), (B2 + 0.6, "pass"), (B3, "click"), (B4, "chime"), (B5, "thump"),
                    (B6, "rumble"), (B7, "thump"), (B8, "chime"), (B9, "chime")])
