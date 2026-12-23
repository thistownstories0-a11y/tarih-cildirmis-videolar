"""Hachiko, Tokyo 1925-1935: ölen sahibini Shibuya İstasyonu'nda dokuz yıl bekleyen köpek."""

import sys
from math import cos, pi, sin
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parents[1] / "katalog"))
import aksesuar as A  # noqa: E402
import hava  # noqa: E402
from hayvan import PAINT_GLSL, kopek  # noqa: E402

from engine.animation import walk  # noqa: E402
from engine.camera import Shot  # noqa: E402
from engine.characters import CharacterSpec, pose  # noqa: E402
from engine.core import V, ease, roll, rot, tilt  # noqa: E402
from engine.environments import terrain  # noqa: E402
from engine.scene import Scene  # noqa: E402

_N = [0]


def ch(style, body, clothes, skin="#f3d2b0", hair="#1a1410", hat="#2a2a30", expr="neutral"):
    _N[0] += 1
    return CharacterSpec(f"k{_N[0]}", style, skin, body, clothes, hair=hair, hat=hat, ratio=1.07,
                         band=(1.03, 1.11), expression=expr)


prof = ch("bowler", "#2e2e36", "#efece4", skin="#f0cfa8", hair="#3a3a3a", hat="#24242a", expr="smile")
sef = ch("plain", "#1c2a4a", "#e8e4d8", skin="#eccaa4", hair="#1a1410")
YOLCU = [ch(s, b, c, skin=k, hair="#141010", hat=h) for s, b, c, k, h in [
    ("swept", "#b8456a", "#f3e2c8", "#f6d6b8", "#2a2a30"),
    ("plain", "#3a3f4a", "#e6e2d6", "#eccaa4", "#2a2a30"),
    ("curl", "#3a5a8a", "#efe2c8", "#f6d6b8", "#2a2a30"),
    ("brim", "#5a4a3a", "#e6e0d0", "#e8c49c", "#d8c48a"),
    ("scarf", "#7a3a2a", "#e8dcc4", "#f0cfa8", "#6a2a2a"),
    ("swept", "#2f6a5a", "#f0e6d0", "#f6d6b8", "#2a2a30")]]
MODERN = [ch(s, b, c, skin=k, hair=hh) for s, b, c, k, hh in [
    ("curl", "#e85a3a", "#2a2a3a", "#f6d6b8", "#2a1a12"), ("plain", "#3a8ad8", "#f0f0f0", "#eccaa4", "#1a1410"),
    ("swept", "#f0c040", "#3a3a4a", "#f3d2b0", "#5a3a2a"), ("knit", "#7a3ab8", "#e8e8e8", "#e0b890", "#1a1410")]]
CAST = (prof, sef, *YOLCU, *MODERN)

ST = V(0, 0, -8.0)       # istasyon kapısı
WOOD, ROOF, WALL, PINK, BRONZE, TRAM = 22, 61, 62, 58, 55, 60


def ground(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float)
    return 0.0 * x + 12 * np.clip((-z - 60) / 40, 0, None) ** 1.5


def jhouse(m, p, w, d, h, yaw, lantern=True):
    """1920'ler Tokyo dükkân-evi: beyaz duvar, koyu ahşap kirişler, çift kat kiremit çatı."""
    R = rot(yaw)
    m.box(p + R @ V(0, h / 2, 0), (w, h, d), WALL, R=R)
    for x in np.linspace(-w / 2, w / 2, 4):
        m.box(p + R @ V(x, h / 2, d / 2 + 0.03), (0.18, h, 0.08), WOOD, R=R)
    m.box(p + R @ V(0, h * 0.5, d / 2 + 0.03), (w, 0.18, 0.08), WOOD, R=R)
    m.box(p + R @ V(0, h * 0.45, d / 2 + 0.6), (w + 0.6, 0.12, 1.3), ROOF, R=R @ tilt(0.35))    # saçak
    for side in (-1, 1):
        m.box(p + R @ V(0, h + 0.7, side * d / 4), (w + 0.8, 0.15, d / 2 + 0.9), ROOF, R=R @ tilt(side * 0.55))
    m.box(p + R @ V(0, 0.9, d / 2 + 0.05), (w * 0.6, 1.8, 0.05), WOOD, R=R)                      # kapı/sürgü
    if lantern:
        for x in (-w / 3, w / 3):
            m.ball(p + R @ V(x, h * 0.42, d / 2 + 1.0), (0.22, 0.32, 0.22), 32, R=R, n=12, m=8)


