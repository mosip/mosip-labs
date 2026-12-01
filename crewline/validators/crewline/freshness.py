"""A deterministic PASS belongs to the inputs it checked and the commit it was checked at.

  MAN-020  a bound gate is PASS but its inputs_hash does not match the manifest now, or checked_at_commit
           is not the branch head; a tree gate is PASS but was not checked at the current branch head   BLOCK

Field-bound gates (the fields hashed):
  integration_disposition  integration_dispositions
  dependencies_merged      hard_dependencies and each repository's chosen base branch

Tree gates (the input is the checkout, so the commit is the check):
  build, unit_tests, diff_coverage, deterministic_validation, coding_standards, robustness,
  requirement_fit, test_integrity, migration_pairing, dependency_security, secrets, change_scope

`crewline gates refresh` writes inputs_hash and checked_at_commit. COMMIT_PR refuses a field-bound stamp
whose hash no longer matches, and a stamp whose commit is not the current head when both are known. A
tree-gate PASS counts only when checked_at_commit is the branch head and that head can be read. A
hand-written `merged` flag is not part of the hash. Review stamps are unchanged.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from .result import BLOCK

BOUND = ("integration_disposition", "dependencies_merged")
TREE = (
    "build", "unit_tests", "diff_coverage", "deterministic_validation", "coding_standards", "robustness",
    "requirement_fit", "test_integrity", "migration_pairing", "dependency_security", "secrets", "change_scope",
)


def _payload(doc: dict, gate: str):
    if gate == "integration_disposition":
        return doc.get("integration_dispositions") or []
    if gate == "dependencies_merged":
        repos = (doc.get("scope") or {}).get("repositories") or []
        bases = [(r.get("name") or "", r.get("path") or "", r.get("base_branch") or "") for r in repos]
        return {"hard_dependencies": doc.get("hard_dependencies") or [], "bases": bases}
    return None


def digest(doc: dict, gate: str) -> str:
    """Stable hash of the fields `gate` reads. Empty string when the gate is not bound."""
    payload = _payload(doc, gate)
    if payload is None:
        return ""
    raw = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def branch_head(doc: dict) -> str:
    """HEAD of the first repository checkout recorded on the manifest, or "" when none can be read."""
    from .gitio import head
    for r in (doc.get("scope") or {}).get("repositories") or []:
        path = r.get("path") or ""
        if path and Path(path).is_dir():
            try:
                return head(path)
            except (RuntimeError, OSError):
                return ""
    return ""


def stale(doc: dict, entry: dict, head_commit: str | None = None) -> str:
    """Why this PASS stamp is not current, or "" when it still matches."""
    gate = entry.get("gate") or ""
    if entry.get("status") != "PASS" or gate not in BOUND + TREE:
        return ""
    head_now = branch_head(doc) if head_commit is None else head_commit
    checked = entry.get("checked_at_commit") or ""
    if gate in BOUND:
        want = digest(doc, gate)
        have = entry.get("inputs_hash") or ""
        if have != want:
            return (f"{gate} PASS does not match the current manifest inputs: re-run "
                    f"`crewline gates refresh` after the edit (inputs_hash)")
        if head_now and checked and checked != head_now:
            return f"{gate} was checked at {checked}, branch head is {head_now}"
        return ""
    if gate in TREE and head_now and checked != head_now:
        where = checked or "nothing"
        return f"{gate} was checked at {where}, branch head is {head_now}"
    return ""


def enforce(doc: dict, res) -> None:
    """COMMIT_PR: a bound or tree gate's PASS counts only for the inputs and commit it recorded."""
    for entry in doc.get("gates") or []:
        why = stale(doc, entry)
        if why:
            res.add("MAN-020", BLOCK, why, remediation="crewline gates refresh --manifest <m> --all, then move again")
