"""Hayalet Ordu, 1944: four GIs lift a 40-ton Sherman... made of rubber."""

from math import cos, pi, sin
from pathlib import Path

import numpy as np

from engine.animation import gesture, turn, walk
from engine.camera import Shot
from engine.characters import CharacterSpec, pose
from engine.core import V, rot, tilt, roll, up, lathe, ease, sat
from engine.environments import house, lantern, terrain
from engine.scene import Scene

# ---------------------------------------------------------------- cast
gi = CharacterSpec("Asker", "plain", "#ffd9b0", "#5d6b3a", "#3e4a28", hair="#3a2416", hat="#4f5a30",
                   ratio=1.07, band=(1.03, 1.11), expression="determined")
gi_smile = CharacterSpec("Shilstone", "swept", "#ffdcb8", "#5d6b3a", "#3e4a28", hair="#6b3d1f",
                         ratio=1.06, band=(1.02, 1.10), expression="smile")
farmer = CharacterSpec("Köylü", "knit", "#ffd2a6", "#3b5f8f", "#d8c39a", hair="#2a1a12", hat="#262a3a",
                       ratio=1.08, band=(1.04, 1.12), expression="surprised")
farmer2 = CharacterSpec("Köylü2", "curl", "#ffd8b4", "#8f3b3b", "#e8dcc0", hair="#d9d2c6",
                        ratio=1.07, band=(1.03, 1.11), expression="surprised")
painter = CharacterSpec("Ressam", "knit", "#ffd9b0", "#5d6b3a", "#e0d6b0", hat="#b8322a",
                        ratio=1.07, band=(1.03, 1.11), expression="smile")


def road_x(z):
    return 9 + 2.2 * np.sin(z * 0.045) + 1.2 * np.sin(z * 0.13)


def ground(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float)
    h = 0.9 * np.sin(x * 0.035 + 1.1) * np.sin(z * 0.03) + 0.6 * np.sin(x * 0.011 - z * 0.017)
    far = np.clip((np.hypot(x, z + 40) - 130) / 60, 0, None)
    flat = np.exp(-((x / 26) ** 2) - ((z + 2) / 22) ** 2) + np.exp(-((x / 45) ** 2) - ((z + 90) / 40) ** 2)
    return h * (1 - 0.92 * np.clip(flat, 0, 1)) + 6 * far ** 1.4


def at(x, z, lift=0.0):
    return V(x, float(ground(x, z)) + lift, z)


# ---------------------------------------------------------------- props
def tank(m, o, yaw=0.0, k=60, squash=1.0, tip=0.0, scale=1.0):
    """M4 Sherman silhouette. squash<1 deflates it (sagging, wrinkling), tip rolls it."""
    R = rot(yaw) @ roll(tip)
    s = scale
    sq = max(0.06, squash)
    sag = 1 - sq

    def P(x, y, z):
        wob = 0.12 * sag * sin(3.1 * x + 2.3 * z)
        return o + R @ V(x * s * (1 + 0.08 * sag), (y * sq + wob * y) * s, z * s * (1 + 0.12 * sag))

    for side in (-1, 1):  # tracks and road wheels
        m.box(P(0, 0.5, side * 1.12), (5.9 * s, 1.0 * s * sq, 0.62 * s), k if k != 60 else 63, R=R)
        for j in range(6):
            m.ball(P(-2.3 + j * 0.92, 0.45, side * 1.45), (0.38 * s, 0.38 * s * sq, 0.07 * s), 63, R=R, n=12, m=8)
    m.ball(P(0, 1.25, 0), (2.95 * s, 0.55 * s * sq, 1.4 * s), k, R=R, n=16, m=12)          # puffy hull
    m.box(P(0.2, 1.35, 0), (5.4 * s, 0.6 * s * sq, 2.5 * s), k, R=R)
    m.ball(P(0.3, 2.0, 0), (1.25 * s, 0.6 * s * sq, 1.1 * s), k, R=R, n=16, m=12)            # turret
    m.ball(P(0.3, 2.55, 0.35), (0.3 * s, 0.14 * s * sq, 0.3 * s), k, R=R, n=10, m=8)         # hatch
    bend = R @ unit_dir(1, -0.9 * sag, 0)
    rodv(m, P(1.4, 2.0, 0), bend * 2.9 * s, 0.12 * s, k, n=10)                                    # gun barrel
    m.ball(P(-0.4, 1.5, 1.27), (0.42 * s, 0.42 * s * sq, 0.02 * s), 64, R=R @ tilt(pi / 2) if False else R, n=12, m=8)
    m.ball(P(-0.4, 1.5, -1.27), (0.42 * s, 0.42 * s * sq, 0.02 * s), 64, R=R, n=12, m=8)


