"""Liechtenstein, 1866: 80 soldiers march to an Alpine pass and 81 come home."""

from math import cos, pi, sin

import numpy as np

from engine.animation import gesture, turn, walk
from engine.camera import Shot
from engine.characters import CharacterSpec, pose
from engine.characters.presets import mayor
from engine.core import V, rot, up
from engine.environments import bank, house, lantern, pine, terrain, tower
from engine.scene import Scene

# ---------------------------------------------------------------- cast
soldier = CharacterSpec("Asker", "knit", "#ffd9b0", "#25386b", "#d9b24a", hair="#3a2416",
                        hat="#b8322a", ratio=1.07, band=(1.03, 1.11), expression="determined")
extra = CharacterSpec("Misafir", "swept", "#ffdcb8", "#eae4d4", "#3f6b3a", hair="#6b3d1f",
                      ratio=1.06, band=(1.02, 1.10), expression="smile")
chief = CharacterSpec("Komutan", "curl", "#ffd4a8", "#1d2b52", "#e0b84e", hair="#d8d2c8",
                      ratio=1.08, band=(1.04, 1.12), expression="determined")
runner = CharacterSpec("Ulak", "knit", "#ffd2a6", "#2d5f3a", "#f0d9a0", hat="#e3a63a",
                       ratio=1.07, band=(1.03, 1.11), expression="surprised")


# ---------------------------------------------------------------- land
def ground(x, z):
    """Village floor near z>0, a long forested slope to the north, a saddle (the pass) at z=-70."""
    x, z = np.asarray(x, float), np.asarray(z, float)
    climb = np.clip(-z - 8, 0, 62) * 0.38
    ridge = np.clip(-z - 20, 0, None) / 50
    side = ridge * (0.011 * x ** 2) + np.clip(-z - 70, 0, None) * 0.9
    roll_ = 0.5 * np.sin(x * 0.21 + z * 0.13) + 0.35 * np.sin(x * 0.07 - z * 0.19)
    knoll = 5.5 * np.exp(-(((x + 26) / 9) ** 2) - ((z - 6) / 8) ** 2)
    return climb + side + roll_ * np.clip((-z - 4) / 20, 0.15, 1) + knoll


def at(x, z, lift=0.0):
    return V(x, float(ground(x, z)) + lift, z)


PASS = at(0, -68)
CASTLE = at(-26, 6) + up * 0.2


def ranges(m, rng):
    """Rings of broken Alpine peaks around the valley, the far ones taller and snow-capped."""
    r = rng.uniform
    for j in range(46):
        a = j * 2.399
        dist = r(180, 300)
        R = rot(a)
        o = V(0, -6, -40) + R[:, 2] * dist
        ang = np.linspace(0, 2 * pi, 81)
        u = np.linspace(0, 1, 35)[:, None]
        h = dist * r(0.34, 0.7) * (1.25 if cos(a) < -0.2 else 1.0)
        radius = r(48, 105)
        folds = 1 + 0.1 * np.cos(7 * ang) + 0.07 * np.cos(12 * ang + j) + 0.075 * np.sin(19 * ang)
        dr = radius * ((1 - u) ** 1.12 * folds + u * (1 - u) * np.sin(5 * ang + u * 6) * 0.23)
        dr *= 1 + r(-0.05, 0.05, dr.shape)
        dr[:, -1] = dr[:, 0]
        q = np.stack((dr * np.sin(ang) + u * h * 0.18, u * h + 0 * dr, dr * np.cos(ang)), 2)
        m.add(q @ R.T + o, 21, r(0.3, 0.7), uv=q)


