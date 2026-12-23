"""Domuz Savaşı, San Juan Adası 1859: bir domuz yüzünden ABD ve İngiltere savaşın eşiğine gelir."""

import sys
from math import cos, pi, sin
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parents[1] / "katalog"))
import aksesuar as A  # noqa: E402
import hava  # noqa: E402
import varlik as VL  # noqa: E402
from hayvan import PAINT_GLSL, domuz  # noqa: E402

from engine.animation import gesture, walk  # noqa: E402
from engine.camera import Shot  # noqa: E402
from engine.characters import CharacterSpec, pose  # noqa: E402
from engine.core import V, ease, roll, rot, tilt  # noqa: E402
from engine.environments import terrain  # noqa: E402
from engine.scene import Scene  # noqa: E402

KH = "/home/claude/varliklar/kaykit-hex/addons/kaykit_medieval_hexagon_pack/Assets/gltf/"
NK = "/home/claude/varliklar/kenney/kenney_natureKit_2.1"
PK = "/home/claude/varliklar/kenney/kenney_piratekit_1.1/Models/glTF format/"


def nk(name):
    return VL.yukle(next(p for p in VL.ara(NK, name) if p.stem == name))


M = {n: nk(n) for n in ["tree_pineTallA_detailed", "tree_pineTallB_detailed", "tree_pineRoundC", "tree_pineDefaultA",
                        "rock_largeB", "rock_smallC", "fence_simple", "tent_detailedOpen", "tent_detailedClosed",
                        "log_stack", "crops_dirtRow", "crop_turnip", "campfire_logs", "stone_tallA"]}
for n in ["ship_light", "ship_dark", "cannon", "cannonMobile", "boat_small"]:
    M[n] = VL.yukle(PK + n + ".gltf")
M["home"] = VL.yukle(KH + "buildings/blue/building_home_A_blue.gltf")
M["store"] = VL.yukle(KH + "buildings/red/building_tavern_red.gltf")
M["barn"] = VL.yukle(KH + "buildings/yellow/building_home_B_yellow.gltf")
VL.kaydet(*M.values())

# ---------------------------------------------------------------- kadro
_N = [0]


def ch(style, body, clothes, skin="#f2c8a0", hair="#4a2e1a", hat="#3a2a1a", expr="neutral"):
    _N[0] += 1
    return CharacterSpec(f"k{_N[0]}", style, skin, body, clothes, hair=hair, hat=hat, ratio=1.07,
                         band=(1.03, 1.11), expression=expr)


ciftci = ch("plain", "#7a5a3a", "#d8c8a0", skin="#eab890", hair="#8a5a2a", hat="#6b4a2a", expr="determined")
mudur = ch("plain", "#2a2a36", "#e8e0d0", skin="#ffd8c0", hair="#c8c8c8", expr="determined")
amiral = ch("plain", "#1a2350", "#e8e0d0", skin="#ffdcc4", hair="#e0e0e0", expr="neutral")
US = [ch("plain", "#22305e", "#9ab0d0", skin=s, hair=h) for s, h in
      [("#f2c8a0", "#3a2414"), ("#ffd9b0", "#c9a060"), ("#e0a878", "#2a1a12"), ("#ffdcc0", "#8a5a2a")]]
UK = [ch("plain", "#c4202a", "#f0ece0", skin=s, hair=h) for s, h in
      [("#ffd9b0", "#6b3d1f"), ("#f6c99c", "#2a1a12"), ("#ffe0c4", "#c87a3a"), ("#eab88e", "#3a2414")]]
CAST = (ciftci, mudur, amiral, *US, *UK)

# ---------------------------------------------------------------- setler (hepsi deniz kıyısında)
ADA, CIFT, GEMI, KAMP, CENNET = 0.0, 200.0, 400.0, 600.0, 800.0
SEA_Z = -16.0
WATER = -0.55


def ground(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float)
    hills = 0.25 * np.sin(x * 0.17) * np.cos(z * 0.21) + 2.2 * np.clip((z - 8) / 12, 0, None) ** 1.3
    shore = np.clip((SEA_Z - z) / 5, 0, 1)
    far_isl = 9 * np.clip((-z - 120) / 30, 0, 1) ** 1.5 * (0.5 + 0.5 * np.sin(x * 0.02 + 1))
    return hills * (1 - shore) - 1.6 * shore + far_isl


