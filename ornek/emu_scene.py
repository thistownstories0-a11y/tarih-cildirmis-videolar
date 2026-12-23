"""Büyük Emu Savaşı, Avustralya 1932: 3 asker, 2 makineli tüfek, 10 bin mermi... ve kazanan kuşlar."""

import sys
from math import cos, pi, sin
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parents[1] / "katalog"))
import aksesuar as A  # noqa: E402
import hava  # noqa: E402
import varlik as VL  # noqa: E402
from hayvan import PAINT_GLSL, emu  # noqa: E402

from engine.animation import gesture, walk  # noqa: E402
from engine.camera import Shot  # noqa: E402
from engine.characters import CharacterSpec, pose  # noqa: E402
from engine.core import V, ease, rot, tilt  # noqa: E402
from engine.environments import terrain  # noqa: E402
from engine.scene import Scene  # noqa: E402

KH = "/home/claude/varliklar/kaykit-hex/addons/kaykit_medieval_hexagon_pack/Assets/gltf/"
NK = "/home/claude/varliklar/kenney/kenney_natureKit_2.1"


def nk(name):
    return VL.yukle(next(p for p in VL.ara(NK, name) if p.stem == name))


M = {n: nk(n) for n in ["crops_wheatStageB", "crops_wheatStageA", "tree_plateau", "tree_thin", "tree_default",
                        "plant_bush", "plant_bushLarge", "rock_tallA", "rock_largeB", "rock_smallC", "fence_simple",
                        "tent_detailedOpen", "campfire_logs", "log", "grass_large", "cactus_short"]}
M["farm"] = VL.yukle(KH + "buildings/yellow/building_home_A_yellow.gltf")
M["barn"] = VL.yukle(KH + "buildings/red/building_home_B_red.gltf")
M["mill"] = VL.yukle(KH + "buildings/yellow/building_windmill_yellow.gltf")
M["well"] = VL.yukle(KH + "buildings/neutral/building_well_blue.gltf") if Path(
    KH + "buildings/neutral/building_well_blue.gltf").exists() else VL.yukle(KH + "buildings/blue/building_well_blue.gltf")
VL.kaydet(*M.values())

# ---------------------------------------------------------------- kadro
_N = [0]


def ch(style, body, clothes, skin="#f2c8a0", hair="#4a2e1a", hat="#6b5a3a", expr="neutral"):
    _N[0] += 1
    return CharacterSpec(f"k{_N[0]}", style, skin, body, clothes, hair=hair, hat=hat, ratio=1.07,
                         band=(1.03, 1.11), expression=expr)


meredith = ch("plain", "#9c8a58", "#6e5e38", skin="#f4caa4", hair="#b8b0a0", expr="determined")
asker1 = ch("plain", "#a3905c", "#74643c", skin="#eab890", hair="#3a2414", expr="determined")
asker2 = ch("plain", "#988656", "#6a5a36", skin="#ffd8b4", hair="#c87a3a", expr="neutral")
ciftci = ch("brim", "#3e5f8a", "#e8d8b0", skin="#e2a878", hair="#3a2a1a", hat="#c8a870", expr="determined")
ciftci2 = ch("swept", "#8a3a3a", "#efe0c4", skin="#f0c49a", hair="#6b3d1f", expr="surprised")
bakan = ch("plain", "#2b2b3a", "#e8e0d0", skin="#ffd8c0", hair="#d0d0d0", expr="determined")
CAST = (meredith, asker1, asker2, ciftci, ciftci2, bakan)
SOLD = (meredith, asker1, asker2)

# ---------------------------------------------------------------- setler
FARM, YOL, PUSU, KOVAL, KAMP, TEPE = 0.0, 200.0, 400.0, 600.0, 800.0, 1000.0


def S(x0, x, z, y=0.0):
    return V(x0 + x, y, z)


def ground(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float)
    far = np.clip((-z - 60) / 40, 0, None)
    return 0.15 * np.sin(x * 0.21) * np.cos(z * 0.17) + 10 * far ** 1.6 * (0.6 + 0.4 * np.sin(x * 0.03))


def gy(x, z):
    return float(ground(x, z))


def put(m, name, x, z, yaw=0.0, boy=1.0):
    VL.koy(m, M[name], V(x, gy(x, z), z), yaw=yaw, boy=boy)


