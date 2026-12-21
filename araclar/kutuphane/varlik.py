import os
VARLIK = os.environ.get("VARLIK", "/home/claude/varliklar")
"""Hazır 3D modelleri (glTF/GLB/OBJ — KayKit, Kenney, Quaternius gibi CC0 paketler) motora aktarır.

Modelin renkleri (doku atlası ya da malzeme rengi) yüzey başına okunur, en yakın renge yuvarlanır
ve her renk için özel bir materyal numarası (70+) ayrılır. Sahnenin shader'ına paint_glsl()
çıktısını eklemek gerekir; böylece modeller motorun ışığı, mürekkep çizgileri ve sisiyle boyanır.

Kullanım:
    import varlik
    kale = varlik.yukle(".../building_castle_blue.gltf")
    def world(m): varlik.koy(m, kale, V(0,0,-10), yaw=0.3, olcek=4)
    shader = ... + varlik.paint_glsl()
"""

from pathlib import Path

import numpy as np

from engine.core import rot

_PALET = {}          # rgb (yuvarlanmış) -> materyal numarası
_K0 = 70
_CACHE = {}


def _renk_k(rgb):
    key = tuple(np.round(np.clip(rgb, 0, 1) * 15).astype(int))
    if key not in _PALET:
        if len(_PALET) >= 120:
            # palet doldu: en yakın kayıtlı rengi kullan
            keys = np.array(list(_PALET.keys()))
            j = np.argmin(((keys - np.array(key)) ** 2).sum(1))
            return _PALET[tuple(keys[j])]
        _PALET[key] = _K0 + len(_PALET)
    return _PALET[key]


def _yuz_renkleri(geom):
    import trimesh
    n = len(geom.faces)
    vis = geom.visual
    try:
        if isinstance(vis, trimesh.visual.texture.TextureVisuals):
            mat = vis.material
            img = getattr(mat, "baseColorTexture", None) or getattr(mat, "image", None)
            if img is not None and vis.uv is not None and len(vis.uv):
                arr = np.asarray(img.convert("RGB"), float) / 255
                uv = vis.uv[geom.faces].mean(1)
                h, w = arr.shape[:2]
                x = np.clip((uv[:, 0] % 1) * (w - 1), 0, w - 1).astype(int)
                y = np.clip((1 - uv[:, 1] % 1) * (h - 1), 0, h - 1).astype(int)
                return arr[y, x]
            col = getattr(mat, "baseColorFactor", None)
            if col is None:
                col = getattr(mat, "main_color", None)
            if col is not None:
                c = np.asarray(col, float)[:3]
                c = c / 255 if c.max() > 1 else c
                return np.tile(c, (n, 1))
        fc = vis.face_colors
        if fc is not None and len(fc) == n:
            return np.asarray(fc, float)[:, :3] / 255
    except Exception:
        pass
    return np.tile([0.7, 0.7, 0.7], (n, 1))


def yukle(yol):
    """Model dosyasını okur; (üçgen köşeleri [T,3,3], yüz renkleri [T,3]) döndürür. Önbelleğe alır."""
    yol = str(yol)
    if yol in _CACHE:
        return _CACHE[yol]
    import trimesh
    sc = trimesh.load(yol, force="scene")
    tris, cols = [], []
    for node in sc.graph.nodes_geometry:
        T, gname = sc.graph[node]
        g = sc.geometry[gname]
        if not hasattr(g, "faces") or len(g.faces) == 0:
            continue
        v = trimesh.transformations.transform_points(g.vertices, T)
        tris.append(v[g.faces])
        cols.append(_yuz_renkleri(g))
    tri = np.concatenate(tris).astype("f4")
    col = np.concatenate(cols).astype("f4")
    # tabanı y=0'a, merkezi x/z=0'a oturt
    lo, hi = tri.reshape(-1, 3).min(0), tri.reshape(-1, 3).max(0)
    tri -= np.array([(lo[0] + hi[0]) / 2, lo[1], (lo[2] + hi[2]) / 2], "f4")
    model = (tri, col, hi - lo)
    _CACHE[yol] = model
    return model


def koy(m, model, pos, yaw=0.0, olcek=1.0, boy=None):
    """Modeli sahneye ekler. boy verilirse model o yüksekliğe ölçeklenir."""
    tri, col, size = model
    s = (boy / max(size[1], 1e-6)) if boy else olcek
    R = rot(yaw).astype("f4")
    p = (tri.reshape(-1, 3) * s) @ R.T + np.asarray(pos, "f4")
    p = p.reshape(-1, 3, 3)
    nrm = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-9
    ks = np.array([_renk_k(c) for c in col], "f4")
    T = len(p)
    ar = np.empty((T, 3, 11), "f4")
    ar[:, :, :3] = p
    ar[:, :, 3:6] = nrm[:, None, :]
    ar[:, :, 6:9] = p
    ar[:, :, 9] = ks[:, None]
    ar[:, :, 10] = 0
    m.v.append(ar.reshape(-1, 11))
    idx = np.arange(T * 3) + m.count
    if m.i:
        idx = idx.astype(m.i[0].dtype).reshape((-1,) + m.i[0].shape[1:]) if m.i[0].ndim > 1 else idx.astype(m.i[0].dtype)
    m.i.append(idx)
    m.count += T * 3


def paint_glsl():
    """Kayıtlı model renkleri için paint() satırları (shader içine eklenir)."""
    satir = []
    for key, k in _PALET.items():
        r, g, b = (np.array(key) / 15) ** 1.0
        satir.append(f"if(k=={k})col=vec3({r:.3f},{g:.3f},{b:.3f})*(.42+.66*nl)+.04*grit;")
    return "\n    ".join(satir)


def ara(kok, *kelimeler):
    """Bir paket klasöründe adında kelimeleri geçen model dosyalarını bulur."""
    kok = Path(kok)
    out = []
    for ext in ("*.glb", "*.gltf", "*.obj"):
        for f in kok.rglob(ext):
            if all(k.lower() in f.name.lower() for k in kelimeler):
                out.append(f)
    return sorted(out)


def kaydet(*modeller):
    """Modellerin renklerini shader oluşturulmadan ÖNCE kaydeder (sahne dosyasının üstünde çağır)."""
    for model in modeller:
        for c in model[1]:
            _renk_k(c)
