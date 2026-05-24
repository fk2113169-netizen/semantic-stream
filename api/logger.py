"""
SemanticStream -- Cost Savings Dashboard (Terminal Logger)
==========================================================
Prints a formatted dashboard to stdout after every request
showing original vs. compressed token counts and estimated savings.

Token estimation: 1 token ~ 4 characters.
Cost basis:       $5.00 / 1 M input tokens.
"""

import sys
import io

_COST_PER_MILLION_TOKENS = 5.00
_CHARS_PER_TOKEN = 4

# Box-drawing constants (pure ASCII for Windows cp1252 compatibility)
_WIDTH = 60
_H = "-"
_V = "|"
_TL = "+"
_TR = "+"
_BL = "+"
_BR = "+"
_ML = "+"
_MR = "+"


def _estimate_tokens(text: str) -> int:
    """Rough token count: 1 token ~ 4 characters."""
    return max(len(text) // _CHARS_PER_TOKEN, 1)


def log_savings(original: str, compressed: str) -> None:
    """
    Calculate and print a formatted cost-savings dashboard.

    Parameters
    ----------
    original : str
        The raw user prompt before compression.
    compressed : str
        The prompt after compression.
    """
    orig_chars = len(original)
    comp_chars = len(compressed)
    chars_saved = orig_chars - comp_chars

    orig_tokens = _estimate_tokens(original)
    comp_tokens = _estimate_tokens(compressed)
    tokens_saved = orig_tokens - comp_tokens

    if orig_tokens > 0:
        pct_saved = (tokens_saved / orig_tokens) * 100
    else:
        pct_saved = 0.0

    cost_saved = (tokens_saved / 1_000_000) * _COST_PER_MILLION_TOKENS

    # -- Build the dashboard ------------------------------------------------
    bar_inner = _H * (_WIDTH - 2)
    pad = _WIDTH - 4  # inside the box minus the two "| " and " |"

    title = ">> SemanticStream -- Token Savings <<"
    title_padded = title.center(pad)

    output = io.StringIO()
    output.write("\n")
    output.write(f"  {_TL}{bar_inner}{_TR}\n")
    output.write(f"  {_V} {title_padded} {_V}\n")
    output.write(f"  {_ML}{bar_inner}{_MR}\n")
    output.write(_row("Original Length", f"{orig_chars} chars ({orig_tokens} tokens)", pad))
    output.write(_row("Compressed Length", f"{comp_chars} chars ({comp_tokens} tokens)", pad))
    output.write(_row("Length Saved", f"{chars_saved} chars", pad))
    output.write(_row("Tokens Saved", f"{tokens_saved} ({pct_saved:.1f}%)", pad))
    output.write(_row("Est. Cost Saved", f"${cost_saved:.6f}", pad))
    output.write(f"  {_BL}{bar_inner}{_BR}\n")
    output.write("\n")

    # Use sys.stdout.buffer for safe writing on Windows
    try:
        sys.stdout.write(output.getvalue())
        sys.stdout.flush()
    except UnicodeEncodeError:
        sys.stdout.buffer.write(output.getvalue().encode("utf-8", errors="replace"))
        sys.stdout.buffer.flush()


def _row(label: str, value: str, pad: int) -> str:
    """Format a single row inside the box."""
    content = f"{label:<20s}: {value}"
    return f"  {_V} {content:<{pad}} {_V}\n"
