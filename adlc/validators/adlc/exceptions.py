"""An exception counts only as the person approved it.

`bound_sha256` is the hash of the fields that grant the exception, taken when the record is written.
A later edit of those fields does not apply. A record from before 1.3.0 has no hash and still applies.
"""
from __future__ import annotations

import hashlib
import json

BODY = ("action", "gate", "reason", "scope", "follow_up", "no_follow_up", "budget_limit", "budget_spent",
        "deferred_to", "targets", "test_ids", "bug", "kind", "gates", "paths")


def body(rec: dict) -> str:
    kept = {key: rec.get(key) for key in BODY if rec.get(key) not in (None, "", [], {})}
    return json.dumps(kept, sort_keys=True, ensure_ascii=False)


def bind(rec: dict) -> None:
    rec["bound_sha256"] = hashlib.sha256(body(rec).encode("utf-8")).hexdigest()


def live(rec: dict) -> bool:
    """True when this exception still says what was approved."""
    if not isinstance(rec, dict) or rec.get("removed_at"):
        return False
    bound = rec.get("bound_sha256")
    if not bound:
        return True
    return bound == hashlib.sha256(body(rec).encode("utf-8")).hexdigest()
