"""Logging: redaction, rotation config, idempotent init, failure handling."""
import logging

from maxapi.core.logging import (
    SecretRedactionFilter,
    configure_logging,
    redact,
    shutdown_logging,
)


def teardown_function(_):
    shutdown_logging()


def test_redact_masks_authorization():
    assert "REDACTED" in redact("Authorization: Bearer abc.def.ghi")
    assert "abc.def.ghi" not in redact("Authorization: Bearer abc.def.ghi")


def test_redact_masks_api_key():
    s = redact("X-API-Key: sk_live_supersecret")
    assert "supersecret" not in s
    assert "REDACTED" in s


def test_redact_masks_password():
    s = redact("password=hunter2")
    assert "hunter2" not in s


def test_redact_masks_private_key_block():
    key = "-----BEGIN RSA PRIVATE KEY-----\nabc\n-----END RSA PRIVATE KEY-----"
    out = redact(key)
    assert "abc" not in out
    assert "REDACTED PRIVATE KEY" in out


def test_configure_logging_creates_file(tmp_path):
    setup = configure_logging(tmp_path / "logs")
    assert setup.error is None
    assert setup.log_file is not None
    assert setup.log_file.exists()


def test_configure_logging_is_idempotent_same_path(tmp_path):
    s1 = configure_logging(tmp_path / "logs")
    s2 = configure_logging(tmp_path / "logs")
    # Same handler object is reused; handler count does not grow.
    handlers_1 = [h for h in s1.logger.handlers if hasattr(h, "baseFilename")]
    handlers_2 = [h for h in s2.logger.handlers if hasattr(h, "baseFilename")]
    assert len(handlers_1) == len(handlers_2) == 1


def test_configure_logging_replaces_handler_on_new_path(tmp_path):
    s1 = configure_logging(tmp_path / "logs-a")
    s2 = configure_logging(tmp_path / "logs-b")
    file_handlers = [h for h in s2.logger.handlers if hasattr(h, "baseFilename")]
    assert len(file_handlers) == 1
    assert "logs-b" in file_handlers[0].baseFilename
    assert s1.log_file != s2.log_file


def test_logging_does_not_propagate_to_root(tmp_path):
    setup = configure_logging(tmp_path / "logs")
    assert setup.logger.propagate is False


def test_logging_file_failure_does_not_raise(tmp_path):
    """Block the log dir with a regular file -> setup reports error, no raise."""
    blocked = tmp_path / "blocked_logs"
    blocked.write_text("x", encoding="utf-8")
    setup = configure_logging(blocked)
    assert setup.error is not None
    # Logger still usable via NullHandler.
    assert any(isinstance(h, logging.NullHandler) for h in setup.logger.handlers)


def test_redaction_filter_applied_to_records(tmp_path):
    setup = configure_logging(tmp_path / "logs")
    setup.logger.info("calling with Authorization: Bearer leakme")
    for h in setup.logger.handlers:
        h.flush()
    contents = setup.log_file.read_text(encoding="utf-8")
    assert "leakme" not in contents
    assert "REDACTED" in contents