def sakura(m, p, s=1.0):
    m.rod(p, p + V(0.3, 2.6 * s, 0), 0.22 * s, WOOD, n=8)
    for a in range(9):
        q = a * 0.7
        c = p + V(0.3 + 1.4 * s * cos(q) * (0.6 + 0.4 * (a % 2)), 3.0 * s + 0.6 * sin(a * 1.3) * s,
                  1.4 * s * sin(q) * (0.6 + 0.4 * (a % 2)))
        m.ball(c, (0.9 * s, 0.7 * s, 0.9 * s), PINK, n=12, m=8)


def station(m):
    o = ST
    m.box(o + V(0, 2.6, -3), (16, 5.2, 6), WALL)
    for x in np.arange(-8, 8.1, 2):
        m.box(o + V(x, 2.6, 0.03), (0.25, 5.2, 0.12), WOOD)
    m.box(o + V(0, 5.9, -3), (17.5, 0.2, 7.5), ROOF, R=tilt(0.0))
    for side in (-1, 1):
        m.box(o + V(0, 6.8, -3 + side * 1.9), (17.5, 0.18, 4.4), ROOF, R=tilt(side * 0.45))
    m.box(o + V(0, 3.8, 0.12), (7.5, 1.3, 0.2), 51)                       # SHIBUYA tabelası
    m.ball(o + V(0, 5.3, 0.15), (0.6, 0.6, 0.06), 13, n=20, m=8)           # saat
    m.box(o + V(0, 5.3, 0.2), (0.05, 0.45, 0.02), 8, R=roll(0.5))
    m.box(o + V(0, 1.5, 0.08), (4.0, 3.0, 0.08), 8)                         # kapı boşluğu
    m.box(o + V(0, 3.15, 0.9), (9.5, 0.15, 2.0), ROOF, R=tilt(0.18))        # giriş saçağı
    # raylar ve tramvay hattı direkleri
    for z in (-14.0, -12.6):
        m.box(V(0, 0.1, z), (120, 0.12, 0.15), 63)
    for x in range(-40, 41, 10):
        m.rod(V(x, 0, -10.6), V(x, 7, -10.6), 0.12, 22, n=6)
    m.box(V(0, 6.8, -13.3), (120, 0.04, 0.04), 8)


def world(m):
    terrain(m, np.linspace(-80, 80, 161), np.r_[np.linspace(-140, -60, 20, endpoint=False), np.linspace(-60, 40, 101)],
            ground)
    station(m)
    rng = np.random.default_rng(3)
    for side in (-1, 1):   # meydanın iki yanı: dükkân-evler
        for i, z in enumerate(np.arange(-6, 30, 6.2)):
            jhouse(m, V(side * 13.5, 0, z), 5.6, 5.0, float(rng.uniform(3.6, 5.2)), -side * pi / 2)
        for i, x in enumerate(np.arange(10, 60, 6.5)):
            jhouse(m, V(side * x, 0, -9 + 0.0 * i), 6.0, 5.0, float(rng.uniform(4, 6)), 0, lantern=False)
    for x, z in [(-6.5, -3.5), (7, -3.2), (-9, 3), (9, 4), (-9, 15), (9, 17), (-20, -18), (18, -20)]:
        sakura(m, V(x, 0, z), 1.1)
    for side in (-1, 1):   # istasyonun iki yanı bitişik binalar
        jhouse(m, V(side * 11.5, 0, -10), 6.0, 6.0, 6.5, 0, lantern=True)
    for i, x in enumerate(np.arange(-30, 31, 7.5)):   # istasyonun arkasından görünen yüksek binalar
        m.box(V(float(x), 6 + 2 * (i % 3), -26 - 2 * (i % 2)), (6.5, 12 + 4 * (i % 3), 6), WALL if i % 2 else 63)
        for y in range(2, 14 + 4 * (i % 3), 3):
            m.box(V(float(x), y, -22.9 - 2 * (i % 2)), (5.2, 0.9, 0.1), 49)
    for i, x in enumerate(np.arange(-60, 61, 7)):   # uzak sıra
        jhouse(m, V(float(x), 0, -24 - 3 * (i % 3)), 6.0, 5.0, 5.0 + 2 * (i % 2), 0, lantern=False)
    # zamanla değişen meydan: bugünkü heykel kaidesi aşağıda (sahne 7'de)


# ---------------------------------------------------------------- yardımcılar
_m = [None]


def dress(hh, *acc):
    head, H = hh
    for a in acc:
        a(_m[0], head, H)


