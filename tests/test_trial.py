import unittest

from pathlib import Path
from runpy import run_path

check = run_path(str(Path(__file__).resolve().parents[1] / "tools/check_trial.py"))[
    "check"
]


class NativeEvidence(unittest.TestCase):
    def setUp(self):
        snap = "snapshot {X:0 Y:1 Z:2} {X:0 Y:0 Z:0 W:1} paint=" + ",".join(["1"] * 33)
        self.before = ["spawn returned roots=1 blocks=33", snap, "autosave requested"]
        closed = "blocks=33 door=Closed ratio=0 supplied=True lights=2/2"
        opened = "blocks=33 door=Open ratio=1 supplied=True lights=2/2"
        off = "blocks=33 door=Closed ratio=0 supplied=False lights=0/2"
        for tick, state in (
            (480, closed),
            (600, opened),
            (720, closed),
            (840, off),
            (960, off),
            (1080, closed),
            (1200, opened),
            (1500, opened),
        ):
            self.before.append(f"tick={tick} {state}")
        self.after = [
            "skipped occupied world",
            "tick=360 " + opened,
            snap,
            "reload verified",
        ]

    def test_reject_conflicting_observations(self):
        with self.assertRaises(ValueError):
            check(self.before + [self.before[-1]], self.after)
        with self.assertRaises(ValueError):
            check(self.before, self.after + [self.after[2]])

    def test_shutdown_samples_must_agree(self):
        extra = [self.after[1].replace("360", "480"), *self.after[2:]]
        check(self.before, self.after + extra)
        for old, new in (("480", "360"), ("480", "600"), ("2/2", "0/2"),
                         ("Y:1", "Y:2"), ("paint=1", "paint=2")):
            with self.subTest(change=new), self.assertRaises(ValueError):
                check(self.before, self.after + [r.replace(old, new) for r in extra])

    def test_trial(self):
        check(self.before, self.after)

    def test_missing_evidence(self):
        for row in self.before + self.after:
            with self.assertRaises((ValueError, StopIteration)):
                check(
                    [r for r in self.before if r != row],
                    [r for r in self.after if r != row],
                )

    def test_reject_respawn(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            check(self.before, self.after + self.before[:1])

    def test_reject_moved_grid(self):
        with self.assertRaisesRegex(ValueError, "position"):
            check(self.before, [s.replace("Y:1", "Y:2") for s in self.after])