def forest(m, rng):
    r = rng.uniform
    placed = 0
    for i in range(2600):
        x, z = r(-110, 110), r(-140, 60)
        # keep the village street, the march road and the camp clearing open
        if z > -6 and abs(x) < 16:
            continue
        if -70 < z < -4 and abs(x - 0.06 * z) < 5.5:
            continue
        if z < -58 and abs(x) < 12 and z > -80:
            continue
        if abs(x + 26) < 9 and abs(z - 6) < 8:
            continue
        if z > 10 and abs(x) < 34:
            continue
        o = at(x, z, -0.15)
        near = abs(x) < 40 and z > -90
        h = r(4.5, 12.5) if near else r(6, 15)
        if near or i % 3 == 0:
            pine(m, o, h, phase=i * 0.37)
            placed += 1
        else:  # cheap far trees: two stacked cones
            for k in range(2):
                w = (0.26 - 0.06 * k) * h
                m.shape(o + up * k * h * 0.27, [0.02, w, w * 0.6, 0.01],
                        np.array([0.05, 0.22, 0.45, 0.7]) * h, 23, n=7)
        if i % 9 == 0:
            bank(m, o + up * 0.05, (r(1.2, 2.6), r(0.4, 0.8), r(1, 2)))
    # a fringe of tall pines framing the pass
    for x, z, h in [(-9, -64, 9), (-12, -70, 11), (-8, -75, 8), (10, -65, 10), (13, -71, 12), (8, -76, 9),
                    (-15, -60, 13), (16, -59, 12)]:
        pine(m, at(x, z, -0.1), h, phase=x)
    for x, z in [(-6, -66), (6, -66), (-4, -72), (5, -73)]:
        bank(m, at(x, z, 0.05), (1.8, 0.6, 1.4))


def village(m):
    chim = []
    for x, z, w, h, s in [(-10, 18, 7, 6, False), (11, 17, 8, 7, True), (-12, 30, 7, 6, False),
                          (12, 30, 7, 6.5, False), (-20, 42, 8, 7, True), (20, 42, 7, 6, False)]:
        o = at(x, z)
        chim.append(house(m, V(o[0], o[1] - 0.1, o[2]), w=w, h=h, c=(x + z) % 1, shop=s))
    tower(m, CASTLE + up * 6)
    for x, z in [(-5, 9), (5, 9), (-5, 24), (5, 24)]:
        lantern(m, at(x, z) + up * 2.4)
    return chim


CHIMNEYS = []


def world(m):
    rng = np.random.default_rng(1866)
    xs = np.r_[np.linspace(-260, -60, 40, endpoint=False), np.linspace(-60, 60, 241), np.linspace(60.5, 260, 40)]
    zs = np.r_[np.linspace(-260, -100, 40, endpoint=False), np.linspace(-100, 70, 341), np.linspace(70.5, 200, 30)]
    terrain(m, xs, zs, ground)
    ranges(m, rng)
    forest(m, rng)
    CHIMNEYS[:] = village(m)
    # the flagpole at the pass
    m.rod(PASS + V(3, 0, -2), up, 0.06, 44, n=8)
    m.box(PASS + V(3.75, 4.3, -2), V(1.5, 0.9, 0.04), 32)
    m.box(PASS + V(3.75, 4.0, -2), V(1.5, 0.3, 0.05), 35)


# ---------------------------------------------------------------- action
COLUMN = [(row, side) for row in range(5) for side in (-1, 1)]  # 10 visible soldiers stand for 80


def march(m, t, t0, start, yaw, face="determined", stride=0.62):
    for row, side in COLUMN:
        o = start + rot(yaw) @ V(side * 0.75, 0, -row * 1.25)
        h, H = walk(m, t - t0 + row * 0.13, soldier, V(o[0], o[1], o[2]), yaw, stride=stride, cadence=2.4,
                    nod=0.04 * sin(5 * t + row), expression=face, id=f"s{row}{side}")


def stand(m, t, base, face, look=0.0, bored=0.0):
    for row, side in COLUMN:
        o = base + V(side * 0.85 + 0.25 * row * side, 0, row * 1.2)
        o = V(o[0], float(ground(o[0], o[2])), o[2])
        sway = bored * 0.12 * sin(1.3 * t + row * 1.7 + side)
        pose(m, t, soldier, o, yaw=pi + 0.12 * side, turn=look + sway, nod=-0.1 * bored + 0.05 * sin(t + row),
             lean=bored * 0.05 * side, expression=face, id=f"p{row}{side}")