def bush_ring(m, x0, seed, n=60, zmin=-55, zmax=-8, spread=45, near=False):
    """Çalılık, okaliptüs, kaya: setin arkasını doldurur."""
    rng = np.random.default_rng(seed)
    names = ["tree_plateau", "tree_thin", "tree_default", "rock_smallC", "rock_tallA", "rock_largeB", "tree_plateau",
             "tree_thin"]
    sizes = [9, 8, 6, 0.9, 3.2, 2.4, 7, 6]
    for i in range(n):
        k = int(rng.integers(len(names)))
        x = float(rng.uniform(-spread, spread))
        z = float(rng.uniform(zmin, zmax))
        put(m, names[k], x0 + x, z, yaw=float(rng.uniform(0, 6.28)), boy=sizes[k] * float(rng.uniform(0.75, 1.3)))
    if near:
        for i in range(24):
            x = float(rng.uniform(-14, 14))
            z = float(rng.uniform(-6, 10))
            if abs(x) < 4.5:
                continue
            put(m, ["rock_smallC", "rock_largeB", "rock_smallC"][i % 3], x0 + x, z, yaw=i, boy=[0.8, 1.4, 0.6][i % 3])


def mesas(m, x0):
    """Ufukta kızıl kayalık tepeler."""
    for i, (x, w, h) in enumerate([(-90, 40, 22), (-40, 30, 16), (10, 50, 26), (70, 36, 18), (120, 44, 24)]):
        m.box(V(x0 + x, h / 2 - 2, -150 - 10 * (i % 2)), (w, h, 20), 62)
        m.box(V(x0 + x, h + 0.2 - 2, -150 - 10 * (i % 2)), (w + 3, 1.0, 23), 62)


def farm(m):
    o = FARM
    put(m, "farm", o - 9, -16, yaw=0.3, boy=9)
    put(m, "barn", o + 11, -22, yaw=-0.4, boy=10)
    put(m, "mill", o + 20, -34, boy=14)
    for x in range(-40, 41, 4):
        put(m, "fence_simple", o + x, -9.5, boy=1.3)
    rng = np.random.default_rng(3)
    for i in range(330):   # buğday tarlası
        x = float(rng.uniform(-28, 28))
        z = float(rng.uniform(-8, 12))
        put(m, "crops_wheatStageB", o + x, z, yaw=float(rng.uniform(0, 6)),
            boy=float(rng.uniform(1.1, 1.6)))
    bush_ring(m, o, 11, n=40, zmin=-60, zmax=-26)
    mesas(m, o)


def road(m):
    o = YOL
    bush_ring(m, o, 21, n=70, near=True)
    for z in range(-60, 12, 6):
        put(m, "fence_simple", o - 6.5, z, yaw=pi / 2, boy=1.3)
    mesas(m, o)


def ambush(m):
    o = PUSU
    bush_ring(m, o, 31, n=80, zmin=-70, zmax=-34)
    for x, z, n, b in [(-4.5, 1.2, "rock_largeB", 1.6), (4.6, 1.0, "rock_largeB", 1.5),
                       (-7, -2, "rock_tallA", 3.4), (7.5, -3, "tree_plateau", 9), (-9, 3.5, "tree_thin", 8)]:
        put(m, n, o + x, z, yaw=x, boy=b)
    for i in range(14):
        put(m, "rock_smallC", o - 14 + 2 * i, -6 - 2 * (i % 4), yaw=i, boy=0.8)
    mesas(m, o)


def chase_set(m):
    o = KOVAL
    for x in range(-120, 121, 5):
        put(m, "fence_simple", o + x, -14, boy=1.3)
    bush_ring(m, o, 41, n=110, zmin=-70, zmax=-18, spread=120)
    rng = np.random.default_rng(42)
    for i in range(50):
        put(m, ["rock_smallC", "rock_largeB", "rock_smallC"][i % 3], o + float(rng.uniform(-120, 120)),
            float(rng.uniform(6, 16)), boy=1.2)
    mesas(m, o)
    mesas(m, o + 160)


def camp(m):
    o = KAMP
    put(m, "tent_detailedOpen", o - 4.5, -6, yaw=0.5, boy=3.4)
    put(m, "tent_detailedOpen", o + 5, -7, yaw=-0.4, boy=3.2)
    put(m, "campfire_logs", o, -1.0, boy=0.9)
    for x, z in [(-1.8, 0.6), (2.0, 0.4)]:
        put(m, "log", o + x, z, yaw=1.5, boy=0.5)
    bush_ring(m, o, 51, n=60, zmin=-50, zmax=-12)
    # boş mermi kovanları ve kasalar
    rng = np.random.default_rng(5)
    for i in range(70):
        p = S(o, 2.8 + rng.normal(0, 0.45), 1.6 + rng.normal(0, 0.35), 0.05)
        m.rod(p, p + rot(float(rng.uniform(0, 6))) @ V(0.16, 0.02, 0), 0.035, 46, n=6)
    for i, (x, z) in enumerate([(3.6, -0.6), (4.4, -0.4), (4.0, -1.3)]):
        m.box(S(o, x, z, 0.32 + 0.0 * i), (0.8, 0.6, 0.5), 22, R=rot(0.3 * i))
    mesas(m, o)