def rodv(m, a, v, r, k, n=12):
    """Rod from point a along vector v (the engine's rod takes two end points)."""
    m.rod(a, a + np.asarray(v, float), r, k, n=n)


def unit_dir(x, y, z):
    v = V(x, y, z)
    return v / np.linalg.norm(v)


def bicycle(m, o, yaw):
    R = rot(yaw)
    for dz in (-0.55, 0.55):
        c = o + R @ V(0, 0.36, dz)
        m.ball(c, (0.05, 0.36, 0.36), 63, R=R, n=18, m=8)
        m.ball(c, (0.055, 0.06, 0.06), 48, R=R, n=8, m=6)
    a, b, h = o + R @ V(0, 0.36, -0.55), o + R @ V(0, 0.36, 0.55), o + R @ V(0, 0.95, 0.42)
    seat = o + R @ V(0, 0.92, -0.25)
    for p, q in ((a, seat), (seat, b), (b, h), (seat, o + R @ V(0, 0.36, 0.0)), (o + R @ V(0, 0.36, 0.0), b)):
        rodv(m, p, q - p, 0.025, 32, n=6)
    rodv(m, h + R @ V(-0.25, 0, 0), R @ V(0.5, 0, 0), 0.02, 63, n=6)
    return seat, h + R @ V(-0.22, 0, 0), h + R @ V(0.22, 0, 0)


def bulldozer(m, o, yaw):
    R = rot(yaw)
    m.box(o + R @ V(0, 0.55, 0), (2.4, 0.9, 3.0), 63, R=R)
    m.box(o + R @ V(0, 1.4, -0.2), (1.9, 0.9, 2.2), 46, R=R)
    m.box(o + R @ V(0, 2.3, -0.6), (1.4, 0.9, 1.2), 46, R=R)
    m.box(o + R @ V(0, 0.6, 1.9), (3.0, 1.1, 0.18), 63, R=R)
    rodv(m, o + R @ V(0.4, 2.0, 0.5), up * 1.2, 0.07, 63, n=8)


def truck(m, o, yaw):
    R = rot(yaw)
    m.box(o + R @ V(0, 1.4, -1.2), (2.3, 2.0, 4.2), 37, R=R)            # canvas body with the title text
    m.box(o + R @ V(0, 1.2, 1.9), (2.2, 1.6, 1.8), 66, R=R)              # cab
    m.box(o + R @ V(0, 1.75, 2.5), (1.9, 0.55, 0.05), 49, R=R)           # windscreen
    for x in (-1.0, 1.0):
        for z in (-2.4, -0.9, 1.9):
            m.ball(o + R @ V(x, 0.45, z), (0.12, 0.45, 0.45), 63, R=R, n=14, m=8)
    horn = o + R @ V(0, 2.55, -1.2)
    rodv(m, horn, up * 0.5, 0.06, 63, n=8)
    q = lathe([0.08, 0.2, 0.55, 0.62], [0, 0.4, 1.1, 1.15], 20)
    for d in (-1, 1):
        A = rot(yaw + d * pi / 2) @ tilt(-pi / 2 + 0.25)
        m.add(q @ A.T + horn + up * 0.5, 48, 0.4)
    return horn + up * 0.6


