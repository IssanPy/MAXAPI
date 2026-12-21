"""Structured logging with rotation and secret redaction.

Design constraints (from M1 review):
- Idempotent init keyed by resolved log-file path.
- Rotation so long-running assessments don't fill the disk.
- Redaction filter masks common credential patterns before lines hit disk.
- Only the `maxapi` logger is configured — third-party library logs untouched.
- Log-file creation failure never crashes the app; a NullHandler is installed
  and the setup result reports the failure for readiness to surface.
"""
from __future__ import annotations

import logging
import re
from dataclasses import dataclass
from logging.handlers import RotatingFileHandler
from pathlib import Path

# Patterns we mask in log lines. Defense in depth — the authoritative redaction
# happens at HTTP capture time (M7); this filter catches accidental leaks.
#
# Each pattern must be *greedy to end-of-line* for header-style values:
# `Authorization: Bearer abc.def.ghi` has TWO tokens after the header name
# (scheme + credential). A `\S+` value pattern would only consume "Bearer" and
# leave the credential exposed. The `.+$` pattern consumes the whole value.
_REDACTION_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"(?im)^(authorization\s*[:=]\s*)(.+)$"), r"\1***REDACTED***"),
    (re.compile(r"(?i)(authorization\s*[:=]\s*)(.+)$"), r"\1***REDACTED***"),
    (re.compile(r"(?i)(bearer\s+)([A-Za-z0-9._\-+/=]+)"), r"\1***REDACTED***"),
    (re.compile(r"(?im)^(x-api-key\s*[:=]\s*)(.+)$"), r"\1***REDACTED***"),
    (re.compile(r"(?i)(x-api-key\s*[:=]\s*)(.+)$"), r"\1***REDACTED***"),
    (re.compile(r"(?im)^(cookie\s*[:=]\s*)(.+)$"), r"\1***REDACTED***"),
    (re.compile(r"(?i)(cookie\s*[:=]\s*)(.+)$"), r"\1***REDACTED***"),
    (re.compile(r"(?i)(password\s*[:=]\s*)(\S+)"), r"\1***REDACTED***"),
    (re.compile(r"(?i)(token\s*[:=]\s*)(\S+)"), r"\1***REDACTED***"),
    (
        re.compile(
            r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z ]*PRIVATE KEY-----"
        ),
        "***REDACTED PRIVATE KEY***",
    ),
]


def redact(text: str) -> str:
    """Return `text` with common credential patterns masked.

    Order matters: header-style patterns run first so their greedy `.+$`
    value capture consumes the whole header value before the narrower
    `Bearer <token>` pattern can partially consume it.
    """
    out = text
    for pattern, repl in _REDACTION_PATTERNS:
        out = pattern.sub(repl, out)
    return out


class SecretRedactionFilter(logging.Filter):
    """Masks credential patterns in the *formatted* log message."""

    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.msg, str):
            record.msg = redact(record.msg)
        if record.args:
            try:
                record.msg = redact(record.getMessage())
                record.args = ()
            except Exception:  # pragma: no cover - defensive
                pass
        return True


@dataclass
class LoggingSetup:
    """Outcome of `configure_logging`."""

    logger: logging.Logger
    log_file: Path | None
    error: str | None = None


# Registry of handlers keyed by resolved log path so re-init is idempotent.
_HANDLER_REGISTRY: dict[Path, logging.Handler] = {}
_LOGGER_NAME = "maxapi"


def _make_handler(log_file: Path) -> logging.Handler:
    # 5 MB per file, keep 5 backups -> 30 MB max
    handler = RotatingFileHandler(
        log_file, maxBytes=5 * 1024 * 1024, backupCount=5, encoding="utf-8"
    )
    handler.setFormatter(
        logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")
    )
    handler.addFilter(SecretRedactionFilter())
    return handler


def configure_logging(log_dir: Path, level: int = logging.INFO) -> LoggingSetup:
    """Configure the `maxapi` logger for `log_dir/maxapi.log`.

    Idempotent for the same resolved path. Re-configuring to a different path
    replaces the previous handler. File-creation failures do not raise — the
    returned `LoggingSetup.error` is set and a `NullHandler` is installed.
    """
    logger = logging.getLogger(_LOGGER_NAME)
    logger.setLevel(level)
    # Do not propagate to root — stop polluting third-party library logs.
    logger.propagate = False

    log_file: Path | None = None
    error: str | None = None
    try:
        log_dir.mkdir(parents=True, exist_ok=True)
        log_file = (log_dir / "maxapi.log").resolve()
    except OSError as exc:
        error = str(exc)

    if log_file is not None:
        existing = _HANDLER_REGISTRY.get(log_file)
        if existing is None:
            try:
                handler = _make_handler(log_file)
                logger.addHandler(handler)
                _HANDLER_REGISTRY[log_file] = handler
            except OSError as exc:
                error = str(exc)
                log_file = None

    if not logger.handlers or log_file is None:
        # Ensure the logger never emits "no handler" warnings.
        if not any(isinstance(h, logging.NullHandler) for h in logger.handlers):
            logger.addHandler(logging.NullHandler())

    # Remove handlers for other paths so re-configuration doesn't duplicate.
    if log_file is not None:
        for path, handler in list(_HANDLER_REGISTRY.items()):
            if path != log_file:
                logger.removeHandler(handler)
                handler.close()
                del _HANDLER_REGISTRY[path]

    return LoggingSetup(logger=logger, log_file=log_file, error=error)


def shutdown_logging() -> None:
    """Close and remove all MAXAPI handlers. Used in tests and clean exit."""
    logger = logging.getLogger(_LOGGER_NAME)
    for path, handler in list(_HANDLER_REGISTRY.items()):
        logger.removeHandler(handler)
        handler.close()
        del _HANDLER_REGISTRY[path]
