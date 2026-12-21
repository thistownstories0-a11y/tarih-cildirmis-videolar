"""Örnek dünyalar: kostüm + mekân + hava birleşimleri (still ile bakılır)."""

import sys
from math import pi, sin
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parents[1] / "katalog"))
import aksesuar as A  # noqa: E402
import hava  # noqa: E402
import mekan  # noqa: E402

from engine.camera import Shot
from engine.characters import CharacterSpec, pose
from engine.core import V
from engine.environments import terrain
from engine.scene import Scene

_N = [0]


def ch(style, body, clothes, skin="#ffd9b0", hair="#2a1a12", hat="#246776", expr="smile"):
    _N[0] += 1
    return CharacterSpec(f"d{_N[0]}", style, skin, body, clothes, hair=hair, hat=hat, ratio=1.07,
                         band=(1.03, 1.11), expression=expr)


X = [0.0, 150.0, 300.0, 450.0, 600.0, 760.0]
SCENES = [
    # (ad, ışık, [(spec, aksesuarlar, (x,z), yaw)])
    ("carsi", "firtina", [
        (ch("plain", "#1f4f8b", "#e8dcc0", expr="determined"), ["yeniceri", "biyik"], (-1.6, 0), 0.3),
        (ch("curl", "#7a2a2a", "#e0c070", skin="#e9b98a"), ["fes", "biyik"], (0, -0.6), 0.0),
        (ch("swept", "#2d6b3a", "#f0e0c0", expr="surprised"), ["bas_ortusu"], (1.6, 0), -0.3),
        (ch("plain", "#c96b1c", "#f6e7c8", skin="#8d5a3b", expr="squint"), ["sarik", "sakal"], (0.8, -2.4), -0.1),
    ]),
    ("col", "col", [
        (ch("plain", "#f2e2b8", "#d8b13a", skin="#c98a5a", expr="determined"), ["firavun"], (0, 0), 0.0),
        (ch("plain", "#e8dcc0", "#b89a60", skin="#a86f45", expr="surprised"), ["kesis"], (-1.6, -0.8), 0.4),
        (ch("plain", "#e8dcc0", "#b89a60", skin="#8d5a3b"), ["bas_ortusu"], (1.6, -0.8), -0.4),
    ]),
    ("kale", "dawn", [
        (ch("plain", "#6b6f74", "#b8322a", expr="determined"), ["sovalye"], (-1.1, 0.3), 0.3),
        (ch("plain", "#5b3a8f", "#f0c84a", skin="#ffe3c4", expr="squint"), ["tac", "sakal"], (0.1, -0.5), 0.0),
        (ch("plain", "#6b4a2a", "#c8a878", expr="sad"), ["kesis"], (1.6, 0), -0.3),
    ]),
    ("liman", "aksam", [
        (ch("plain", "#8f1f2a", "#e8d39a", skin="#f1c08f", expr="smile"), ["korsan", "biyik"], (-1.4, 0), 0.3),
        (ch("scarf", "#1f3f6b", "#f0e8d8"), [], (0.2, -0.6), 0.0),
        (ch("knit", "#2d5f3a", "#e8d39a", hat="#b8322a", expr="surprised"), [], (1.6, 0), -0.3),
    ]),
    ("koy", "alpine", [
        (ch("fur", "#7a3b1e", "#d9c49a", hair="#c96b1c", expr="determined"), ["viking", "sakal"], (-1.4, 0), 0.3),
        (ch("plain", "#2b2b3a", "#e0d6b0", expr="squint"), ["silindir", "biyik", "gozluk"], (0.2, -0.6), 0.0),
        (ch("plain", "#1d2b52", "#c0a060", expr="smile"), ["kep", "biyik"], (1.6, 0), -0.3),
    ]),
]
NEW = [("yeniceri", ch("plain", "#1f4f8b", "#e8dcc0")), ("firavun", ch("plain", "#f2e2b8", "#d8b13a", skin="#c98a5a")),
       ("kovboy", ch("plain", "#8f5a2a", "#e8d39a")), ("kesis", ch("plain", "#6b4a2a", "#c8a878")),
       ("sovalye", ch("plain", "#6b6f74", "#b8322a")), ("kep", ch("plain", "#1d2b52", "#c0a060")),
       ("bas_ortusu", ch("swept", "#2d6b3a", "#f0e0c0"))]
NS = len(SCENES)