def plane(m, o, yaw, t):
    R = rot(yaw)
    q = lathe([0.05, 0.55, 0.7, 0.6, 0.3, 0.08], [0, 0.8, 2.4, 4.6, 6.4, 7.2], 20)
    q = q[:, :, [0, 2, 1]] * V(1, 1, 1)
    q = q - V(0, 0, 3.6)
    m.add(q @ R.T + o, 62, 0.3)
    m.box(o + R @ V(0, 0.1, 0.6), (11.5, 0.18, 1.6), 62, R=R)
    m.box(o + R @ V(0, 0.2, -3.2), (3.6, 0.12, 0.9), 62, R=R)
    m.box(o + R @ V(0, 0.9, -3.3), (0.12, 1.5, 0.9), 62, R=R)
    m.box(o + R @ V(0, 0.4, 1.4), (0.5, 0.35, 1.0), 49, R=R)
    for x in (-3.0, 3.0):
        hub = o + R @ V(x, -0.1, 1.5)
        m.ball(hub + R @ V(0, 0, 0.5), (0.25, 0.25, 0.4), 63, R=R, n=10, m=8)
        a = 40 * t + x
        m.box(hub + R @ V(0, 0, 0.75), (1.8, 0.12, 0.03), 63, R=R @ roll(0) @ rot(0) @ tilt(0) @ np.array(
            [[cos(a), -sin(a), 0], [sin(a), cos(a), 0], [0, 0, 1]]))


def crate(m, o, lid):
    m.box(o + V(0, 0.45, 0), (1.6, 0.9, 1.0), 44)
    m.box(o + V(0, 0.5, 0.505), (1.2, 0.5, 0.02), 50)       # "GİZLİ" stamp
    m.box(o + V(0.805, 0.5, 0), (0.02, 0.45, 0.8), 51)       # "1944 → 1996"
    hinge = o + V(0, 0.92, -0.5)
    a = lid * 1.9
    c = hinge + V(0, 0.5 * sin(a) * 0.08, 0) + V(0, 0.05 * cos(a), 0)
    m.box(hinge + V(0, 0.5 * sin(a), 0.5 * cos(a)), (1.65, 0.08, 1.05), 44, R=tilt(-a))


def oak(m, o, h, c):
    rodv(m, o, up * h * 0.55, 0.18 * h / 6, 22, n=8)
    for j in range(4):
        d = V(sin(j * 2.1 + c) * 0.25 * h, 0, cos(j * 2.1 + c) * 0.25 * h)
        m.ball(o + up * h * (0.62 + 0.08 * (j % 2)) + d * 0.6, (0.38 * h, 0.3 * h, 0.38 * h), 23, n=12, m=9)


def hedge(m, a, b, rng):
    n = int(np.linalg.norm(b - a) / 2.2)
    for i in range(n):
        p = a + (b - a) * (i + rng.uniform(0, 0.5)) / n
        p = V(p[0], float(ground(p[0], p[2])), p[2])
        m.ball(p + up * 0.8, (rng.uniform(1.1, 1.6), rng.uniform(0.9, 1.5), rng.uniform(1.1, 1.6)), 23, n=10, m=8)


def hills(m, rng):
    for j in range(40):
        a = j * 2.399
        d = rng.uniform(340, 430)
        o = V(sin(a) * d, -4, cos(a) * d - 40)
        h = rng.uniform(18, 45)
        r = rng.uniform(70, 110)
        m.ball(o, (r, h, r * 0.8), 21, n=24, m=14)


CHIMNEYS = []


def world(m):
    rng = np.random.default_rng(1944)
    xs = np.r_[np.linspace(-300, -80, 40, endpoint=False), np.linspace(-80, 80, 241), np.linspace(80.5, 300, 40)]
    zs = np.r_[np.linspace(-320, -140, 30, endpoint=False), np.linspace(-140, 60, 301), np.linspace(60.5, 220, 30)]
    terrain(m, xs, zs, ground)
    hills(m, rng)
    # bocage: hedgerows framing the fields, oaks and an orchard
    for z in (-34, 26):
        hedge(m, V(-70, 0, z), V(-4, 0, z + 3), rng)
        hedge(m, V(15, 0, z + 2), V(80, 0, z - 2), rng)
    for x in (-36, 36):
        hedge(m, V(x, 0, -30), V(x + 2, 0, 24), rng)
    for i in range(260):
        x, z = rng.uniform(-140, 140), rng.uniform(-200, 70)
        if abs(x) < 34 and -32 < z < 24:
            continue
        if abs(x - road_x(z)) < 4 or (abs(x) < 46 and -128 < z < -55):
            continue
        oak(m, at(x, z, -0.1), rng.uniform(5, 10), i)
    for i in range(6):
        for j in range(5):
            oak(m, at(-60 + i * 5.5 + (j % 2), -12 + j * 5.5, -0.05), 3.6, i * 7 + j)
    CHIMNEYS[:] = [house(m, at(-52, 40) - up * 0.1, w=9, h=7, c=0.2), house(m, at(-40, 46) - up * 0.1, w=7, h=6, c=0.6)]
    # night camp: crate and lanterns
    crate_pos[:] = [at(-6, -84)]
    for x in (-12, 0, 12):
        lantern(m, at(x, -76) + up * 2.6)


