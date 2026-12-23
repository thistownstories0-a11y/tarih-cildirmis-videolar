"""Stanislav Petrov, 26 Eylül 1983: ekranda 5 füze, alarmı arıza diye bildiren adam."""

import sys
from math import cos, pi, sin
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parents[1] / "katalog"))
import aksesuar as A  # noqa: E402
import hava  # noqa: E402
import varlik as VL  # noqa: E402

from engine.camera import Shot  # noqa: E402
from engine.characters import CharacterSpec, pose  # noqa: E402
from engine.core import V, ease, roll, rot, tilt  # noqa: E402
from engine.environments import terrain  # noqa: E402
from engine.scene import Scene  # noqa: E402

NK = "/home/claude/varliklar/kenney/kenney_natureKit_2.1"


def nk(name):
    return VL.yukle(next(p for p in VL.ara(NK, name) if p.stem == name))


M = {n: nk(n) for n in ["tree_pineTallA_detailed", "tree_pineTallB_detailed", "tree_pineRoundC"]}
VL.kaydet(*M.values())

_N = [0]


def ch(style, body, clothes, skin="#f2cfa8", hair="#3a2a1a", hat="#2a2a30", expr="neutral"):
    _N[0] += 1
    return CharacterSpec(f"k{_N[0]}", style, skin, body, clothes, hair=hair, hat=hat, ratio=1.07,
                         band=(1.03, 1.11), expression=expr)


petrov = ch("plain", "#55603e", "#c8c0a0", skin="#f4d2b0", hair="#3a2818", expr="determined")
OPS = [ch("plain", "#55603e", "#c8c0a0", skin=s, hair=h) for s, h in
       [("#f2cfa8", "#c8a060"), ("#ffd9b8", "#5a3a1a"), ("#eab890", "#2a1a12"), ("#ffdcc4", "#8a5a2a")]]
nobet = ch("plain", "#4a4e38", "#4a4e38", skin="#f0c8a0", hair="#3a2818", expr="squint")
CAST = (petrov, *OPS, nobet)

B = V(300.0, 0.0, 0.0)          # sığınak içi
SP = V(900.0, 0.0, 0.0)         # uzay
SCR, MISS, LAMP_ON, LAMP_OFF, MAPBG, EARTH, CONC, PANEL = 200, 203, 201, 32, 202, 204, 205, 206


def ground(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float)
    hill = 3.2 * np.exp(-((x / 9) ** 2) - ((z + 12) / 7) ** 2)
    far = np.clip((-z - 30) / 30, 0, None)
    return 0.15 * np.sin(x * 0.3) * np.cos(z * 0.27) + hill + 10 * far ** 1.3 * (0.6 + 0.4 * np.sin(x * 0.07))


def gy(x, z):
    return float(ground(x, z))


def G(p):
    return V(p[0], gy(p[0], p[2]), p[2]) if p[0] < 200 else V(p[0], 0.0, p[2])


def put(m, name, x, z, yaw=0.0, boy=1.0):
    VL.koy(m, M[name], V(x, gy(x, z), z), yaw=yaw, boy=boy)


def console(m, p, yaw=pi, w=2.0):
    R = rot(yaw)
    m.box(p + R @ V(0, 0.45, 0), (w, 0.9, 0.9), PANEL, R=R)
    m.box(p + R @ V(0, 1.05, 0.25), (w, 0.08, 0.5), PANEL, R=R @ tilt(-0.35))
    m.box(p + R @ V(0, 1.45, 0.42), (w * 0.4, 0.7, 0.5), PANEL, R=R)
    m.box(p + R @ V(0, 1.5, 0.16), (w * 0.33, 0.48, 0.02), SCR, R=R)


