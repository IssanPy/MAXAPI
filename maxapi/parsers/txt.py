"""TXT endpoint inventory parser.

Line formats accepted (each line is one source item):
    METHOD /path
    METHOD /path extra-tokens-ignored
    /path                       (defaults to GET)

Blank lines and comment lines (# prefix) are skipped silently — they are
not source items. A line that has tokens but neither a valid method nor a
slash-prefixed path is recorded as invalid.
"""
from __future__ import annotations

from pathlib import Path

from maxapi.parsers.base import ImportResult, RawItem, RawOperation, SourceType

_VALID_METHODS = {
    "GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS", "TRACE",
}


def parse_txt_inventory(path: Path) -> ImportResult:
    """Parse a TXT file where each line is METHOD /path or /path."""
    source_file = str(path)
    result = ImportResult(source_file=source_file, source_type=SourceType.TXT)

    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        result.invalid.append(RawItem(
            source_item_id="__file__", raw_reference=str(path),
            reason=f"cannot read file: {exc}",
        ))
        result.build_summary()
        return result

    seen_identities: dict[tuple[str, str, str], str] = {}

    for line_num, raw_line in enumerate(lines, start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue

        tokens = line.split()
        if len(tokens) >= 2 and tokens[0].upper() in _VALID_METHODS:
            method = tokens[0].upper()
            path_raw = tokens[1]
        elif line.startswith("/"):
            method = "GET"
            path_raw = line
        else:
            result.invalid.append(RawItem(
                source_item_id=f"line{line_num}",
                raw_reference=f"line {line_num}",
                reason=f"cannot parse line: {line[:60]!r}",
            ))
            continue

        if not path_raw.startswith("/"):
            path_raw = "/" + path_raw
        identity = (method, "", path_raw)
        if identity in seen_identities:
            result.duplicate.append(RawItem(
                source_item_id=f"line{line_num}",
                raw_reference=f"line {line_num}",
                reason=f"duplicate of {seen_identities[identity]}",
            ))
            continue
        seen_identities[identity] = f"line{line_num}"

        result.normalized.append(RawOperation(
            source_type=SourceType.TXT,
            source_item_id=f"line{line_num}",
            method=method,
            path=path_raw,
            host=None,
            raw_url=line,
            raw_reference=f"line {line_num}",
            headers={},
            query_params={},
            path_params=[],
            body=None,
            auth={},
            name=None,
        ))

    result.build_summary()
    return result
