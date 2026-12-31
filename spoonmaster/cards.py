"""Portable text hygiene."""

import re
import unicodedata


def plain(value, limit=200):
    if not isinstance(value, str):
        return "Unknown"
    value = "".join(c for c in value if unicodedata.category(c) not in ("Cc", "Cf", "Zl", "Zp"))
    value = re.sub(r"[\[\]()`*_<>]", "", value).strip()
    if len(value) > limit:
        if limit <= 3:
            return "." * max(0, limit)
        boundary = max(
            (word.end() for word in re.finditer(r"\S+", value) if word.end() <= limit - 3),
            default=0,
        )
        return value[:boundary] + "..."
    return value or "Unknown"
