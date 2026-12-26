import hashlib
import os
import re
import subprocess


def game_version(game):
    if not (game / "Game2/Game2.Simulation.dll").is_file():
        raise ValueError("Supply the SE2 installation root containing Game2")
    return subprocess.check_output(
        [
            "pwsh",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            "(Get-Item -LiteralPath $env:GF_BINARY -ErrorAction Stop).VersionInfo.FileVersion",
        ],
        env={**os.environ, "GF_BINARY": str(game / "Game2/Game2.Simulation.dll")},
        text=True,
        timeout=8,
    ).strip()


def identity(game, version):
    digest = hashlib.sha256(version.encode())
    paths = [game / "Game2/Game2.Simulation.dll"]
    for group in ("Armors", "Blocks"):
        definitions = sorted(
            (game / "GameData/Vanilla/Content" / group).rglob("*_Server.def")
        )
        if not definitions:
            raise ValueError(f"Missing {group} definitions")
        paths.extend(definitions)
    for path in paths:
        digest.update(path.relative_to(game).as_posix().encode())
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    manifest = game.parent.parent / "appmanifest_1133870.acf"
    if manifest.is_file():
        match = re.search(
            r'"buildid"\s+"(\d+)"', manifest.read_text(encoding="utf-8-sig")
        )
        if match:
            digest.update(match[1].encode())
    return digest.hexdigest()
