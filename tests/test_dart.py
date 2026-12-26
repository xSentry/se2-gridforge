"""Exercise the Dart layout with a private, synthetic catalogue."""

import json
import runpy
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from gridforge.engineering import analyze
from gridforge.mounts import disconnected
from gridforge.project import parse, read

ROOT = Path(__file__).resolve().parents[1]
FACES = {"Up", "Down", "Forward", "Backward", "Right", "Left"}


class Dart(unittest.TestCase):
    def setUp(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.example = runpy.run_path(str(ROOT / "examples/dart.py"))
        self.catalog = Path(work.name) / "fixture.json"
        sizes = {
            "FighterCockpit300": [6, 8, 12],
            "Battery150": [6, 4, 6],
            "CargoContainer150": [6, 6, 6],
            "IonThruster150": [6, 4, 6],
            "IonThruster500": [10, 10, 20],
            "Spotlight50": [2] * 3,
            "Gyroscope50": [2] * 3,
            "ArmorCubeLight50": [2] * 3,
            "ArmorSlopeLight50": [2] * 3,
            "ArmorHalfLight50": [2, 2, 1],
            "ArmorHalfLongSlope50Light": [2, 1, 2],
            "ArmorCornerLight50": [2] * 3,
            "ArmorInvCornerLight50": [2] * 3,
        }
        rows = {
            k: {
                "prefab": f"00000000-0000-0000-0000-{i:012}",
                "size": size,
                "min": [-1, 0, 1],
                "faces": sorted(FACES),
            }
            for i, (k, size) in enumerate(sizes.items(), 1)
        }
        self.catalog.write_text(json.dumps(rows))

    def test_round_trip_and_thrust(self):
        path = self.catalog.parent / "plans" / "dart.json"
        self.example["write"](path, self.catalog)
        name, (p,), checks = parse(read(path), self.catalog)
        self.assertEqual(name, "Dart")
        self.assertTrue(p.dynamic)
        self.assertFalse(disconnected(p))
        self.assertTrue(analyze([p], checks)["ok"])
        self.assertEqual(
            {b.forward for b in p.parts if b.kind.startswith("IonThruster")}, FACES
        )
        # The outboard fins bridge these exhaust paths, leaving both sides clear.
        for x in (*range(-23, -15), *range(15, 23)):
            for y in range(-4, 0):
                for z in range(28, 34):
                    self.assertNotIn((x, y, z), p.cells)
        with self.assertRaises(FileExistsError):
            self.example["write"](path, self.catalog)

    def test_service_obstruction(self):
        p, checks = self.example["dart"](self.catalog)
        p.put("ArmorCubeLight50", 0, -8, 8)
        issues = analyze([p], checks)["issues"]
        self.assertEqual(
            [(i["name"], i["code"]) for i in issues], [("Cargo access", "clearance")]
        )
