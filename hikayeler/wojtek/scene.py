"""Onbaşı Wojtek, 1942-1944: Polonya ordusuna resmen yazılan, Monte Cassino'da mermi taşıyan ayı."""

import sys
from math import cos, pi, sin
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parents[1] / "katalog"))
import aksesuar as A  # noqa: E402
import hava  # noqa: E402
import varlik as VL  # noqa: E402
from hayvan import PAINT_GLSL, ayi  # noqa: E402

from engine.camera import Shot  # noqa: E402
from engine.characters import CharacterSpec, pose  # noqa: E402
from engine.core import V, ease, roll, rot, tilt  # noqa: E402
from engine.environments import terrain  # noqa: E402
from engine.scene import Scene  # noqa: E402

KH = "/home/claude/varliklar/kaykit-hex/addons/kaykit_medieval_hexagon_pack/Assets/gltf/"
NK = "/home/claude/varliklar/kenney/kenney_natureKit_2.1"


def nk(name):
    return VL.yukle(next(p for p in VL.ara(NK, name) if p.stem == name))


M = {n: nk(n) for n in ["tree_pineRoundC", "tree_pineTallA_detailed", "tree_pineTallB_detailed", "tent_detailedOpen", "tent_detailedClosed"]}
M["church"] = VL.yukle(KH + "buildings/neutral/building_church_blue.gltf") if Path(
    KH + "buildings/neutral/building_church_blue.gltf").exists() else VL.yukle(KH + "buildings/yellow/building_church_yellow.gltf")
M["tower"] = VL.yukle(KH + "buildings/yellow/building_tower_A_yellow.gltf")
VL.kaydet(*M.values())

_N = [0]


def ch(style, body, clothes, skin="#f2cfa8", hair="#5a3a1a", hat="#2a2a30", expr="neutral"):
    _N[0] += 1
    return CharacterSpec(f"k{_N[0]}", style, skin, body, clothes, hair=hair, hat=hat, ratio=1.07,
                         band=(1.03, 1.11), expression=expr)


SOLD = [ch("plain", "#7a6e48", "#5e5638", skin=s, hair=h) for s, h in
        [("#f2cfa8", "#c8a060"), ("#ffd9b8", "#5a3a1a"), ("#eab890", "#2a1a12"), ("#ffdcc4", "#a0602a")]]
subay = ch("plain", "#6e6444", "#d8d0b0", skin="#f4d0ac", hair="#8a8a8a", expr="determined")
coban = ch("scarf", "#8a6a3a", "#e8d8b0", skin="#c89468", hair="#1a1410", hat="#d8d0c0", expr="smile")
CAST = (*SOLD, subay, coban)

IRAN, KAMP, CASS = 0.0, 200.0, 400.0
STONE, MUD, GOLD, SHELL = 63, 62, 46, 60


def ground(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float)
    far = np.clip((-z - 30) / 30, 0, None)
    cas = (x > 300) * (30 * np.exp(-(((x - 400) / 45) ** 2)) * np.clip((-z - 40) / 25, 0, 1) ** 1.2)
    return 0.2 * np.sin(x * 0.2) * np.cos(z * 0.23) + 14 * far ** 1.4 * (0.6 + 0.4 * np.sin(x * 0.05)) + cas


def gy(x, z):
    return float(ground(x, z))


def G(p):
    return V(p[0], gy(p[0], p[2]), p[2])


def put(m, name, x, z, yaw=0.0, boy=1.0):
    VL.koy(m, M[name], V(x, gy(x, z), z), yaw=yaw, boy=boy)


def mudhouse(m, p, w, h, d, yaw=0.0):
    R = rot(yaw)
    m.box(p + R @ V(0, h / 2, 0), (w, h, d), MUD, R=R)
    m.box(p + R @ V(0, h + 0.15, 0), (w + 0.3, 0.3, d + 0.3), MUD, R=R)
    m.box(p + R @ V(0, 0.9, d / 2 + 0.02), (0.9, 1.8, 0.05), 22, R=R)
    m.box(p + R @ V(w / 3, h * 0.65, d / 2 + 0.02), (0.6, 0.6, 0.05), 8, R=R)