crate_pos = []

# ---------------------------------------------------------------- action
TANK = V(-3.0, 0, -4.0)
CORNERS = [(-2.2, -1.3), (2.2, -1.3), (-2.2, 1.3), (2.2, 1.3)]


def lifted(t):
    """Height of the dummy tank above the soldiers' hands and its spin, keyed to the narration."""
    h = 2.05 + 0.05 * sin(2.3 * t)
    if t > 16.6:
        h = 2.05 - 1.6 * ease(16.6, 18.6, t) if t < 21 else 0.45
    spin = 0.35 * ease(7.0, 9.4, t) - 0.15 * ease(11.5, 13.5, t)
    squash = 1.0 - 0.85 * ease(16.9, 18.4, t)
    return h, spin, squash


def lift_scene(m, t, keep_peasants=True):
    h, spin, squash = lifted(t)
    base = at(TANK[0], TANK[2])
    tank(m, base + up * h, yaw=0.35 + spin, squash=squash, tip=0.05 * sin(1.7 * t) * (1 - ease(16.6, 18.4, t)))
    R = rot(0.35 + spin)
    for k, (x, z) in enumerate(CORNERS):
        g = base + R @ V(x * 1.05, 0, z * 1.55)
        hand = base + R @ V(x * 0.9, 0, z * 1.05) + up * (h + 0.35)
        spec = gi
        face = "determined" if t < 16.6 else "squint"
        yaw = (0.35 + spin) + (pi if z > 0 else 0)
        look = 0.0
        pose(m, t, spec, g, yaw=yaw, turn=look, nod=-0.08 + 0.06 * sin(3 * t + k),
             hands=(hand + R @ V(-0.25, 0, 0), hand + R @ V(0.25, 0, 0)), expression=face, id=f"gi{k}")
    if t > 16.9 and t < 20:  # air rushes out of the valve
        valve = base + up * (h + 1.0 * squash) + R @ V(-2.6, 0, 0.6)
        for i in range(26):
            a = (t * 3 + i * 0.13) % 1
            m.air.emit(valve + R @ V(-a * 2.2, a * 0.6 + 0.1 * sin(i), 0.3 * sin(i * 2.3)) , 0.12 + 0.5 * a,
                       0.5 * (1 - a), 2, i)
    # Shilstone stands aside, facing the farmers, and explains with a grin
    sh = at(4.0, -7.0)
    talk = gesture(t, 12.3, 14.4)
    shrug = gesture(t, 17.2, 19.4)
    hands = None
    if talk > 0.05 or shrug > 0.05:
        Rs = rot(0.62)
        w = max(talk, shrug)
        hands = (sh + Rs @ V(-0.5 - 0.2 * w, 1.15 + 0.45 * w, 0.3), sh + Rs @ V(0.5 + 0.2 * w, 1.15 + 0.45 * w, 0.3))
    pose(m, t, gi_smile, sh, yaw=0.62, turn=-0.35 * gesture(t, 10.0, 11.6) + 0.1 * sin(2 * t),
         nod=0.12 * talk - 0.05 + 0.08 * shrug, hands=hands,
         expression="smile" if t > 10.5 else "neutral", id="shilstone")
    if keep_peasants:
        peasants(m, t)


