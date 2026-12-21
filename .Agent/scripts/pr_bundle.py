"""Gom một PR thành file để model không chạy được `gh` (vd Gemini headless qua agy) vẫn review được.

    python .Agent/scripts/pr_bundle.py 60          # -> .handoff/reviews/pr-60/{meta.json,diff.patch,files.txt}

Chỉ đọc GitHub qua `gh`; không sửa gì trên PR. `.handoff/` không commit.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIELDS = "number,title,body,author,headRefName,baseRefName,state,additions,deletions,changedFiles,files,commits,statusCheckRollup,url"


def gh(*args: str) -> str:
    out = subprocess.run(["gh", *args], capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    if out.returncode:
        sys.exit(f"gh {' '.join(args)}: {out.stderr.strip()}")
    return out.stdout


def main(argv: list[str]) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    if len(argv) != 1 or not argv[0].isdigit():
        sys.exit("cách dùng: python .Agent/scripts/pr_bundle.py <số PR>")
    n = argv[0]
    dest = ROOT / ".handoff" / "reviews" / f"pr-{n}"
    dest.mkdir(parents=True, exist_ok=True)
    meta = json.loads(gh("pr", "view", n, "--json", FIELDS))
    (dest / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    (dest / "diff.patch").write_text(gh("pr", "diff", n), encoding="utf-8")
    files = [f"+{f['additions']:<6} -{f['deletions']:<6} {f['path']}" for f in meta["files"]]
    (dest / "files.txt").write_text("\n".join(files) + "\n", encoding="utf-8")
    print(f"{dest.relative_to(ROOT).as_posix()}  ({meta['changedFiles']} file, +{meta['additions']}/-{meta['deletions']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