def gun(m, p, yaw, recoil=0.0):
    """25 librelik sahra topu: kalkan, namlu, iki tekerlek."""
    R = rot(yaw)
    m.box(p + R @ V(0, 1.2, 0.3), (1.8, 1.3, 0.08), 66, R=R @ tilt(-0.15))
    m.rod(p + R @ V(0, 1.15, -0.2 - recoil), p + R @ V(0, 1.55, 2.6 - recoil), 0.12, 61, n=10)
    for d in (-1, 1):
        m.ball(p + R @ V(d * 0.9, 0.65, 0), (0.12, 0.65, 0.65), 61, R=R, n=14, m=8)
    m.rod(p + R @ V(0, 0.6, 0), p + R @ V(0, 0.1, -2.2), 0.1, 66, n=6)


def crate(m, p, yaw=0.0):
    m.box(p, (0.9, 0.5, 0.6), 22, R=rot(yaw))
    m.box(p + rot(yaw) @ V(0, 0.26, 0), (0.92, 0.04, 0.62), 66, R=rot(yaw))


def truck(m, p, yaw):
    R = rot(yaw)
    m.box(p + R @ V(0, 1.4, 1.7), (2.3, 1.4, 1.9), 66, R=R)
    m.box(p + R @ V(0, 1.0, 3.2), (1.8, 1.0, 1.3), 66, R=R)
    m.box(p + R @ V(0, 1.5, -1.2), (2.5, 1.8, 4.0), 66, R=R)
    m.box(p + R @ V(0, 2.5, -1.2), (2.6, 0.2, 4.1), 59, R=R)
    for z in (3.0, -0.4, -2.4):
        for d in (-1, 1):
            m.ball(p + R @ V(d * 1.15, 0.55, z), (0.2, 0.55, 0.55), 61, R=R, n=14, m=8)
    m.ball(p + R @ V(1.26, 1.6, -1.2), (0.02, 0.5, 0.5), 13, R=R @ roll(pi / 2), n=12, m=6)   # beyaz yıldız yeri


