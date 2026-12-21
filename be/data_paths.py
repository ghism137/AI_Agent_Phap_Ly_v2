"""Where the data lives: outside the repository, in a sibling folder `Data/` (issue #17).

Layout of the data root:
    Data/DATA/      legacy data (labour law docx, form templates, form dataset)
    Data/DATA_v2/   v2 catalog, inbox, work files, manifest (specs 001, 002)

`DATA_ROOT` overrides the data root; `DATA_V2_ROOT` overrides the v2 folder only. Without `DATA_ROOT`, the first
`Data/` folder found in the parents of the repository is used, so the same code works from the main checkout and from
`.worktrees/<item>/`.
"""

from __future__ import annotations

import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
_SEARCH_LEVELS = 3  # repo/.. and, for .worktrees/<item>, the folder that holds the main checkout


def data_root() -> Path:
    """Data root folder; it may not exist (callers that need files check and fail with a clear message)."""
    configured = os.getenv("DATA_ROOT")
    if configured:
        return Path(configured).expanduser()
    for parent in list(REPO_ROOT.parents)[:_SEARCH_LEVELS]:
        candidate = parent / "Data"
        # Require a known child: on Windows "Data" also matches an old in-repo "DATA/" folder (case-insensitive).
        if (candidate / "DATA").is_dir() or (candidate / "DATA_v2").is_dir():
            return candidate
    return REPO_ROOT.parent / "Data"


def legacy_data_dir() -> Path:
    """Legacy data (former `DATA/` at the repository root)."""
    return data_root() / "DATA"


def v2_data_dir() -> Path:
    """v2 data folder (`DATA_v2`), see specs/002-ingestion-v2/research.md R10."""
    configured = os.getenv("DATA_V2_ROOT")
    return Path(configured).expanduser() if configured else data_root() / "DATA_v2"


def require_dir(path: Path, what: str) -> Path:
    """Return `path` if it is a folder, else raise with a hint about DATA_ROOT."""
    if not path.is_dir():
        raise FileNotFoundError(
            f"{what} not found at {path}. Put the data folder next to the repository (Data/) "
            "or set DATA_ROOT to its location."
        )
    return path
