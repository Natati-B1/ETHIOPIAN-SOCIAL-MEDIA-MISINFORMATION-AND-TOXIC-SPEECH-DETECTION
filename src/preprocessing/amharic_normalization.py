"""Conservative whitespace normalization for Amharic sentiment data.

Policy version: 1.0

Approved transformations:
- Collapse consecutive whitespace into one ordinary space.
- Strip leading and trailing whitespace.

All other linguistic and expressive content is preserved.
"""

import re
from typing import Optional


def normalize_amharic_text(text: Optional[str]) -> Optional[str]:
    """Normalize whitespace without changing linguistic content.

    Non-string values are returned unchanged so that missing or unexpected
    values can be handled explicitly by the calling pipeline.
    """
    if not isinstance(text, str):
        return text

    return re.sub(r"\s+", " ", text).strip()
