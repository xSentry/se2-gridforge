import io
import json
import os
import shutil
import struct
import subprocess
import unittest
import zlib
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from gridforge.cli import main
from gridforge.review import inspect_project


class Inspection(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        base = Path(temp.name)
        self.out = base / "review"
        self.path = base / "source.json"
        self.cat = base / "data.json"
        self.cat.write_text(
            json.dumps(
                {
                    "Block": {
                        "prefab": "00000000-0000-0000-0000-000000000001",
                        "size": [2, 2, 2],
                        "min": [0, 0, 0],
                        "faces": [],
                    }
                }
            )
        )
        self.block = {"kind": "Block", "x": 0, "y": 0, "z": 0}
        self.layout = {"name": "Test", "blocks": [self.block]}

    def review(self, *options, fail=False):
        source = json.dumps(self.layout)
        self.path.write_text(source)
        args = [
            "gridforge",
            "--catalog",
            str(self.cat),
            "inspect",
            str(self.path),
            "--output",
            str(self.out),
            *options,
        ]
        stdout, stderr = io.StringIO(), io.StringIO()
        with patch("sys.argv", args), redirect_stdout(stdout), redirect_stderr(stderr):
            self.assertEqual(main(), int(fail), stderr.getvalue())
        result = (
            json.loads(stderr.getvalue())["error"]
            if fail
            else json.loads(stdout.getvalue())
        )
        self.assertEqual(self.path.read_text(), source)
        self.assertEqual(result["ok"], not fail)
        report = json.loads(Path(result["report"]).read_text())
        self.assertEqual(len(report["issues"]), result["issue_count"])
        return report

    def test_sheet(self):
        report = self.review("--highlight", "0")
        self.assertTrue(report["ok"])
        self.assertEqual(report["preview"]["highlights"], [0])
        png = (self.out / "sheet.png").read_bytes()
        self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
        self.assertEqual(struct.unpack_from(">II", png, 16), (1200, 800))
        length, tag = struct.unpack_from(">I4s", png, 33)
        self.assertEqual(tag, b"IDAT")
        rgb = zlib.decompress(png[41 : 41 + length])
        self.assertEqual(len(rgb), 800 * 3601)
        for x, y in ((300, 200), (900, 200), (300, 600), (900, 600)):
            i = 3601 * y + x * 3 + 1
            self.assertNotEqual(rgb[i : i + 3], b"\x11\x1a\x24")

    def test_collision(self):
        self.layout["blocks"].append(self.block)
        report = self.review(fail=True)
        self.assertEqual(report["issues"][0]["location"]["parts"], [0, 1])
        self.assertEqual(report["preview"]["collisions"][0]["cells"], 8)
        self.assertNotIn("engineering", report)

    def test_engineering_and_mounts(self):
        self.layout["blocks"].append(dict(self.block, x=2))
        self.layout["checks"] = {
            "clearance": [{"name": "Door", "lower": [0, 0, 0], "size": [1, 1, 1]}]
        }
        report = self.review("--mounts", "--cut", "0", fail=True)
        self.assertEqual([x["code"] for x in report["issues"]], ["clearance", "mounts"])
        self.assertEqual(report["preview"]["highlights"], [0, 1])

    def test_missing_block(self):
        self.block["kind"] = "Unknown"
        report = self.review(fail=True)
        self.assertEqual(report["issues"][0]["code"], "block")
        self.assertIsNone(report["preview"])
        self.assertFalse((self.out / "sheet.png").exists())

    def test_bad_revision_does_not_claim_previous_images(self):
        self.review()
        self.path.write_text("{")
        result = inspect_project(self.path, self.out, catalog=self.cat)
        self.assertFalse(result["ok"])
        self.assertEqual(result["files"], [])
        self.assertIsNone(json.loads(Path(result["report"]).read_text())["preview"])

    def test_cross_root_clearance(self):
        self.layout = {
            "name": "Fixture",
            "roots": [
                {"name": "Base", "blocks": [self.block]},
                {"name": "Cart", "blocks": [dict(self.block, x=2)]},
            ],
        }
        self.review()
        report = self.review("--isolated", fail=True)
        self.assertEqual(report["issues"][0]["code"], "adjacent")
        self.assertEqual(report["preview"]["highlights"], [0, 1])

    def test_output_collision(self):
        path = self.cat.parent / "report.json"
        path.write_text("{}")
        with self.assertRaises(ValueError):
            inspect_project(path, path.parent, catalog=self.cat)
        self.assertEqual(path.read_text(), "{}")

    @unittest.skipUnless(
        os.environ.get("GRIDFORGE_CHROMIUM"), "Optional headless Chromium test"
    )
    def test_browser(self):
        self.layout["blocks"].append(self.block)
        self.review(fail=True)
        page = self.out / "preview.html"
        proof = """
        <script>
        draw();
        if (paths.length!==6 || picked!==0) throw Error("isometric");
        $("collisions").children[0].click();
        if (picked!==1 || parts[picked].source_index!==1) throw Error("mapping");
        preset("front");cut.value=0;cut.oninput();draw();
        if (paths.length!==2) throw Error("section");
        root.value=0;root.onchange();draw();
        if (paths.length!==1) throw Error("root");
        $("in").click();if(zoom<=1) throw Error("zoom");
        $("fit").click();if(zoom!==1) throw Error("fit");
        if (!ctx.getImageData(0,0,canvas.width,canvas.height).data.some(x=>x)) throw Error("empty");
        document.title="verified"+"-canvas";
        </script>
        """
        page.write_text(
            page.read_text(encoding="utf-8").replace("</html>", proof + "</html>"),
            encoding="utf-8",
        )
        result = subprocess.run(
            [
                os.environ["GRIDFORGE_CHROMIUM"],
                "--headless",
                "--no-first-run",
                "--disable-background-networking",
                "--disable-extensions",
                "--disable-sync",
                "--disable-gpu",
                "--dump-dom",
                "--user-data-dir=" + str(self.out / "browser"),
                page.as_uri(),
            ],
            capture_output=True,
            timeout=7,
            check=True,
        )
        self.assertIn(b"<title>verified-canvas</title>", result.stdout[:1000])

    @unittest.skipUnless(shutil.which("node"), "Node unavailable for viewer logic test")
    def test_canvas_interactions(self):
        self.layout["blocks"].append(self.block)
        self.review(fail=True)
        script = (
            (self.out / "preview.html")
            .read_text(encoding="utf-8")
            .split("<script>")[1]
            .split("</script>")[0]
        )
        harness = (
            Path(__file__).with_name("viewer_harness.js").read_text(encoding="utf-8")
        )
        subprocess.run(
            ["node", "-"],
            input=harness.replace("/*VIEWER*/", script),
            check=True,
            encoding="utf-8",
            timeout=3,
        )