def hill(m):
    o = TEPE
    bush_ring(m, o, 61, n=70, zmin=-60, zmax=-14)
    for x in (-9, 8, 12):
        put(m, "tree_plateau", o + x, -8 + x * 0.2, boy=10)
    mesas(m, o)


def world(m):
    xs = np.linspace(-80, 1100, 760)
    zs = np.r_[np.linspace(-200, -60, 30, endpoint=False), np.linspace(-60, 30, 120)]
    terrain(m, xs, zs, ground)
    farm(m)
    road(m)
    ambush(m)
    chase_set(m)
    camp(m)
    hill(m)


# ---------------------------------------------------------------- aksesuar & alet
_m = [None]


def dress(hh, *acc):
    head, H = hh
    for a in acc:
        a(_m[0], head, H)


def stache(c):
    return lambda m_, h, H: A.biyik(m_, h, H, color=c)


def soldier(m, t, i, p, yaw, walking=None, **kw):
    spec = SOLD[i]
    p = V(p[0], gy(p[0], p[2]), p[2])
    if walking is not None:
        hh = walk(m, t, spec, p, yaw, id=f"s{i}", **walking, **kw)
    else:
        hh = pose(m, t, spec, p, yaw=yaw, id=f"s{i}", **kw)
    dress(hh, A.avustralya)
    if i == 0:
        dress(hh, stache(13))
    elif i == 1:
        dress(hh, stache(8))
    return hh


def lewis(m, p, yaw, pitch=0.0, smoke=0.0, t=0.0):
    """Lewis makineli tüfeği: kalın soğutma namlusu, üstte tava şarjör, çatal ayak."""
    R = rot(yaw) @ tilt(-pitch)
    m.rod(p, p + R @ V(0, 0, 1.6), 0.11, 61, n=12)
    m.rod(p + R @ V(0, 0, 1.6), p + R @ V(0, 0, 2.0), 0.04, 61, n=8)
    m.ball(p + R @ V(0, 0.2, 0.35), (0.34, 0.07, 0.34), 61, R=R, n=16, m=6)
    m.rod(p, p + R @ V(0, -0.12, -0.7), 0.07, 22, n=8)
    m.box(p + R @ V(0, -0.15, -0.85), (0.12, 0.26, 0.3), 22, R=R)
    for d in (-1, 1):
        m.rod(p + R @ V(0, 0, 1.2), p + R @ V(d * 0.35, -0.85, 1.35), 0.025, 61, n=6)
    if smoke > 0.01:
        for i in range(10):
            a = ((t * 1.7 + i / 10) % 1)
            m.air.emit(p + R @ V(0.2 * sin(i * 2), 0.2 + 0.8 * a, 1.8 + 0.4 * a), 0.3 + 0.6 * a,
                       0.6 * smoke * (1 - a), 3, i)


def truck(m, t, p, yaw, bounce=0.0, gun=True):
    """1930'lar ordu kamyonu (haki), arkada tüfek."""
    R = rot(yaw)
    b = V(0, bounce * 0.12 * sin(t * 13), 0)
    rr = R @ tilt(bounce * 0.03 * sin(t * 9))
    c = p + b
    m.box(c + R @ V(0, 1.35, 1.7), (2.3, 1.3, 1.9), 66, R=rr)       # kabin
    m.box(c + R @ V(0, 2.05, 1.7), (2.4, 0.12, 2.0), 61, R=rr)
    m.box(c + R @ V(0, 1.55, 1.75 + 0.96), (1.9, 0.7, 0.05), 49, R=rr)  # cam
    m.box(c + R @ V(0, 1.0, 3.3), (1.7, 0.9, 1.6), 66, R=rr)       # motor kaputu
    m.box(c + R @ V(0, 1.0, 4.12), (1.5, 0.8, 0.06), 63, R=rr)     # ızgara
    m.box(c + R @ V(0, 0.95, -1.2), (2.5, 0.25, 4.0), 22, R=rr)    # kasa
    for d in (-1, 1):
        m.box(c + R @ V(d * 1.2, 1.3, -1.2), (0.12, 0.6, 4.0), 22, R=rr)
        m.ball(c + R @ V(d * 0.9, 1.5, 3.4), (0.4, 0.35, 0.7), 61, R=R, n=12, m=8)  # çamurluk
    m.box(c + R @ V(0, 1.3, -3.15), (2.5, 0.6, 0.12), 22, R=rr)
    for z in (3.1, -0.4, -2.4):
        for d in (-1, 1):
            m.ball(p + R @ V(d * 1.15, 0.55, z), (0.18, 0.55, 0.55), 61, R=R, n=14, m=8)
    for d in (-1, 1):
        m.ball(c + R @ V(d * 0.6, 1.15, 4.15), (0.16, 0.16, 0.06), 46, R=R, n=10, m=6)
    if gun:
        lewis(m, c + R @ V(0, 2.25, -1.2), yaw, 0.08)
        m.rod(c + R @ V(0, 1.1, -1.2), c + R @ V(0, 2.2, -1.2), 0.06, 61, n=6)