def tram(m, t, x):
    p = V(x, 0, -13.3)
    m.box(p + V(0, 1.9, 0), (9.0, 2.6, 2.4), TRAM)
    m.box(p + V(0, 3.3, 0), (9.2, 0.25, 2.6), ROOF)
    for i in range(5):
        m.box(p + V(-3.4 + 1.7 * i, 2.4, 1.22), (1.1, 0.9, 0.05), 49)
    m.rod(p + V(0, 3.4, 0), p + V(1.5, 6.8, 0), 0.04, 8, n=4)
    for x2 in (-3, 3):
        for zz in (-1.05, 1.05):
            m.ball(p + V(x2, 0.45, zz), (0.45, 0.45, 0.08), 8, n=12, m=6)


def crowd(m, t, t0, n, seed, modern=False):
    rng = np.random.default_rng(seed)
    specs = MODERN if modern else YOLCU
    for i in range(n):
        side = 1 if i % 2 else -1
        x0 = side * float(rng.uniform(2, 9))
        z0 = float(rng.uniform(-6, 6))
        yaw = pi / 2 if side < 0 else -pi / 2
        st, cad = 0.65, 1.9
        start = V(x0, 0, z0)
        hh = walk(m, t, specs[i % len(specs)], start - rot(yaw) @ V(0, 0, t0 * st * cad), yaw, stride=st, cadence=cad,
                  id=f"y{i}", expression="neutral")
        if i % 3 == 0 and not modern:
            dress(hh, A.bas_ortusu)


def professor(m, t, p, yaw, walking=False, t0=0.0, **kw):
    if walking:
        st, cad = 0.6, 1.9
        hh = walk(m, t, prof, p - rot(yaw) @ V(0, 0, t0 * st * cad), yaw, stride=st, cadence=cad, id="prof", **kw)
    else:
        hh = pose(m, t, prof, p, yaw=yaw, id="prof", **kw)
    dress(hh, A.gozluk, lambda m_, h, H: A.biyik(m_, h, H, color=8))
    return hh


def hachi_sits(m, t, p, yaw=0.0, look=0.0, **kw):
    return kopek(m, t, p, yaw, otur=1.0, kuyruk=kw.pop("kuyruk", 0.15), bas=look, **kw)


# ---------------------------------------------------------------- sahneler
def s_kanca(m, t):
    """0-4.8: yalnız bekleyen köpek, kar yağıyor, insanlar geçip gidiyor."""
    hachi_sits(m, t, ST + V(0.6, 0, 3.0), 0.0, look=0.25)
    crowd(m, t, 0.0, 6, 1)
    hava.kar(m, m.eye, t)


def s_tokyo(m, t):
    """4.8-7.45: Tokyo, 1925 (sakura, tramvay)."""
    tram(m, t, -30 + 10 * (t - 4.8))
    crowd(m, t, 4.8, 6, 2)
    hava.yaprak(m, m.eye, t)


def s_karsila(m, t):
    """7.45-12.0: her akşam istasyonda profesörü karşılıyor."""
    pp0 = ST + V(0, 0, 0.8)
    arrive = 8.6
    if t < arrive:
        professor(m, t, pp0, 0.0, expression="smile")
    else:
        k = min(1.0, (t - arrive) / 2.2)
        if k < 1.0:
            professor(m, t, pp0, 0.0, walking=True, t0=arrive, expression="smile")
        else:
            professor(m, t, pp0 + V(0, 0, 0.6 * 1.9 * 2.2), 0.0, expression="smile", nod=0.25,
                      hands=(None, ST + V(0.45, 1.5, 4.0)))
    run = ease(8.0, 9.6, t)
    dp = ST + V(1.8 - 1.6 * run, 0, 8.4 - 3.2 * run)
    if t < 9.6:
        kopek(m, t, dp, pi + 0.3, kos=1.0, kuyruk=1.0, bas=0.2)
    else:
        kopek(m, t, dp, pi, kos=0.0, otur=0.0, kuyruk=1.0, bas=0.45)
    crowd(m, t, 7.45, 2, 3)


def s_donmuyor(m, t):
    """12.0-15.4: bir gün profesör dönmüyor: tren gelir, herkes iner, o yok."""
    hachi_sits(m, t, ST + V(0.4, 0, 3.0), 0.0, look=0.35 if t < 13.9 else -0.2, kuyruk=0.6 if t < 13.9 else 0.0)
    crowd(m, t, 12.0, 6, 4)
    hava.yagmur(m, m.eye, t, yogunluk=1100)