def world(m):
    # --- dış: karlı orman, tepeye gömülü sığınak, radar ve antenler
    terrain(m, np.linspace(-70, 70, 160), np.r_[np.linspace(-140, -40, 20, endpoint=False), np.linspace(-40, 30, 90)],
            ground)
    rng = np.random.default_rng(5)
    for i in range(70):
        x, z = float(rng.uniform(-60, 60)), float(rng.uniform(-70, 10))
        if abs(x) < 12 and z > -24:
            continue
        put(m, ["tree_pineTallA_detailed", "tree_pineTallB_detailed", "tree_pineRoundC"][i % 3], x, z, yaw=i,
            boy=float(rng.uniform(5, 9)))
    door = V(0, gy(0, -6.4), -6.4)
    m.box(door + V(0, 1.6, -1.0), (6.0, 3.2, 3.0), CONC)
    m.box(door + V(0, 3.3, -0.8), (6.6, 0.35, 3.4), CONC)
    m.box(door + V(0, 1.2, 0.52), (2.2, 2.4, 0.1), 63)
    m.box(door + V(0, 2.75, 0.56), (2.6, 0.5, 0.05), 51)              # SERPUHOV-15
    m.ball(door + V(1.6, 2.4, 0.6), (0.14, 0.14, 0.14), 34, n=10, m=6)
    for x in (-12, 12):
        base = V(x, gy(x, -14), -14)
        m.rod(base, base + V(0, 4, 0), 0.25, 63, n=8)
        m.ball(base + V(0, 5.2, 0), (2.6, 2.6, 0.5), 63, R=tilt(-0.5) @ rot(0.3 * np.sign(x)), n=24, m=10)
        m.rod(base + V(0, 5.2, 0), base + V(0, 5.4, 1.6), 0.06, 63, n=6)
    for x in (-5, 6):
        base = V(x, gy(x, -18), -18)
        m.rod(base, base + V(0, 12, 0), 0.12, 63, n=6)
        for h in range(1, 6):
            m.rod(base + V(-0.8, 2 * h, 0), base + V(0.8, 2 * h, 0), 0.04, 63, n=4)
        m.ball(base + V(0, 12.2, 0), (0.15, 0.15, 0.15), LAMP_ON, n=8, m=6)
    for x in range(-14, 15, 2):                                         # tel örgü
        m.rod(V(x, gy(x, 2), 2), V(x, gy(x, 2) + 2.0, 2), 0.05, 63, n=4)
    for h in (0.6, 1.2, 1.8):
        m.rod(V(-14, gy(-14, 2) + h, 2), V(14, gy(14, 2) + h, 2), 0.02, 63, n=3)

    # --- iç: beton oda, dev harita ekranı, konsol sıraları
    m.box(B + V(0, -0.05, -1), (22, 0.1, 22), CONC)
    m.box(B + V(0, 5, -9), (22, 10, 0.3), CONC)
    for d in (-1, 1):
        m.box(B + V(d * 11, 5, -1), (0.3, 10, 22), CONC)
    m.box(B + V(0, 4.3, -8.8), (13, 6.4, 0.1), MAPBG)
    for (x, y, w, h) in [(-4.2, 4.8, 3.2, 1.6), (-3.6, 3.6, 1.6, 1.2), (-2.6, 2.4, 0.9, 1.3),     # Amerika
                         (2.6, 5.3, 6.0, 1.6), (1.4, 4.3, 3.0, 1.0), (3.8, 4.0, 2.4, 1.2),       # Avrasya
                         (1.0, 2.6, 1.2, 1.6), (-0.6, 5.0, 1.0, 0.6)]:
        m.box(B + V(x, y, -8.72), (w, h, 0.04), SCR)
    m.box(B + V(0, 8.2, -8.7), (4.4, 1.0, 0.08), 50)                 # START
    console(m, B + V(0, 0, -2.6), pi, 3.0)
    m.box(B + V(0.9, 1.15, -2.05), (0.45, 0.18, 0.3), 32)              # kırmızı telefon
    m.rod(B + V(0.72, 1.3, -2.05), B + V(1.08, 1.3, -2.05), 0.07, 32, n=8)
    for row in range(2):
        for d in (-1, 1):
            console(m, B + V(d * 5.5, 0, 0.5 + 3.4 * row), pi, 2.6)
    for x in (-9.5, 9.5):
        for z in (-7, -2, 3):
            m.box(B + V(x, 1.5, z), (1.0, 3.0, 1.6), PANEL)           # dolap bilgisayarlar
            m.box(B + V(x - np.sign(x) * 0.52, 2.2, z), (0.02, 0.6, 0.6), 48)

    # --- uzay: Dünya, bulutlar
    m.ball(SP + V(0, -62, -20), (60, 60, 60), EARTH, n=64, m=40)
    for i in range(40):
        a, b = float(rng.uniform(-0.5, 0.5)), float(rng.uniform(-0.25, 0.45))
        c = SP + V(0, -62, -20) + 60.6 * V(sin(a) * cos(b), cos(a) * cos(b), sin(b))
        m.ball(c, (float(rng.uniform(1.5, 4)), 0.4, float(rng.uniform(1.0, 2.5))), 24, R=rot(a), n=12, m=6)


