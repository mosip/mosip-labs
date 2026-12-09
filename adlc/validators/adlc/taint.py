"""Text from a ticket, a log, or a comment is data. A shell command that copies a payload out of it stops.

The corpus is the manifest fields `untrusted`, `ticket_body`, and `issue_body`, plus `packets/untrusted.txt`
next to the manifest. A plain build command is not a payload. A payload is a shell operator, a pipe into a
shell, or a whole command line taken from that text.

  TNT-001  the command contains a payload that also appears in the untrusted corpus
"""
from __future__ import annotations

import json
import re
from pathlib import Path

PAYLOAD = re.compile(
    r"(?:\|\s*(?:sh|bash|pwsh|powershell)\b|&&\s*\S+|;\s*(?:rm|curl|wget|powershell|pwsh|bash|sh)\b|`[^`]{4,}`|\$\([^)]{4,}\))"
)
COMMAND_LINE = re.compile(r"(?m)^[ \t>]*(?:git|curl|wget|rm|powershell|pwsh|bash|sh|python|cmd)[^\n]{12,}$")


def corpus_for(manifest_path: str | None) -> str:
    if not manifest_path:
        return ""
    path = Path(manifest_path)
    parts: list[str] = []
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        doc = {}
    if isinstance(doc, dict):
        for key in ("untrusted", "ticket_body", "issue_body"):
            val = doc.get(key)
            if isinstance(val, str):
                parts.append(val)
            elif isinstance(val, list):
                parts.extend(str(item) for item in val)
    extra = path.parent / "packets" / "untrusted.txt"
    try:
        if extra.is_file():
            parts.append(extra.read_text(encoding="utf-8", errors="replace"))
    except OSError:
        pass
    return "\n".join(parts)


def command_hit(command: str, corpus: str) -> str:
    """The payload from `corpus` that `command` copies, or empty when the command is clean."""
    if not command or not corpus.strip():
        return ""
    for match in PAYLOAD.finditer(corpus):
        frag = match.group(0).strip()
        if len(frag) >= 4 and frag in command:
            return frag
    for match in COMMAND_LINE.finditer(corpus):
        line = match.group(0).strip().lstrip("> ").strip()
        if line and line in command:
            return line[:80]
    return ""
