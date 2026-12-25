"""Official legal sources (spec 001 FR-003, spec 008 FR-002). The only reader of `config/legal_sources.json`."""

from __future__ import annotations

import json
import re
from pathlib import Path
from urllib.parse import urlparse

CONFIG = json.loads((Path(__file__).resolve().parents[1] / "config" / "legal_sources.json").read_text(encoding="utf-8"))
DOMAINS = (*CONFIG["domains"], *CONFIG["approved_domains"])
SOURCE_SITES = CONFIG["source_sites"]


def is_official(url: str | None) -> bool:
    """True for an https link whose host is an official domain or one of its subdomains."""
    try:
        parts = urlparse(url or "")
        host = parts.hostname or ""
    except ValueError:
        return False
    # Browsers read `evil.com\.vbpl.vn` as host evil.com, so a host with any other character is refused.
    if parts.scheme != "https" or not re.fullmatch(r"[a-z0-9.-]+", host):
        return False
    return any(host == d or host.endswith("." + d) for d in DOMAINS)


def source_tier(source_site: str, doc_type: str | None = None) -> int | None:
    """1 or 2; None when the source code is not in the list."""
    site = SOURCE_SITES.get(source_site)
    return site and site.get("tier_by_doc_type", {}).get(doc_type, site["tier"])