_m = [None]


def dress(hh, *acc):
    head, H = hh
    for a in acc:
        a(_m[0], head, H)


def petrov_at(m, t, p, yaw, **kw):
    hh = pose(m, t, petrov, p, yaw=yaw, id="petrov", **kw)
    dress(hh, A.sovyet_kep)
    return hh


def ops(m, t, panic=0.0, relief=0.0):
    for i, (x, z) in enumerate([(-5.5, 1.4), (5.5, 1.4), (-5.5, 4.8), (5.5, 4.8)]):
        p = B + V(x, 0, z) + V(0, 0, 0) * panic
        up = panic * (0.6 + 0.4 * sin(7 * t + i))
        hands = None
        if panic > 0.3 and relief < 0.5:
            hands = (p + V(-0.5, 2.6 + 0.3 * up, -0.3), p + V(0.5, 2.6 + 0.3 * up, -0.3)) if i % 2 else \
                    (p + V(-0.45, 2.0, -0.6), p + V(0.45, 2.0, -0.6))
        hh = pose(m, t, OPS[i], p, yaw=pi + (0.5 * np.sign(-x) * panic if relief < 0.5 else 0.6 * np.sign(-x)),
                  id=f"op{i}", expression="surprised" if panic > 0.3 and relief < 0.5 else ("smile" if relief else "neutral"),
                  hands=hands, turn=0.3 * sin(5 * t + i) * panic * (1 - relief))
        dress(hh, A.gozluk if i == 2 else (lambda m_, h, H: None))


def arcs(m, prog, n=5, hi=-1):
    for i in range(n):
        a = B + V(-3.6 + 0.35 * i, 3.6 + 0.3 * i, -8.66)
        b = B + V(2.6 - 0.15 * i, 4.6 + 0.12 * i, -8.66)
        k = int(prog * 22)
        for j in range(k + 1):
            s = j / 22
            p = a + (b - a) * s + V(0, 2.4 * s * (1 - s) * (1 + 0.1 * i), 0)
            m.ball(p, (0.13, 0.13, 0.03), MISS, n=8, m=4)
        if k:
            m.ball(a + (b - a) * (k / 22) + V(0, 2.4 * (k / 22) * (1 - k / 22) * (1 + 0.1 * i), 0), (0.3, 0.3, 0.05),
                   MISS, n=10, m=6)


def lamps(m, t, on):
    blink = on and (int(t * 4) % 2 == 0)
    for x in (-7, 7):
        m.ball(B + V(x, 7.6, -8.6), (0.45, 0.45, 0.3), LAMP_ON if blink else LAMP_OFF, n=12, m=8)
    m.box(B + V(0, 8.2, -8.8), (5.0, 1.5, 0.05), LAMP_ON if blink else 63)


def phone_hand(p, hover):
    return (B + V(-0.5, 1.2, -2.1), B + V(0.9, 1.3 + 0.25 * hover, -2.0))


# ------------------------------------------------------------- sahneler
PP = B + V(0, 0, -1.0)


def s_kanca(m, t):
    arcs(m, ease(0.0, 2.2, t))
    lamps(m, t, True)
    ops(m, t, panic=1.0)
    petrov_at(m, t, PP, pi, expression="squint", hands=phone_hand(PP, 0.6 + 0.3 * sin(3 * t)),
              nod=-0.08, turn=0.15 * sin(2 * t))


def s_dis(m, t):
    hava.kar(m, m.eye, t, yogunluk=420)
    p = G(V(2.4, 0, -4.2))
    hh = pose(m, t, nobet, p, yaw=0.25, id="nobet", expression="squint", hands=(p + V(-0.4, 1.8, 0.5), p + V(0.2, 2.4, 0.6)))
    dress(hh, A.usanka)
    m.rod(p + V(-0.1, 1.2, 0.5), p + V(0.3, 3.0, 0.4), 0.05, 8, n=6)                # tüfek


