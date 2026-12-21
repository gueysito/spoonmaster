"""Portable text hygiene."""

import re
import unicodedata


def plain(value, limit=200):
    if not isinstance(value, str):
        return "Unknown"
    value = "".join(c for c in value if unicodedata.category(c) not in ("Cc", "Cf", "Zl", "Zp"))
    value = re.sub(r"[\[\]()`*_<>]", "", value).strip()
    return value[:limit] or "Unknown"
