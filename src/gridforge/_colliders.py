"""Read local SDK rigid collision pieces. No collision assets are exported."""

import json
import struct
from itertools import product
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from ._sdk import SDK, _id, _index, _read, xyz
from .blueprint import matrix
from .rotation import BY_DIRECTION, DIRECTION


def directions(rows):
    a = np.asarray(rows, dtype=float)
    norms = np.linalg.norm(a, axis=1)
    a = a[norms > 1e-9] / norms[norms > 1e-9, None]
    a *= np.where(a[np.arange(len(a)), np.abs(a).argmax(1)] < 0, -1.0, 1.0)[:, None]
    return a[np.unique(a.round(7), axis=0, return_index=True)[1]]


def piece(v, n, e):
    if not np.isfinite(v).all() or np.linalg.matrix_rank(v - v[0]) < 3:
        raise ValueError("Degenerate collider")
    return v, directions(n), directions(e)


def transform(hull, rotation, translation):
    v, n, e = hull
    return v @ rotation.T + translation, n @ rotation.T, e @ rotation.T


def cuboid(lo, hi):
    corners = np.array(list(product(*zip(lo, hi))))
    return corners, np.eye(3), np.eye(3)


def chunks(data, start, end):
    while start < end:
        header, name = struct.unpack_from(">I4s", data, start)
        size = header & 0x3FFFFFFF
        if size < 8 or start + size > end:
            raise ValueError("Invalid tag length")
        yield name, data[start + 8 : start + size]
        start += size


def tag_items(data):
    names = data[b"TST1"].split(b"\0")
    stream = iter(data[b"TNA1"])

    def integer():
        v = next(stream)
        if v < 128:
            return v
        if v < 192:
            return ((v & 63) << 8) + next(stream)
        if v < 224:
            return ((v & 31) << 16) + next(stream) * 256 + next(stream)
        if v == 232:
            return int.from_bytes(bytes(next(stream) for _ in range(4)), "big")
        raise ValueError("Unsupported tag integer")

    types = [b""]
    for _ in range(integer() - 1):
        types.append(names[integer()])
        for _ in range(integer()):
            integer()
            integer()
    return [
        (types[t & 0xFFFFFF], off, count)
        for t, off, count in struct.iter_unpack("<III", data[b"ITEM"])
    ]


def havok(path):
    raw = path.read_bytes()
    root = dict(chunks(raw, 0, len(raw)))[b"TAG0"]
    sections = dict(chunks(root, 0, len(root)))
    if sections[b"SDKV"] != b"20230100":
        raise ValueError("Unknown collision schema")
    for group in (b"TYPE", b"INDX"):
        sections.update(chunks(sections[group], 0, len(sections[group])))
    table = tag_items(sections)
    data = sections[b"DATA"]

    def array(i, kind, size):
        name, off, n = table[i]
        if name != kind or not 4 <= n <= 512:
            raise ValueError("Unsupported hull")
        return np.frombuffer(data, "<f4", size * n, off).reshape(-1, size).astype(float)

    result = []
    for typ, off, count in table:
        if typ != b"hknpPhysicsSystemData::ExtendedBodyCinfo":
            continue
        for index in range(count):
            body = off + 160 * index
            name, s, n = table[struct.unpack_from("<I", data, body)[0]]
            if (
                name not in (b"hknpConvexShape", b"hknpBoxShape")
                or n != 1
                or struct.unpack_from("<f", data, s + 4)[0] != 0
            ):
                raise ValueError("Unsupported physics shape")
            i, j = struct.unpack_from("<II", data, s + 24)
            points = array(i, b"hkFloat3", 3)
            planes = array(j, b"hkVector4", 4)
            distance = points @ planes[:, :3].T + planes[:, 3]
            if np.max(abs(distance.max(0))) > 1e-5:
                raise ValueError("Invalid hull planes")
            active = (abs(distance) < 1e-5).astype(int)
            u, v = np.where(np.triu(active @ active.T >= 2, 1))
            shape = piece(points, planes[:, :3], points[u] - points[v])
            radius = struct.unpack_from("<f", data, s + 8)[0]
            if not 0 <= radius <= 1:
                raise ValueError("Invalid convex radius")
            if radius:
                # A cube bounds the native rounded skin on every axis.
                v, n, e = shape
                offsets = np.array(list(product((-radius, radius), repeat=3)))
                points = (v[:, None, :] + offsets).reshape(-1, 3)
                sides = np.cross(e[:, None, :], np.eye(3)).reshape(-1, 3)
                shape = piece(
                    points, np.vstack([n, np.eye(3), sides]), np.vstack([e, np.eye(3)])
                )
            pose = struct.unpack_from("<8f", data, body + 48)
            result.append(transform(shape, np.array(matrix(pose[4:])), pose[:3]))
    return result