def dust(m, p, t, n=16, size=1.0, alpha=0.5):
    for i in range(n):
        a = (t * 1.2 + i / n) % 1
        m.air.emit(p + V(1.6 * sin(i * 2.4) * a, 0.3 + 1.5 * a, 1.4 * cos(i * 1.7) * a - 1.5 * a),
                   (0.5 + 1.8 * a) * size, alpha * (1 - a), 3, i)


def herd(m, t, center, yaw, n, kos, hiz, t0, spread=(16, 10), seed=0, kizgin=0.0, gaga=0.0):
    rng = np.random.default_rng(seed)
    R = rot(yaw)
    for i in range(n):
        x = float(rng.uniform(-spread[0] / 2, spread[0] / 2))
        z = float(rng.uniform(-spread[1] / 2, spread[1] / 2))
        sp = hiz * float(rng.uniform(0.85, 1.15))
        p = center + R @ V(x, 0, z + sp * (t - t0))
        p = V(p[0], gy(p[0], p[2]), p[2])
        emu(m, t, p, yaw + float(rng.uniform(-0.15, 0.15)), kos=kos, faz=float(rng.uniform(0, 6.28)),
            gaga=gaga * float(i % 2 == 0), kizgin=kizgin * float(i % 3 == 0), olcek=float(rng.uniform(0.9, 1.08)))


# ---------------------------------------------------------------- sahneler (zamanlar: words.json)
def s_kanca(m, t):
    """0-3.5: Koca bir ordu... kuşlara savaşı kaybetti!"""
    o = PUSU
    sp = 0.0 if t < 1.2 else 1.0
    soldier(m, t, 0, S(o, -1.4, 3.2), 0.15, expression="surprised", nod=0.1, lean=-0.1,
            hands=(S(o, -2.1, 3.6, 2.7), S(o, -0.7, 3.6, 2.7)))
    soldier(m, t, 1, S(o, 0.6, 3.6), -0.1, expression="surprised")
    lewis(m, S(o, -0.4, 4.6, 1.1), 0.4, 0.05, smoke=1.0, t=t)
    herd(m, t, S(o, 0, -6), 0.0, 14, 1.0, 9.0 * sp, 1.2, spread=(18, 8), seed=1)
    # öne gelip kameraya meydan okuyan emu
    k = ease(0.0, 1.6, t)
    ep = S(o, 2.9, -2.0 + 5.0 * k)
    emu(m, t, ep, 0.0, kos=1.0 - k, kizgin=1.0, boyun_don=0.15 * sin(3 * t))
    dust(m, S(o, 0, -6), t, n=14, size=1.2, alpha=0.35)


def s_ciftlik(m, t):
    """3.5-9.5: Avustralya 1932, yirmi bin emu buğdayı yiyip bitiriyor."""
    o = FARM
    herd(m, t, S(o, 0, 2), 0.3, 26, 0.0, 0.0, 0.0, spread=(40, 18), seed=2, gaga=1.0)
    for i in range(8):   # uzakta, tarlaya dalan ikinci sürü
        x = -30 + 7 * i
        emu(m, t, V(o + x + 4 * (t - 3.5), gy(o + x, -6), -6 - (i % 3)), 1.2, kos=1.0, faz=i)
    cp = S(o, -4.5, 7.0)
    shake = gesture(t, 7.3, 9.4)
    hh = pose(m, t, ciftci, V(cp[0], gy(cp[0], cp[2]), cp[2]), yaw=0.4, expression="determined" if t < 7 else "surprised",
              hands=(None, cp + V(0.6, 2.3 + 0.8 * shake + 0.2 * sin(12 * t) * shake, 0.3)), nod=-0.05, id="ciftci")
    dress(hh, lambda m_, h, H: A.sakal(m_, h, H, color=22, long=0.25))
    wp = S(o, -7.0, 5.0)
    pose(m, t, ciftci2, V(wp[0], gy(wp[0], wp[2]), wp[2]), yaw=0.6, expression="surprised",
         hands=(wp + V(-0.5, 2.6, 0.5), wp + V(0.5, 2.6, 0.5)), id="ciftci2")


