"""Hazır CC0 modellerle kurulan dünyalar + bizim kostümlü karakterler (still ile bakılır)."""

import sys
from math import pi, sin
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parents[1] / "katalog"))
import aksesuar as A  # noqa: E402
import hava  # noqa: E402
import varlik as VL  # noqa: E402

from engine.camera import Shot
from engine.characters import CharacterSpec, pose
from engine.core import V
from engine.environments import terrain
from engine.scene import Scene

KH = "/home/claude/varliklar/kaykit-hex/addons/kaykit_medieval_hexagon_pack/Assets/gltf/"
KN = "/home/claude/varliklar/kenney/"


def kk(name, renk="blue"):
    return VL.yukle(f"{KH}buildings/{renk}/building_{name}_{renk}.gltf")


def kn(kit, name):
    return VL.yukle(VL.ara(KN + kit, name)[0])


def nat(name):
    return VL.yukle(next(p for p in VL.ara(KN + "kenney_natureKit_2.1", name) if p.stem == name))


def pir(name):
    return VL.yukle(next(p for p in VL.ara(KN + "kenney_piratekit_1.1", name) if p.stem == name and p.suffix == ".gltf"))


M = {
    "castle": kk("castle"), "windmill": kk("windmill"), "tavern": kk("tavern", "red"), "market": kk("market", "yellow"),
    "church": kk("church"), "homeA": kk("home_A", "red"), "homeB": kk("home_B", "green"), "well": kk("well"),
    "blacksmith": kk("blacksmith", "yellow"), "watermill": kk("watermill", "green"),
    "stall": kn("fantasy-town-kit-1.0", "stallGreen"), "stallR": kn("fantasy-town-kit-1.0", "stallRed"),
    "cart": kn("fantasy-town-kit-1.0", "cart"), "fountain": kn("fantasy-town-kit-1.0", "fountainRound"),
    "oak": nat("tree_oak"), "oakD": nat("tree_detailed"), "pine": nat("tree_pineTallB_detailed"),
    "rock": nat("rock_largeB"), "tent": nat("tent_detailedOpen"), "fire": nat("campfire_stones"),
    "palm": nat("tree_palmBend"), "cactus": nat("cactus_tall"), "flowers": nat("flower_yellowC"),
    "bush": nat("plant_bushLarge"), "log": nat("log_large"),
    "ship": pir("ship_dark"), "shipL": pir("ship_light"), "chest": pir("chest"), "cannon": pir("cannon"),
    "ptower": pir("tower"), "barrel": nat("stump_old"),
}
HW = "/home/claude/varliklar/KayKit-Halloween-Bits-1.0/"
CB = "/home/claude/varliklar/KayKit-City-Builder-Bits-1.0/"


def kb(kok, name):
    return VL.yukle(next(p for p in VL.ara(kok, name) if p.stem == name))


for n in ["crypt", "grave_A", "grave_B", "gravestone", "tree_dead_large", "tree_dead_medium", "fence", "fence_pillar",
          "lantern_standing", "pumpkin_orange_jackolantern", "coffin", "arch_gate", "candle_triple"]:
    M["h_" + n] = kb(HW, n)
for n in ["building_A", "building_B", "building_C", "building_D", "building_E", "building_F", "car_sedan", "car_taxi",
          "streetlight", "watertower", "bench", "trash_A"]:
    M["c_" + n] = kb(CB, n)
VL.kaydet(*M.values())

_N = [0]


def ch(style, body, clothes, skin="#ffd9b0", hair="#2a1a12", hat="#246776", expr="smile"):
    _N[0] += 1
    return CharacterSpec(f"m{_N[0]}", style, skin, body, clothes, hair=hair, hat=hat, ratio=1.07,
                         band=(1.03, 1.11), expression=expr)


