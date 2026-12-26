"""Synthetic collider and inverse dynamics checks, without installed content."""

import json
import math
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path

from test_motion import part, rig

from gridforge._dynamics import component_mass, tensors
from gridforge._loads import reactions
from gridforge.motion import flex_contacts, schedule, simulate


class CommandTests(unittest.TestCase):
    def test_delay_and_quintic_peak_speed(self):
        m = rig()
        data = dict(
            seconds=2,
            profile="smooth",
            tracks=[dict(base=[0, 0], extension=[0, 2])],
            drives=[dict(base=[0, 0], delay_s=0.5)],
        )
        times, m.curves, warnings = schedule(m.joints, data)
        self.assertIn(0.5, times)
        self.assertEqual(len(warnings), 1)
        self.assertEqual(m.pose(0.4).states[0]["extension"], 0)
        self.assertAlmostEqual(m.pose(1.25).derivatives[0][2], 2.5)
        for changes in (
            dict(profile="instant"),
            dict(drives=data["drives"] * 2),
            dict(drives=[dict(base=[0, 0], friction=-1)]),
        ):
            with self.assertRaises(ValueError):
                schedule(m.joints, dict(data, **changes))

    def test_mass_curve(self):
        self.assertEqual(component_mass(1, 7, 3), 3)
        self.assertEqual(component_mass(100, 7, 3), 143)