def s_cozum(m, t):
    """9.5-12.2: Hükümetin çözümü? Makineli tüfek!"""
    o = YOL
    p = S(o, 0, 2)
    bang = ease(10.95, 11.2, t)
    soldier(m, t, 0, p, 0.0, expression="smile" if t > 11 else "determined", nod=-0.05,
            hands=(p + V(-0.5, 1.6 + 0.6 * bang, 0.9), p + V(0.6, 1.6, 0.9)))
    lewis(m, p + V(0, 1.75 + 0.6 * bang, 1.0), -0.9, 0.1 + 0.2 * bang)
    for i, x in enumerate((-2.6, 2.6)):
        soldier(m, t, 1 + i, S(o, x, 0.6), 0.25 * (1 if x < 0 else -1), expression="smile" if t > 11 else "neutral",
                hands=(None, S(o, x + 0.45 * (1 if x < 0 else -1), 0.6 + 0.3, 2.9)) if t > 11.2 else None)
    for i in range(3):
        m.box(S(o, -3.5 + 3.5 * i, -2.0, 0.35), (1.0, 0.7, 0.6), 22, R=rot(0.2 * i))


def s_yola(m, t):
    """12.2-16.9: Üç asker, iki tüfek, on bin mermi, yola çıkıyorlar."""
    o = YOL
    go = ease(14.8, 16.9, t)
    tp = S(o, 0.5, -4.0 - 22 * go ** 1.6)
    truck(m, t, V(tp[0], gy(tp[0], tp[2]), tp[2]), pi, bounce=go)
    for i in range(3):
        if t < 14.8:
            p = S(o, -2.5 + 2.5 * i, 2.8)
            carry = i == 2
            soldier(m, t, i, p, pi * 0.0 + 0.2 * (i - 1), expression="determined",
                    hands=(p + V(-0.45, 1.8, 0.6), p + V(0.45, 1.8, 0.6)) if carry else
                    (None, p + V(0.45, 2.9, 0.3)) if i == 0 else None)
            if carry:
                m.box(p + V(0, 2.0, 0.75), (1.0, 0.6, 0.5), 22)
        else:
            q = tp + rot(pi) @ V(-0.6 + 0.6 * i, 1.05, -1.6 + 0.9 * i)
            soldier(m, t, i, q, pi, expression="smile")
    lewis(m, S(o, 2.8, 0.2, 0.9), 0.6, 0.1) if t < 14.8 else None
    for i in range(4):
        m.box(S(o, 3.0 + 0.0 * i, -1.6 - 0.7 * i, 0.35) if t < 14.8 else tp + rot(pi) @ V(0.8, 1.4, -0.3 - 0.7 * i),
              (1.0, 0.6, 0.55), 22)
    if go > 0.05:
        dust(m, tp + rot(pi) @ V(0, 0, -3.5), t, n=18, size=1.4, alpha=0.5 * go)


def s_pusu(m, t):
    """16.9-21.9: bin kuşluk sürüye pusu... silah tutukluk yapıyor!"""
    o = PUSU
    jam = t > 20.4
    scat = ease(20.6, 22.6, t)
    gp = S(o, 0.0, 2.2, 0.75)
    lewis(m, gp, pi, 0.06, smoke=1.0 if jam else 0.0, t=t)
    soldier(m, t, 0, S(o, 0.0, 3.6), pi, expression="surprised" if jam else "determined", lean=0.25, nod=0.15,
            hands=(gp + V(-0.35, 0.2, 0.9), gp + V(0.35, 0.1, 0.6)))
    soldier(m, t, 1, S(o, -2.0, 3.3), pi - 0.3, expression="surprised" if jam else "squint", lean=0.2)
    soldier(m, t, 2, S(o, 2.1, 3.4), pi + 0.3, expression="surprised" if jam else "determined",
            hands=(None, S(o, 2.4, 3.0, 3.3)) if jam else None)
    # yavaşça yaklaşan dev sürü; tutuklukta dört bir yana dağılıyor
    rng = np.random.default_rng(7)
    for i in range(46):
        x = float(rng.uniform(-22, 22))
        z = float(rng.uniform(-38, -12))
        f = float(rng.uniform(0, 6.28))
        z += 0.9 * min(t - 16.9, 3.5)
        side = 1 if x > 0 else -1
        p = S(o, x + side * 8 * scat, z - 3 * scat)
        emu(m, t, V(p[0], gy(p[0], p[2]), p[2]), (pi / 2 * side * scat) + 0.0, kos=0.4 + 0.6 * scat, faz=f,
            gaga=0.0 if scat > 0.1 else float(i % 4 == 0), olcek=float(rng.uniform(0.9, 1.08)))
    if scat > 0.05:
        dust(m, S(o, 0, -22), t, n=20, size=2.0, alpha=0.4 * scat)