X = [0.0, 200.0, 400.0, 600.0, 800.0, 1000.0]
CAST = [
    [(ch("plain", "#6b6f74", "#b8322a", expr="determined"), ["sovalye"], (-1.3, 0.4), 0.3),
     (ch("plain", "#5b3a8f", "#f0c84a", skin="#ffe3c4", expr="squint"), ["tac", "sakal"], (0.2, -0.3), 0.0),
     (ch("swept", "#2d6b3a", "#f0e0c0", expr="surprised"), ["bas_ortusu"], (1.5, 0.4), -0.3)],
    [(ch("curl", "#7a2a2a", "#e0c070", skin="#e9b98a"), ["fes", "biyik"], (-1.3, 0.4), 0.3),
     (ch("plain", "#c96b1c", "#f6e7c8", skin="#8d5a3b", expr="surprised"), ["sarik", "sakal"], (0.2, -0.3), 0.0),
     (ch("plain", "#1f4f8b", "#e8dcc0", expr="determined"), ["yeniceri", "biyik"], (1.5, 0.4), -0.3)],
    [(ch("plain", "#8f1f2a", "#e8d39a", skin="#f1c08f"), ["korsan", "biyik"], (-1.2, 0.4), 0.3),
     (ch("scarf", "#1f3f6b", "#f0e8d8", expr="surprised"), [], (0.3, -0.2), 0.0),
     (ch("knit", "#2d5f3a", "#e8d39a", hat="#b8322a", expr="determined"), [], (1.6, 0.4), -0.3)],
    [(ch("fur", "#7a3b1e", "#d9c49a", hair="#c96b1c", expr="determined"), ["viking", "sakal"], (-1.2, 0.4), 0.3),
     (ch("plain", "#6b4a2a", "#c8a878", expr="sad"), ["kesis"], (0.3, -0.2), 0.0),
     (ch("plain", "#8f5a2a", "#e8d39a"), ["kovboy"], (1.6, 0.4), -0.3)],
    [(ch("plain", "#2b2b3a", "#c8c0b0", skin="#f0e0d0", expr="surprised"), ["silindir", "biyik"], (-1.2, 0.4), 0.3),
     (ch("plain", "#4a3a5a", "#c8a878", expr="sad"), ["kesis"], (0.3, -0.2), 0.0),
     (ch("swept", "#6b2a2a", "#e0d0c0", expr="surprised"), ["bas_ortusu"], (1.6, 0.4), -0.3)],
    [(ch("bowler", "#3a3a4a", "#e0d6b0", expr="squint"), ["biyik"], (-1.2, 0.4), 0.3),
     (ch("driver", "#1f3f6b", "#f0e8d8"), [], (0.3, -0.2), 0.0),
     (ch("plain", "#8f1f2a", "#e8d39a", expr="surprised"), ["kep", "biyik"], (1.6, 0.4), -0.3)],
]


def ground(x, z):
    return np.zeros_like(np.asarray(x, float) + np.asarray(z, float))


