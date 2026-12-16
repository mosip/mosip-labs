"""Name a module's `.adlc/` context that an older ADLC wrote.

  python -m adlc drift --repo <module repo>

  DRF-001  module.yaml has no adlc_version, or an older minor than this ADLC          WARN

The files are the ones `adlc discover` drafts. A matching minor is quiet. Re-run discover and
review the draft before publishing it over the module's copy.
"""
from __future__ import annotations

from pathlib import Path

import yaml

from .result import INFO, WARN, Result
from .version import SEMVER, current

CONTEXT = (
    ".adlc/module.yaml",
    ".adlc/README.md",
    ".adlc/development/local-context.md",
    ".adlc/development/discovery.json",
    ".adlc/development/standards-proposal.md",
    ".adlc/qa/module-context.md",
    ".adlc/qa/profile.draft.yaml",
)


def _minor(version: str) -> tuple[int, int] | None:
    match = SEMVER.match(version or "")
    if not match:
        return None
    return int(match.group(1)), int(match.group(2))


def present(repo: Path) -> list[str]:
    return [rel for rel in CONTEXT if (repo / rel).is_file()]


def run(repo: str) -> Result:
    res = Result("drift", inputs={"repo": repo})
    root = Path(repo)
    spec = root / ".adlc" / "module.yaml"
    if not spec.is_file():
        return Result.not_run("drift", f"no {spec}")
    try:
        doc = yaml.safe_load(spec.read_text(encoding="utf-8")) or {}
    except (OSError, yaml.YAMLError) as exc:
        res.add("DRF-001", WARN, f"cannot read .adlc/module.yaml: {exc}")
        return res.finish()
    have = str((doc or {}).get("adlc_version") or "")
    now = current()
    files = present(root)
    shown = ", ".join(files) or ".adlc/module.yaml"
    older = _minor(have)
    running = _minor(now)
    if not have:
        res.add("DRF-001", WARN, f"context was written before ADLC recorded a version: {shown}",
                remediation="adlc discover --repo <module> --module <name> --force, then review and publish the draft")
    elif running and older and older < running:
        res.add("DRF-001", WARN, f"context was written by ADLC {have}; this ADLC is {now}: {shown}",
                remediation="adlc discover --repo <module> --module <name> --force, then review and publish the draft")
    elif not older:
        res.add("DRF-001", WARN, f"context records adlc_version {have!r}, which is not MAJOR.MINOR.PATCH: {shown}")
    else:
        res.add("DRF-001", INFO, f"context matches ADLC {now}")
    return res.finish()
