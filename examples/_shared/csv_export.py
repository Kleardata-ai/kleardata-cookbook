"""Keep scalar cells readable while preventing spreadsheet formula execution."""

from __future__ import annotations


def csv_cell(value: object) -> str:
    """Preserve nulls as blanks and prefix formula-like text with an apostrophe."""
    if value is None:
        return ""
    if type(value) not in (str, int):
        raise TypeError("Expected a string, integer or null field")
    text = str(value)
    if text.startswith(("\t", "\r", "\n")) or text.lstrip(" \t\r\n\ufeff").startswith(
        ("=", "+", "-", "@")
    ):
        return "'" + text
    return text