def ground(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float)
    dunes = np.where((x > 100) & (x < 220), 1.3 * np.sin(x * 0.12 + z * 0.07) * np.clip(-z / 20, 0, 1), 0)
    return dunes


SHADER = """void deform(inout vec3 P,inout vec3 N){}
void paint(inout vec3 col,int k,vec3 P,vec3 n,float nl,float a,float grit){
    float lit=.45+.6*nl;
    if(k==20){
        vec3 base=mix(vec3(.24,.5,.18),vec3(.4,.62,.22),noise(P.xz*.08));
        if(P.x<70.){base=mix(vec3(.62,.58,.52),vec3(.72,.68,.6),noise(P.xz*.6));
            base*=.85+.15*step(.5,fract(P.x*.5))*step(.5,fract(P.z*.5));}
        else if(P.x<220.)base=mix(vec3(.93,.76,.45),vec3(.98,.86,.58),noise(P.xz*.1));
        else if(P.x<370.)base=mix(vec3(.3,.46,.2),vec3(.45,.4,.28),noise(P.xz*.2));
        else if(P.x<520.)base=mix(vec3(.82,.72,.52),vec3(.6,.52,.4),noise(P.xz*.3));
        else if(P.x<680.)base=mix(vec3(.92,.95,1.),vec3(.8,.86,.95),noise(P.xz*.2));
        col=base*lit;
    }
    if(k==63)col=vec3(.62,.64,.68)*(.45+.65*nl)+.25*pow(sat(nl),8.);
}
"""


def world(m):
    xs = np.linspace(-60, 860, 460)
    zs = np.linspace(-100, 30, 110)
    terrain(m, xs, zs, ground)
    mekan.carsi(m, V(X[0], 0, 4))
    mekan.col(m, V(X[1], 0, 0))
    mekan.kale(m, V(X[2], 0, 0))
    mekan.orman(m, V(X[2], 0, -10), n=30, alan=40)
    mekan.liman(m, V(X[3], 0, 0))
    mekan.koy(m, V(X[4], 0, 0))
    mekan.orman(m, V(X[4], 0, -20), n=40, alan=45)


def animate(m, t):
    m.uniforms.update(flash=0.0, burst=V(0, -50, 0))
    i = int(t)
    if i < NS:
        name, _, cast = SCENES[i]
        o = V(X[i], 0, 0)
        for j, (sp, acc, (x, z), yaw) in enumerate(cast):
            head, H = pose(m, t, sp, o + V(x, 0, z), yaw=yaw, turn=0.1 * sin(j), nod=0.03, id=f"s{i}{j}")
            for a in acc:
                A.KATALOG.get(a, getattr(A, a, None))(m, head, H)
        if name == "carsi":
            hava.yagmur(m, m.eye, t, yogunluk=1100)
            hava.simsek(m, t, [0.45], o + V(-6, 30, -40))
        if name == "col":
            hava.kum_firtinasi(m, m.eye, t)
        if name == "kale":
            hava.sis(m, o + V(0, 0, -8), t, genislik=40, yogunluk=70)
        if name == "koy":
            hava.kar(m, m.eye, t)
    else:
        k = i - NS
        for j, (a, sp) in enumerate(NEW):
            p = V(X[5] + (j - 3) * 1.7, 0, -(j % 2) * 2.2)
            head, H = pose(m, t, sp, p, yaw=0.0, nod=0.02, id=f"n{j}")
            A.KATALOG[a](m, head, H)


SHOTS = []
for i, (name, light, _) in enumerate(SCENES):
    x = X[i]
    SHOTS.append(Shot(name, i, [(i - 0.2, (x + 1.5, 2.6, 7.5), (x, 2.6, -6), 54),
                                (i + 1.2, (x + 1.5, 2.6, 7.5), (x, 2.6, -6), 54)],
                      light=light, shadow=((x, 0, -4), 16), sd=0.1))
SHOTS.append(Shot("yeni", NS, [(NS - 0.2, (X[5], 5.0, 12.5), (X[5], 1.6, -1.0), 50),
                              (NS + 1.2, (X[5], 5.0, 12.5), (X[5], 1.6, -1.0), 50)],
                  light="noon", shadow=((X[5], 0, 0), 8), sd=0.1))

scene = Scene(length=float(NS + 1), fps=30, shots=SHOTS, world=world, animate=animate,
              cast=tuple([c[0] for s in SCENES for c in s[2]] + [sp for _, sp in NEW]), shader=SHADER)