def gltf(path):
    doc = json.loads(path.read_bytes())
    colliders = doc["extensions"]["MSFT_collision_primitives"]["colliders"]
    if sorted(doc["scenes"][doc.get("scene", 0)]["nodes"]) != list(
        range(len(doc["nodes"]))
    ):
        raise ValueError("Nested collider")

    def accessor(index):
        a = doc["accessors"][index]
        view = doc["bufferViews"][a["bufferView"]]
        uri = doc["buffers"][view["buffer"]]["uri"]
        if Path(uri).name != uri or not uri.endswith(".bin"):
            raise ValueError("Expected local geometry buffer")
        if "byteStride" in view or "sparse" in a:
            raise ValueError("Unsupported layout")
        dtype = {5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}[a["componentType"]]
        n = {"SCALAR": 1, "VEC3": 3}[a["type"]]
        return np.frombuffer(
            path.with_name(uri).read_bytes(),
            dtype,
            n * a["count"],
            a.get("byteOffset", 0) + view.get("byteOffset", 0),
        )

    result = []
    for node in doc["nodes"]:
        if "MSFT_rigid_bodies" not in node.get("extensions", {}):
            continue
        if "matrix" in node or node.get("scale", [1, 1, 1]) != [1, 1, 1]:
            raise ValueError("Unsupported node transform")
        c = colliders[node["extensions"]["MSFT_rigid_bodies"]["collider"]]
        if "box" in c:
            r = np.asarray(c["box"]["size"]) * 0.5
            shape = cuboid(-r, r)
        elif "cylinder" in c:
            # Circumscribed polygon never cuts into the circular section.
            angles = (np.arange(48) + 0.5) * np.pi / 24
            sides = np.array([np.sin(angles), np.zeros(48), np.cos(angles)]).T
            ring = sides * c["cylinder"]["radius"] / np.cos(np.pi / 48)
            y = np.array([0, c["cylinder"]["height"] / 2, 0])
            edges = np.roll(ring, 1, 0) - ring
            shape = piece(
                np.vstack([ring + y, ring - y]),
                np.vstack([np.cross(y, edges), y]),
                np.vstack([edges, y]),
            )
        else:
            (prim,) = doc["meshes"][c["convex"]["mesh"]]["primitives"]
            if prim.get("mode", 4) != 4:
                raise ValueError("Expected triangles")
            points = (
                accessor(prim["attributes"]["POSITION"]).reshape(-1, 3).astype(float)
            )
            if np.linalg.matrix_rank(points - points[0]) < 3:
                # Retain collision sheets as conservatively thickened bounds.
                shape = cuboid(points.min(0) - 1e-6, points.max(0) + 1e-6)
                result.append(
                    transform(
                        shape,
                        np.array(matrix(node.get("rotation", [0, 0, 0, 1]))),
                        node.get("translation", [0, 0, 0]),
                    )
                )
                continue
            tri = points[accessor(prim["indices"]).reshape(-1, 3)]
            edges = np.roll(tri, 1, 1) - tri
            normals = np.cross(edges[:, 0], edges[:, 1])
            shape = piece(points, normals, edges.reshape(-1, 3))
        result.append(
            transform(
                shape,
                np.array(matrix(node.get("rotation", [0, 0, 0, 1]))),
                node.get("translation", [0, 0, 0]),
            )
        )
    return result