def world(m):
    terrain(m, np.linspace(-80, 480, 420), np.r_[np.linspace(-150, -40, 25, endpoint=False), np.linspace(-40, 30, 90)],
            ground)
    # İran köyü
    rng = np.random.default_rng(2)
    for i in range(16):
        x = float(rng.uniform(-30, 30))
        z = float(rng.uniform(-30, -6))
        if abs(x) < 5 and z > -12:
            continue
        mudhouse(m, G(V(IRAN + x, 0, z)), float(rng.uniform(3, 5)), float(rng.uniform(2.4, 3.6)),
                 float(rng.uniform(3, 4.5)), float(rng.uniform(-0.3, 0.3)))
    for x in (-8, 9, 14):
        put(m, "tree_pineTallA_detailed", IRAN + x, -8 - abs(x) * 0.3, boy=7)
    truck(m, G(V(IRAN - 7, 0, 2)), 0.4)
    # Kamp
    for i, (x, z) in enumerate([(-9, -6), (-4, -10), (5, -9), (10, -5), (-12, 2), (13, 3)]):
        put(m, "tent_detailedOpen" if i % 2 else "tent_detailedClosed", KAMP + x, z, yaw=0.5 * (1 if x < 0 else -1), boy=3.4)
    for x in (-20, -14, 16, 22):
        put(m, "tree_pineTallB_detailed", KAMP + x, -14, boy=7)
    m.box(G(V(KAMP, 0, -3)) + V(0, 0.75, 0), (2.4, 0.12, 1.2), 22)      # masa
    for d in (-1, 1):
        m.box(G(V(KAMP + d * 1.0, 0, -3)) + V(0, 0.37, 0), (0.12, 0.74, 1.0), 22)
    m.box(G(V(KAMP, 0, -3.3)) + V(0, 1.5, 0), (1.6, 0.9, 0.05), 50)       # kayıt kâğıdı: "WOJTEK 253"
    truck(m, G(V(KAMP + 7, 0, 3)), -0.5)
    # Monte Cassino: tepedeki manastır, yamaçta ağaçlar, topçu mevzisi
    VL.koy(m, M["church"], V(CASS, gy(CASS, -70), -70), boy=14)
    VL.koy(m, M["tower"], V(CASS + 8, gy(CASS + 8, -68), -68), boy=10)
    for i in range(40):
        x = float(rng.uniform(-60, 60))
        z = float(rng.uniform(-60, -15))
        put(m, "tree_pineRoundC" if i % 2 else "tree_pineTallA_detailed", CASS + x, z, yaw=i, boy=float(rng.uniform(4, 7)))
    for x in (-6, 0, 6):
        gun(m, G(V(CASS + x, 0, -2)), pi + 0.15)
    truck(m, G(V(CASS + 10, 0, 6)), pi / 2)
    for i in range(10):
        crate(m, G(V(CASS + 8.5 + (i % 3) * 1.0, 0, 3.0 + (i // 3) * 0.7)) + V(0, 0.25 + 0.5 * (i // 9), 0))


# ---------------------------------------------------------------- yardımcılar
_m = [None]


def dress(hh, *acc):
    head, H = hh
    for a in acc:
        a(_m[0], head, H)


def soldier(m, t, i, p, yaw, **kw):
    hh = pose(m, t, SOLD[i % 4], G(p), yaw=yaw, id=f"s{i}", **kw)
    dress(hh, A.brodie)
    if i % 2:
        dress(hh, lambda m_, h, H: A.biyik(m_, h, H, color=22))
    return hh


def salute(p, yaw):
    return (None, G(p) + rot(yaw) @ V(0.42, 2.9, 0.32))


def chevrons(m, chest, R):
    for k in range(2):
        for d in (-1, 1):
            m.box(chest + R @ V(-0.75 + d * 0.09, 0.15 - 0.16 * k, 0.45), (0.2, 0.05, 0.04), GOLD,
                  R=R @ roll(d * 0.6))


def bear(m, t, p, yaw, rank=False, **kw):
    kw.setdefault("olcek", 0.78)
    head, carry = ayi(m, t, G(p), yaw, **kw)
    if rank:
        chevrons(m, G(p) + V(0, 2.0, 0), rot(yaw))
    return head, carry


def blast(m, t, p, t0):
    if t0 <= t < t0 + 1.0:
        a = (t - t0)
        m.uniforms.update(flash=max(0.0, 1 - 3 * a) * 0.6, burst=p)
        for i in range(16):
            ang = i * 2.4
            m.air.emit(p + V(3 * a * cos(ang), 2.5 * a * (0.5 + (i % 3) / 3), 3 * a * sin(ang)), 1 + 3 * a,
                       0.7 * (1 - a), 3, i)


# ---------------------------------------------------------------- sahneler
def s_kanca(m, t):
    """0-3.9: rütbeli asker... ve o bir ayı (kamerada önce apolet, sonra yüz)."""
    o = V(KAMP, 0, 2.0)
    bear(m, t, o, 0.0, rank=True, ayakta=1.0, ag=0.3 * abs(sin(4 * t)))
    for i, x in enumerate((-2.4, 2.4, -4.6, 4.6)):
        p = o + V(x, 0, -1.0 - 0.4 * abs(x))
        soldier(m, t, i, p, -0.25 * np.sign(x), expression="surprised" if t > 2.1 else "determined",
                hands=salute(p, -0.25 * np.sign(x)) if t < 2.1 else None)


def s_iran(m, t):
    """3.9-6.5: 1942, İran."""
    hava.kum_firtinasi(m, m.eye, t) if False else None
    for i in range(3):
        soldier(m, t, i, V(IRAN - 4 + 1.6 * i, 0, 4.5), 0.3, expression="neutral")


def s_yavru(m, t):
    """6.5-11.36: yetim yavru ayıyı buluyorlar, adını Wojtek koyuyorlar."""
    cp = V(IRAN + 1.6, 0, 2.6)
    give = ease(6.8, 8.4, t)
    hh = pose(m, t, coban, G(cp), yaw=-0.7, id="coban", expression="smile",
              hands=(G(cp) + rot(-0.7) @ V(-0.45, 1.8 + 0.3 * give, 0.7), G(cp) + rot(-0.7) @ V(0.45, 1.8 + 0.3 * give, 0.7)))
    sp = V(IRAN - 0.6, 0, 2.6)
    soldier(m, t, 1, sp, 0.7, expression="smile" if t > 8.4 else "surprised",
            hands=(G(sp) + rot(0.7) @ V(-0.4, 1.9, 0.8), G(sp) + rot(0.7) @ V(0.4, 1.9, 0.8)) if t > 8.4 else None)
    cub = (G(cp) + rot(-0.7) @ V(0, 1.5 + 0.3 * give, 0.85)) * (1 - ease(8.4, 9.0, t)) + \
          (G(sp) + rot(0.7) @ V(0, 1.6, 0.9)) * ease(8.4, 9.0, t)
    ayi(m, t, cub - V(0, 0.35, 0), 0.0, ayakta=1.0, kucak=0.0, olcek=0.2, ag=0.5 * abs(sin(5 * t)))
    for i, x in enumerate((-3.2, 3.6)):
        soldier(m, t, 2 + i, V(IRAN + x, 0, 0.6), -0.4 * np.sign(x), expression="smile")


def s_kayit(m, t):
    """11.36-15.6: ordu hayvan almıyor... onu resmen askere yazıyorlar!"""
    o = V(KAMP, 0, -3)
    stamp = abs(sin(9 * (t - 14.0))) if 13.9 < t < 15.0 else 0.0
    hh = pose(m, t, subay, G(o + V(0, 0, -1.4)), yaw=0.0, id="subay",
              expression="squint" if t < 13.3 else "smile",
              hands=(G(o) + V(-0.5, 1.0, -0.4), G(o) + V(0.3, 1.0 + 0.5 * stamp, -0.2)), turn=0.4 * sin(5 * t) if t < 12.6 else 0)
    dress(hh, A.bere_kep, lambda m_, h, H: A.biyik(m_, h, H, color=13))
    bear(m, t, o + V(0.2, 0, 1.6), pi, ayakta=1.0, ag=0.6 if t > 14.2 else 0.0)


def s_cassino(m, t):
    """15.6-21.8: Monte Cassino; dört kişinin taşıdığı sandığı tek başına taşıyor."""
    o = V(CASS, 0, 0)
    k = ((t - 16.0) / 2.8) % 1
    p = o + V(6.5 - 7.0 * k, 0, 3.4 - 1.8 * k)
    head, carry = bear(m, t, p, -2.0 + 0.0 * k, ayakta=1.0, kucak=1.0, kos=0.7)
    crate(m, carry + V(0, 0.15, 0), -2.0)
    for i, (x, z) in enumerate([(-1.2, 0.2), (1.4, 0.6), (-6.5, 0.6), (5.6, 0.2)]):
        soldier(m, t, i, o + V(x, 0, z), pi * 0 + (0.9 if x < 0 else -0.9), expression="surprised" if i < 2 else "determined",
                nod=0.05 * sin(3 * t + i))
    for j, t0 in enumerate((16.4, 18.2, 20.0)):
        blast(m, t, V(CASS - 20 + 18 * j, gy(CASS - 20 + 18 * j, -55) + 2, -55), t0)


def s_dusurmeden(m, t):
    """21.8-23.6: hiçbirini düşürmeden (yakın plan, yavaş)."""
    o = V(CASS, 0, 0)
    p = o + V(3.0 - 0.6 * (t - 21.8), 0, 2.0)
    head, carry = bear(m, t, p, -pi / 2, ayakta=1.0, kucak=1.0, kos=0.4)
    crate(m, carry + V(0, 0.15, 0), -pi / 2)
    crate(m, carry + V(0, 0.68, 0), -pi / 2)


def s_onbasi(m, t):
    """23.6-26.5: onbaşı oluyor, birliğin amblemi bile o."""
    o = V(KAMP, 0, 2.0)
    bear(m, t, o, 0.0, rank=True, ayakta=1.0, ag=0.4)
    for i, x in enumerate((-2.4, 2.4, -4.6, 4.6)):
        p = o + V(x, 0, -1.0 - 0.4 * abs(x))
        soldier(m, t, i, p, -0.25 * np.sign(x), expression="smile", hands=salute(p, -0.25 * np.sign(x)))
    # amblem: yuvarlak rozet üzerinde mermi taşıyan ayı silueti
    c = G(o) + V(0, 6.6, -4.0)
    m.ball(c, (2.0, 2.0, 0.1), 13, n=28, m=6)
    m.ball(c + V(0, 0, 0.05), (1.75, 1.75, 0.08), 32, n=28, m=6)
    ayi(m, t, c + V(0, -1.4, 0.15), 0.0, ayakta=1.0, kucak=1.0, olcek=0.42)
    m.rod(c + V(-0.25, -0.15, 0.6), c + V(0.35, 0.25, 0.6), 0.12, GOLD, n=8)


def s_final(m, t):
    """26.5-29: sen böyle bir silah arkadaşı ister miydin?"""
    o = V(KAMP, 0, 2.0)
    head, carry = bear(m, t, o + V(-0.8, 0, 0), 0.3, rank=True, ayakta=1.0, ag=0.5 * abs(sin(3 * t)))
    soldier(m, t, 0, o + V(1.0, 0, 0.2), -0.3, expression="smile",
            hands=(G(o) + V(0.3, 2.6, 0.4), None))


def animate(m, t):
    _m[0] = m
    m.uniforms.update(flash=0.0, burst=V(0, -50, 0))
    for lim, f in ((3.9, s_kanca), (6.5, s_iran), (11.36, s_yavru), (15.6, s_kayit), (21.8, s_cassino),
                   (23.6, s_dusurmeden), (26.5, s_onbasi)):
        if t < lim:
            f(m, t)
            return
    s_final(m, t)


SHADER = """void deform(inout vec3 P,inout vec3 N){}
void paint(inout vec3 col,int k,vec3 P,vec3 n,float nl,float a,float grit){
    float lit=.45+.6*nl;
    if(k==20){
        vec3 sand=mix(vec3(.78,.64,.44),vec3(.86,.74,.52),noise(P.xz*.3));
        vec3 grass=mix(vec3(.42,.52,.28),vec3(.52,.6,.32),noise(P.xz*.2));
        vec3 base=P.x<100.?sand:(P.x<300.?mix(sand,grass,.6):grass);
        base=mix(base,vec3(.55,.5,.44),smoothstep(6.,14.,P.y));
        col=base*lit;
    }
    if(k==62)col=mix(vec3(.72,.56,.4),vec3(.8,.64,.46),noise(P.xy*2.+P.z))*lit;
    if(k==66)col=vec3(.46,.44,.28)*lit+.03*grit;
    if(k==61)col=vec3(.16,.16,.15)*lit;
    if(k==59)col=vec3(.4,.38,.26)*lit;
    """ + PAINT_GLSL + VL.paint_glsl() + """
}
"""

K0 = V(KAMP, 0, 2.0)
SHOTS = [
    Shot("kanca", 0, [
        (-0.2, (KAMP - 0.6, 2.0, 5.6), (KAMP - 0.5, 2.0, 2.0), 26),
        (1.9, (KAMP - 0.5, 2.1, 6.2), (KAMP - 0.4, 2.0, 2.0), 28, 0),
        (2.3, (KAMP + 0.4, 3.4, 7.5), (KAMP, 3.2, 2.0), 40, 0),
        (4.0, (KAMP + 1.4, 3.6, 11.0), (KAMP, 3.0, 1.0), 54, 0),
    ], light="dawn", shadow=((KAMP, 0, 1), 14), sd=0.3, rush=((2.05, 2.3),)),
    Shot("iran", 3.9, [
        (3.7, (IRAN + 6.0, 6.0, 20.0), (IRAN, 3.0, -10.0), 56, 1),
        (6.6, (IRAN + 3.0, 4.0, 14.0), (IRAN, 2.6, -6.0), 52, 0),
    ], light="col", shadow=((IRAN, 0, -4), 24), sd=0.3),
    Shot("yavru", 6.5, [
        (6.4, (IRAN + 0.6, 2.6, 9.0), (IRAN + 0.6, 2.0, 2.0), 46),
        (9.0, (IRAN + 0.2, 2.4, 6.5), (IRAN + 0.0, 2.0, 2.4), 38, 0),
        (11.5, (IRAN - 0.6, 2.4, 6.0), (IRAN - 0.4, 2.0, 2.6), 36, 0),
    ], light="col", shadow=((IRAN, 0, 2), 12), sd=0.3),
    Shot("kayit", 11.36, [
        (11.2, (KAMP + 4.5, 3.4, 4.0), (KAMP, 1.8, -3.4), 46),
        (13.4, (KAMP + 3.4, 3.0, 2.5), (KAMP, 1.8, -3.4), 42, 0),
        (13.7, (KAMP + 5.5, 2.8, 1.2), (KAMP, 1.9, -2.4), 46, 0),
        (15.7, (KAMP + 5.2, 2.8, 1.6), (KAMP, 1.9, -2.4), 48, 0),
    ], light="dawn", shadow=((KAMP, 0, -3), 10), sd=0.3, rush=((13.4, 13.7),)),
    Shot("cassino", 15.6, [
        (15.4, (CASS - 2.0, 8.0, 18.0), (CASS, 10.0, -50.0), 56, 0),
        (17.6, (CASS + 2.5, 3.6, 13.0), (CASS + 2.5, 2.2, 1.0), 56, 1),
        (21.9, (CASS + 1.0, 3.4, 12.0), (CASS + 2.0, 2.2, 1.0), 54, 0),
    ], light="firtina", shadow=((CASS, 0, 0), 20), sd=0.32),
    Shot("dusurmeden", 21.8, [
        (21.7, (CASS + 1.5, 2.6, 6.5), (CASS + 2.5, 2.4, 2.0), 36),
        (23.7, (CASS + 1.2, 2.6, 6.0), (CASS + 1.6, 2.4, 2.0), 34, 0),
    ], light="firtina", shadow=((CASS + 2, 0, 2), 8), sd=0.32),
    Shot("onbasi", 23.6, [
        (23.5, (KAMP + 0.4, 3.4, 13.0), (KAMP, 4.6, 0.0), 54),
        (26.6, (KAMP + 0.3, 3.0, 10.5), (KAMP, 4.0, 0.0), 52, 0),
    ], light="noon", shadow=((KAMP, 0, 0), 14), sd=0.3),
    Shot("final", 26.5, [
        (26.4, (KAMP + 0.3, 2.6, 7.0), (KAMP, 2.6, 2.0), 38),
        (29.1, (KAMP + 0.5, 3.0, 9.0), (KAMP, 2.8, 2.0), 44, 0),
    ], light="aksam", shadow=((KAMP, 0, 2), 10), sd=0.3),
]

scene = Scene(length=29.1, fps=30, shots=SHOTS, world=world, animate=animate, cast=CAST, shader=SHADER,
              signs=("", "WOJTEK  253", ""),
              cues=[(0.1, "chime"), (2.1, "thump"), (3.9, "wind"), (6.5, "chime"), (11.36, "click"), (14.0, "thump"),
                    (14.3, "thump"), (15.6, "rumble"), (16.4, "crack"), (18.2, "crack"), (20.0, "crack"),
                    (21.8, "wind"), (23.6, "chime"), (26.5, "chime")])