@unittest.skipUnless(find_spec("numpy"), "needs NumPy")
class PhysicsTests(unittest.TestCase):
    def test_compound_and_traversal(self):
        import numpy as np

        from gridforge._colliders import cuboid, gltf, project, transform

        spec = dict(
            extensions=dict(
                MSFT_collision_primitives=dict(
                    colliders=[dict(box=dict(size=[1, 4, 1]))]
                )
            ),
            scenes=[dict(nodes=[0, 1])],
            nodes=[
                dict(
                    translation=[x, 0, 0],
                    extensions=dict(MSFT_rigid_bodies=dict(collider=0)),
                )
                for x in [-2, 2]
            ],
        )
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "door.gltf"
            path.write_text(json.dumps(spec))
            sides = gltf(path)
            spec["nodes"][0]["scale"] = [2, 2, 2]
            path.write_text(json.dumps(spec))
            with self.assertRaises(ValueError):
                gltf(path)
        center = cuboid([-0.5] * 3, [0.5] * 3)
        right = transform(center, np.eye(3), [4, 0, 0])
        for piece in sides:
            self.assertIsNone(project(piece, center, piece, center, 0))
        crossing = project(sides[1], center, sides[1], right, 0)
        self.assertAlmostEqual(crossing[0], 0.25, places=5)
        self.assertAlmostEqual(crossing[1], 0.75, places=5)
        self.assertFalse(any(crossing[2:]))

    def test_acceleration_drag_and_reversal(self):
        import numpy as np

        m = rig()
        m.inertia = {1: np.eye(3)}
        m.drives = {(0, 0): dict(friction=5, viscous=2)}
        m.curves[(0, 0), "extension"] = (0, 1, [0, 1, 0], True)
        case = ({1: (100, [0.125] * 3)}, [0, -10, 0], "rigid")
        frames, *_ = simulate(m, [0.25, 1, 1.25], case)
        for frame, sign in zip(frames[::2], [1, -1]):
            r = frame["load"]["reactions"][0]
            speed = sign * 1.0546875
            force = 1000 + sign * 562.5
            self.assertAlmostEqual(r["force_n"][1], force)
            self.assertAlmostEqual(
                r["drive_power_w"], speed * (force + sign * 5 + 2 * speed)
            )

    def test_rotating_mass_and_tensor(self):
        m = rig(rotary=True)
        m.curves[(0, 0), "angle"] = (0, 1, [0, 90])
        row = dict(grid=1, inertia_kg_m2=[1, 1, 1])
        pose = m.pose(0)
        pose.inertia = tensors([row], m.parts)
        r = reactions(
            pose, m.joints, ({1: (1, [1.125, 0.125, 0.125])}, [0] * 3, "rigid")
        )
        self.assertAlmostEqual(r["accelerations_m_s2"][1][0], -(math.pi**2) / 4)
        for bad in ([1, 1, 3], {}, [1, -1, 1], [[1, 2, 0], [0, 1, 0], [0, 0, 1]]):
            with self.assertRaises(ValueError):
                tensors([dict(row, inertia_kg_m2=bad)], m.parts)

    def test_redundant_supports(self):
        m = rig(paired=True)
        m.parts[0, 1] = part(0, 0)
        m.parts[1, 1] = part(0, 0)
        m.drives = {
            (0, i): dict(stiffness_n_m=k, stiffness_nm_rad=1e6)
            for i, k in enumerate([1e6, 3e6])
        }
        case = ({1: (100, [0.125] * 3)}, [0, -10, 0], "rigid")
        r = reactions(m.pose(0), m.joints, case)
        self.assertEqual(r["free_modes"], 0)
        self.assertAlmostEqual(r["deflection"][0]["translation_m"][1], -0.00025)
        for reaction, expected in zip(r["reactions"], [250, 750]):
            self.assertAlmostEqual(reaction["force_n"][1], expected)
        del m.drives[0, 0]
        with self.assertRaises(ValueError):
            reactions(m.pose(0), m.joints, case)

    def test_flex_only_contact_is_non_mutating(self):
        m = rig()
        m.parts[0, 2] = part(2, 0)
        m.parts[1, 3] = part(2, 0)
        p = m.pose(0)
        delta = dict(grid=1, translation_m=[0, -0.001, 0], rotation_rad=[0] * 3)
        self.assertEqual(flex_contacts(m, p, [delta]), [((0, 2), (1, 3))])
        self.assertEqual(flex_contacts(m, p, []), [])

    def test_tag_body_transform_and_version_gate(self):
        import struct
        from itertools import product

        from gridforge._colliders import havok

        def chunk(name, body):
            return struct.pack(">I4s", len(body) + 8, name) + body

        names = [
            b"hknpPhysicsSystemData::ExtendedBodyCinfo",
            b"hknpBoxShape",
            b"hkFloat3",
            b"hkVector4",
        ]
        types = chunk(b"TST1", b"\x00".join(names)) + chunk(
            b"TNA1", bytes([5, 0, 0, 1, 0, 2, 0, 3, 0])
        )
        table = [(0, 0, 0), (1, 0, 1), (2, 160, 1), (3, 192, 8), (4, 288, 6)]
        items = chunk(b"ITEM", b"".join(struct.pack("<III", *row) for row in table))
        data = bytearray(384)
        struct.pack_into("<I", data, 0, 2)
        struct.pack_into("<8f", data, 48, 3, 1, 0, 0, 0, 0, 0, 1)
        struct.pack_into("<II", data, 184, 3, 4)
        for i, v in enumerate(product((-1, 1), repeat=3)):
            struct.pack_into("<3f", data, 192 + 12 * i, *v)
        for i in range(6):
            axis = [0] * 3
            axis[i // 2] = 1 if i % 2 else -1
            struct.pack_into("<4f", data, 288 + 16 * i, *axis, -1)
        payload = chunk(
            b"TAG0",
            chunk(b"SDKV", b"20230100")
            + chunk(b"TYPE", types)
            + chunk(b"INDX", items)
            + chunk(b"DATA", data),
        )
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "shape.hkt"
            path.write_bytes(payload)
            (shape,) = havok(path)
            self.assertEqual(shape[0].min(0).tolist(), [2, 0, -1])
            path.write_bytes(payload.replace(b"20230100", b"99999999"))
            with self.assertRaises(ValueError):
                havok(path)

    def test_auto_includes_cargo_and_parallel_axis(self):
        from types import SimpleNamespace

        from gridforge._dynamics import estimate

        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "cube.def").touch()
            (root / "Items").mkdir()
            item = {"MassPerUnit": 2, "Guid": "tool", "DisplayName": "Tool"}
            (root / "Items/tool.def").write_text(json.dumps({"$Value": item}))
            lib = SimpleNamespace(
                content=root,
                definition=lambda path: dict(Guid="cube", MinBlockMass=2),
                resolve=lambda *args: (None, "cube"),
                chain=lambda path: [item] if path.stem == "tool" else [{}],
            )
            parts = {(1, i): part(i * 4, 0) for i in range(2)}
            for p in parts.values():
                p.kind = "Cube"
            inventory = {
                "Value": {
                    "$Type": "InventoryObjectBuilder",
                    "Items": [dict(Definition="tool", Amount=2)],
                }
            }
            edit = SimpleNamespace(
                lib=lib,
                blocks={k: dict(id=1) for k in parts},
                bridge=SimpleNamespace(catalog={"Cube": dict(source="cube.def")}),
                entities={
                    k: dict(ObjectBuilders=[inventory] if k[1] else []) for k in parts
                },
            )
            (row,) = estimate(edit, parts, {0})
            self.assertEqual(row["mass_kg"], 8)
            self.assertEqual(row["center_m"], [0.75, 0, 0])
            self.assertAlmostEqual(row["inertia_kg_m2"][1][1], 1.5 + 4 * 0.25**2 / 6)

    def test_hinge_arc_keeps_midpoint_collision_in_both_directions(self):
        from gridforge._colliders import cuboid
        from gridforge._sweep import sweep

        for anchor in (0, 1):
            m = rig(rotary=True)
            m.joints[0].kind = "hinge"
            m.fixed = {anchor}
            m.parts[0, 2] = part(4, 0)
            m.parts[1, 3] = part(4, 0)
            for key in [(0, 2), (1, 3)]:
                m.hulls[key] = [cuboid([3.5, -0.5, -0.5], [4.5, 0.5, 0.5])]
            m.curves[(0, 0), "angle"] = (0, 1, [60, 120])
            hits = sweep(m.pose(0), m.pose(1), m.pose, m.excluded)
            self.assertTrue(
                any(
                    pair == ((0, 2), (1, 3)) and status == "collision" and a <= 0.5 <= b
                    for pair, status, a, b in hits
                )
            )