def gy(x, z):
    return float(ground(x, z))


def put(m, name, x, z, yaw=0.0, boy=1.0, y=None):
    VL.koy(m, M[name], V(x, gy(x, z) if y is None else y, z), yaw=yaw, boy=boy)


def forest(m, x0, seed, n=70, zmin=-12, zmax=8, spread=50, keep=7.0):
    rng = np.random.default_rng(seed)
    names = ["tree_pineTallA_detailed", "tree_pineTallB_detailed", "tree_pineRoundC", "tree_pineDefaultA"]
    for i in range(n):
        x = float(rng.uniform(-spread, spread))
        z = float(rng.uniform(zmin, zmax))
        if abs(x) < keep and z < 14:
            continue
        put(m, names[i % 4], x0 + x, z, yaw=float(rng.uniform(0, 6)), boy=float(rng.uniform(7, 13)))


def flag(m, p, kind, t):
    """Direk + dalgalanan bayrak: 'us' (çizgili, mavi köşe) ya da 'uk' (mavi, kırmızı-beyaz haç)."""
    m.rod(p, p + V(0, 9, 0), 0.08, 22, n=8)
    w = lambda u: 0.15 * sin(4 * t - 2.5 * u)
    for i in range(10):
        u = i / 10
        c = p + V(0.25 + 2.6 * u, 7.6, w(u))
        if kind == "us":
            for j in range(7):
                m.box(c + V(0, 0.95 - 0.27 * j, 0), (0.27, 0.27, 0.05), 32 if j % 2 == 0 else 13)
            if u < 0.4:
                m.box(c + V(0, 0.55, 0.01), (0.27, 0.8, 0.06), 35)
        else:
            m.box(c + V(0, 0.15, 0), (0.27, 1.9, 0.05), 35)
            if 0.35 < u < 0.55:
                m.box(c + V(0, 0.15, 0.01), (0.27, 1.9, 0.06), 13)
                m.box(c + V(0, 0.15, 0.02), (0.27, 1.9, 0.07), 32) if 0.4 < u < 0.5 else None
            m.box(c + V(0, 0.15, 0.01), (0.27, 0.45, 0.06), 13)
            m.box(c + V(0, 0.15, 0.02), (0.27, 0.22, 0.07), 32)


def coast(m):
    o = ADA
    forest(m, o, 1, n=90, keep=16)
    for x, yaw in [(-14, 0.4), (14, -0.4)]:
        put(m, "cannonMobile", o + x * 0.55, -6, yaw=pi * 0 + yaw + (pi if x > 0 else 0) * 0, boy=1.6)
    put(m, "tent_detailedOpen", o - 16, 2, yaw=0.5, boy=3.4)
    put(m, "tent_detailedClosed", o + 17, 1, yaw=-0.5, boy=3.4)
    for i, x in enumerate((-30, 0, 30)):
        put(m, "ship_light" if i != 1 else "ship_dark", o + x, -46 - 6 * (i % 2), yaw=pi / 2, boy=16, y=WATER - 0.9)
    put(m, "boat_small", o + 6, -22, yaw=0.6, boy=1.4, y=WATER - 0.3)


def farm(m):
    o = CIFT
    forest(m, o, 2, n=80, keep=14)
    rng = np.random.default_rng(12)
    for i, x in enumerate(np.arange(-34, 35, 3.2)):   # çiftliğin arkasında çam sırası
        put(m, ["tree_pineTallA_detailed", "tree_pineTallB_detailed", "tree_pineRoundC"][i % 3],
            o + float(x) + float(rng.uniform(-1, 1)), -12.5 + float(rng.uniform(-1.5, 1.5)), yaw=i,
            boy=float(rng.uniform(8, 13)))
    put(m, "home", o - 9, -4, yaw=0.3, boy=6)
    put(m, "store", o + 12, -6, yaw=-0.5, boy=9)
    m.box(V(o + 9.5, 6.0, -1.6), (0.2, 1.1, 5.8), 37, R=rot(pi / 2 - 0.25))     # HUDSON'S BAY Co.
    put(m, "barn", o - 17, 6, yaw=0.9, boy=6)

    for i in range(6):   # patates tarlası
        for j in range(5):
            put(m, "crop_turnip", o - 3 + 1.4 * j, 3.5 + 1.1 * i, yaw=i + j, boy=0.7)
    for x in range(-8, 9, 3):
        put(m, "fence_simple", o + x, 9.5, boy=1.2)


