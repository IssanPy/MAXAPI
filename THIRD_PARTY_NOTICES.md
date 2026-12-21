# Third-Party Notices

MAXAPI depends on the following third-party Python packages. Their licenses
are listed here for compliance.

## Runtime dependencies

| Package | Version constraint | License |
|---|---|---|
| typer | >=0.12,<0.13 | MIT |
| rich | >=13.7,<14 | MIT |
| pydantic | >=2.6,<3 | MIT |
| sqlalchemy | >=2.0,<2.1 | MIT |
| httpx | >=0.27,<0.28 | BSD-3-Clause |
| pyyaml | >=6.0,<7 | MIT |
| jinja2 | >=3.1,<4 | BSD-3-Clause |
| weasyprint | >=60.0,<62 | BSD-3-Clause |
| pydyf | >=0.8.0,<0.11 | BSD-3-Clause |

## Development dependencies

| Package | Version constraint | License |
|---|---|---|
| pytest | >=8.0,<9 | MIT |
| pytest-asyncio | >=0.23,<0.24 | Apache-2.0 |
| bandit | >=1.7,<2 | Apache-2.0 |
| pip-audit | >=2.7,<3 | Apache-2.0 |

## Transitive dependencies

WeasyPrint pulls in ~13 transitive dependencies (pillow, fonttools, cffi,
html5lib, cssselect2, tinycss2, pyphen, brotli, zopfli, pycparser, six,
webencodings, pydyf). Their licenses are a mix of MIT, BSD, Apache-2.0, and
PSF (pillow). Run `pip-licenses --format=markdown` for the complete list.

## System libraries (for PDF generation)

- libpango-1.0-0 — LGPL-2.1-or-later
- libpangoft2-1.0-0 — LGPL-2.1-or-later
- libcairo2 — LGPL-2.1-or-later / MPL-1.1
- libgdk-pixbuf-2.0-0 — LGPL-2.1-or-later

These are system packages provided by the OS — installed via apt and
covered by the OS's own license compliance. MAXAPI does not redistribute
them.

## MAXAPI itself

Proprietary — see LICENSE.
