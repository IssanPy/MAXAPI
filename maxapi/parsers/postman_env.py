"""Postman Environment JSON parser.

Postman environment format:
{
  "id": "...",
  "name": "UAT",
  "values": [
    {"key": "base_url", "value": "https://uat.example.com", "enabled": true, "type": "default"},
    {"key": "api_key", "value": "sk_live_SECRET", "enabled": true, "type": "secret"}
  ],
  "_postman_variable_scope": "environment"
}

Security: we extract KEY NAMES and a redacted VALUE. Secret-typed variables
or keys matching secret patterns are recorded with value="***REDACTED***".
Raw values for non-secret variables are preserved because MAXAPI needs them
to resolve `{{base_url}}` in URLs — but we never persist them unencrypted in
the SourceRecord.raw_reference (2C will write only the key name + a hash).

Dispositions:
- Variable with enabled=True and a key -> normalized (RawOperation-like record)
- Variable with enabled=False -> excluded
- Variable entry without a key -> invalid
- Non-object file / missing "values" -> invalid at file level

Every variable (enabled, disabled, or malformed) gets exactly one disposition.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from maxapi.parsers.base import (
    Disposition,
    ImportResult,
    RawItem,
    RawOperation,
    SourceType,
)

# Heuristic: names that commonly hold secrets. Case-insensitive.
_SECRET_KEY_RE = re.compile(
    r"(?i)(secret|password|passwd|pwd|token|api[_-]?key|access[_-]?key|"
    r"private[_-]?key|client[_-]?secret|bearer|authorization|cookie)"
)

REDACTED = "***REDACTED***"


def _is_secret(key: str, explicit_type: str | None) -> bool:
    if (explicit_type or "").lower() == "secret":
        return True
    return bool(_SECRET_KEY_RE.search(key or ""))


def parse_postman_env(path: Path) -> ImportResult:
    """Parse a Postman Environment JSON file.

    Returns an ImportResult where every `values[]` entry receives exactly one
    disposition. Secret-looking values are redacted before they land in the
    `RawOperation.body` field (which is what gets persisted in 2C).
    """
    source_file = str(path)
    result = ImportResult(
        source_file=source_file,
        source_type=SourceType.POSTMAN_ENV,
    )

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        result.invalid.append(RawItem(
            source_item_id="__file__",
            raw_reference=str(path),
            reason=f"invalid JSON: {exc}",
        ))
        result.build_summary()
        return result
    except OSError as exc:
        result.invalid.append(RawItem(
            source_item_id="__file__",
            raw_reference=str(path),
            reason=f"cannot read file: {exc}",
        ))
        result.build_summary()
        return result

    if not isinstance(data, dict):
        result.invalid.append(RawItem(
            source_item_id="__file__",
            raw_reference=str(path),
            reason="top-level JSON is not an object",
        ))
        result.build_summary()
        return result

    values = data.get("values")
    if not isinstance(values, list):
        result.invalid.append(RawItem(
            source_item_id="__file__",
            raw_reference=str(path),
            reason="environment has no 'values' array",
        ))
        result.build_summary()
        return result

    env_name = data.get("name") or "unnamed"

    for i, entry in enumerate(values):
        if not isinstance(entry, dict):
            result.invalid.append(RawItem(
                source_item_id=f"values/{i}",
                raw_reference=f"/values/{i}",
                reason="value entry is not an object",
            ))
            continue

        key = entry.get("key")
        if not key or not isinstance(key, str):
            result.invalid.append(RawItem(
                source_item_id=f"values/{i}",
                raw_reference=f"/values/{i}",
                reason="value entry has no 'key'",
            ))
            continue

        if entry.get("enabled") is False:
            result.excluded.append(RawItem(
                source_item_id=f"values/{i}:{key}",
                raw_reference=f"/values/{i}",
                reason="variable disabled in environment",
            ))
            continue

        raw_value = entry.get("value", "")
        if _is_secret(key, entry.get("type")):
            stored_value = REDACTED
            secret_flagged = True
        else:
            stored_value = raw_value
            secret_flagged = False

        # Represent the variable as a RawOperation with a synthetic
        # method/path so downstream code can carry it uniformly. The `body`
        # carries the variable metadata.
        result.normalized.append(RawOperation(
            source_type=SourceType.POSTMAN_ENV,
            source_item_id=f"values/{i}:{key}",
            method="VAR",
            path=f"/__env__/{env_name}/{key}",
            host=None,
            raw_url=None,
            raw_reference=f"/values/{i}",
            headers={},
            query_params={},
            path_params=[],
            body={
                "name": env_name,
                "key": key,
                "value": stored_value,
                "secret_flagged": secret_flagged,
                "type": entry.get("type", "default"),
            },
            auth={},
            name=key,
        ))

    result.build_summary()
    return result