def deck(m):
    o = GEMI
    forest(m, o, 3, n=50, zmin=-4, zmax=8, keep=12)
    put(m, "ship_dark", o + 2, -26, yaw=pi / 2 + 0.3, boy=22, y=WATER - 1.2)
    put(m, "ship_light", o - 30, -48, yaw=pi / 2, boy=16, y=WATER - 0.9)
    for z in range(-15, 2, 2):   # iskele
        m.box(V(o, 0.25 + max(0.0, gy(o, z)), z), (3.2, 0.25, 1.8), 22)


def camps(m):
    o = KAMP
    forest(m, o, 4, n=80, keep=18)
    for i, (x, z) in enumerate([(-12, -4), (-8, -7), (-15, 2), (12, -4), (8, -7), (15, 2)]):
        put(m, "tent_detailedOpen" if i % 2 else "tent_detailedClosed", o + x, z, yaw=(0.4 if x < 0 else -0.4), boy=3.2)
    put(m, "ship_light", o + 20, -44, yaw=pi / 2, boy=14, y=WATER - 0.9)


def world(m):
    xs = np.linspace(-80, 900, 640)
    zs = np.r_[np.linspace(-180, -40, 20, endpoint=False), np.linspace(-40, 40, 130)]
    terrain(m, xs, zs, ground)
    coast(m)
    farm(m)
    deck(m)
    camps(m)
    forest(m, CENNET, 5, n=60, keep=10)


# ---------------------------------------------------------------- yardımcılar
_m = [None]


def dress(hh, *acc):
    head, H = hh
    for a in acc:
        a(_m[0], head, H)


def stache(c):
    return lambda m_, h, H: A.biyik(m_, h, H, color=c)


def G(p):
    return V(p[0], gy(p[0], p[2]), p[2])


def musket(m, a, b):
    m.rod(a, b, 0.045, 22, n=6)
    m.rod(a + (b - a) * 0.45, b + (b - a) * 0.15, 0.03, 61, n=6)


def us_sold(m, t, i, p, yaw, rifle=True, **kw):
    p = G(p)
    hh = pose(m, t, US[i % 4], p, yaw=yaw, id=f"us{i}", **kw)
    dress(hh, A.kepi)
    if i % 2:
        dress(hh, lambda m_, h, H: A.sakal(m_, h, H, color=8, long=0.15))
    if rifle and "hands" not in kw:
        R = rot(yaw)
        musket(m, p + R @ V(0.45, 0.3, 0.2), p + R @ V(0.5, 3.6, 0.25))
    return hh


def uk_sold(m, t, i, p, yaw, rifle=True, **kw):
    p = G(p)
    hh = pose(m, t, UK[i % 4], p, yaw=yaw, id=f"uk{i}", **kw)
    dress(hh, A.shako)
    if i % 2 == 0:
        dress(hh, stache(22))
    if rifle and "hands" not in kw:
        R = rot(yaw)
        musket(m, p + R @ V(0.45, 0.3, 0.2), p + R @ V(0.5, 3.6, 0.25))
    return hh


def farmer(m, t, p, yaw, **kw):
    hh = pose(m, t, ciftci, G(p), yaw=yaw, id="ciftci", **kw)
    dress(hh, lambda m_, h, H: A.sakal(m_, h, H, color=22, long=0.35), A.kovboy)
    return hh


def manager(m, t, p, yaw, **kw):
    hh = pose(m, t, mudur, G(p), yaw=yaw, id="mudur", **kw)
    dress(hh, A.silindir, stache(13))
    return hh