def lineup(m, t, base, face):
    """Ten soldiers in one row along X, the extra man at the far right end."""
    for k in range(10):
        o = base + V(k * 1.05 - 4.7, 0, 0)
        pose(m, t, soldier, o, yaw=0, nod=0.03 * sin(2 * t + k), expression=face, id=f"l{k}")
    o = base + V(10 * 1.05 - 4.7 + 0.15, 0, 0)
    wave = gesture(t, 28.0, 30.6)
    shrug = gesture(t, 31.6, 33.8)
    hands = None
    if wave > 0.01:
        hands = (None, o + V(0.55, 1.75 + 0.55 * wave + 0.15 * sin(14 * t), 0.15))
    pose(m, t, extra, o, yaw=-0.2 * shrug, turn=0.25 * sin(1.7 * t) * shrug, nod=0.1 * shrug,
         hands=hands, expression="smile" if shrug < 0.5 else "squint", id="extra")


def animate(m, t):
    m.air.snow(m.eye, t, count=380 if t < 21 else 220, span=18)
    for c in CHIMNEYS:
        m.air.smoke(c + up * 0.4, t, r=0.6)
    if t < 7.6:  # march out of the village towards the mountains (north = -Z)
        march(m, t, 0, at(0, 22), pi, face="determined")
        cheer = gesture(t, 0.3, 7)
        for k, (x, z) in enumerate([(-6, 13), (6, 14), (-7, 19), (7, 21)]):
            hands = (None, at(x, z) + V(0.3, 1.9 + 0.4 * cheer * (0.5 + 0.5 * sin(9 * t + k)), 0.1))
            pose(m, t, mayor if k == 0 else runner, at(x, z), yaw=0.5 * (1 if x < 0 else -1) + pi / 2 * 0,
                 hands=hands, expression="smile", id=f"v{k}")
    elif t < 12.4:  # climbing the forest road to the pass
        start = at(0.0, -40)
        march(m, t, 7.6, start, pi, face="determined", stride=0.5)
    elif t < 20.7:  # waiting at the pass: nothing happens, for weeks
        bored = min(1.0, (t - 12.4) / 3)
        stand(m, t, PASS + V(0, 0, 3), "blink" if (t % 3.1) < 0.12 else ("squint" if t > 16 else "neutral"),
              look=0.5 * sin(0.4 * t), bored=bored)
    elif t < 25.6:  # the news arrives, everyone marches home
        if t < 23.1:
            stand(m, t, PASS + V(0, 0, 3), "surprised" if t > 21.9 else "squint", look=-0.3)
            k = min(1.0, (t - 20.7) / 1.2)
            o = at(-1.0 + 0 * k, -50 - 13 * k)
            walk(m, t, runner, at(-1.2, -48), pi, stride=0.9, cadence=3.6, running=True,
                 wave=gesture(t, 21.0, 23.0), expression="surprised", id="ulak")
        else:
            march(m, t, 23.1, at(0, -64), 0, face="smile", stride=0.66)
    elif t < 34.6:  # the count in the village square
        lineup(m, t, at(0, 12), "neutral" if t < 26.7 else "surprised")
        cx = -6.2 + min(1.0, max(0.0, (t - 25.6) / 1.0)) * 0.0
        count = min(10.0, max(0.0, (t - 24.3) * 9))
        look = turn(t, 25.7, 26.4, -0.4, 0.55) + 0.25 * gesture(t, 26.7, 27.9)
        pose(m, t, chief, at(-7.4, 14.2), yaw=pi / 2 + 0.25, turn=look, nod=-0.05 + 0.2 * gesture(t, 26.7, 27.6),
             expression="surprised" if 25.4 < t < 31 else "determined", id="chief")
    else:  # two years later: the army is gone, only the village and the mountains
        fade = gesture(t, 34.6, 41.5)
        for k in range(4):
            o = at(-3 + 2 * k, 14 + 0.5 * k)
            walk(m, t, soldier, o, pi / 2 * (1 if k % 2 else -1), stride=0.6, cadence=2.0,
                 expression="smile", id=f"h{k}")
        pose(m, t, extra, at(0.5, 12), yaw=0, hands=(None, at(0.5, 12) + V(0.5, 2.1 + 0.2 * sin(10 * t), 0.2)),
             expression="smile", id="extra2")
        pose(m, t, chief, at(-1.5, 12.5), yaw=0.3, expression="smile", id="chief2")