def world(m):
    terrain(m, np.linspace(-60, 1080, 560), np.linspace(-120, 30, 100), ground)
    # 1) Ortaçağ kasabası
    o = V(X[0], 0, 0)
    VL.koy(m, M["castle"], o + V(0, 0, -34), yaw=0.2, boy=24)
    VL.koy(m, M["windmill"], o + V(-17, 0, -22), yaw=0.8, boy=11)
    VL.koy(m, M["tavern"], o + V(9, 0, -12), yaw=-0.5, boy=7)
    VL.koy(m, M["homeA"], o + V(-8, 0, -11), yaw=0.6, boy=6)
    VL.koy(m, M["homeB"], o + V(-14, 0, -8), yaw=0.9, boy=5.5)
    VL.koy(m, M["church"], o + V(17, 0, -24), yaw=-0.3, boy=13)
    VL.koy(m, M["well"], o + V(3.5, 0, -5), yaw=0.0, boy=2.4)
    for i, (x, z) in enumerate([(-22, -14), (22, -12), (-26, -30), (26, -36), (-4, -20)]):
        VL.koy(m, M["oak" if i % 2 else "oakD"], o + V(x, 0, z), yaw=i, boy=7 + i % 3)
    # 2) Pazar
    o = V(X[1], 0, 0)
    for i, x in enumerate([-7, -3.5, 3.5, 7]):
        VL.koy(m, M["stall" if i % 2 else "stallR"], o + V(x, 0, -7 - abs(x) * 0.3), yaw=0.15 * x / 7, boy=3.2)
    VL.koy(m, M["fountain"], o + V(0, 0, -12), boy=2.4)
    VL.koy(m, M["cart"], o + V(5, 0, -3), yaw=1.0, boy=1.8)
    VL.koy(m, M["market"], o + V(-12, 0, -18), yaw=0.5, boy=7)
    VL.koy(m, M["blacksmith"], o + V(12, 0, -19), yaw=-0.5, boy=7)
    VL.koy(m, M["watermill"], o + V(0, 0, -30), boy=9)
    # 3) Liman
    o = V(X[2], 0, 0)
    m.box(o + V(0, -0.05, -48), (160, 0.1, 80), 49)
    VL.koy(m, M["ship"], o + V(-4, -0.5, -22), yaw=1.4, boy=14)
    VL.koy(m, M["shipL"], o + V(16, -0.5, -40), yaw=2.2, boy=12)
    VL.koy(m, M["ptower"], o + V(-16, 0, -10), boy=9)
    VL.koy(m, M["chest"], o + V(2.5, 0, -2.5), yaw=0.4, boy=0.9)
    VL.koy(m, M["cannon"], o + V(-3, 0, -3), yaw=0.8, boy=1.2)
    for i, x in enumerate([-12, 12, 20]):
        VL.koy(m, M["palm"], o + V(x, 0, -4 - i * 2), yaw=i, boy=8)
    # 4) Kamp / orman
    o = V(X[3], 0, 0)
    VL.koy(m, M["tent"], o + V(-4, 0, -6), yaw=0.6, boy=3)
    VL.koy(m, M["fire"], o + V(0.5, 0, -3.5), boy=0.7)
    VL.koy(m, M["log"], o + V(2.6, 0, -4.5), yaw=1.2, boy=0.6)
    for i in range(26):
        a = i * 2.39
        r = 9 + (i * 3.7) % 22
        VL.koy(m, M["pine" if i % 3 else "oak"], o + V(r * np.sin(a), 0, -10 - abs(r * np.cos(a))), yaw=i, boy=8 + i % 5)
    for i in range(6):
        VL.koy(m, M["rock" if i % 2 else "bush"], o + V(-8 + i * 3.3, 0, -9 - i % 3), yaw=i, boy=1.2 + i % 2)


