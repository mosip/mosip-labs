"""Context index, template drift, prior commits, and a fresh-context finding that names the diff."""
import json
import subprocess
from pathlib import Path

import yaml
from test_sdlc import _module_repo, doc, write

from adlc import discover, drift, history, queue, records
from adlc.version import current


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), "-c", "user.name=T", "-c", "user.email=t@example.org", *args],
                          check=True, capture_output=True, text=True).stdout


def _repo(tmp_path):
    repo = tmp_path / "svc"
    repo.mkdir()
    git(repo, "init", "-q")
    (repo / "src").mkdir()
    (repo / "src" / "A.java").write_text("class A {}\n", encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-s", "-m", "MOSIP-1: first attempt")
    (repo / "src" / "A.java").write_text("class A { int n; }\n", encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-s", "-m", "MOSIP-10: a different ticket")
    base = git(repo, "rev-parse", "HEAD").strip()
    (repo / "src" / "B.java").write_text("class B {}\n", encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-s", "-m", "MOSIP-1: second attempt")
    return repo, base


def test_prior_commits_keep_the_key_boundary(tmp_path):
    repo, _base = _repo(tmp_path)
    rows = history.prior_lines(str(repo), "MOSIP-1")
    assert any("first attempt" in row for row in rows)
    assert any("second attempt" in row for row in rows)
    assert not any("MOSIP-10" in row for row in rows)


def test_repo_note_lists_prior_commits(tmp_path):
    repo, _base = _repo(tmp_path)
    text = queue.repo_note(str(repo), "abc", False, "MOSIP-1")
    assert "Prior commits for MOSIP-1" in text
    assert "first attempt" in text
    assert "MOSIP-10" not in text


def test_drift_names_context_from_an_older_adlc(tmp_path):
    root = tmp_path / "mod"
    (root / ".adlc" / "development").mkdir(parents=True)
    (root / ".adlc" / "module.yaml").write_text("module: m\nadlc_version: 1.3.0\n", encoding="utf-8")
    (root / ".adlc" / "development" / "local-context.md").write_text("# old\n", encoding="utf-8")
    res = drift.run(str(root))
    text = res.to_text()
    assert "DRF-001" in text and "1.3.0" in text and "local-context.md" in text and current() in text
    (root / ".adlc" / "module.yaml").write_text(f"module: m\nadlc_version: {current()}\n", encoding="utf-8")
    assert "matches" in drift.run(str(root)).to_text()
    (root / ".adlc" / "module.yaml").write_text("module: m\n", encoding="utf-8")
    assert "before ADLC recorded a version" in drift.run(str(root)).to_text()


def test_fresh_context_finding_must_name_a_diff_path(tmp_path):
    repo, base = _repo(tmp_path)
    manifest = write(tmp_path, doc(
        current_state="FRESH_CONTEXT_REVIEW",
        scope={"module": "svc", "repositories": [{"name": "svc", "path": str(repo), "baseline_commit": base}],
               "approved_paths": ["src/**"]},
        reviews={"implementation_review": "PASS", "fresh_context_review": "NOT_STARTED"}))
    findings = tmp_path / "findings.json"
    findings.write_text(json.dumps([
        {"id": "F-1", "severity": "MAJOR", "status": "open", "path": "src/B.java"},
        {"id": "F-2", "severity": "MAJOR", "status": "open", "path": "src/Missing.java"},
        {"id": "F-3", "severity": "MINOR", "status": "open"},
    ]), encoding="utf-8")
    res = records.review_findings(str(manifest), "fresh_context_review", str(findings))
    assert res.status == "PASS", res.to_text()
    saved = json.loads(Path(manifest).read_text(encoding="utf-8"))["reviews"]["findings"]["fresh_context_review"]
    assert [row["id"] for row in saved] == ["F-1"]
    assert "F-2" in res.to_text() and "F-3" in res.to_text()


def test_discover_draft_opens_with_an_index(tmp_path):
    out = tmp_path / "draft"
    discover.run(str(_module_repo(tmp_path / "mod")), "newmod", str(out))
    md = (out / ".adlc" / "development" / "local-context.md").read_text(encoding="utf-8")
    assert md.startswith("## Index") and "Use when building" in md
    spec = yaml.safe_load((out / ".adlc" / "module.yaml").read_text(encoding="utf-8"))
    assert spec["adlc_version"] == current()


def test_status_warns_when_module_context_is_older(tmp_path):
    root = tmp_path / "mod"
    (root / ".adlc").mkdir(parents=True)
    (root / ".adlc" / "module.yaml").write_text("module: m\nadlc_version: 1.3.0\n", encoding="utf-8")
    path = write(tmp_path, doc(scope={"module": "m", "repositories": [{"name": "m", "path": str(root)}],
                                     "approved_paths": []}))
    res = records.status(path)
    assert res.status == "PASS"
    assert "DRF-001" in res.to_text()
