"""Exercise file identity and provenance only. No generated gameplay observations."""

import hashlib
import json
import unittest
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory

archive = run_path(str(Path(__file__).resolve().parents[1] / "tools/check_trial.py"))[
    "archive"
]


class Provenance(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.stage = Path(temp.name)
        token = "a" * 32
        (self.stage / "generated").mkdir()
        for name in (
            "catalog.json",
            "generated/Forge.cs",
            "generated/Layout_Threshold.cs",
        ):
            (self.stage / name).write_text("fixture")
        for frame in (440, 570, 900, 1180, 1420):
            (self.stage / f"GF-Threshold-{token}-{frame}.png").write_text(
                "test data only"
            )
        for phase in ("Catalog", "Threshold", "Reload"):
            label = f"GF-{phase}-{token}"
            (self.stage / f"{phase}.id").write_text(label)
            (self.stage / f"{phase}.log").write_text(f"-start:{label} fixture")
        files = {
            p.relative_to(self.stage).as_posix(): hashlib.sha256(
                p.read_bytes()
            ).hexdigest()
            for p in self.stage.rglob("*")
            if p.is_file()
        }
        self.meta = {
            "build": "4.1.1.97",
            "run": token,
            "revision": "b" * 40,
            "files": files,
        }
        (self.stage / "manifest.json").write_text(json.dumps(self.meta))

    def test_hash_drift(self):
        self.assertEqual(archive(self.stage), self.meta)
        (self.stage / "generated/Forge.cs").write_text("different")
        with self.assertRaisesRegex(ValueError, "Evidence changed"):
            archive(self.stage)

    def test_mixed_session(self):
        (self.stage / "Reload.id").write_text("unrelated")
        with self.assertRaisesRegex(ValueError, "marker mismatch"):
            archive(self.stage)

    def test_mixed_log(self):
        (self.stage / "Threshold.log").write_text("unrelated")
        with self.assertRaisesRegex(ValueError, "another run"):
            archive(self.stage)

    def test_mixed_build(self):
        (self.stage / "manifest.json").write_text(
            json.dumps({**self.meta, "build": "other"})
        )
        with self.assertRaisesRegex(ValueError, "Unknown build"):
            archive(self.stage)