def s_ertesi(m, t):
    """15.4-19.4: ertesi gün yine geliyor, sonraki gün de..."""
    k = ease(15.6, 17.6, t)
    if t < 17.6:
        kopek(m, t, V(9 - 8.4 * k, 0, 6 - 3 * k), -pi / 2 - 0.3, kos=0.5, kuyruk=0.3)
    else:
        hachi_sits(m, t, V(0.6, 0, 3.0), 0.0, look=0.3)
    crowd(m, t, 15.4, 4, 5)


def s_mevsim(m, t):
    """19.4-22.9: dokuz yıl, her gün aynı saatte (mevsimler geçer)."""
    hachi_sits(m, t, ST + V(0.6, 0, 3.0), 0.0, look=0.25, olcek=1.0 if t < 21 else 0.96)
    seg = int((t - 19.4) / 0.88)
    if seg == 0:
        hava.yaprak(m, m.eye, t)
    elif seg == 2:
        hava.yaprak(m, m.eye, t)
    elif seg >= 3:
        hava.kar(m, m.eye, t)


def s_heykel(m, t):
    """22.9-26.1: bugün istasyonun önünde onun heykeli var."""
    base = ST + V(0.6, 0, 3.4)
    m.box(base + V(0, 0.55, 0), (1.6, 1.1, 2.2), 63)
    kopek(m, 0.0, base + V(0, 1.1, 0), 0.0, otur=1.0, kuyruk=0.0, bas=0.3, renk=BRONZE)
    for i in range(4):   # bugünün insanları fotoğraf çekiyor
        a = -0.9 + 0.6 * i
        p = base + V(4.2 * sin(a) + (1.2 if sin(a) > 0 else -1.2), 0, 2.2 * cos(a) - 1.0)
        yaw = a + pi
        pose(m, t, MODERN[i], p, yaw=yaw, id=f"m{i}", expression="smile",
             hands=(p + rot(yaw) @ V(-0.2, 2.4, 0.6), p + rot(yaw) @ V(0.2, 2.4, 0.6)))
        m.box(p + rot(yaw) @ V(0, 2.45, 0.7), (0.45, 0.3, 0.06), 8, R=rot(yaw))


def s_final(m, t):
    """26.1-28.5: sen birini bu kadar bekler miydin?"""
    base = ST + V(0.6, 0, 3.4)
    m.box(base + V(0, 0.55, 0), (1.6, 1.1, 2.2), 63)
    kopek(m, 0.0, base + V(0, 1.1, 0), 0.0, otur=1.0, kuyruk=0.0, bas=0.3, renk=BRONZE)
    for i in range(7):   # kaideye bırakılmış çiçekler
        m.ball(base + V(-0.6 + 0.2 * i, 1.15, 1.05), (0.09, 0.09, 0.09), (32, 58, 46)[i % 3], n=8, m=6)
    hava.yaprak(m, m.eye, t)


def animate(m, t):
    _m[0] = m
    m.uniforms.update(flash=0.0, burst=V(0, -50, 0))
    for lim, f in ((4.8, s_kanca), (7.45, s_tokyo), (12.0, s_karsila), (15.4, s_donmuyor), (19.4, s_ertesi),
                   (22.9, s_mevsim), (26.1, s_heykel)):
        if t < lim:
            f(m, t)
            return
    s_final(m, t)


SHADER = """void deform(inout vec3 P,inout vec3 N){}
void paint(inout vec3 col,int k,vec3 P,vec3 n,float nl,float a,float grit){
    float lit=.45+.6*nl;
    if(k==20){
        vec2 q=P.xz*vec2(.9,.9);
        float tile=smoothstep(.04,.09,abs(fract(q.x)-.5))*smoothstep(.04,.09,abs(fract(q.y+.5*floor(q.x))-.5));
        vec3 base=mix(vec3(.55,.52,.48),vec3(.64,.6,.55),noise(P.xz*.5))*(.85+.15*tile);
        if(P.z<-11.&&P.z>-16.)base=vec3(.42,.38,.34);
        if(P.z<-60.)base=mix(vec3(.4,.52,.38),vec3(.5,.6,.44),noise(P.xz*.05));
        col=base*lit;
    }
    if(k==62)col=vec3(.94,.9,.82)*lit;
    if(k==61)col=vec3(.24,.26,.3)*lit+.03*grit;
    if(k==58)col=mix(vec3(.98,.72,.82),vec3(1.,.84,.9),noise(P.xz*3.+P.y))*(.55+.5*nl);
    if(k==55)col=mix(vec3(.45,.34,.18),vec3(.62,.5,.28),nl)*(.6+.6*pow(max(nl,0.),6.))+vec3(.15,.12,.06)*pow(max(nl,0.),12.);
    if(k==60)col=vec3(.22,.42,.3)*lit;
    """ + PAINT_GLSL + """
}
"""