def local_shapes(sdk, kind, entry):
    models = list(sdk.block(kind, entry))
    if models and all(isinstance(m[3], str) for m in models):
        from .render import _mesh, _rotation

        points = []
        edges = []
        normals = []
        for path, tr, extra, _ in models:
            outer = _rotation(extra)
            rotation = outer @ _rotation(xyz(tr["Rotation"])) * tr["Scale"]
            for _, v, indices in _mesh(path):
                verts = v[:, :3] @ rotation.T + outer @ xyz(tr["Translation"])
                tri = verts[indices.reshape(-1, 3)]
                diff = tri - np.roll(tri, 1, 1)
                points.extend(verts)
                edges.extend(diff.reshape(-1, 3))
                normals.extend(np.cross(diff[:, 0], diff[:, 1]))
        v = np.unique(np.round(points, 6), axis=0) * 4
        v += (
            np.array(entry["min"])
            + (np.array(entry["size"]) - 1) / 2
            - (v.min(0) + v.max(0)) / 2
        )
        if len(v) > 128:
            raise ValueError("Complex composite")
        return [(*piece(v, normals, edges), 0.0)], "plate envelope"
    f, tr, extra, _ = models[0]
    shapes, source = read_shapes(f, tr, extra)
    parts = [
        (4 * (points + xyz(tr["Translation"])), n, e, 0.0) for points, n, e in shapes
    ]
    stages = []
    for mesh, transform_, side, _ in models[1:]:
        if mesh not in sdk.shafts:
            continue
        top, fraction = sdk.shafts[mesh]
        segments, _ = read_shapes(mesh, transform_, side)
        hi = max(v[:, 1].max() for v, _, _ in segments)
        translation = np.array(xyz(transform_["Translation"]))
        translation[1] = top - hi
        stages.extend((4 * (v + translation), n, e, fraction) for v, n, e in segments)
    return parts + stages, source


def read_shapes(f, tr, extra):
    if any(extra) or any(xyz(tr["Rotation"])) or tr["Scale"] != 1:
        raise ValueError("Nonstandard model transform")
    matches = [
        m
        for m in f.parent.glob("*.model")
        if _id(_read(m)["GeometryAssets"][0]["AssetReference"])
        == _read(Path(str(f) + ".meta"))["AssetID"]
    ]
    (model,) = matches
    ref = _id(_read(model)["CollisionShapesAsset"]["AssetReference"])
    files = _index(f.parent, "*.hkt") | _index(f.parent, "*.gltf")
    if ref not in files:
        files = _index(f.parent.parent, "*.hkt") | _index(f.parent.parent, "*.gltf")
    path = files[ref]
    shapes = havok(path) if path.suffix == ".hkt" else gltf(path)
    if not shapes:
        raise ValueError("Empty collider")
    return shapes, path.suffix


def prepare(edit, parts):
    sdk = SDK(edit.lib.sdk.parent.parent, geometry_only=True)
    cache = {}
    coverage = {}
    hulls = {}
    envelopes = {}
    for key, p in parts.items():
        kind = p.kind
        if kind not in cache:
            try:
                cache[kind], coverage[kind] = local_shapes(
                    sdk, kind, edit.bridge.catalog[kind]
                )
            except (
                ImportError,
                AttributeError,
                KeyError,
                IndexError,
                ValueError,
                TypeError,
                StopIteration,
                struct.error,
                OSError,
                RuntimeError,
                OverflowError,
            ):
                cache[kind] = []
                coverage[kind] = "box"
        if not cache[kind]:
            continue
        axes = BY_DIRECTION[p.forward, p.up]
        rot = np.array([np.eye(3)[abs(d) - 1] * np.sign(d) for d in axes])
        hulls[key] = [transform(h[:3], rot, p.pivot) for h in cache[kind] if not h[3]]
        if any(h[3] for h in cache[kind]):
            hulls[(*key, "shaft")] = [
                (transform(h[:3], rot, p.pivot), rot[:, 1] * h[3])
                for h in cache[kind]
                if h[3]
            ]
        v = np.vstack([h[0] for h in hulls[key]])
        lo = np.minimum(v.min(0) + 0.5, p.lower)
        hi = np.maximum(v.max(0) + 0.5, np.add(p.lower, p.size))
        envelopes[key] = SimpleNamespace(lower=lo, size=hi - lo)
    return hulls, envelopes, coverage


