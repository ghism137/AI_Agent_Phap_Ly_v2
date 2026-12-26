"""Write the real address next to each Google search redirect link in blind-lookup files (docs/kiem-danh-muc.md).

Gemini search returns `grounding-api-redirect` links that hide the page. This asks Google only and reads the `Location`
header; the target page is never opened. The real address goes to `url_that`; `url` stays as the model wrote it.
Run it soon after the lookup: these links expire.
Links that failed (network, expired) stay as they are; run again for them.

    cd be; python -m intake.resolve_links ../Data/xu_ly/kiem_cheo/kc_CH2.json
"""

from __future__ import annotations

import http.client
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlsplit

HOST, PATH = "vertexaisearch.cloud.google.com", "/grounding-api-redirect/"


def is_redirect(url: str | None) -> bool:
    return (url or "").startswith(f"https://{HOST}{PATH}")


def real_url(url: str) -> str:
    """Target of one redirect link, or "" when Google no longer knows it or cannot be reached."""
    connection = http.client.HTTPSConnection(HOST, timeout=10)
    try:
        connection.request("GET", urlsplit(url).path)
        return connection.getresponse().getheader("Location") or ""
    except (OSError, http.client.HTTPException):
        return ""
    finally:
        connection.close()


def redirects(lookups: list[dict]) -> list[dict]:
    """Sources still waiting for their real address: `nguon` of ordinary documents, `vbhn` of consolidated texts."""
    sources = [s for x in lookups for key in ("nguon", "vbhn") for s in x.get(key) or []]
    return [s for s in sources if is_redirect(s.get("url")) and not s.get("url_that")]


def main(paths: list[str]) -> int:
    failed = 0
    for path in map(Path, paths):
        lookups = json.loads(path.read_text(encoding="utf-8-sig"))
        waiting = redirects(lookups)
        with ThreadPoolExecutor(4) as pool:
            for source, target in zip(waiting, pool.map(real_url, [s["url"] for s in waiting])):
                if target:
                    source["url_that"] = target
        left = len(redirects(lookups))
        failed += left
        path.write_text(json.dumps(lookups, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{path.name}: giải được {len(waiting) - left}/{len(waiting)}" + (f", còn {left}, chạy lại" if left else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