def peasants(m, t):
    # they ride in on the road, then brake and stare
    k = ease(0.0, 5.4, t)
    for j, spec in enumerate((farmer, farmer2)):
        zr = -12 + 13.5 * k - j * 2.2
        x = float(road_x(zr)) + (j - 0.5) * 1.3
        o = at(x, zr)
        yaw = -0.05 if t < 5.4 else -0.05 + turn(t, 5.4, 6.4, 0, -1.2)
        seat, hl, hr = bicycle(m, o, yaw)
        stare = t > 6.4
        pedal = 0 if t > 5.4 else 7 * t
        if not stare:
            f1 = o + rot(yaw) @ V(-0.18, 0.36 + 0.18 * sin(pedal), 0.15 * cos(pedal))
            f2 = o + rot(yaw) @ V(0.18, 0.36 - 0.18 * sin(pedal), -0.15 * cos(pedal))
            pose(m, t, spec, o + up * 0.12 + rot(yaw) @ V(0, 0, -0.2), yaw=yaw, lean=0.25,
                 feet=((f1, None), (f2, None)), hands=(hl, hr), expression="smile", id=f"f{j}")
        else:
            stand = o + rot(yaw) @ V(0.7 * (1 if j else -1), 0, 0)
            wide = gesture(t, 7.8, 10.2) + gesture(t, 17.0, 19.3)
            hands = None
            if wide > 0.05:
                hands = (stand + rot(yaw) @ V(-0.55, 1.2 + 0.5 * wide, 0.25),
                         stand + rot(yaw) @ V(0.55, 1.2 + 0.5 * wide, 0.25))
            pose(m, t, spec, stand, yaw=yaw + 0.25 * (1 if j else -1), turn=0.15 * sin(t * 2 + j),
                 nod=0.1 * gesture(t, 12.4, 14.6), hands=hands,
                 expression="surprised" if t < 12.4 or t > 16.7 else "squint", id=f"fs{j}")


CAMP = [(x, z) for z in (-72, -86, -100, -114) for x in (-24, -12, 0, 12, 24)]


def camp(m, t):
    m.air.snow  # noqa: B018 (keep attribute warm; no snow at night here)
    for i, (x, z) in enumerate(CAMP):
        grow = ease(19.6 + 0.25 * i, 22.6 + 0.25 * i, t) if t < 29.6 else 1.0
        tank(m, at(x, z), yaw=0.08 * sin(i), squash=0.15 + 0.85 * grow)
    # the painter
    p = at(-9.2, -73.5)
    brush = p + V(0.9, 1.5 + 0.15 * sin(9 * t), -0.4 + 0.2 * sin(5 * t))
    pose(m, t, painter, p, yaw=-pi / 2 + 0.5, turn=0.2 * sin(t), hands=(None, brush), id="painter")
    rodv(m, brush, V(0.35, 0.25, 0), 0.025, 44, n=6)
    # soldiers inflating with a pump line
    for k, (x, z) in enumerate([(3.0, -70.5), (-3.0, -70.8), (14.5, -84.5)]):
        walk(m, t, gi, at(x, z), pi / 2 if k % 2 else -pi / 2, stride=0.0001, cadence=0.0001,
             expression="determined", id=f"pump{k}") if False else pose(
            m, t, gi, at(x, z), yaw=pi * (k % 2), nod=0.2 * abs(sin(4 * t + k)), lean=0.15,
            hands=(at(x, z) + V(0.3, 0.9 - 0.3 * abs(sin(4 * t + k)), 0.4),
                   at(x, z) + V(-0.3, 0.9 - 0.3 * abs(sin(4 * t + k)), 0.4)), id=f"pump{k}")
    # bulldozer pressing fake tracks
    bz = min(1.0, max(0.0, (t - 21.5) / 8.1))
    bulldozer(m, at(31, -58 - 22 * bz), pi)
    # sound truck pulsing rings of noise into the dark
    horn = truck(m, at(-31, -96), 0.4)
    if t > 26.8:
        for ring in range(4):
            a = ((t - 26.8) * 0.9 + ring * 0.25) % 1
            r = 1 + 14 * a
            for i in range(28):
                ang = i / 28 * 2 * pi
                m.air.emit(horn + V(r * cos(ang), 0.4 * sin(ang * 3), r * sin(ang)), 0.25 + 0.4 * a,
                           0.45 * (1 - a), 2, i + ring * 31)


def recon(m, t):
    camp(m, 29.7)
    k = (t - 29.6) / 4.6
    plane(m, V(-60 + 120 * k, 52, -92 + 8 * sin(k * 2)), pi / 2 - 0.08, t)