def s_alarm(m, t):
    arcs(m, ease(9.3, 11.5, t))
    lamps(m, t, True)
    ops(m, t, panic=ease(9.25, 9.7, t))
    petrov_at(m, t, PP, pi, expression="surprised", hands=None if t < 10 else phone_hand(PP, 0.0),
              nod=-0.1 * ease(9.25, 9.6, t))


def s_gorev(m, t):
    arcs(m, 1.0)
    lamps(m, t, True)
    ops(m, t, panic=1.0)
    petrov_at(m, t, PP, pi, expression="squint", hands=phone_hand(PP, 0.4 + 0.4 * ease(12, 14.5, t)), nod=0.15)


def s_dusun(m, t):
    arcs(m, 1.0, hi=int((t - 18.9) * 3) if t > 18.9 else -1)
    lamps(m, t, True)
    ops(m, t, panic=1.0)
    petrov_at(m, t, PP, pi, expression="squint" if t < 18.5 else "determined", hands=phone_hand(PP, 0.1),
              turn=0.25 * sin(1.3 * t) if t < 18.5 else 0.0, nod=-0.05)


def s_ariza(m, t):
    arcs(m, 1.0 - ease(22.6, 23.7, t))
    lamps(m, t, t < 22.6)
    rel = ease(22.6, 23.2, t)
    ops(m, t, panic=1.0, relief=rel)
    up = ease(21.0, 21.5, t)
    petrov_at(m, t, PP, pi, expression="determined", hands=(B + V(-0.5, 1.2, -2.1), B + V(0.4, 1.3 + 1.2 * up, -1.6)),
              turn=0.3 * up)
    if up > 0.5:
        hp = B + V(0.35, 1.3 + 1.2 * up, -1.55)
        m.rod(hp + V(0, -0.2, 0), hp + V(0, 0.2, 0.05), 0.07, 32, n=8)


def s_uydu(m, t):
    k = (t - 23.74) / 4.3
    sat = SP + V(-6 + 4 * k, 6.0, -4.0)
    m.box(sat, (1.0, 1.4, 1.0), 48, R=rot(0.4 * k))
    for d in (-1, 1):
        m.box(sat + rot(0.4 * k) @ V(d * 2.2, 0, 0), (3.2, 0.06, 1.2), 35, R=rot(0.4 * k))
    m.ball(sat + V(0, -0.8, 0), (0.3, 0.3, 0.3), 63, n=10, m=6)
    # güneşin bulutlardan yansıması: parıltı
    glow = SP + V(4.0, -1.2, -18.0)
    pulse = 2.4 + 0.6 * sin(10 * t)
    m.ball(glow, (pulse, 0.25 * pulse, pulse), 46, n=16, m=8)
    if t > 25.0:
        for j in range(18):
            s = j / 17
            m.ball(sat + (glow - sat) * s, (0.07, 0.07, 0.07), MISS, n=6, m=4)


def s_final(m, t):
    arcs(m, 0.0)
    lamps(m, t, False)
    ops(m, t, panic=1.0, relief=1.0)
    petrov_at(m, t, PP, 0.0, expression="smile" if t < 29.8 else "determined", nod=0.05)


def animate(m, t):
    _m[0] = m
    for lim, f in ((5.04, s_kanca), (9.25, s_dis), (11.99, s_alarm), (14.9, s_gorev), (20.95, s_dusun),
                   (23.74, s_ariza), (27.97, s_uydu)):
        if t < lim:
            f(m, t)
            return
    s_final(m, t)


SHADER = """void deform(inout vec3 P,inout vec3 N){}
void paint(inout vec3 col,int k,vec3 P,vec3 n,float nl,float a,float grit){
    float lit=.45+.6*nl;
    if(k==20)col=mix(vec3(.82,.86,.94),vec3(.9,.93,1.),noise(P.xz*.4))*lit;
    if(k==200)col=vec3(.25,1.,.5)*(.8+.2*step(.5,fract(P.y*12.)));
    if(k==201)col=vec3(1.6,.12,.06);
    if(k==202){vec2 g=abs(fract(P.xy*1.2)-.5);col=vec3(.02,.08,.1)+vec3(0.,.12,.08)*step(.47,max(g.x,g.y));}
    if(k==203)col=vec3(2.2,1.,.25);
    if(k==204){float c=noise(P.xz*.06+P.y*.03);col=mix(vec3(.08,.22,.55),vec3(.22,.45,.2),step(.62,c))*lit;}
    if(k==205)col=mix(vec3(.38,.41,.38),vec3(.46,.48,.44),noise(P.xy*1.5+P.z))*lit;
    if(k==206){col=vec3(.28,.32,.3)*lit;float d=step(.85,noise(P.xy*9.+P.z*3.));col+=d*vec3(.9,.7,.1);}
    """ + VL.paint_glsl() + """
}
"""

