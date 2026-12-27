"""Folder discovery and browser handoff using only synthetic inputs."""

import json
import os
import subprocess
import threading
import unittest
from http.client import HTTPConnection
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

from gridforge._library import collect, title
from gridforge._viewer_link import Launcher


class Discovery(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.plan = {
            "name": "Fixture",
            "blocks": [{"kind": "Plate", "x": 0, "y": 0, "z": 0}],
        }

    def write(self, name, data):
        file = self.root / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(json.dumps(data))
        return file

    def test_collection_keeps_input_order_and_skips_report_and_private_payload(self):
        plan = self.write("plain.json", self.plan)
        mod = self.write(
            "A/second.JSON",
            {"schema": 2, "mods": {}, "name": "Mod", "roots": [self.plan]},
        )
        imported = self.write(
            "B/blueprint.json",
            {"format": "gridforge-blueprint-1", "grids": [self.plan]},
        )
        self.write("B/native/grid.json.vrb", {})
        self.write("B/native/snapshot.vrb", {})
        native = self.write("C/grid.json.vrb", {}).parent
        self.write("C/snapshot.vrb", {})
        legacy = self.write("D/grid.json", {"$Value": {"Entities": [1]}}).parent
        self.write("E/grid.json.vrb", {})
        self.write("F/report.json", {"name": "Report", "roots": [{"blocks": 43}]})
        self.write(".git/temp.json", self.plan)
        self.write("malformed.json", {}).write_text("{")
        paths, folders = collect([self.root, plan, mod])
        self.assertEqual(paths, [plan, mod, imported, native, legacy])
        self.assertEqual(folders, [self.root])
        self.assertEqual(collect([native, legacy]), ([native, legacy], []))
        self.assertEqual(collect([mod, self.root])[0][0], mod)

    def test_empty_collection_and_link_boundaries(self):
        self.write("readme.json", {"text": "ignore"})
        blocked = self.write("linked/ignored.json", self.plan).parent
        with (
            patch("gridforge._library._linked", side_effect=lambda p: p == blocked),
            self.assertRaisesRegex(ValueError, "No GridForge plans"),
        ):
            collect([self.root])

    def test_native_title_without_bridge(self):
        path = self.write(
            "123/.container-info",
            {"$Value": {"Meta": {"BaseMetadata": {"Title": "Design A"}}}},
        ).parent
        self.assertEqual(title(path), "Design A")
        (path / ".container-info").write_text("{")
        self.assertEqual(title(path), "123")

    def test_rescan_and_duplicate_paths(self):
        first = self.write("a.json", self.plan)
        self.assertEqual(collect([self.root])[0], [first])
        second = self.write("another folder/added.json", self.plan)
        self.assertEqual(collect([self.root, second.parent])[0], [first, second])


class BrowserLink(unittest.TestCase):
    def setUp(self):
        self.launch = Mock()
        self.server = Launcher(self.launch)
        self.addCleanup(self.server.server_close)
        thread = threading.Thread(target=self.server.serve_forever, args=(0.02,))
        thread.start()
        self.addCleanup(thread.join, 1)
        self.addCleanup(self.server.shutdown)

    def request(self, method="POST", route=None, body=None, **headers):
        conn = HTTPConnection(*self.server.server_address, timeout=2)
        try:
            values = {"Origin": self.server.origin, "X-GridForge": "view", **headers}
            conn.request(method, route or self.server.route, body, values)
            response = conn.getresponse()
            return response.status, response.read()
        finally:
            conn.close()

    def test_only_fixed_origin_and_empty_request_can_launch(self):
        self.assertEqual(self.request("GET")[0], 200)
        self.assertEqual(
            self.request(route=self.server.route + "?file=elsewhere")[0], 403
        )
        self.assertEqual(self.request(Origin="https://invalid.example")[0], 403)
        self.assertEqual(self.request(Host="invalid.example")[0], 403)
        self.assertEqual(self.request(body="other input")[0], 403)
        self.launch.assert_not_called()
        self.assertEqual(self.request()[0], 200)
        self.server.deadline = 0
        self.assertEqual(self.request()[0], 403)
        self.launch.assert_called_once_with()

    def test_failure_does_not_claim_success(self):
        self.launch.side_effect = ValueError("No matching designs")
        code, result = self.request()
        self.assertEqual(code, 500)
        self.assertEqual(json.loads(result)["error"], "No matching designs")

    @unittest.skipUnless(
        os.environ.get("GRIDFORGE_CHROMIUM"), "Optional headless Chromium test"
    )
    def test_browser_navigation_launches_once(self):
        with TemporaryDirectory() as profile:
            result = subprocess.run(
                [
                    os.environ["GRIDFORGE_CHROMIUM"],
                    "--headless",
                    "--no-first-run",
                    "--disable-background-networking",
                    "--disable-extensions",
                    "--disable-sync",
                    "--disable-gpu",
                    "--user-data-dir=" + profile,
                    "--virtual-time-budget=1500",
                    "--dump-dom",
                    self.server.origin + self.server.route,
                ],
                capture_output=True,
                timeout=7,
                check=True,
            )
            self.launch.assert_called_once_with()
            self.assertIn(b'role="status">Viewer opened', result.stdout)
