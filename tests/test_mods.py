import json
import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
from uuid import UUID

from gridforge import PlanError, export, load_catalog
from gridforge._profile import Profile, REVISION, build, cached_for, generated, geometry
from gridforge.blueprint import convert, definitions
from gridforge.catalog import checked, snapshot
from gridforge.mods import Index, content_path, digest, inventory, select
from gridforge.project import document, parse, read
from gridforge.schema import schema


def uid(n):
    return str(UUID(int=n))


def save(file, data):
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(json.dumps(data), encoding="utf-8")


class Mods(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        env = patch.dict(
            os.environ, GRIDFORGE_STEAM=str(self.root), LOCALAPPDATA=str(self.root)
        )
        env.start()
        self.addCleanup(env.stop)
        workshop = self.root / "other/steamapps/workshop/content/1133870"
        save(self.root / "steamapps/libraryfolders.vdf", {})
        (self.root / "steamapps/libraryfolders.vdf").write_text(
            '"path" "' + str(self.root / "other") + '"'
        )
        save(workshop / "12/grid.json", {})
        self.mod = workshop / "42"
        self.project = self.mod / "fixture.vrgproj"
        self.content = self.mod / "Content"
        save(
            self.project,
            {
                "$Value": dict(
                    Type="Mod",
                    Name="Utility",
                    ProjectID=dict(Guid=uid(2)),
                    ProjectDependencies=[dict(Guid=uid(1))],
                )
            },
        )
        self.definition(
            "misc/Bracket 2_ServerPrefab", 3, "Prefab", _entity=dict(Definition=uid(4))
        )
        self.definition(
            "unrelated",
            4,
            "EntityComposite",
            Components=[
                dict(Value=dict(Definition=uid(5))),
                dict(Value=dict(Definition=uid(6))),
            ],
        )
        self.definition("pivot", 5, "CubeBlock")
        self.definition("model", 6, "BlockModelComponent", Model="{G}" + uid(7))
        self.definition("link", 8, "PrefabBinding", ServerComposite=uid(4))
        self.definition("drop_Server", 9, "Prefab", _entity=dict(Definition=uid(10)))
        self.definition("handheld", 10, "EntityComposite", Components=[])
        self.definition("tool", 11, "PrefabBinding", ServerComposite=uid(10))
        self.vanilla = self.root / "GameData/Vanilla"
        save(
            self.vanilla / "Vanilla.vrgproj",
            {"$Value": dict(ProjectID=dict(Guid=uid(1)))},
        )
        self.base = self.root / "base.json"
        save(
            self.base,
            snapshot(
                {
                    "Stock": dict(
                        min=[0] * 3,
                        size=[1] * 3,
                        faces=[],
                        prefab=uid(12),
                        source="Blocks/Stock_Server.def",
                    )
                },
                "1.2",
            ),
        )
        save(
            self.vanilla / "Content/Blocks/Stock_Server.def",
            {"$Value": dict(Guid=uid(12), _entity=dict(Definition=uid(13)))},
        )
        (self.vanilla / "Content/Armors").mkdir()
        self.args = SimpleNamespace(
            game=self.root, catalog=self.base, output=None, world=None, log=None
        )
        self.kind = "kit:Bracket 2"
        self.layout = dict(
            name="Fixture",
            schema=2,
            mods=dict(kit=dict(workshop="42")),
            blocks=[dict(kind=self.kind, x=1, y=2, z=3, pose="E")],
        )
        self.geom = dict(
            Occupancy=dict(
                Bounds=dict(Min=dict(X=-1, Y=0, Z=0), Max=dict(X=1, Y=1, Z=3))
            ),
            MountPointSurfels=dict(Left=[dict(X=-1, Y=1, Z=3)]),
        )

    def definition(self, name, n, typ, **values):
        save(
            self.content / (name + ".def"),
            {
                "$Type": "Example." + typ + "DefinitionObjectBuilder",
                "$Value": dict(Guid=uid(n), **values),
            },
        )

    def decode(self, cmd, requests, temp):
        for _, target, mode in requests:
            value = dict(Mapping=[])
            if mode == "sets":
                value = dict(DefinitionSets={"World": {"_definitions": {}}})
            if mode == "cache":
                value["BlobData"] = {
                    "X.GeneratedBlockData": {
                        "Data": {
                            "$Value": [{"$Key": "{G}" + uid(7), "$Value": self.geom}]
                        }
                    }
                }
            save(target, {"$Value": value})

    def build(self, requested=None):
        with (
            patch("gridforge._profile.batch", self.decode),
            patch("gridforge._profile.game_version", return_value="1.2"),
            patch("gridforge._profile.identity", return_value="local"),
            patch("gridforge.blueprint.build_reader", return_value=["unused"]),
        ):
            return build(
                self.args,
                inventory(),
                {"kit": "42"} if requested is None else requested,
            )

    def test_inventory_and_exact_identity(self):
        rows = inventory()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][1]["workshop"], "42")
        index = Index(self.mod)
        self.assertEqual(list(index.blocks), ["Bracket 2"])
        self.assertEqual(index.blocks["Bracket 2"]["composition"], "unrelated.def")
        self.definition("dup", 3, "CubeBlock")
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            Index(self.mod)

    def test_conflicts_and_dependencies(self):
        rows = inventory()
        path, mod = rows[0]
        other = (
            path.with_name("second.vrgproj"),
            dict(mod, project=uid(50), workshop="15", dependencies=[uid(2)]),
        )
        with self.assertRaisesRegex(ValueError, "Missing"):
            select([other], dict(one="15"), uid(1))
        self.assertEqual(
            [x[2]["workshop"] for x in select([*rows, other], dict(one="15"), uid(1))],
            ["42", "15"],
        )
        mod["dependencies"] = [uid(50)]
        with self.assertRaisesRegex(ValueError, "Cyclic"):
            select([*rows, other], dict(one="15"), uid(1))
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            select(rows * 2, dict(one="42"), uid(1))

    def test_roundtrip(self):
        folder, cat = self.build()
        self.assertEqual(cached_for(self.layout), folder / "catalog.json")
        self.assertEqual(list(cat[self.kind]["size"]), [3, 2, 4])
        name, plans, checks = parse(self.layout)
        plan = plans[0]
        self.assertEqual(plan.parts[0].size, (4, 2, 3))
        self.assertEqual(plan.parts[0].pivot, (4, 2, 4))
        before = plan.cells.copy()
        with self.assertRaises(PlanError):
            plan.put(self.kind, 1, 2, 3, progress=0.5)
        self.assertEqual(plan.cells, before)
        self.assertEqual(plan.progress, {})
        self.assertEqual(len(plan.parts), 1)
        data = document(name, plans, checks)
        self.assertEqual(parse(data, cat)[1][0].parts, plan.parts)
        self.assertEqual(data["mods"]["kit"]["sha256"], digest(self.mod))
        path = export(name, plans, self.root / "out")
        self.assertIn(uid(3), path.read_text())
        self.assertNotIn(str(self.root), str(read(path.with_suffix(".mods.json"))))
        self.assertIn("mods", schema()["oneOf"][1]["required"])
        index, sources, changed = definitions(self.vanilla / "Content", cat)
        self.assertFalse(changed)
        block = dict(id=uid(4), p=[1, 0, 0], q=[0, 0, 0, 1])
        scene = dict(grids=[dict(q=[0, 0, 0, 1], blocks=[block])])
        self.assertFalse(convert(scene, cat, index, sources)["unknown"])
        self.assertEqual(block["kind"], self.kind)
        self.assertEqual(block["lower"], [3, 0, 0])

    def test_missing_stale_and_unpinned(self):
        folder, cat = self.build()
        for mods in (
            {},
            {"other": {"workshop": "42"}},
            {"kit": {"workshop": "12"}},
            {"kit": {"project": uid(2), "sha256": "old"}},
        ):
            with self.assertRaises(ValueError):
                parse(dict(self.layout, mods=mods), cat)
        with self.assertRaises(ValueError):
            parse(dict(self.layout, schema=1), cat)
        save(self.mod / "Scripts/changed.cs", {})
        with self.assertRaisesRegex(ValueError, "changed"):
            load_catalog(folder / "catalog.json")
        self.assertNotEqual(self.build()[0], folder)

    def test_probe_completeness_and_changed_bounds(self):
        self.args.log = self.root / "probe.log"
        start = "[GridForge] start\n[GridForge] catalog " + uid(12) + " 0 0 0 0 0 0\n"
        end = "[GridForge] done\n"
        self.args.log.write_text(start + end)
        with self.assertRaisesRegex(ValueError, "Missing native"):
            self.build()
        self.args.log.write_text(
            start + "[GridForge] catalog " + uid(3) + " -2 0 0 4 2 3\n" + end
        )
        self.assertEqual(self.build()[1][self.kind]["size"], [7, 3, 4])

    def test_refuse_external_assets_and_malformed_geometry(self):
        with self.assertRaises(ValueError):
            content_path(self.content, "../fixture.vrgproj")
        row = {"$Key": uid(1), "$Value": self.geom}
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            generated(
                {"BlobData": {"X.GeneratedBlockData": {"Data": {"$Value": [row, row]}}}}
            )
        self.geom["Occupancy"]["Bounds"]["Max"]["X"] = -2
        with self.assertRaises(ValueError):
            checked({"Bad": dict(geometry(self.geom), prefab=uid(1))})

    def test_lock_reports_missing_and_changed_mods(self):
        from gridforge.mods import compatibility

        cat = self.build()[1]
        lock = cat.profile.manifest([self.kind])
        self.assertTrue(compatibility(lock, inventory())["ok"])
        with self.assertRaises(PlanError) as err:
            compatibility(lock, [])
        self.assertEqual(err.exception.detail["changes"][0]["issue"], "missing")
        (self.content / "misc/Bracket 2_ServerPrefab.def").unlink()
        with self.assertRaises(PlanError) as err:
            compatibility(lock, inventory())
        self.assertEqual(
            err.exception.detail["changes"][0]["missing_blocks"], [self.kind]
        )

    def test_world_and_local_selection(self):
        self.args.world = self.root
        with patch(
            "gridforge._profile.decode",
            return_value={"Records": [{"Project": {"Guid": uid(2)}}]},
        ):
            cat = self.build({})[1]
        self.assertEqual(len(inventory([self.mod])), 1)
        local = self.root / "dev" / "new.vrgproj"
        save(local, read(self.project))
        selection = select(inventory([local]), dict(local=str(local.resolve())), uid(1))
        self.assertIsNone(selection[0][2]["workshop"])
        self.assertTrue(any(k.startswith("world_") for k in cat))

    def device(self, *ids):
        self.definition(
            "unrelated",
            4,
            "EntityComposite",
            Components=[dict(Value=dict(Definition=uid(n))) for n in (5, 6, *ids)],
        )
        (self.vanilla / "Assets/Blocks").mkdir(parents=True)
        from gridforge._sdk import SDK

        return SDK(self.root), self.build()[1][self.kind]

    def test_mod_power_and_weapon(self):
        from gridforge.systems import Ratings

        self.definition("pivot", 5, "PowerableBlock", ConsumedResource={"Amount": 3})
        self.definition(
            "gun",
            20,
            "ProjectileWeapon",
            RoundsPerMinute=4,
            AmmoTypes=[dict(Value=uid(22))],
        )
        self.definition(
            "store", 21, "Inventory", WhitelistedItems=[uid(22)], MaxMass=100
        )
        self.definition("ammo", 22, "Item", DisplayName="Charge", MassPerUnit=2)
        sdk, entry = self.device(20, 21)
        self.assertEqual(entry["role"], "service")
        report = Ratings(sdk).equipment(self.kind, entry)
        self.assertEqual(report, dict(load=3, ammo="Charge", rpm=4, ammo_slots=50))

    def test_mod_production(self):
        from gridforge.logistics import _machine

        self.definition(
            "press",
            20,
            "ItemConverter",
            RecipeDefinitions={"ModifiedKeys": [{"$Value": ["tools"]}]},
            ConsumedResource=2,
            MaxQueueSize=2,
        )
        self.definition("feed", 21, "InventoryIn", MaxMass=10, WhitelistedItems=["raw"])
        self.definition(
            "result", 22, "InventoryOut", MaxMass=10, WhitelistedItems=["parts"]
        )
        sdk, entry = self.device(20, 21, 22)
        self.assertEqual(entry["role"], "production")
        _, info, items = _machine(
            sdk.server(self.kind, entry), self.kind, entry["role"], entry, sdk
        )
        self.assertEqual(items, ({"raw"}, {"parts"}))
        self.assertEqual(info, dict(recipe_groups=1, converter_load=2))

    def test_overrides(self):
        with self.assertRaisesRegex(ValueError, "Conflicting"):
            Profile(
                dict(
                    revision=REVISION,
                    mods=[],
                    parents={"a": "x", "b": "x"},
                    overrides=["a", "b"],
                ),
                {},
            )
