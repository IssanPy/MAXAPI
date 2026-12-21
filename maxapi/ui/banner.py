"""MAXAPI banner — block-letter wordmark + Live-based animation.

Uses rich.live.Live for staged reveal — this is the ONLY correct way to
animate in Rich. Console.print(..., end="\\r") does NOT overwrite lines
in Rich (it still emits newlines), which stacked every frame in an earlier
version. Live owns a refresh region and truly redraws.

Animation is auto-disabled on: non-TTY, narrow terminals, NO_COLOR,
TERM=dumb — so piping / tests / CI never hang.
"""
from __future__ import annotations

import os
import shutil
import sys
import time

from rich.align import Align
from rich.console import Console, Group
from rich.live import Live
from rich.rule import Rule
from rich.text import Text

from maxapi import __author__, __org__, __version__

# Block-letter MAXAPI (ANSI Shadow-style). 6 lines, 48 chars wide.
_WORDMARK = [
    "███╗   ███╗ █████╗ ██╗  ██╗ █████╗ ██████╗ ██╗",
    "████╗ ████║██╔══██╗╚██╗██╔╝██╔══██╗██╔══██╗██║",
    "██╔████╔██║███████║ ╚███╔╝ ███████║██████╔╝██║",
    "██║╚██╔╝██║██╔══██║ ██╔██╗ ██╔══██║██╔═══╝ ██║",
    "██║ ╚═╝ ██║██║  ██║██╔╝ ██╗██║  ██║██║     ██║",
    "╚═╝     ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝     ╚═╝",
]

_SUBTITLE = "Automated API Security Assessment Platform"
_DEVELOPER = "DEVELOPED BY MAX"
_VERSION = f"VERSION {__version__}  ·  {__org__}"
_TAGLINE = "DISCOVER  ·  ASSESS  ·  VERIFY  ·  REPORT"


def _anim_enabled(console: Console) -> bool:
    if not sys.stdout.isatty():
        return False
    if shutil.get_terminal_size().columns < 80:
        return False
    if os.environ.get("NO_COLOR") or os.environ.get("TERM") == "dumb":
        return False
    return True


# ── Static render (no animation) — the fallback ──────────────

def _static_render(console: Console) -> None:
    """Print the whole banner in one shot. No animation, no Live."""
    for line in _WORDMARK:
        console.print(Align.center(Text(line, style="bold cyan")))
    console.print(Align.center(Text(_SUBTITLE, style="bright_cyan")))
    console.print()
    console.print(Align.center(Text(_DEVELOPER, style="bold white")))
    console.print(Align.center(Text(_VERSION, style="white")))
    console.print()
    console.print(Align.center(Rule(style="cyan")))
    console.print(Align.center(Text(_TAGLINE, style="italic grey70")))
    console.print()


# ── Animated render (Live-based) — the primary path ──────────

def _build_frame(
    wordmark_lines: list[Text],
    subtitle: Text | None,
    developer: Text | None,
    version: Text | None,
    tagline: Text | None,
) -> Group:
    """Assemble the current frame as a Rich Group (center-aligned)."""
    parts = [Align.center(line) for line in wordmark_lines]
    if subtitle is not None:
        parts.append(Align.center(subtitle))
    if developer is not None:
        parts.append(Align.center(Text("")))
        parts.append(Align.center(developer))
    if version is not None:
        parts.append(Align.center(version))
    if tagline is not None:
        parts.append(Align.center(Text("")))
        parts.append(Align.center(Rule(style="cyan")))
        parts.append(Align.center(tagline))
    return Group(*parts)


def _animated_render(console: Console) -> None:
    """Staged reveal using rich.live.Live — proper redraw, no stacking."""
    # Convert raw wordmark lines into Text objects we can style progressively
    styled_lines = [Text(line, style="bold cyan") for line in _WORDMARK]

    with Live(
        console=console,
        refresh_per_second=30,
        transient=False,
        screen=False,
        auto_refresh=True,
    ) as live:
        # Frame 1: wordmark only (instant appear — block letters don't
        # typewriter well; the reveal below is the "animation")
        live.update(_build_frame(styled_lines, None, None, None, None))
        time.sleep(0.20)

        # Frame 2: + subtitle (bright cyan)
        live.update(_build_frame(
            styled_lines,
            Text(_SUBTITLE, style="bright_cyan"),
            None, None, None,
        ))
        time.sleep(0.15)

        # Frame 3: + developer + version
        live.update(_build_frame(
            styled_lines,
            Text(_SUBTITLE, style="bright_cyan"),
            Text(_DEVELOPER, style="bold white"),
            Text(_VERSION, style="white"),
            None,
        ))
        time.sleep(0.15)

        # Frame 4: + divider + tagline (final)
        live.update(_build_frame(
            styled_lines,
            Text(_SUBTITLE, style="bright_cyan"),
            Text(_DEVELOPER, style="bold white"),
            Text(_VERSION, style="white"),
            Text(_TAGLINE, style="italic grey70"),
        ))
        time.sleep(0.15)

    # After Live exits, print a blank line so the readiness section has space
    console.print()


def render_banner(console: Console) -> None:
    """Render the branded MAXAPI banner (animated on TTY, static otherwise)."""
    if _anim_enabled(console):
        _animated_render(console)
    else:
        _static_render(console)