SHOTS = [
    Shot("kanca", 0, [
        (-0.2, (300.0, 4.6, -4.0), (300.0, 4.6, -8.8), 60),
        (1.8, (300.0, 4.4, -2.6), (300.0, 4.4, -8.8), 62, 0),
        (2.4, (302.6, 3.0, -3.4), (300.0, 2.5, -1.0), 44, 0),
        (5.1, (302.3, 2.9, -3.1), (300.0, 2.5, -1.0), 40, 0),
    ], light="night", shadow=((300, 0, -2), 10), sd=0.3, rush=((1.9, 2.4),)),
    Shot("dis", 5.04, [
        (4.9, (3.0, 4.5, 14.0), (0.0, 4.0, -10.0), 56, 0),
        (9.3, (2.0, 3.2, 6.0), (0.5, 2.6, -6.0), 52, 0),
    ], light="night", shadow=((0, 0, -5), 16), sd=0.3),
    Shot("alarm", 9.25, [
        (9.1, (300.0, 4.6, 9.0), (300.0, 3.2, -6.0), 58, 0),
        (12.1, (300.0, 4.0, 7.0), (300.0, 3.0, -6.0), 56, 0),
    ], light="night", shadow=((300, 0, 0), 14), sd=0.3),
    Shot("gorev", 11.99, [
        (11.9, (303.4, 2.4, -1.4), (300.5, 1.5, -2.0), 44),
        (15.0, (302.9, 2.2, -1.6), (300.5, 1.5, -2.0), 38, 0),
    ], light="night", shadow=((300, 0, -2), 6), sd=0.3),
    Shot("dusun", 14.9, [
        (14.8, (302.6, 2.8, -3.6), (300.0, 2.5, -1.0), 44),
        (18.55, (302.0, 2.7, -3.0), (300.0, 2.5, -1.0), 36, 0),
        (18.75, (300.0, 4.6, -2.6), (300.0, 4.6, -8.8), 50, 0),
        (21.0, (300.0, 4.6, -3.4), (300.0, 4.6, -8.8), 54, 0),
    ], light="night", shadow=((300, 0, -2), 8), sd=0.3, rush=((18.55, 18.75),)),
    Shot("ariza", 20.95, [
        (20.9, (301.8, 2.8, -4.4), (300.0, 2.4, -1.2), 48),
        (23.8, (302.4, 3.4, -5.4), (300.0, 2.4, -0.5), 56, 0),
    ], light="night", shadow=((300, 0, -1), 10), sd=0.3),
    Shot("uydu", 23.74, [
        (23.6, (896.0, 9.0, 10.0), (899.0, 4.0, -6.0), 54),
        (28.0, (902.0, 8.0, 9.0), (902.0, 1.0, -12.0), 58, 0),
    ], light="night", shadow=((900, 0, -6), 30), sd=0.3),
    Shot("final", 27.97, [
        (27.9, (300.0, 2.6, 3.2), (300.0, 2.5, -1.0), 40),
        (31.0, (300.0, 2.6, 2.2), (300.0, 2.5, -1.0), 36, 0),
    ], light="night", shadow=((300, 0, -1), 8), sd=0.3),
]

scene = Scene(length=30.9, fps=30, shots=SHOTS, world=world, animate=animate, cast=CAST, shader=SHADER,
              signs=("", "START", "SERPUHOV-15"),
              cues=[(0.1, "chime"), (2.4, "thump"), (5.04, "wind"), (9.25, "crack"), (9.6, "chime"), (10.1, "chime"),
                    (11.99, "click"), (14.9, "rumble"), (18.6, "click"), (20.95, "click"), (23.74, "chime"),
                    (27.97, "chime")])
