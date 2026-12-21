"""cURL command parser.

Parses a curl command *as text* — **never executes it**. This is critical
(no subprocess, no shell). The input is typically a `.txt` file containing
one or more curl invocations separated by newlines or `&&`/`;`.

Recognised flags:
- -X / --request METHOD
- -H / --header "Key: Value"
- -d / --data / --data-raw
- -u / --user user:pass  (recorded in auth with secret redaction)
- -b / --cookie
- -A / --user-agent
- -G (force GET even with data)

Anything else in the command is ignored but noted in warnings.

If the command cannot be parsed at all (no URL, unknown method), the entry
is invalid.
"""
from __future__ import annotations

import re
import shlex
from pathlib import Path
from urllib.parse import urlsplit

from maxapi.parsers.base import ImportResult, RawItem, RawOperation, SourceType

# Placeholder for redacted credentials — NOT an actual secret.
_REDACTED = "***REDACTED***"

_VALID_METHODS = {
    "GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS",
}

# Headers whose values must be redacted before persisting. Case-insensitive
# match on the header name. Same contract as postman_env.py: never persist
# secret material raw.
_SENSITIVE_HEADER_RE = re.compile(
    r"(?i)^(authorization|cookie|set-cookie|x[-_]?api[-_]?key|"
    r"x[-_]?auth[-_]?token|x[-_]?access[-_]?token|"
    r"proxy[-_]?authorization)$"
)
REDACTED = "***REDACTED***"


def _redact_header(name: str, value: str) -> str:
    if _SENSITIVE_HEADER_RE.match(name.strip()):
        return REDACTED
    return value


# Tokenize a curl command with quote support. Falls back to split on error.
def _shlex_split(command: str) -> list[str]:
    try:
        return shlex.split(command)
    except ValueError:
        return command.split()


def _split_commands(text: str) -> list[str]:
    """Split a text blob into individual curl commands.

    Recognises line boundaries and `&&` / `;` separators.
    """
    lines = text.splitlines()
    commands: list[str] = []
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        # Split on ; or && when not inside quotes — simple approach: try
        # common separators at token level after shlex. Fall back to line.
        if ";" in line and "http" in line:
            for part in line.split(";"):
                part = part.strip()
                if part:
                    commands.append(part)
        elif "&&" in line:
            for part in line.split("&&"):
                part = part.strip()
                if part:
                    commands.append(part)
        else:
            commands.append(line)
    return commands


def _parse_single_curl(command: str) -> tuple[dict | None, str | None]:
    """Parse one curl command string. Returns (parsed, error_reason)."""
    if not command.strip().lower().startswith("curl"):
        return None, "not a curl command"
    tokens = _shlex_split(command)
    if not tokens or tokens[0].lower() != "curl":
        return None, "not a curl command"

    method: str | None = None
    url: str | None = None
    headers: dict[str, str] = {}
    data: str | None = None
    user: str | None = None
    cookie: str | None = None
    force_get = False
    unknown_flags: list[str] = []

    i = 1
    while i < len(tokens):
        tok = tokens[i]
        if tok in ("-X", "--request") and i + 1 < len(tokens):
            method = tokens[i + 1].upper()
            i += 2
        elif tok in ("-H", "--header") and i + 1 < len(tokens):
            raw = tokens[i + 1]
            if ":" in raw:
                k, v = raw.split(":", 1)
                headers[k.strip()] = _redact_header(k.strip(), v.strip())
            i += 2
        elif tok in ("-d", "--data", "--data-raw") and i + 1 < len(tokens):
            data = tokens[i + 1]
            i += 2
        elif tok in ("-u", "--user") and i + 1 < len(tokens):
            user = tokens[i + 1]
            i += 2
        elif tok in ("-b", "--cookie") and i + 1 < len(tokens):
            cookie = tokens[i + 1]
            i += 2
        elif tok == "-G":
            force_get = True
            i += 1
        elif tok.startswith("-"):
            unknown_flags.append(tok)
            # Skip one token if next doesn't look like a URL
            if i + 1 < len(tokens) and not tokens[i + 1].startswith(("http://", "https://", "-")):
                i += 2
            else:
                i += 1
        elif tok.startswith(("http://", "https://")):
            url = tok
            i += 1
        else:
            i += 1

    if not url:
        return None, "no URL found in curl command"

    if not method:
        if data is not None and not force_get:
            method = "POST"
        else:
            method = "GET"

    if method not in _VALID_METHODS:
        return None, f"invalid method {method!r}"

    auth: dict = {}
    if user and ":" in user:
        # Store redacted — never persist raw credentials
        u, _p = user.split(":", 1)
        auth = {"type": "basic", "username": u, "password": _REDACTED}
    if cookie:
        headers["Cookie"] = _redact_header("Cookie", cookie)

    return {
        "method": method,
        "url": url,
        "headers": headers,
        "data": data,
        "auth": auth,
        "unknown_flags": unknown_flags,
    }, None


def parse_curl_file(path: Path) -> ImportResult:
    """Parse a file of curl commands (one per line, or separated by ; / &&)."""
    source_file = str(path)
    result = ImportResult(source_file=source_file, source_type=SourceType.CURL)

    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        result.invalid.append(RawItem(
            source_item_id="__file__", raw_reference=str(path),
            reason=f"cannot read file: {exc}",
        ))
        result.build_summary()
        return result

    commands = _split_commands(text)
    if not commands:
        result.invalid.append(RawItem(
            source_item_id="__file__", raw_reference=str(path),
            reason="no curl commands found",
        ))
        result.build_summary()
        return result

    seen_identities: dict[tuple[str, str, str], str] = {}

    for i, command in enumerate(commands):
        parsed, err = _parse_single_curl(command)
        if err is not None or parsed is None:
            result.invalid.append(RawItem(
                source_item_id=f"curl{i}",
                raw_reference=f"command {i}",
                reason=err or "parse failed",
            ))
            continue

        url = parsed["url"]
        parts = urlsplit(url)
        host = parts.netloc or None
        path_raw = parts.path or "/"
        normalized = path_raw if path_raw.startswith("/") else "/" + path_raw
        query: dict[str, str] = {}
        if parts.query:
            for pair in parts.query.split("&"):
                if "=" in pair:
                    k, v = pair.split("=", 1)
                    query[k] = v
                elif pair:
                    query[pair] = ""

        identity = (parsed["method"], host or "", normalized)
        if identity in seen_identities:
            result.duplicate.append(RawItem(
                source_item_id=f"curl{i}",
                raw_reference=f"command {i}",
                reason=f"duplicate of {seen_identities[identity]}",
            ))
            continue
        seen_identities[identity] = f"curl{i}"

        if parsed["unknown_flags"]:
            result.warnings.append(
                f"curl{i}: ignored flags {parsed['unknown_flags']}"
            )

        body = {"mode": "raw", "raw": parsed["data"]} if parsed["data"] is not None else None

        result.normalized.append(RawOperation(
            source_type=SourceType.CURL,
            source_item_id=f"curl{i}",
            method=parsed["method"],
            path=normalized,
            host=host,
            raw_url=url,
            raw_reference=f"command {i}",
            headers=parsed["headers"],
            query_params=query,
            path_params=[],
            body=body,
            auth=parsed["auth"],
            name=f"{parsed['method']} {normalized}",
        ))

    result.build_summary()
    return result
