"""
SemanticStream — Compression Engine
====================================
Stateless, rule-based prompt compression pipeline.

Pipeline order:
  1. Filler phrase removal   (regex, case-insensitive)
  2. Intent shorthand mapping (longest-match-first)
  3. Whitespace normalization
"""

import re
from typing import List, Tuple

# ---------------------------------------------------------------------------
# Step 1 — Filler phrases to strip (order doesn't matter, all case-insensitive)
# ---------------------------------------------------------------------------
_FILLER_PATTERNS: List[str] = [
    # Multi-word fillers (longest first to avoid partial matches)
    r"\bi\s+would\s+like\s+you\s+to\b",
    r"\bi\s+need\s+you\s+to\b",
    r"\bi\s+want\s+you\s+to\b",
    r"\bcould\s+you\s+please\b",
    r"\bcan\s+you\s+please\b",
    r"\bcould\s+you\b",
    r"\bcan\s+you\b",
    # Single-word fillers
    r"\bplease\b",
    r"\bthank\s+you\b",
    r"\bthanks\b",
    r"\bjust\b",
    r"\bsimply\b",
    r"\bbasically\b",
    r"\bessentially\b",
    r"\bkindly\b",
    r"\bwrite\s+a\s+code\s+for\b",
]

# Pre-compile for performance
_FILLER_REGEXES = [re.compile(p, re.IGNORECASE) for p in _FILLER_PATTERNS]

# ---------------------------------------------------------------------------
# Step 2 — Intent → shorthand mapping (longest phrase first)
# ---------------------------------------------------------------------------
_INTENT_MAP: List[Tuple[str, str]] = [
    # Python-specific
    (r"write\s+a\s+python\s+function\s+that", "[py:gen]"),
    (r"create\s+a\s+python\s+function\s+that", "[py:gen]"),
    (r"write\s+a\s+python\s+function",         "[py:gen]"),
    (r"create\s+a\s+python\s+function",         "[py:gen]"),
    # JavaScript-specific
    (r"write\s+a\s+javascript\s+function\s+that", "[js:gen]"),
    (r"create\s+a\s+javascript\s+function\s+that", "[js:gen]"),
    (r"write\s+a\s+javascript\s+function",         "[js:gen]"),
    (r"create\s+a\s+javascript\s+function",         "[js:gen]"),
    # Generic function
    (r"write\s+a\s+function\s+that", "[fn:gen]"),
    (r"create\s+a\s+function\s+that", "[fn:gen]"),
    (r"write\s+a\s+function",        "[fn:gen]"),
    (r"create\s+a\s+function",        "[fn:gen]"),
    # Testing
    (r"write\s+unit\s+tests?\s+for", "[test:gen]"),
    (r"write\s+tests?\s+for",        "[test:gen]"),
    (r"add\s+tests?\s+for",          "[test:gen]"),
    # Code operations
    (r"optimize\s+this\s+code",   "[opt:code]"),
    (r"optimize\s+the\s+code",    "[opt:code]"),
    (r"refactor\s+this\s+code",   "[refactor:code]"),
    (r"refactor\s+the\s+code",    "[refactor:code]"),
    (r"fix\s+this\s+bug",         "[fix:bug]"),
    (r"fix\s+the\s+bug",          "[fix:bug]"),
    (r"debug\s+this",             "[fix:bug]"),
    (r"explain\s+this\s+code",    "[explain:code]"),
    (r"explain\s+the\s+code",     "[explain:code]"),
    (r"add\s+error\s+handling\s+to", "[add:errhandling]"),
    (r"add\s+error\s+handling",      "[add:errhandling]"),
    (r"convert\s+this\s+to",   "[convert:to]"),
    (r"translate\s+this\s+to", "[translate:to]"),
    (r"optimize\s+the\s+performance\s+of\s+this\s+code", "[opt:perf]"),
    (r"find\s+bugs\s+or\s+security\s+issues\s+in\s+this", "[debug:sec]"),
    (r"write\s+unit\s+tests\s+for\s+this\s+using\s+pytest", "[test:pytest]"),
    (r"explain\s+how\s+this\s+code\s+works", "[explain:dense]"),
]

# Pre-compile (case-insensitive)
_INTENT_REGEXES: List[Tuple[re.Pattern, str]] = [
    (re.compile(r"\b" + pattern + r"\b", re.IGNORECASE), shorthand)
    for pattern, shorthand in _INTENT_MAP
]


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def compress(text: str) -> str:
    """
    Run the full compression pipeline on *text* and return the compressed result.

    Pipeline:
      1. Strip filler phrases
      2. Replace intent phrases with symbolic shorthand
      3. Normalize whitespace
    """
    if not text:
        return text

    result = text

    # Step 1 — filler removal
    for rx in _FILLER_REGEXES:
        result = rx.sub("", result)

    # Step 2 — intent shorthand
    for rx, shorthand in _INTENT_REGEXES:
        result = rx.sub(shorthand, result)

    # Step 3 — whitespace normalization
    result = re.sub(r"\s+", " ", result).strip()

    return result
