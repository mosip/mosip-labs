"""Earlier commits whose message names this task's tracker key."""
from __future__ import annotations

import re
import subprocess
from pathlib import Path


def prior_lines(repo: str, key: str, limit: int = 8) -> list[str]:
    """`sha subject` lines. MOSIP-1 does not match MOSIP-10."""
    if not repo or not key or not Path(repo).is_dir():
        return []
    pattern = r"(^|[^A-Za-z0-9])" + re.escape(key) + r"([^0-9]|$)"
    try:
        proc = subprocess.run(
            ["git", "-C", repo, "log", "-n", str(limit), "--extended-regexp", f"--grep={pattern}", "--format=%h %s"],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=8)
    except (OSError, subprocess.TimeoutExpired):
        return []
    if proc.returncode != 0:
        return []
    return [line.strip() for line in proc.stdout.splitlines() if line.strip()]