def world2(m):
    o = V(X[4], 0, 0)
    VL.koy(m, M["h_crypt"], o + V(0, 0, -14), boy=7)
    VL.koy(m, M["h_arch_gate"], o + V(0, 0, -5), boy=4.5)
    for i in range(9):
        x = -9 + (i % 5) * 4.5
        z = -7 - (i // 5) * 5
        if abs(x) < 2:
            continue
        VL.koy(m, M[["h_grave_A", "h_grave_B", "h_gravestone"][i % 3]], o + V(x, 0, z), yaw=0.2 * i, boy=1.3)
    for x, z, n in [(-12, -10, "h_tree_dead_large"), (11, -12, "h_tree_dead_large"), (-6, -20, "h_tree_dead_medium"),
                    (8, -22, "h_tree_dead_medium")]:
        VL.koy(m, M[n], o + V(x, 0, z), yaw=x, boy=8)
    for x in (-3, 3):
        VL.koy(m, M["h_lantern_standing"], o + V(x, 0, -4), boy=2.2)
    VL.koy(m, M["h_pumpkin_orange_jackolantern"], o + V(2.4, 0, -1.6), boy=0.6)
    VL.koy(m, M["h_coffin"], o + V(-2.6, 0, -2.4), yaw=0.6, boy=0.7)
    o = V(X[5], 0, 0)
    for i, n in enumerate(["c_building_A", "c_building_B", "c_building_C", "c_building_D", "c_building_E", "c_building_F"]):
        side = -1 if i % 2 else 1
        VL.koy(m, M[n], o + V(side * 9, 0, -8 - (i // 2) * 9), yaw=-side * pi / 2, boy=10 + (i % 3) * 3)
    VL.koy(m, M["c_watertower"], o + V(-4, 0, -40), boy=14)
    VL.koy(m, M["c_car_sedan"], o + V(-2.5, 0, -7), yaw=0.1, boy=1.5)
    VL.koy(m, M["c_car_taxi"], o + V(2.5, 0, -14), yaw=pi, boy=1.5)
    for z in (-3, -13, -23):
        VL.koy(m, M["c_streetlight"], o + V(-4.8, 0, z), boy=4.5)
        VL.koy(m, M["c_streetlight"], o + V(4.8, 0, z), yaw=pi, boy=4.5)
    VL.koy(m, M["c_bench"], o + V(-4.2, 0, -1.5), yaw=pi / 2, boy=0.9)


_world1 = world


def world(m):
    _world1(m)
    world2(m)


def animate(m, t):
    m.uniforms.update(flash=0.0, burst=V(0, -50, 0))
    i = min(int(t), 5)
    o = V(X[i], 0, 0)
    for j, (sp, acc, (x, z), yaw) in enumerate(CAST[i]):
        head, H = pose(m, t, sp, o + V(x, 0, z), yaw=yaw, turn=0.1 * sin(j), nod=0.03, id=f"c{i}{j}")
        for a in acc:
            A.KATALOG.get(a, getattr(A, a, None))(m, head, H)
    if i == 3:
        m.air.smoke(o + V(0.5, 0.5, -3.5), t, r=0.5)
        hava.sis(m, o + V(0, 0, -14), t, genislik=36, yogunluk=40)
    if i == 2:
        hava.yaprak(m, m.eye, t)
    if i == 4:
        hava.sis(m, o + V(0, 0, -10), t, genislik=34, yogunluk=60, yukseklik=0.8)
    if i == 5:
        hava.yagmur(m, m.eye, t, yogunluk=1200)


SHADER = """void deform(inout vec3 P,inout vec3 N){}
void paint(inout vec3 col,int k,vec3 P,vec3 n,float nl,float a,float grit){
    float lit=.45+.6*nl;
    if(k==20){
        vec3 base=mix(vec3(.3,.55,.2),vec3(.42,.64,.24),noise(P.xz*.08));
        if(P.x>100.&&P.x<300.)base=mix(vec3(.66,.6,.5),vec3(.75,.7,.6),noise(P.xz*.5));
        if(P.x>300.&&P.x<500.)base=mix(vec3(.93,.8,.55),vec3(.98,.88,.62),noise(P.xz*.2));
        if(P.x>700.&&P.x<900.)base=mix(vec3(.22,.26,.2),vec3(.32,.3,.24),noise(P.xz*.3));
        if(P.x>900.){base=vec3(.35,.36,.4)*(.9+.1*noise(P.xz*.5));
            if(abs(P.x-1000.)<4.)base=vec3(.2,.21,.24)+vec3(.6)*step(abs(P.x-1000.),.12)*step(.5,fract(P.z*.25));}
        col=base*lit;
    }
    """ + VL.paint_glsl() + """
}
"""

LIGHTS = ["noon", "col", "aksam", "dawn", "night", "firtina"]
SHOTS = []
for i in range(6):
    x = X[i]
    SHOTS.append(Shot(f"s{i}", i, [(i - 0.2, (x + 2.0, 3.0, 9.0), (x, 3.2, -8), 56),
                                    (i + 1.2, (x + 2.0, 3.0, 9.0), (x, 3.2, -8), 56)],
                      light=LIGHTS[i], shadow=((x, 0, -8), 22), sd=0.1))

scene = Scene(length=6.0, fps=30, shots=SHOTS, world=world, animate=animate,
              cast=tuple(c[0] for grp in CAST for c in grp), shader=SHADER)
