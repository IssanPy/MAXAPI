"""PDF report renderer (M12). Converts HTML → PDF via WeasyPrint.

If WeasyPrint is not installed or the system deps are missing, `render_pdf`
raises a clear error with a repair hint — but the caller (report orchestrator)
should preserve the HTML and inform the user rather than fail the whole report.

This satisfies M1 §21: "If PDF generation fails, preserve all successful formats."
"""
from __future__ import annotations

from pathlib import Path

from maxapi.core.exceptions import MaxApiError
from maxapi.reporting.data import ReportData
from maxapi.reporting.html import render_html


class PdfRenderError(MaxApiError):
    code = "PDF_RENDER_ERROR"


def write_pdf(model: ReportData, path: Path) -> Path:
    """Render `model` to PDF at `path`. Raises PdfRenderError on failure."""
    try:
        from weasyprint import HTML  # lazy — optional dependency
    except ImportError as exc:
        raise PdfRenderError(
            f"WeasyPrint is not available: {exc}",
            hint="Install WeasyPrint + system libs: "
                 "sudo apt install libpango-1.0-0 libpangoft2-1.0-0 libcairo2 libgdk-pixbuf-2.0-0",
        ) from exc

    html_str = render_html(model)
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        HTML(string=html_str).write_pdf(str(path))
    except Exception as exc:  # noqa: BLE001
        raise PdfRenderError(
            f"PDF rendering failed: {type(exc).__name__}: {exc}",
            hint="Check that the system libraries for WeasyPrint are installed.",
        ) from exc
    return path
