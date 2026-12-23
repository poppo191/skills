"""File names from customer names."""

import re


def slug(text):
    """Lowercase ASCII letters and digits joined by "-"; anything else separates. Raises if nothing is left."""
    out = "-".join(re.findall(r"[a-z0-9]+", text.lower()))
    if not out:
        raise ValueError(f"no usable characters in {text!r}")
    return out