def assault(m, t):
    """Far away, the real army strikes: flashes on the horizon, real tanks rolling out of the smoke."""
    for i in range(5):
        x = -30 + 15 * i
        o = at(x + 6 * (t - 34.2), 150 + 4 * sin(i))
        tank(m, o, yaw=pi / 2, k=66)
    for i in range(6):
        ti = 34.3 + i * 0.5
        age = (t - ti) / 1.6
        if 0 <= age < 1:
            c = at(-50 + 21 * i, 185 + 9 * sin(i * 3))
            m.air.powder(c + up * 2, age, size=6)
            m.air.smoke(c + up * (3 + 8 * age), t, r=4)
    beat = max(np.exp(-((t - (34.3 + 0.5 * i)) ** 2) / 0.012) for i in range(6))
    m.uniforms.update(flash=float(5.5 * beat), burst=at(-30 + 18 * int((t - 34.3) / 0.5 % 6), 185) + up * 3)


def secret(m, t):
    lid = 1 - ease(38.1, 39.6, t)
    crate(m, crate_pos[0], lid)
    folded = crate_pos[0] + V(0.2, 0.75, 0)
    if t < 38.6:
        m.ball(folded + up * 0.1 * (1 - ease(37.6, 38.6, t)) * 3, (0.55, 0.25, 0.4), 60, n=12, m=8)
    pose(m, t, gi_smile, crate_pos[0] + V(-1.5, 0, 0.6), yaw=pi / 2 + 0.3, turn=-0.3 + 0.5 * gesture(t, 39.2, 40.4),
         nod=0.25 * gesture(t, 39.2, 40.4), hands=(crate_pos[0] + V(-0.7, 1.0 + 0.4 * lid, 0.2), None),
         expression="smile", id="keeper")


def finale(m, t):
    camp(m, 29.7)
    for i, (x, z) in enumerate([(-6, -66), (6, -66)]):
        pose(m, t, gi if i == 0 else gi_smile, at(x, z), yaw=0, nod=0.05 * sin(2 * t + i), expression="smile",
             hands=(None, at(x, z) + V(0.55, 2.1 + 0.15 * sin(9 * t + i), 0.2)) if i else None, id=f"end{i}")


def animate(m, t):
    m.uniforms.update(flash=0.0, burst=V(0, -50, 0))
    for c in CHIMNEYS:
        m.air.smoke(c + up * 0.4, t, r=0.5)
    if t < 19.55:
        # dawn mist drifting over the fields
        for i in range(40):
            p = V(-40 + (i * 7.3 + 1.5 * t) % 80, 0.6 + 0.4 * sin(i), -30 + (i * 13.7) % 50)
            m.air.emit(p, 3.5, 0.06, 2, i)
        lift_scene(m, t)
    elif t < 29.6:
        camp(m, t)
    elif t < 34.2:
        recon(m, t)
    elif t < 37.45:
        assault(m, t)
    elif t < 40.45:
        secret(m, t)
    else:
        finale(m, t)


