"""Fictional marker transforms and resources. No game files required."""

import json
import unittest
from argparse import Namespace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from uuid import UUID

from gridforge import Plan, PlanError, export
from gridforge.cli import run
from gridforge.logistics import logistics
from gridforge.project import document
from gridforge.review import inspect_project
from gridforge.rotation import DIRECTION


class Networks(unittest.TestCase):
    def save(self, path, **data):
        dest = self.content / (path + ".def")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps({"$Value": data}))

    def model(self, kind, faces):
        rows = []
        for i, (axis, bore) in enumerate(faces):
            # North, south or east on a one-cell synthetic box
            x, y, z = {"N": (0, 0, -1), "S": (0, 0, 1), "E": (1, 0, 0)}[axis]
            position = {"X": x / 8, "Y": y / 8, "Z": z / 8}
            q = {
                "X": 0,
                "Y": -(((1 + z) / 2) ** 0.5),
                "Z": 0,
                "W": ((1 - z) / 2) ** 0.5,
            }
            rows.append(
                {
                    "Value": {
                        "Name": f"Conveyor{i}",
                        "Scale": {"X": bore, "Y": bore, "Z": 0.1},
                        "Transform": {
                            "Transform": {"Position": position, "Orientation": q}
                        },
                    }
                }
            )
        self.save(
            "Blocks/" + kind + "_BlockModelDefinition",
            Model="dummy",
            Dummies={"Changed": rows},
        )

    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.content = self.base / "GameData/Vanilla/Content"
        (self.content.parent / "Assets/Blocks").mkdir(parents=True)
        self.catalog = self.base / "catalog.json"
        rows = {}
        for i, k in enumerate(
            (
                "CargoContainer",
                "Connector",
                "ConveyorStraight",
                "ConveyorSorter",
                "ConveyorJunction",
                "PipeSet",
                "Assembler",
                "Refinery",
                "SurvivalKit",
                "HydrogenTank",
                "OxygenTank",
                "HydrogenThruster",
                "O2H2Generator",
                "MedicalRoom",
            ),
            1,
        ):
            guid = str(UUID(int=i))
            self.save(f"Blocks/{k}_Server", Guid=guid)
            rows[k] = {
                "prefab": guid,
                "source": f"Blocks/{k}_Server.def",
                "min": [0] * 3,
                "size": [1] * 3,
                "faces": list(DIRECTION),
            }
            self.model(
                k,
                [(axis, 1.5) for axis in ("NSE" if k == "ConveyorJunction" else "NS")],
            )
        self.catalog.write_text(json.dumps(rows))
        self.save("System/ResourceTypes/Hydrogen", Guid="fuel")
        self.save("System/ResourceTypes/Oxygen", Guid="air")
        self.save("Items/Ores/IceOre/IceOreItem", Guid="frozen")
        self.generator("air", "fuel")
        self.save(
            "Blocks/O2H2Generator_InventoryDefinition",
            Guid="in",
            MaxMass=10,
            WhitelistedItems={"Added": ["frozen"]},
        )
        for machine in ("Assembler", "Refinery", "O2H2Generator"):
            prefix = "Blocks/" + machine + "_"
            self.save(
                prefix + "ServerComposition",
                Components={
                    "Changed": [
                        {"Value": {"Definition": g}} for g in ("in", "out", "converter")
                    ]
                },
            )
            if machine == "O2H2Generator":
                continue
            self.save(
                prefix + "ItemConverterDefinition",
                Guid="converter",
                MaxQueueSize=1,
                ConsumedResource=8,
                RecipeDefinitions={"ModifiedKeys": [{"$Value": ["tools"]}]},
            )
            self.save(
                prefix + "InventoryInDefinition",
                Guid="in",
                MaxMass=1,
                WhitelistedItems={
                    "Added": ["steel" if machine == "Assembler" else "ore"]
                },
            )
            self.save(
                prefix + "InventoryOutDefinition",
                Guid="out",
                MaxMass=1,
                WhitelistedItems={
                    "Added": ["tools" if machine == "Assembler" else "steel"]
                },
            )
        for kind, gases in [
            ("HydrogenTank", ["fuel"]),
            ("OxygenTank", ["air"]),
            ("MedicalRoom", ["air", "fuel"]),
            ("SurvivalKit", ["air", "fuel", "power"]),
        ]:
            self.save(
                "Blocks/" + kind + "_InteractionStatModifierDefinition",
                Stats={
                    "Changed": [{"Value": {"Resource": g, "MaxRate": 1}} for g in gases]
                },
            )

    def generator(self, *gases):
        self.save(
            "Blocks/O2H2Generator_ItemToResourceConverter",
            Guid="converter",
            PowerableBlockResourceRequiredToOperate=7,
            ItemConsumed="frozen",
            MaxItemsPerSecondConsumed=1,
            ResourcesProduced={
                "Changed": [
                    {"Value": {"Resource": g, "ConversionRate": 1}} for g in gases
                ]
            },
        )

    def line(self, *kinds):
        p = Plan("Site", catalog=self.catalog)
        for z, kind in enumerate(kinds):
            p.put(kind, 0, 0, z)
        return p

    def codes(self, *plans, **kw):
        return {r["code"] for r in logistics(plans, sdk=self.base, **kw)["issues"]}

    def test_supply_branches_and_resources(self):
        for kind in (
            "HydrogenTank",
            "OxygenTank",
            "HydrogenThruster",
            "SurvivalKit",
            "MedicalRoom",
        ):
            with self.subTest(kind=kind):
                p = self.line("Connector", "CargoContainer", "ConveyorJunction", kind)
                p.put("O2H2Generator", 1, 0, 2, pose="W")
                result = logistics([p], sdk=self.base)
                self.assertTrue(result["ok"], result["issues"])
                d = result["roots"][0]["devices"]
                self.assertEqual(d[2]["ports"][2]["at"], (0.5, 0, 2))
                self.assertEqual(d[2]["ports"][2]["normal"], (1, 0, 0))
                self.assertEqual(d[3]["generator_path"], [3, 2, 4])
                self.assertEqual(d[4]["cargo_path"], [4, 2, 1])
                self.assertIn("gas_supply", self.codes(p, disabled=[4]))
                p.progress[2] = 0.75
                self.assertIn("unfinished_line", self.codes(p))
        self.generator("fuel")
        with self.assertRaisesRegex(ValueError, "Oxygen"):
            self.codes(p)

    def test_independent_roots_and_unverified_equipment(self):
        a = self.line("CargoContainer")
        b = Plan("Visitor", catalog=self.catalog)
        b.put("Assembler", 0, 0, 1)
        self.assertIn("unserved", self.codes(a, b))
        for kind, expected in [
            ("ConveyorSorter", "sorter"),
            ("PipeSet", "unserved"),
            ("Assembler", "unserved"),
        ]:
            self.assertIn(
                expected, self.codes(self.line("CargoContainer", kind, "Refinery"))
            )
        self.assertIn(
            "dead_end", self.codes(self.line("CargoContainer", "ConveyorStraight"))
        )
        self.assertIn(
            "gas_supply", self.codes(self.line("CargoContainer", "SurvivalKit"))
        )

    def test_self_obstructed_port_and_separate_visitor(self):
        site = self.line("Connector", "CargoContainer")
        guest = Plan("Visitor", catalog=self.catalog, dynamic=True)
        guest.put("Connector", 0, 0, -1, pose="S")
        guest.put("CargoContainer", 0, 0, -2)
        self.assertEqual(self.codes(site, guest), set())
        site.put("PipeSet", 0, 0, -1)
        self.assertEqual(self.codes(site), {"blocked_face"})
        with self.assertRaisesRegex(ValueError, "placement index"):
            self.codes(site, disabled=[99])

    def test_production_links_require_registered_machines_and_matching_items(self):
        p = self.line("Refinery", "CargoContainer", "Assembler")
        network = logistics([p], sdk=self.base)["roots"][0]
        self.assertEqual(
            network["production_links"], [{"path": [0, 1, 2], "compatible_items": 1}]
        )
        self.assertEqual(network["converter_load"], 16)
        self.save("Blocks/Assembler_ServerComposition", Components={"Changed": []})
        with self.assertRaisesRegex(ValueError, "registered"):
            self.codes(p)

    def test_production_bottleneck_and_reversed_line(self):
        p = self.line("CargoContainer", "ConveyorStraight", "Assembler")
        self.assertEqual(self.codes(p), set())
        self.model("ConveyorStraight", [("N", 1.5), ("S", 0.5)])
        self.assertIn("bore", self.codes(p))
        self.model("Assembler", [("N", 0.5), ("S", 1.5)])
        self.assertIn("restricted", self.codes(p))
        self.model("ConveyorStraight", [("N", 1.5), ("E", 0.5)])
        self.assertIn("dead_end", self.codes(p))

    def test_inspection_validation_and_export_fail_closed(self):
        p = self.line("Connector", "CargoContainer", "PipeSet", "Refinery")
        layout = self.base / "site.json"
        layout.write_text(json.dumps(document("Site", [p])))
        out = self.base / "out"
        before = (p.cells.copy(), p.parts.copy(), p.progress.copy())
        with (
            patch.dict("os.environ", GRIDFORGE_SDK=""),
            self.assertRaisesRegex(ValueError, "SDK"),
        ):
            export("Site", [p], out)
        with self.assertRaisesRegex(PlanError, "network"):
            export("Site", [p], out, sdk=self.base)
        self.assertFalse(out.exists())
        for command in ("validate", "analyze"):
            with self.assertRaises(PlanError) as err:
                run(
                    Namespace(
                        command=command,
                        file=layout,
                        catalog=self.catalog,
                        sdk=self.base,
                    )
                )
            self.assertEqual(err.exception.detail["code"], "logistics")
        self.assertFalse(
            inspect_project(layout, out, catalog=self.catalog, sdk=self.base)["ok"]
        )
        issue = json.loads((out / "report.json").read_text())["issues"][0]
        self.assertEqual(issue["location"]["cell"], [0, 0, 3])
        self.assertEqual(before, (p.cells, p.parts, p.progress))