D = ST + V(0.6, 0, 3.0)
SHOTS = [
    Shot("kanca", 0, [
        (-0.2, (0.9, 1.4, 0.8), (0.6, 1.6, -5.0), 34),
        (2.4, (1.6, 2.0, 3.0), (0.4, 2.2, -6.0), 46, 0),
        (4.9, (2.6, 3.4, 9.0), (0.0, 3.0, -8.0), 54, 0),
    ], light="dusk", shadow=((0, 0, -4), 16), sd=0.3),
    Shot("tokyo", 4.8, [
        (4.6, (-3.0, 5.0, 14.0), (0.0, 4.0, -10.0), 60, 1),
        (7.6, (-1.5, 3.6, 10.0), (0.0, 3.6, -8.0), 58, 0),
    ], light="dawn", shadow=((0, 0, 0), 30), sd=0.3),
    Shot("karsila", 7.45, [
        (7.3, (3.5, 2.6, 9.0), (0.4, 2.0, -4.0), 46),
        (9.6, (2.4, 2.2, 6.0), (0.2, 1.8, -3.5), 42, 0),
        (12.1, (1.6, 2.4, 3.2), (0.0, 2.0, -4.4), 40, 0),
    ], light="aksam", shadow=((0, 0, -4), 14), sd=0.3),
    Shot("donmuyor", 12.0, [
        (11.9, (-3.0, 2.4, 3.6), (0.6, 2.0, -6.0), 46),
        (13.9, (-1.6, 1.4, 1.6), (0.6, 1.4, -5.0), 38, 0),
        (15.5, (-0.4, 1.2, 0.0), (0.6, 1.5, -5.0), 32, 0),
    ], light="night", shadow=((0, 0, -5), 12), sd=0.35),
    Shot("ertesi", 15.4, [
        (15.3, (6.0, 3.0, 12.0), (3.0, 1.0, 3.0), 50),
        (19.5, (2.0, 2.4, 7.5), (0.4, 1.4, -3.0), 44, 0),
    ], light="dawn", shadow=((2, 0, 2), 14), sd=0.3),
    Shot("bahar", 19.4, [(19.2, (1.2, 1.5, 0.8), D + V(0, 1.6, 0), 40), (20.4, (1.2, 1.5, 0.8), D + V(0, 1.6, 0), 40)],
         light="dawn", shadow=(D, 8), sd=0.3),
    Shot("yaz", 20.28, [(20.2, (1.2, 1.5, 0.8), D + V(0, 1.6, 0), 40), (21.3, (1.2, 1.5, 0.8), D + V(0, 1.6, 0), 40)],
         light="noon", shadow=(D, 8), sd=0.3),
    Shot("guz", 21.16, [(21.1, (1.2, 1.5, 0.8), D + V(0, 1.6, 0), 40), (22.1, (1.2, 1.5, 0.8), D + V(0, 1.6, 0), 40)],
         light="aksam", shadow=(D, 8), sd=0.3),
    Shot("kis", 22.04, [(22.0, (1.2, 1.5, 0.8), D + V(0, 1.6, 0), 40), (23.0, (1.4, 1.6, 1.4), D + V(0, 1.6, 0), 42)],
         light="night", shadow=(D, 8), sd=0.35),
    Shot("heykel", 22.9, [
        (22.8, (0.8, 1.6, 0.6), (0.6, 2.0, -4.6), 40),
        (26.2, (1.6, 2.6, 4.0), (0.6, 2.0, -4.6), 50, 0),
    ], light="noon", shadow=((0.6, 0, -4.6), 14), sd=0.3),
    Shot("final", 26.1, [
        (26.0, (1.0, 2.2, -1.6), (0.6, 2.1, -4.6), 34),
        (28.6, (1.2, 2.6, 0.4), (0.6, 2.2, -4.6), 42, 0),
    ], light="aksam", shadow=((0.6, 0, -4.6), 10), sd=0.3),
]

scene = Scene(length=28.6, fps=30, shots=SHOTS, world=world, animate=animate, cast=CAST, shader=SHADER,
              signs=("", "", "SHIBUYA"),
              cues=[(0.1, "chime"), (4.8, "rumble"), (7.45, "chime"), (9.0, "click"), (12.0, "rumble"),
                    (15.4, "wind"), (19.4, "chime"), (20.28, "chime"), (21.16, "chime"), (22.04, "chime"),
                    (22.9, "chime"), (26.1, "chime")])