# ---------------------------------------------------------------- camera
TK = (-3.0, 0.0, -4.0)
S = [
    Shot("yol", 0, [
        (-0.4, (15.5, 1.7, 5.5), (-3.0, 2.4, -4.0), 54),
        (2.6, (15.0, 1.5, 3.5), (-2.0, 2.4, -4.5), 52, -2),
        (5.8, (14.0, 1.8, 2.0), (2.0, 2.2, -3.0), 50, 1),
    ], light="dawn", shadow=((0, 0, -2), 24), sd=0.3),
    Shot("kaldir", 5.6, [
        (5.4, (-0.5, 0.7, 4.5), (-3.0, 3.0, -4.0), 62, 3),
        (7.9, (2.8, 0.6, 1.5), (-3.0, 3.1, -4.0), 60, -2),
        (9.3, (4.0, 1.9, 2.8), (9.4, 2.0, 0.4), 42, 0),
        (10.4, (4.3, 1.9, 2.9), (9.5, 2.0, 0.5), 40, 0),
    ], light="dawn", shadow=((0, 0, -2), 20), sd=0.33, fast=((8.8, 9.4),)),
    Shot("asker", 10.2, [
        (10.0, (7.6, 2.6, -2.0), (4.0, 2.4, -7.0), 48),
        (12.6, (6.0, 2.55, -4.2), (4.0, 2.5, -7.0), 42, 1),
        (15.0, (5.7, 2.55, -4.6), (4.0, 2.5, -7.0), 38, 0),
    ], light="dawn", shadow=((-2, 0, -3), 14), sd=0.35),
    Shot("lastik", 14.8, [
        (14.6, (5.0, 2.6, 6.0), (-3.0, 2.2, -4.0), 52),
        (16.9, (3.5, 2.4, 4.0), (-3.0, 2.0, -4.0), 50, -1),
        (19.6, (2.5, 1.5, 2.2), (-3.0, 0.9, -4.0), 54, 1),
    ], light="dawn", shadow=((-2, 0, -3), 16), sd=0.3, fast=((17.0, 18.4),)),
    Shot("hayalet", 19.5, [
        (19.3, (0, 3.0, -58), (0, 2.6, -80), 60),
        (21.0, (-7.2, 2.4, -69.0), (-9.4, 1.9, -73.5), 48, -2),
        (23.6, (-2, 9, -58), (0, 1.5, -95), 60, 1),
        (26.3, (24, 4.2, -61), (31, 1.5, -71.5), 50, 2),
        (27.4, (-20, 6, -86), (-31, 2.5, -96), 56, -1),
        (29.8, (-14, 14, -78), (-20, 2, -100), 62, 0),
    ], light="night", shadow=((0, 0, -92), 40), sd=0.36, rush=((26.0, 26.6), (27.0, 27.6))),
    Shot("ucak", 29.6, [
        (29.4, (-50, 62, -74), (-20, 0, -96), 52),
        (31.0, (-37.5, 58, -78), (-17.5, 48, -90), 46, -4),
        (32.2, (-6.2, 58, -76), (13.8, 48, -88), 44, -6),
        (34.4, (30, 66, -70), (0, 0, -95), 60, 4),
    ], light="alpine", shadow=((0, 0, -92), 45), sd=0.35, fast=((31.6, 32.6),)),
    Shot("saldiri", 34.2, [
        (34.0, (-10, 6, 120), (0, 4, 175), 50),
        (37.6, (6, 7, 124), (0, 4, 175), 46, 2),
    ], light="night", shadow=((0, 0, 160), 45), sd=0.4, rim=1),
    Shot("sir", 37.45, [
        (37.2, (-2.5, 2.1, -80.6), (-6, 1.0, -84), 50),
        (40.6, (-4.4, 1.6, -81.6), (-6, 0.8, -84), 40, -1),
    ], light="night", shadow=((-6, 0, -84), 8), sd=0.35),
    Shot("son", 40.45, [
        (40.2, (0, 2.2, -60), (0, 2.0, -70), 52),
        (42.4, (0, 9, -48), (0, 3, -95), 58, 1),
        (44.3, (0, 22, -36), (0, 4, -110), 62, 0),
    ], light="dawn", shadow=((0, 0, -80), 45), sd=0.4),
]

scene = Scene(
    length=44.0,
    fps=30,
    shots=S,
    world=world,
    animate=animate,
    cast=(gi, gi_smile, farmer, farmer2, painter),
    signs=("★  2 3 .  Ö Z E L   B İ R L İ K  ★", "GİZLİ", "1944 – 1996"),
    shader=Path(__file__).with_name("normandy.glsl").read_text(encoding="utf-8"),
    cues=[(0.1, "wind"), (2.0, "click"), (3.0, "click"), (7.2, "thump"), (9.2, "chime"), (12.5, "chime"),
          (16.9, "crack"), (17.1, "wind"), (19.55, "rumble"), (21.0, "click"), (24.1, "wind"),
          (26.2, "rumble"), (27.2, "pass"), (28.0, "pass"), (31.5, "pass"), (34.3, "thump"), (34.8, "thump"),
          (35.3, "thump"), (35.8, "thump"), (36.3, "thump"), (36.8, "thump"), (38.5, "thump"), (40.5, "chime"),
          (43.1, "chime")],
)