# ---------------------------------------------------------------- camera
S = []
S.append(Shot("koy", 0, [
    (-0.4, (1.5, 5.0, 42), (0, 9, -60), 48),
    (2.2, (-1.0, 3.8, 36), (0, 8, -60), 48, -1),
    (4.6, (6.5, 1.6, 18.5), (0, 2.6, 14.0), 50, 2),
    (7.8, (5.5, 6.5, 9), (-1, 14, -60), 62, 0),
], light="dawn", shadow=((0, 0, 10), 40), sd=0.32))

S.append(Shot("yamac", 7.6, [
    (7.4, (12, 30, -12), (0, 14, -46), 60, -4),
    (10.0, (7, 26, -30), (0, 17, -55), 58, -1),
    (12.6, (-3, 27, -40), (0, 20.5, -62), 54, 2),
], light="noon", shadow=((0, 15, -45), 45), sd=0.35))

S.append(Shot("gecit", 12.4, [
    (12.2, (-2.4, 30.0, -73.5), (0, 22.4, -61.5), 48),
    (15.6, (2.2, 29.6, -73.0), (0, 22.4, -61.5), 44, -1),
    (16.2, (6, 42, -76), (0, 30, 60), 64, 0),
    (20.9, (-6, 46, -74), (0, 26, 60), 66, 2),
], light="dusk", shadow=((0, 22, -66), 30), sd=0.4))

S.append(Shot("haber", 20.7, [
    (20.5, (3.5, 30.2, -74), (-0.5, 21.6, -58), 52, -2),
    (23.0, (2.5, 29.8, -73.5), (0, 21.0, -57), 50, 1),
    (25.8, (8, 37, -80), (0, 19, -50), 58, 0),
], light="alpine", shadow=((0, 22, -62), 26), sd=0.3, fast=((22.9, 23.4),)))

S.append(Shot("sayim", 25.6, [
    (25.4, (-5.6, 2.7, 20.5), (-2.8, 2.0, 12.6), 54),
    (26.8, (-1.6, 2.1, 18.4), (1.5, 1.9, 12), 50, -1),
    (27.9, (3.8, 2.2, 16.2), (5.6, 1.95, 12), 44, 1),
    (31.4, (5.9, 2.25, 15.6), (6.0, 1.95, 12), 38, 0),
    (34.8, (2.0, 3.2, 21), (0.5, 2.0, 12), 52, -1),
], light="noon", shadow=((0, 0, 12), 20), sd=0.33, fast=((27.0, 27.9),)))

S.append(Shot("son", 34.6, [
    (34.4, (0, 2.5, 20), (0, 2.2, 12), 52),
    (38.0, (4, 9, 32), (-4, 9, -20), 60, 2),
    (41.2, (8, 24, 52), (-8, 22, -90), 64, 0),
], light="dusk", shadow=((0, 0, 14), 40), sd=0.4))

scene = Scene(
    length=41.0,
    fps=30,
    shots=S,
    world=world,
    animate=animate,
    cast=(soldier, extra, chief, runner, mayor),
    cues=[(0.2, "chime")] + [(t, "step") for t in np.arange(1.0, 7.5, 0.42)]
    + [(9.0, "wind"), (14.2, "wind"), (17.0, "wind"), (20.7, "chime"), (21.9, "click"),
       (25.6, "thump"), (26.73, "crack"), (28.1, "chime"), (34.8, "rumble"), (39.0, "chime")],
)
