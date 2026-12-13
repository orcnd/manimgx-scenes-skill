"""Load an STL (ASCII or binary) or OBJ file into (vertices, triangles) numpy arrays for
manimgx.MeshMobject. ManimGX has no file loader for meshes; this fills the gap with numpy only.

    from mesh_load import load_mesh
    verts, tris = load_mesh("part.stl", size=4.0)   # centred at the origin, longest side 4 units
    part = m.MeshMobject(verts, tris, fill_color=m.GREY_B, shade_in_3d=True)

Command line: python mesh_load.py part.stl  -> prints vertex/triangle counts and the bounding box.
"""
import struct
import sys

import numpy as np


def _stl(path):
    data = open(path, "rb").read()
    if len(data) >= 84:
        n = struct.unpack_from("<I", data, 80)[0]
        if 84 + 50 * n == len(data):  # binary STL: the size matches exactly
            rec = np.frombuffer(data, dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]),
                                count=n, offset=84)
            return rec["v"].reshape(-1, 3).astype(float)
    pts = [list(map(float, line.split()[1:4])) for line in data.decode("utf-8", "replace").splitlines()
           if line.strip().startswith("vertex")]
    return np.array(pts, dtype=float)


def _obj(path):
    verts, tris = [], []
    for line in open(path, encoding="utf-8", errors="replace"):
        parts = line.split()
        if not parts:
            continue
        if parts[0] == "v":
            verts.append([float(x) for x in parts[1:4]])
        elif parts[0] == "f":
            idx = [int(p.split("/")[0]) for p in parts[1:]]
            idx = [i - 1 if i > 0 else len(verts) + i for i in idx]  # OBJ is 1-based, negatives are relative
            tris += [[idx[0], idx[k], idx[k + 1]] for k in range(1, len(idx) - 1)]  # fan-triangulate
    return np.array(verts, dtype=float), np.array(tris, dtype=int)


def load_mesh(path, size=4.0, z_up=True, max_triangles=20000):
    """Return (vertices (n,3), triangles (m,3)), centred and scaled so the longest side is `size`.

    z_up=False swaps Y and Z for files exported Y-up (common for OBJ from Blender/Maya).
    Meshes above max_triangles are subsampled with a warning; decimate in a mesh tool for quality.
    """
    if path.lower().endswith(".stl"):
        soup = _stl(path)
        verts, inv = np.unique(np.round(soup, 6), axis=0, return_inverse=True)  # weld shared corners
        tris = inv.reshape(-1, 3)
    else:
        verts, tris = _obj(path)
    if not z_up:
        verts = verts[:, [0, 2, 1]]
    lo, hi = verts.min(axis=0), verts.max(axis=0)
    verts = (verts - (lo + hi) / 2) * (size / max(hi - lo))
    if len(tris) > max_triangles:
        print(f"mesh_load: {len(tris)} triangles, keeping every {len(tris) // max_triangles + 1}th", file=sys.stderr)
        tris = tris[:: len(tris) // max_triangles + 1]
    return verts, tris


if __name__ == "__main__":
    v, t = load_mesh(sys.argv[1])
    print(f"{len(v)} vertices, {len(t)} triangles, bbox {v.min(axis=0).round(2)} .. {v.max(axis=0).round(2)}")
