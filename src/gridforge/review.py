"""Run one offline review, preserving the input and reporting failures alongside projections."""

import json
import os
from hashlib import sha256
from pathlib import Path

from .catalog import fingerprint, load_catalog
from .engineering import analyze
from .export import validate_roots
from .logistics import screen
from .mounts import contacts, disconnected
from .plan import PlanError
from .preview import VIEWS, locate, preview
from .project import parse, read


def _issue(error):
    if isinstance(error, PlanError):
        return error.detail
    return {"code": "input", "message": str(error)}


def _evaluate(plans, checks, report, isolated, mounts, sdk):
    validate_roots(plans, isolated=isolated)
    report["engineering"] = analysis = analyze(plans, checks, sdk=sdk)
    report["issues"].extend(analysis["issues"])
    report["logistics"] = network = screen(plans, sdk=sdk)
    if network:
        report["issues"].extend(network["issues"])
    if mounts:
        report["mounts"] = {}
        for p in plans:
            missing = sorted(disconnected(p))
            report["mounts"][p.name] = {"contacts": contacts(p), "unreachable": missing}
            if missing:
                report["issues"].append(
                    {
                        "code": "mounts",
                        "message": "Disconnected opposing mounts",
                        "root": p.name,
                        "index": missing[0],
                        "at": p.parts[missing[0]].lower,
                        "unreachable": missing,
                    }
                )


def _highlights(plans, issues):
    for issue in issues:
        offset = 0
        for plan in plans:
            for key in ("at", "existing_cell"):
                if key not in issue:
                    continue
                part = plan.cells.get(tuple(issue[key]))
                if part is not None:
                    yield offset + part
            if issue.get("root") == plan.name:
                for index in issue.get("unreachable", []):
                    yield offset + index
            offset += len(plan.parts)


def inspect_project(
    path,
    output,
    *,
    catalog=None,
    sdk=None,
    isolated=False,
    mounts=False,
    cut=None,
    highlights=(),
    glazing=False,
):
    """Return a compact result. Read report.json for full checks and failed locations."""
    path, folder = Path(path), Path(output)
    names = [
        "report.json",
        "sheet.png",
        "preview.html",
        "preview.json",
        *(f"{v}.svg" for v in VIEWS),
    ]
    protected = {
        path.resolve(),
        Path(catalog or os.environ.get("GRIDFORGE_CATALOG", "catalog.json")).resolve(),
    }
    if any((folder / name).resolve() in protected for name in names):
        raise ValueError("Choose a review directory separate from the input files")
    folder.mkdir(parents=True, exist_ok=True)
    issues = []
    report = {
        "schema": 1,
        "issues": issues,
        "preview": None,
        "checks": {"isolated": isolated, "mounts": mounts},
    }
    plans = []
    try:
        data = load_catalog(catalog)
        report.update(
            catalog=fingerprint(data),
            build=data.build,
            source_sha256=sha256(path.read_bytes()).hexdigest(),
        )
        layout = read(path)
        try:
            name, plans, checks = parse(layout, data)
        except PlanError as error:
            if error.detail["code"] != "overlap":
                raise
            issues.append(error.detail)
            name, plans, checks = parse(layout, data, allow_overlap=True)
        report["name"] = name
        if not issues:
            from .render import check_glazing

            report["glazing"] = check_glazing(plans, sdk, required=glazing)
            issues.extend(report["glazing"]["issues"])
            _evaluate(plans, checks, report, isolated, mounts, sdk)
    except (OSError, ValueError, KeyError) as error:
        issues.append(_issue(error))

    if plans:
        try:
            marked = [*highlights, *_highlights(plans, issues)]
            report["preview"] = preview(
                plans, folder, cut=cut, highlights=marked, contact_sheet=True
            )
            index = read(folder / "preview.json")
            for issue in issues:
                if "at" in issue:
                    issue["location"] = locate(index, issue["at"])
                if "existing_cell" in issue:
                    issue["existing_location"] = locate(index, issue["existing_cell"])
        except (OSError, ValueError, KeyError) as error:
            issues.append(_issue(error))
    report["ok"] = not issues
    target = folder / "report.json"
    target.write_text(
        json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    return {
        "report": str(target),
        "ok": report["ok"],
        "issue_count": len(issues),
        "first_issue": issues[0] if issues else None,
        "files": report["preview"]["files"] if report["preview"] else [],
    }
