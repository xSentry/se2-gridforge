import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from gridforge import extract, load_catalog
from gridforge.cli import main

GUID = "00000000-0000-0000-0000-000000000001"


class Pipeline(unittest.TestCase):
    def setUp(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.log = self.root / "probe.log"
        self.catalog = self.root / "data.json"
        self.file = self.root / "plan.json"
        (self.root / "Armors").mkdir()
        (self.root / "Blocks").mkdir()
        self.definition = self.root / "Blocks" / "Test _Server.def"
        self.definition.write_text(
            json.dumps({"$Value": {"Guid": GUID}}), encoding="utf-8-sig"
        )
        self.log.write_text(
            f"prefix [GridForge] start\n[GridForge] catalog {GUID} -1 0 0 0 1 1 Left,Up,\n[GridForge] done\n"
        )
        self.block = {"kind": "Test ", "x": 0, "y": 0, "z": 0}

    def cli(self, *args, fail=False):
        stdout, stderr = io.StringIO(), io.StringIO()
        with (
            patch(
                "sys.argv",
                ["gridforge", "--catalog", str(self.catalog), *map(str, args)],
            ),
            redirect_stdout(stdout),
            redirect_stderr(stderr),
        ):
            self.assertEqual(main(), int(fail), stderr.getvalue())
        return json.loads((stderr if fail else stdout).getvalue())

    def test_roundtrip(self):
        self.assertEqual(
            self.cli("extract", self.log, self.root, self.catalog)["count"], 1
        )
        self.cli("extract", self.log, self.root, self.catalog, fail=True)
        row = self.cli("query", "TE")["Test "]
        self.assertEqual(row["size"], [2, 2, 2])
        self.assertEqual(row["faces"], ["Left", "Up"])
        self.assertEqual(row["source"], "Blocks/Test _Server.def")
        self.file.write_text(json.dumps({"name": "Fixture", "blocks": [self.block]}))
        self.assertEqual(self.cli("validate", self.file)["cells"], 8)
        out = self.cli(
            "export", self.file, "--namespace", "Demo.Mod", "--output", self.root / "cs"
        )
        self.assertIn(f'Block("{GUID}", 1, 0, 0,', Path(out["path"]).read_text())

    def test_correction(self):
        self.cli("extract", self.log, self.root, self.catalog)
        data = {"name": "Fixture", "blocks": [self.block, self.block.copy()]}
        self.file.write_text(json.dumps(data))
        error = self.cli("validate", self.file, fail=True)["error"]
        self.assertEqual((error["code"], error["at"]), ("overlap", [0, 0, 0]))
        block = data["blocks"][error["index"]]
        block["x"], block["y"], block["z"] = error["suggested_lower"]
        self.file.write_text(json.dumps(data))
        self.assertEqual(self.cli("validate", self.file)["cells"], 16)

    def test_repair(self):
        self.cli("extract", self.log, self.root, self.catalog)
        self.file.write_text(
            json.dumps({"name": "Fixture", "blocks": [self.block] * 3})
        )
        original = self.file.read_bytes()
        dest = self.root / "fixed.json"
        self.cli("repair", self.file, dest, "--limit", "1", fail=True)
        self.assertFalse(dest.exists())
        self.assertEqual(len(self.cli("repair", self.file, dest)["edits"]), 3)
        self.assertEqual(self.cli("validate", dest)["cells"], 24)
        self.assertEqual(self.file.read_bytes(), original)
        self.cli("repair", self.file, dest, fail=True)

    def test_mount_capture(self):
        message = f"[GridForge] mount {GUID} Left -1 0 0\n"
        self.log.write_text(
            self.log.read_text().replace(
                "[GridForge] done", message * 2 + "[GridForge] done"
            )
        )
        self.cli(
            "extract", self.log, self.root, self.catalog, "--expect", "2", fail=True
        )
        self.assertFalse(self.catalog.exists())
        self.cli("extract", self.log, self.root, self.catalog, "--expect", "1")
        self.assertEqual(
            load_catalog(self.catalog)["Test "]["mounts"], {"Left": [[-1, 0, 0]]}
        )

    def test_versioned_snapshot(self):
        self.cli("extract", self.log, self.root, self.catalog, "--build", "4.1.1.97")
        self.assertEqual(load_catalog(self.catalog).build, "4.1.1.97")
        delta = self.cli("diff", self.catalog, self.catalog)
        self.assertEqual(delta["from_build"], "4.1.1.97")
        self.assertEqual(delta["changed"], {})
        self.catalog.write_text(self.catalog.read_text().replace("Left", "Right"))
        with self.assertRaisesRegex(ValueError, "digest"):
            load_catalog(self.catalog)

    def test_incomplete(self):
        self.log.write_text(self.log.read_text() + "[GridForge] start\n")
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            extract(self.log, self.root)

    def test_duplicate(self):
        (self.root / "Armors" / self.definition.name).write_bytes(
            self.definition.read_bytes()
        )
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            extract(self.log, self.root)

    def test_malformed(self):
        for text in ["{}", '{"x":1,"x":2}', "broken"]:
            self.catalog.write_text(text)
            with self.assertRaises(ValueError):
                load_catalog(self.catalog)
        row = extract(self.log, self.root)["Test "]
        for key, value in [
            ("min", [0]),
            ("size", [1, 0, 1]),
            ("prefab", '";'),
            ("faces", ["Side"]),
        ]:
            self.catalog.write_text(json.dumps({"Test": {**row, key: value}}))
            with self.assertRaises(ValueError):
                load_catalog(self.catalog)
