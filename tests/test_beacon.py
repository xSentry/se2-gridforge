"""Exercise the station comparison and its public route on synthetic boxes."""

import json
import runpy
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from gridforge.engineering import analyze
from gridforge.project import parse, read

EXAMPLE = Path(__file__).resolve().parents[1] / "examples/beacon.py"


class BeaconStudy(unittest.TestCase):
    def test_compare_and_close_kiosk(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        base = Path(work.name)
        catalog = base / "fixture.json"
        boxes = {
            (
                10,
                10,
                10,
            ): "ArmorCubeLight250 ArmorSlopeLight250 Battery250 CargoContainer250 Truss250 WindowSlope250",
            (10, 10, 5): "ArmorHalfLight250",
            (10, 5, 10): "ArmorHalfLongSlope250Light",
            (10, 10, 1): "ArmorSlab25Light InteriorWallFlat250 WindowFlat250",
            (10, 10, 2): "ArmorSlab50Light SlidingDoorNarrow250",
            (10, 1, 10): "DeckPanel250",
            (10, 20, 10): "HydrogenTank500 O2H2Generator250",
            (10, 10, 8): "TradeTerminal250",
            (10, 50, 10): "Antenna1250",
            (1, 4, 10): "Handrail250",
            (10, 2, 1): "NeonTubeFlat250 CableStraight250",
            (4, 6, 5): "FlightSeat150",
            (4, 10, 4): "InteriorWallPillarCurvedThick250",
            (2, 10, 2): "InteriorWallPillarCurvedThin250",
            (4, 10, 1): "StructuralSupportWide",
            (6, 6, 3): "WallInsertVent",
            (2, 1, 1): "InteriorLight50",
        }
        rows = {}
        for size, names in boxes.items():
            for kind in names.split():
                rows[kind] = {
                    "prefab": f"00000000-0000-0000-0000-{len(rows) + 1:012}",
                    "min": [1, -2, 0],
                    "size": size,
                    "faces": ["Up", "Down", "Forward", "Backward", "Right", "Left"],
                }
        catalog.write_text(json.dumps(rows))
        folder = base / "studies"
        report = runpy.run_path(str(EXAMPLE))["studies"](folder, catalog)
        self.assertEqual(
            [r["name"] for r in report["rows"]], ["Beacon", "Gate", "Boom", "Meridian"]
        )
        self.assertTrue((folder / "beacons.png").is_file())
        _, plans, checks = parse(read(folder / "Meridian.json"), catalog)
        self.assertTrue(analyze(plans, checks)["ok"])
        self.assertEqual(
            plans[0].parts[checks["doors"][0]["index"]].kind, "SlidingDoorNarrow250"
        )
        checks["doors"][0]["open"] = False
        result = analyze(plans, checks)
        self.assertEqual([r["ok"] for r in result["routes"]], [False, True])
        self.assertEqual(result["issues"][0]["name"], "Claim and cross")
