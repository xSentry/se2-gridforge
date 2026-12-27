import unittest
from pathlib import Path
from runpy import run_path

check = run_path(str(Path(__file__).resolve().parents[1] / "tools/check_paste.py"))[
    "check"
]


class PasteEvidence(unittest.TestCase):
    def setUp(self):
        self.data = {
            "roots": 1,
            "report": {"blocks": 2, "declared": 2, "unknown": [], "issues": {}},
            "files": {"snapshot.vrb": "", "grid.json.vrb": "", ".container-info": ""},
            "grids": [
                {
                    "blocks": [
                        {"id": "test", "lower": [2, -3, 5], "pose": "S", "progress": 1},
                        {"id": "test", "lower": [-1, 0, 7], "pose": "N", "progress": 1},
                    ]
                }
            ],
        }
        self.rows = [
            "empty lab",
            "loaded lab 2",
            "placed lab 1",
            "block test -1 0 7 Forward Up",
            "block test 2 -3 5 Backward Up",
            "paste sampled lab",
        ]

    def test_server_order_can_differ(self):
        self.assertEqual(check(self.data, "lab", self.rows), 2)

    def test_reject_partial_duplicate_or_changed_paste(self):
        for row in [
            self.rows[3],
            "block other 2 -3 5 Backward Up",
            "block test 2 -3 6 Backward Up",
            "block test 2 -3 5 Forward Up",
        ]:
            with self.subTest(row=row), self.assertRaises(ValueError):
                check(self.data, "lab", self.rows[:4] + [row] + self.rows[5:])
        for i in range(len(self.rows)):
            with self.subTest(missing=i), self.assertRaises(ValueError):
                check(self.data, "lab", self.rows[:i] + self.rows[i + 1 :])
            with self.subTest(duplicate=i), self.assertRaises(ValueError):
                check(self.data, "lab", self.rows[: i + 1] + self.rows[i:])

    def test_reject_wrong_copy_count_even_if_block_records_match(self):
        for copies in (0, 2):
            rows = self.rows.copy()
            rows[2] = f"placed lab {copies}"
            with self.assertRaises(ValueError):
                check(self.data, "lab", rows)

    def test_reject_bad_inputs(self):
        for key, value in [
            ("declared", 1),
            ("issues", {"pose": 1}),
            ("unknown", ["test"]),
        ]:
            data = dict(self.data, report={**self.data["report"], key: value})
            with self.subTest(key=key), self.assertRaises(ValueError):
                check(data, "lab", self.rows)
        with self.assertRaises(ValueError):
            check(dict(self.data, roots=2), "lab", self.rows)
        del self.data["files"]["snapshot.vrb"]
        with self.assertRaises(ValueError):
            check(self.data, "lab", self.rows)