def s_kovala(m, t):
    """21.9-26.1: tüfek kamyonda, emular kamyondan hızlı."""
    o = KOVAL
    x = -30 + 11.0 * (t - 21.9)
    tp = V(o + x, gy(o + x, -2), -2.0)
    truck(m, t, tp, pi / 2, bounce=1.0)
    soldier(m, t, 0, tp + rot(pi / 2) @ V(0, 1.05, -1.9), pi / 2, expression="surprised")
    soldier(m, t, 1, tp + rot(pi / 2) @ V(0.4, 1.05, 2.0), pi / 2, expression="determined")
    for i in range(12):
        ex = -26 + 16.5 * (t - 21.9) + 3.2 * (i % 4) - 1.2 * (i // 4)
        ez = -6.5 - 2.4 * (i // 4) + 0.6 * sin(i * 3)
        look = 0.9 if (i == 1 and t > 24.0) else 0.0
        emu(m, t, V(o + ex, gy(o + ex, ez), ez), pi / 2, kos=1.0, faz=i * 1.3, boyun_don=look, kizgin=float(i == 1))
    dust(m, tp + rot(pi / 2) @ V(0, 0, -3.5), t, n=16, size=1.5, alpha=0.5)
    dust(m, V(o - 22 + 16.5 * (t - 21.9), 0, -9), t, n=14, size=1.6, alpha=0.3)


def s_kamp(m, t):
    """26.1-29.5: bir haftada iki bin beş yüz mermi."""
    o = KAMP
    for i, (x, z, yw) in enumerate([(-1.8, 0.6, 0.9), (2.0, 0.4, -0.9), (0.3, -3.0, 0.0)]):
        soldier(m, t, i, S(o, x, z), yw, expression="sad",
                nod=-0.25 + 0.05 * sin(t + i), lean=0.12)
    for i in range(5):
        fl = 0.55 + 0.25 * abs(sin(9 * t + i * 1.7))
        m.ball(S(o, 0.25 * sin(i * 2.2), -1.0, 0.45 + 0.3 * fl), (0.22, fl, 0.22), 60, R=tilt(0.15 * sin(5 * t + i)), n=10, m=8)
    for i in range(8):
        a = (t * 0.8 + i / 8) % 1
        m.air.emit(S(o, 0.2 * sin(i), -1.0, 1.2 + 3 * a), 0.4 + 0.8 * a, 0.35 * (1 - a), 3, i)
    # çalılıkta parlayan emu gözleri
    for i, x in enumerate((-6, -2.5, 3.5, 7)):
        emu(m, t, S(o, x, -10 - (i % 2)), 0.0, kos=0.0, kizgin=1.0, faz=i)


def s_tank(m, t):
    """29.5-32.8: komutan itiraf etti: bu kuşlar tank gibi!"""
    o = PUSU
    k = ease(31.0, 32.6, t)
    soldier(m, t, 0, S(o, -1.6, 6.0), 0.3 + 0.0 * k, expression="surprised" if t > 30.9 else "determined",
            hands=(S(o, -1.9, 6.6, 3.1), S(o, -1.3, 6.6, 3.1)) if t < 30.9 else None, nod=-0.05 + 0.1 * k)
    if t < 30.9:
        m.rod(S(o, -1.95, 6.65, 3.05), S(o, -1.95, 7.0, 3.05), 0.07, 61, n=8)   # dürbün
        m.rod(S(o, -1.25, 6.65, 3.05), S(o, -1.25, 7.0, 3.05), 0.07, 61, n=8)
    # tank düzeninde ilerleyen emu hattı
    for i in range(9):
        x = -8 + 2.0 * i
        z = -9 + 2.4 * (t - 29.5) - 1.5 * abs(i - 4)
        emu(m, t, S(o, x, z, 0), 0.0, kos=0.6, faz=i * 0.7, kizgin=1.0, olcek=1.1 if i == 4 else 1.0)
    dust(m, S(o, 0, -10 + 2.4 * (t - 29.5)), t, n=22, size=2.0, alpha=0.45)


def s_cekil(m, t):
    """32.8-34.6: sonunda ordu geri çekildi."""
    o = KOVAL
    x = 6 - 7.0 * (t - 32.8)
    tp = V(o + x + 60, gy(o + x + 60, 3), 3.0)
    truck(m, t, tp, -pi / 2, bounce=0.6)
    for i in range(3):
        soldier(m, t, i, tp + rot(-pi / 2) @ V(-0.6 + 0.6 * i, 1.05, -1.7 + 0.9 * i), pi / 2, expression="sad", nod=-0.25)
    dust(m, tp + rot(-pi / 2) @ V(0, 0, -3.5), t, n=14, size=1.2, alpha=0.4)
    for i in range(7):
        emu(m, t, V(o + 60 + 4 - 2.6 * i, gy(o + 64 - 2.6 * i, -6), -6 - (i % 2)), -0.4, kos=0.0, kizgin=1.0, faz=i)


def s_final(m, t):
    """34.6-36.5: sence bu savaşı kim kazandı? Tepede askerin şapkasını takmış emu."""
    o = TEPE
    head = emu(m, t, S(o, 0, -2), 0.0, kos=0.0, kizgin=0.6, boyun_don=0.25 * sin(1.5 * t))
    A.avustralya(m, head + V(0, -0.22, 0), rot(0.25 * sin(1.5 * t)) @ tilt(-0.1))
    for i, x in enumerate((-3.4, 3.2, -6.0, 6.2, -1.6, 1.9)):
        emu(m, t, S(o, x, -4.5 - (i // 2) * 2.2), 0.0, kos=0.0, faz=i, kizgin=0.4)


def animate(m, t):
    _m[0] = m
    m.uniforms.update(flash=0.0, burst=V(0, -50, 0))
    for lim, f in ((3.5, s_kanca), (9.5, s_ciftlik), (12.2, s_cozum), (16.9, s_yola), (21.9, s_pusu),
                   (26.1, s_kovala), (29.5, s_kamp), (32.8, s_tank), (34.6, s_cekil)):
        if t < lim:
            f(m, t)
            return
    s_final(m, t)


SHADER = """void deform(inout vec3 P,inout vec3 N){}
void paint(inout vec3 col,int k,vec3 P,vec3 n,float nl,float a,float grit){
    float lit=.45+.6*nl;
    if(k==20){
        vec3 red=mix(vec3(.72,.36,.18),vec3(.86,.52,.28),noise(P.xz*.25));
        red*=.88+.12*noise(P.xz*3.);
        vec3 base=red;
        if(P.x>-30.&&P.x<30.&&P.z>-9.&&P.z<13.)
            base=mix(vec3(.86,.68,.3),vec3(.95,.8,.42),noise(P.xz*.6))*(.85+.15*step(.5,fract(P.z*1.4)));
        if(abs(P.x-200.)<3.&&P.z>-60.)base=mix(base,vec3(.62,.32,.18),.7);
        if(P.z<-60.)base=mix(red,vec3(.6,.42,.24),.4);
        col=base*lit;
    }
    if(k==62)col=mix(vec3(.66,.3,.16),vec3(.8,.42,.22),step(.5,fract(P.y*.35)))*(.55+.5*nl);
    if(k==61)col=vec3(.14,.14,.13)*lit+.03*grit;
    if(k==60)col=mix(vec3(1.,.45,.08),vec3(1.,.85,.3),clamp(P.y-0.6,0.,1.))*1.5;
    if(k==66)col=vec3(.5,.48,.3)*lit+.03*grit;
    """ + PAINT_GLSL + VL.paint_glsl() + """
}
"""


def tracking(t):
    x = -30 + 11.0 * (t - 21.9)
    return (t, (KOVAL + x + 3.0, 2.4, 9.5), (KOVAL + x + 3.5, 2.2, -4.0), 52)


SHOTS = [
    Shot("kanca", 0, [
        (-0.2, (PUSU + 1.4, 2.6, 10.5), (PUSU + 0.6, 2.9, 1.0), 40),
        (1.6, (PUSU + 1.6, 2.0, 12.0), (PUSU + 0.4, 3.4, -2.0), 50, -2),
        (3.6, (PUSU + 2.4, 3.2, 13.5), (PUSU + 0.0, 3.0, -4.0), 56, 1),
    ], light="col", shadow=((PUSU, 0, -2), 20), sd=0.3, rush=((1.15, 1.35),)),
    Shot("ciftlik", 3.5, [
        (3.3, (FARM + 2.0, 9.0, 22.0), (FARM, 2.0, -6.0), 54, 0),
        (6.5, (FARM - 1.0, 5.2, 15.0), (FARM - 1.5, 2.0, 0.0), 50, -1),
        (9.6, (FARM - 2.4, 3.2, 12.0), (FARM - 4.8, 2.9, 6.5), 40, 1),
    ], light="col", shadow=((FARM, 0, 0), 26), sd=0.3),
    Shot("cozum", 9.5, [
        (9.3, (YOL + 2.0, 3.4, 9.5), (YOL, 2.6, 1.0), 46),
        (10.9, (YOL + 1.4, 3.0, 7.5), (YOL, 3.0, 2.0), 40, 0),
        (12.3, (YOL + 0.6, 3.6, 6.2), (YOL, 3.4, 2.0), 34, -2),
    ], light="dawn", shadow=((YOL, 0, 1), 12), sd=0.3, rush=((10.9, 11.1),)),
    Shot("yola", 12.2, [
        (12.0, (YOL - 6.0, 3.0, 12.0), (YOL + 0.5, 2.4, 0.0), 54),
        (14.7, (YOL - 4.5, 3.4, 10.0), (YOL + 0.5, 2.4, -2.0), 52, 1),
        (17.0, (YOL + 4.5, 4.4, 6.0), (YOL + 0.5, 2.0, -26.0), 50, 0),
    ], light="dawn", shadow=((YOL, 0, -6), 24), sd=0.3),
    Shot("pusu", 16.9, [
        (16.7, (PUSU + 1.0, 7.0, 10.5), (PUSU + 0.0, 1.0, -22.0), 54),
        (19.2, (PUSU + 0.9, 6.2, 9.0), (PUSU + 0.0, 1.4, -16.0), 48, 0),
        (20.6, (PUSU + 0.8, 5.6, 8.0), (PUSU + 0.0, 1.6, -14.0), 44, 0),
    ], light="col", shadow=((PUSU, 0, -6), 24), sd=0.3),
    Shot("tutukluk", 20.45, [
        (20.3, (PUSU + 1.4, 2.7, -1.6), (PUSU + 0.0, 2.6, 3.6), 48, 2),
        (21.4, (PUSU + 1.1, 2.8, -1.9), (PUSU + 0.0, 2.6, 3.6), 50, 0),
    ], light="col", shadow=((PUSU, 0, -6), 24), sd=0.3),
    Shot("dagil", 21.25, [
        (21.1, (PUSU + 1.0, 8.0, 12.0), (PUSU + 0.0, 1.0, -16.0), 58),
        (22.0, (PUSU + 1.2, 9.0, 13.0), (PUSU + 0.0, 1.0, -16.0), 62, 0),
    ], light="col", shadow=((PUSU, 0, -10), 30), sd=0.3),
    Shot("kovala", 21.9, [tracking(21.7), tracking(23.9), tracking(26.2)], light="col",
         shadow=((KOVAL, 0, -4), 40), sd=0.3),
    Shot("kamp", 26.1, [
        (25.9, (KAMP + 0.0, 4.2, 9.0), (KAMP, 1.6, -1.0), 50),
        (29.6, (KAMP + 0.5, 2.6, 6.0), (KAMP + 0.6, 1.8, 0.0), 42, 0),
    ], light="night", shadow=((KAMP, 0, -1), 12), sd=0.36),
    Shot("tank", 29.5, [
        (29.3, (PUSU - 4.5, 3.4, 12.0), (PUSU - 1.4, 3.0, 5.0), 44),
        (31.1, (PUSU - 3.0, 3.2, 10.6), (PUSU - 1.4, 3.0, 5.5), 38, 0),
    ], light="firtina", shadow=((PUSU, 0, -4), 20), sd=0.3),
    Shot("tank2", 30.95, [
        (30.8, (PUSU + 0.5, 1.0, 4.0), (PUSU + 0.0, 2.6, -6.0), 54, -2),
        (32.9, (PUSU + 0.3, 0.9, 2.6), (PUSU + 0.0, 2.8, -4.0), 58, 0),
    ], light="firtina", shadow=((PUSU, 0, -4), 20), sd=0.3),
    Shot("cekil", 32.8, [
        (32.6, (KOVAL + 60.0, 3.0, 14.0), (KOVAL + 60.0, 2.4, 0.0), 54),
        (34.7, (KOVAL + 58.0, 3.6, 15.0), (KOVAL + 56.0, 2.4, 0.0), 54, 0),
    ], light="aksam", shadow=((KOVAL + 60, 0, 0), 24), sd=0.3),
    Shot("final", 34.6, [
        (34.4, (TEPE + 0.4, 2.6, 4.2), (TEPE + 0.0, 3.0, -2.0), 40),
        (36.8, (TEPE + 0.6, 3.6, 9.0), (TEPE + 0.0, 3.4, -4.0), 54, 1),
    ], light="aksam", shadow=((TEPE, 0, -3), 14), sd=0.3),
]

scene = Scene(
    length=36.8,
    fps=30,
    shots=SHOTS,
    world=world,
    animate=animate,
    cast=CAST,
    shader=SHADER,
    cues=[(0.1, "chime"), (1.2, "rumble"), (3.5, "wind"), (10.95, "thump"), (11.0, "chime"), (14.8, "rumble"),
          (17.0, "wind"), (20.45, "click"), (20.6, "crack"), (20.8, "rumble"), (21.9, "rumble"), (24.3, "pass"),
          (26.1, "wind"), (29.5, "thump"), (31.0, "rumble"), (32.8, "rumble"), (34.6, "chime")],
)