def admiral(m, t, p, yaw, **kw):
    hh = pose(m, t, amiral, G(p), yaw=yaw, id="amiral", **kw)
    dress(hh, A.bikorn, stache(13), lambda m_, h, H: A.sakal(m_, h, H, color=13, long=0.2))
    R = rot(yaw)
    for d in (-1, 1):   # apolet
        m.ball(G(p) + R @ V(d * 0.62, 2.35, 0), (0.25, 0.08, 0.2), 46, R=R, n=10, m=6)
    return hh


def board(m, p, yaw, k):
    m.box(p, (1.4, 0.9, 0.06), k, R=rot(yaw))


def puff(m, p, t, t0, n=14, size=1.0):
    if t0 <= t < t0 + 1.3:
        a = (t - t0) / 1.3
        for i in range(n):
            ang = i * 2.4
            m.air.emit(p + V(0.9 * a * cos(ang), 0.5 * a * sin(i), 0.9 * a * sin(ang)), (0.3 + 1.2 * a) * size,
                       0.8 * (1 - a), 3, i)


# ---------------------------------------------------------------- sahneler
def s_kanca(m, t):
    """0-3.9: iki ordu karşı karşıya, ortada şaşkın bir domuz."""
    o = ADA
    domuz(m, t, G(V(o, 0, 2.0)), 0.25 * sin(2.2 * t), sok=0.8, kok=0.0)
    for i in range(6):
        us_sold(m, t, i, V(o - 2.2 - 0.9 * (i % 3), 0, -1.0 - 1.8 * (i // 3) - 0.6 * (i % 3)), 0.9, expression="determined")
        uk_sold(m, t, i, V(o + 2.2 + 0.9 * (i % 3), 0, -1.0 - 1.8 * (i // 3) - 0.6 * (i % 3)), -0.9, expression="determined")
    flag(m, G(V(o - 5.5, 0, -6)), "us", t)
    flag(m, G(V(o + 3.0, 0, -6)), "uk", t)


def s_ada(m, t):
    """3.9-7.06: 1859, San Juan Adası."""
    o = CIFT
    domuz(m, t, G(V(o + 2 - 0.6 * (t - 3.9), 0, 5.0)), -0.8, kos=0.6)


def s_vurus(m, t):
    """7.06-10.72: çiftçi patatesleri yiyen domuzu vuruyor."""
    o = CIFT
    pp = V(o - 0.2, 0, 5.5)
    shot = t > 9.75
    domuz(m, t, G(pp), 0.4, kok=0.0 if shot else 1.0, sok=2.0 if t > 10.0 else (0.8 if shot else 0.0))
    fp = V(o - 4.2, 0, 9.2)
    aim = ease(8.4, 9.2, t)
    R = rot(2.4)
    gun_a = G(fp) + R @ V(0.3, 2.3, 0.3)
    gun_b = gun_a + R @ V(0.0, -0.15 * aim + 0.9 * (1 - aim), 1.7)
    farmer(m, t, fp, 2.4, expression="determined" if t < 9.75 else "surprised",
           hands=(gun_a + R @ V(0, 0, 0.9), gun_a + R @ V(0, -0.1, 0.1)))
    musket(m, gun_a - R @ V(0, 0.05, 0.4), gun_b)
    puff(m, gun_b, t, 9.75, size=0.8)


def s_sahip(m, t):
    """10.72-13.11: ama domuz bir İngiliz şirketine ait!"""
    o = CIFT
    mp = V(o + 8.0, 0, 2.0)
    pt = gesture(t, 11.2, 13.1)
    manager(m, t, mp, -0.9, expression="surprised" if t < 11.6 else "determined",
            hands=(None, G(mp) + rot(-0.9) @ V(0.5, 2.4 + 0.6 * pt, 0.6 + 0.5 * pt)), nod=0.05 * sin(6 * t))
    domuz(m, t, G(V(o + 4.0, 0, 3.6)), 0.4, sok=2.0)


def s_pazarlik(m, t):
    """13.11-17.28: 10 dolar mı, 100 dolar mı?"""
    o = CIFT
    fp, mp = V(o - 1.15, 0, 3.0), V(o + 1.15, 0, 3.0)
    up1 = ease(13.2, 13.7, t)
    up2 = ease(15.1, 15.6, t)
    farmer(m, t, fp, 0.55, expression="smile" if t < 15.1 else "surprised",
           hands=(G(fp) + rot(0.55) @ V(-0.4, 2.0 + 0.8 * up1, 0.7), G(fp) + rot(0.55) @ V(0.4, 2.0 + 0.8 * up1, 0.7)))
    board(m, G(fp) + rot(0.55) @ V(0, 2.4 + 0.8 * up1, 0.75), 0.55, 50)
    manager(m, t, mp, -0.55, expression="determined" if t < 15.1 else "squint",
            hands=(G(mp) + rot(-0.55) @ V(-0.4, 2.0 + 0.8 * up2, 0.7), G(mp) + rot(-0.55) @ V(0.4, 2.0 + 0.8 * up2, 0.7)))
    board(m, G(mp) + rot(-0.55) @ V(0, 2.4 + 0.8 * up2, 0.75), -0.55, 51)
    domuz(m, t, G(V(o, 0, 0.8)), 0.0, sok=2.0)


def s_cikarma(m, t):
    """17.28-20.46: iş büyüyor, Amerika adaya asker çıkarıyor."""
    o = ADA
    for i in range(10):
        st, cad = 0.7, 2.0
        start = V(o - 9 + 1.5 * (i % 2), 0, -14 - 2.2 * (i // 2))
        p = start + V(0, 0, st * cad * (t - 17.28))
        p = G(p)
        hh = walk(m, t, US[i % 4], p - V(0, 0, st * cad * t), 0.0, stride=st, cadence=cad, id=f"us{i}",
                  expression="determined")
        dress(hh, A.kepi)
    flag(m, G(V(o - 7, 0, -2)), "us", t)


def s_gemiler(m, t):
    """20.46-22.87: İngiltere üç savaş gemisi gönderiyor (gemiler koya giriyor)."""
    o = GEMI
    for i in range(3):
        x = -40 + 9 * (t - 20.46) + 18 * i
        VL.koy(m, M["ship_dark" if i == 1 else "ship_light"], V(o + x, WATER - 1.0 + 0.15 * sin(t * 1.5 + i), -40 - 5 * i),
               yaw=pi / 2, boy=15)


def s_gerilim(m, t):
    """22.87-26.72: toplar birbirine çevrili, herkes ilk kurşunu bekliyor."""
    o = ADA
    for i in range(6):
        us_sold(m, t, i, V(o - 3.5 - 1.6 * (i % 3), 0, 1.5 - 2.0 * (i // 3)), pi / 2 - 0.1,
                expression="squint" if (t > 24.5 and i % 2) else "determined", nod=0.04 * sin(3 * t + i))
        uk_sold(m, t, i, V(o + 3.5 + 1.6 * (i % 3), 0, 1.5 - 2.0 * (i // 3)), -pi / 2 + 0.1,
                expression="squint" if (t > 24.5 and i % 2 == 0) else "determined", nod=0.04 * sin(3 * t + i))
    for d, x in ((-1, -8.5), (1, 8.5)):
        put_dyn(m, "cannon", V(o + x, 0, 0.5), (pi / 2 if d < 0 else -pi / 2), 1.6)
    domuz(m, t, G(V(o, 0, 3.0)), 0.0, sok=0.9)
    hava.sis(m, V(o, 0, -4), t, genislik=30, yogunluk=50, yukseklik=0.8)
    if 25.3 < t < 26.7:   # alnından ter damlası
        a = (t - 25.3) / 1.4
        m.ball(G(V(o - 3.5, 0, 1.5)) + V(0.1, 3.35 - 0.6 * a, 0.45), (0.06, 0.09, 0.06), 59, n=8, m=6)


def put_dyn(m, name, p, yaw, boy):
    VL.koy(m, M[name], G(p), yaw=yaw, boy=boy)


def s_amiral(m, t):
    """26.72-32.55: İngiliz amiral emri reddediyor."""
    o = GEMI
    ap = V(o + 0.0, 0, -4.0)
    no = gesture(t, 27.6, 29.2)
    cross = t > 29.3
    hands = (G(ap) + V(-0.35, 1.9, 0.55), G(ap) + V(0.35, 1.95, 0.5)) if cross else \
        (None, G(ap) + V(0.6 + 0.4 * sin(10 * t) * no, 2.3 + 0.6 * no, 0.6))
    admiral(m, t, ap, 0.1, expression="determined" if t < 29.3 else "squint",
            turn=0.45 * sin(9 * t) * no, nod=-0.05, hands=hands)
    for d in (-1, 1):
        uk_sold(m, t, 2 + d, V(o + d * 2.4, 0, -6.5), 0.0, expression="surprised" if t > 29.4 else "neutral")
    # elinde emir kâğıdı -> buruşturur
    if t < 29.3:
        m.box(G(ap) + V(0.65, 2.1 + 0.6 * no, 0.7), (0.5, 0.7, 0.03), 13)


def s_yillar(m, t):
    """32.55-36.29: iki ordu on yılı aşkın yan yana yaşadı (mevsimler geçer)."""
    o = KAMP
    us_sold(m, t, 0, V(o - 1.6, 0, 0.6), 0.8, rifle=False, expression="smile",
            hands=(None, G(V(o - 1.6, 0, 0.6)) + V(0.5, 2.0, 0.7)))
    uk_sold(m, t, 0, V(o + 1.6, 0, 0.6), -0.8, rifle=False, expression="smile",
            hands=(None, G(V(o + 1.6, 0, 0.6)) + V(-0.5, 2.0, 0.7)))
    for d in (-1, 1):   # çay fincanları
        c = G(V(o + d * 1.6, 0, 0.6)) + V(-d * 0.5, 2.05, 0.75)
        m.rod(c, c + V(0, 0.18, 0), 0.1, 13, n=10)
    us_sold(m, t, 1, V(o - 5, 0, -2.5), 0.4, expression="smile")
    uk_sold(m, t, 1, V(o + 5, 0, -2.5), -0.4, expression="smile")
    flag(m, G(V(o - 10, 0, -3)), "us", t)
    flag(m, G(V(o + 10, 0, -3)), "uk", t)
    if 33.8 < t < 35.0:
        hava.kar(m, m.eye, t)
    if t >= 35.0:
        hava.yaprak(m, m.eye, t)


def s_kayip(m, t):
    """36.29-39.46: tek kaybı... o domuzdu (melek domuz yükselir)."""
    o = CENNET
    rise = ease(36.4, 39.4, t)
    p = V(o, 1.2 + 3.5 * rise, -2.0)
    head = domuz(m, t, p, 0.3 * sin(t), sok=0.0, faz=0.0)
    m.ball(p + V(0, 2.05, 0.5), (0.45, 0.06, 0.45), 46, n=20, m=6)    # hale
    for d in (-1, 1):   # kanatlar
        fl = 0.4 * sin(6 * t)
        m.ball(p + V(d * 0.9, 1.4, -0.1), (0.75, 0.16, 0.38), 13, R=roll(d * (0.4 + fl)), n=14, m=8)
    hava.sis(m, V(o, 0, -6), t, genislik=26, yogunluk=60, yukseklik=1.0)
    _ = head


def s_final(m, t):
    """39.46-42.2: kaç dolar isterdin?"""
    o = CIFT
    farmer(m, t, V(o - 1.3, 0, 3.0), 0.5, expression="smile",
           hands=(None, G(V(o - 1.3, 0, 3.0)) + rot(0.5) @ V(0.45, 2.9, 0.5)))
    manager(m, t, V(o + 1.3, 0, 3.0), -0.5, expression="smile",
            hands=(None, G(V(o + 1.3, 0, 3.0)) + rot(-0.5) @ V(0.45, 2.9, 0.5)))
    p = V(o, 3.6 + 0.2 * sin(2 * t), 1.0)
    domuz(m, t, p, 0.0)
    m.ball(p + V(0, 2.05, 0.5), (0.45, 0.06, 0.45), 46, n=20, m=6)
    for d in (-1, 1):
        m.ball(p + V(d * 0.9, 1.4, -0.1), (0.75, 0.16, 0.38), 13, R=roll(d * (0.4 + 0.4 * sin(6 * t))), n=14, m=8)


def animate(m, t):
    _m[0] = m
    m.uniforms.update(flash=0.0, burst=V(0, -50, 0))
    for lim, f in ((3.92, s_kanca), (7.06, s_ada), (10.72, s_vurus), (13.11, s_sahip), (17.28, s_pazarlik),
                   (20.46, s_cikarma), (22.87, s_gemiler), (26.72, s_gerilim), (32.55, s_amiral),
                   (36.29, s_yillar), (39.46, s_kayip)):
        if t < lim:
            f(m, t)
            return
    s_final(m, t)


SHADER = """void deform(inout vec3 P,inout vec3 N){}
void paint(inout vec3 col,int k,vec3 P,vec3 n,float nl,float a,float grit){
    float lit=.45+.6*nl;
    if(k==20){
        vec3 grass=mix(vec3(.28,.5,.24),vec3(.4,.6,.28),noise(P.xz*.3));
        vec3 sand=vec3(.82,.74,.56);
        vec3 base=mix(grass,sand,smoothstep(-0.05,-0.4,P.y));
        if(P.y<-0.5){float w=.5+.5*sin(P.x*.9+P.z*.6)*sin(P.z*.7);
            base=mix(vec3(.12,.32,.5),vec3(.2,.48,.66),w*.6+.2*noise(P.xz*.5));}
        if(P.x>196.&&P.x<203.5&&P.z>3.&&P.z<10.)base=mix(vec3(.42,.3,.2),vec3(.3,.2,.13),step(.5,fract(P.z*.9)));
        if(P.z<-110.)base=mix(vec3(.24,.4,.3),vec3(.3,.46,.34),noise(P.xz*.05));
        col=base*lit;
    }
    if(k==61)col=vec3(.14,.14,.13)*lit+.03*grit;
    if(k==59)col=vec3(.6,.85,1.)*(.6+.5*nl);
    """ + PAINT_GLSL + VL.paint_glsl() + """
}
"""

SHOTS = [
    Shot("kanca", 0, [
        (-0.2, (ADA + 0.3, 1.1, 5.4), (ADA, 1.1, 2.0), 40),
        (1.8, (ADA + 0.3, 1.8, 9.0), (ADA, 1.8, 0.0), 50, 0),
        (4.0, (ADA + 0.4, 3.6, 13.5), (ADA, 2.6, -2.0), 58, 0),
    ], light="noon", shadow=((ADA, 0, 0), 18), sd=0.3, rush=((1.6, 1.9),)),
    Shot("ada", 3.92, [
        (3.7, (CIFT - 6.0, 9.0, 24.0), (CIFT + 2.0, 3.0, -8.0), 56, 2),
        (7.2, (CIFT - 3.0, 5.5, 17.0), (CIFT, 1.8, 3.0), 50, 0),
    ], light="dawn", shadow=((CIFT, 0, 0), 30), sd=0.3),
    Shot("vurus", 7.06, [
        (6.9, (CIFT - 7.0, 3.4, 13.5), (CIFT - 2.0, 2.0, 6.0), 50),
        (9.6, (CIFT - 6.0, 3.0, 12.0), (CIFT - 2.0, 2.2, 7.0), 44, 1),
        (9.8, (CIFT + 2.4, 2.2, 10.5), (CIFT - 0.2, 1.0, 5.5), 40, 0),
        (10.8, (CIFT + 2.2, 2.3, 10.0), (CIFT - 0.2, 0.9, 5.5), 38, 0),
    ], light="noon", shadow=((CIFT, 0, 6), 14), sd=0.3, rush=((9.7, 9.85),)),
    Shot("sahip", 10.72, [
        (10.6, (CIFT + 4.5, 2.8, 9.5), (CIFT + 7.5, 3.0, 1.0), 44),
        (13.2, (CIFT + 5.6, 3.0, 7.0), (CIFT + 7.8, 3.1, 1.8), 36, 0),
    ], light="noon", shadow=((CIFT + 6, 0, 2), 14), sd=0.3),
    Shot("pazarlik", 13.11, [
        (13.0, (CIFT, 3.4, 12.5), (CIFT, 2.6, 2.0), 50),
        (15.0, (CIFT - 0.2, 3.3, 11.5), (CIFT - 0.3, 2.8, 2.0), 48, 0),
        (17.4, (CIFT + 0.3, 3.3, 11.0), (CIFT + 0.3, 2.8, 2.0), 46, 0),
    ], light="noon", shadow=((CIFT, 0, 2), 12), sd=0.3),
    Shot("cikarma", 17.28, [
        (17.1, (ADA - 2.0, 3.0, 8.0), (ADA - 8.0, 2.2, -10.0), 52),
        (20.6, (ADA - 3.0, 3.4, 6.0), (ADA - 8.0, 2.4, -6.0), 48, 0),
    ], light="dawn", shadow=((ADA - 8, 0, -8), 20), sd=0.3),
    Shot("gemiler", 20.46, [
        (20.3, (GEMI + 8.0, 3.0, 4.0), (GEMI - 10.0, 4.0, -40.0), 46),
        (23.0, (GEMI + 6.0, 4.0, 2.0), (GEMI + 6.0, 4.5, -40.0), 50, 0),
    ], light="dusk", shadow=((GEMI, 0, -30), 40), sd=0.3),
    Shot("gerilim", 22.87, [
        (22.7, (ADA, 4.5, 15.0), (ADA, 2.2, 0.0), 54),
        (24.5, (ADA - 2.5, 3.2, 6.0), (ADA - 4.5, 3.0, 1.0), 38, -2),
        (25.4, (ADA + 2.5, 3.2, 6.0), (ADA + 4.5, 3.0, 1.0), 38, 2),
        (26.8, (ADA + 0.2, 1.2, 6.5), (ADA, 1.1, 3.0), 40, 0),
    ], light="firtina", shadow=((ADA, 0, 0), 18), sd=0.32, rush=((24.4, 24.6), (25.3, 25.5))),
    Shot("amiral", 26.72, [
        (26.6, (GEMI + 0.8, 3.2, 3.5), (GEMI, 2.8, -4.0), 46),
        (29.3, (GEMI + 0.4, 3.1, 1.6), (GEMI, 3.0, -4.0), 38, 0),
        (32.6, (GEMI + 0.2, 3.1, 0.4), (GEMI, 3.1, -4.0), 30, 0),
    ], light="aksam", shadow=((GEMI, 0, -4), 12), sd=0.3),
    Shot("yillar", 32.55, [
        (32.4, (KAMP, 4.0, 12.0), (KAMP, 2.4, 0.0), 50),
        (36.4, (KAMP, 3.2, 7.5), (KAMP, 2.6, 0.0), 42, 0),
    ], light="noon", shadow=((KAMP, 0, 0), 16), sd=0.3),
    Shot("kayip", 36.29, [
        (36.1, (CENNET, 2.0, 7.0), (CENNET, 2.2, -2.0), 44),
        (39.6, (CENNET, 3.0, 8.5), (CENNET, 5.2, -2.0), 48, 0),
    ], light="dawn", shadow=((CENNET, 0, -2), 10), sd=0.3),
    Shot("final", 39.46, [
        (39.3, (CIFT, 3.4, 10.5), (CIFT, 3.4, 2.0), 50),
        (42.3, (CIFT, 3.8, 12.5), (CIFT, 3.6, 2.0), 54, 0),
    ], light="aksam", shadow=((CIFT, 0, 2), 12), sd=0.3),
]

scene = Scene(
    length=42.3,
    fps=30,
    shots=SHOTS,
    world=world,
    animate=animate,
    cast=CAST,
    shader=SHADER,
    signs=("HUDSON'S  BAY  Co.", "10 $", "100 $"),
    cues=[(0.1, "chime"), (1.7, "thump"), (3.92, "wind"), (9.75, "crack"), (10.0, "thump"), (10.72, "chime"),
          (13.3, "click"), (15.2, "click"), (17.28, "rumble"), (20.46, "rumble"), (22.87, "wind"), (24.45, "thump"),
          (25.35, "thump"), (26.72, "chime"), (29.3, "click"), (32.55, "chime"), (36.29, "chime"), (39.46, "chime")],
)