def world(pose, key):
    if key not in pose.world_hulls:
        origin, q = pose.frames[key[0]]
        rot = np.array(matrix(q))
        if key in pose.hulls and len(key) == 3:
            values = [
                (v + delta * pose.travel[key[:2]], n, e)
                for ((v, n, e), delta) in pose.hulls[key]
            ]
        elif key in pose.hulls:
            values = pose.hulls[key]
        else:
            c, axes, edges, _ = pose.shapes[key]
            corners = np.array(list(product((-1, 1), repeat=3))) @ edges + c
            pose.world_hulls[key] = [(corners, np.array(axes), np.array(axes))]
            return pose.world_hulls[key]
        pose.world_hulls[key] = [transform(h, rot, origin) for h in values]
    return pose.world_hulls[key]


def project(a, b, c, d, pad):
    """Continuous separating-axis bounds per pair of convex pieces."""
    edges = np.cross(a[2][:, None, :], b[2][None, :, :]).reshape(-1, 3)
    axes = np.vstack([a[1], b[1], directions(edges)])
    if pad:
        tail = np.cross(c[2][:, None, :], d[2][None, :, :]).reshape(-1, 3)
        axes = np.vstack([axes, c[1], d[1], directions(tail)])

    def gaps(p, q):
        x = p[0] @ axes.T
        y = q[0] @ axes.T
        return np.concatenate([x.max(0) - y.min(0), y.max(0) - x.min(0)]) - 4e-6

    first, last = gaps(a, b), gaps(c, d)
    f, g = first + pad, last + pad
    if np.any((f <= 0) & (g <= 0)):
        return None
    rising = f <= 0
    falling = g <= 0
    start = np.max(f[rising] / (f[rising] - g[rising]), initial=0.0)
    end = np.min(f[falling] / (f[falling] - g[falling]), initial=1.0)
    if start >= end:
        return None
    return float(start), float(end), bool(first.min() > 0), bool(last.min() > 0)


def arc_enclosure(left, right, i, j):
    """Enclose monotone hinge arcs in the base frame, cancelling upstream travel.

    Each vertex arc lies in the triangle joining both endpoints and the
    intersection of their tangents. Use only a direct solved hinge edge.
    """
    if len(i) != 2 or len(j) != 2:
        return None
    for node in (i[0], j[0]):
        path = left.paths.get(node)
        if path is None or path[0] not in (i[0], j[0]):
            continue
        idx = path[1]
        if left.kinds[idx] != "hinge":
            continue
        grid, child, base, head, dist, _ = left.edges[idx]
        if dist != right.edges[idx][4]:
            continue
        angle = right.angles[idx] - left.angles[idx]
        if abs(angle) > np.pi / 2:
            return None
        p, q = left.frames[grid]
        r, s = right.frames[grid]
        rot = np.array(matrix(q))
        relative = rot @ np.array(matrix(s)).T
        axis = rot[:, abs(DIRECTION[base.forward]) - 1]
        offset = np.array(
            [np.sign(d) * 0.5 for d in BY_DIRECTION[head.forward, head.up]]
        )
        origin = left.frames[child][0] + np.array(matrix(left.frames[child][1])) @ (
            head.pivot + offset
        )

        def separated(a, b, c, d):
            if grid == j[0]:
                a, b, c, d = b, a, d, c
            last = transform(d, relative, p - relative @ r)
            mid = (b[0] + last[0]) / 2
            tangent = (
                mid
                + ((mid - origin) @ (np.eye(3) - np.outer(axis, axis)))
                * np.tan(angle / 2) ** 2
            )
            cover = (
                np.vstack([b[0], last[0], tangent]),
                np.vstack([b[1], last[1]]),
                np.vstack([b[2], last[2]]),
            )
            return project(a, cover, a, cover, 0) is None

        return separated
    return None


def refine(left, right, i, j, pad):
    arc = arc_enclosure(left, right, i, j) if pad else None
    spans = []
    for a, c in zip(world(left, i), world(right, i), strict=True):
        for b, d in zip(world(left, j), world(right, j), strict=True):
            span = project(a, b, c, d, pad)
            if span and not (arc and not span[2] and not span[3] and arc(a, b, c, d)):
                spans.append(span)
    return spans
