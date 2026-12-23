"""Where the data lives: outside the repository, in a sibling folder `Data/` (issue #17).

Layout of the data root, one folder per kind of work:
    danh_muc/   catalog.csv (documents to download), members.csv (member codes)
    nhap/       files downloaded by hand: quy_pham/, an_le/, giai_dap/, ban_an/, named {id}.* (spec 002, B1)
    xu_ly/      intermediate files of steps B1-B4, one folder per catalog id
    van_ban/    approved documents: {domain}/{doc_type}/ + .meta.json, manifest.jsonl, relations.jsonl
    bieu_mau/   blank legal forms: goc/ (source docx), them/ (added forms), chunk/ (form chunks), metadata/, ra_soat/

`DATA_ROOT` overrides the data root. Without it, the first `Data/` folder found in the parents of the repository is
used, so the same code works from the main checkout and from `.worktrees/<item>/`.
"""

from __future__ import annotations

import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
_SEARCH_LEVELS = 3  # repo/.. and, for .worktrees/<item>, the folder that holds the main checkout
_MARKERS = ("danh_muc", "van_ban", "bieu_mau")


def data_root() -> Path:
    """Data root folder; it may not exist (callers that need files check and fail with a clear message)."""
    configured = os.getenv("DATA_ROOT")
    if configured:
        return Path(configured).expanduser()
    for parent in list(REPO_ROOT.parents)[:_SEARCH_LEVELS]:
        candidate = parent / "Data"
        # Require a known child: on Windows "Data" also matches other folders named "DATA" (case-insensitive).
        if any((candidate / name).is_dir() for name in _MARKERS):
            return candidate
    return REPO_ROOT.parent / "Data"


def catalog_dir() -> Path:
    """`danh_muc/`: catalog.csv and members.csv."""
    return data_root() / "danh_muc"


def inbox_dir() -> Path:
    """`nhap/`: hand-downloaded files, `nhap/{group}/{id}.*`."""
    return data_root() / "nhap"


def work_dir() -> Path:
    """`xu_ly/`: intermediate files of B1-B4, `xu_ly/{id}/`."""
    return data_root() / "xu_ly"


def docs_dir() -> Path:
    """`van_ban/`: approved documents and their manifest."""
    return data_root() / "van_ban"


def forms_dir() -> Path:
    """`bieu_mau/`: blank legal forms (Part I)."""
    return data_root() / "bieu_mau"


def require_dir(path: Path, what: str) -> Path:
    """Return `path` if it is a folder, else raise with a hint about DATA_ROOT."""
    if not path.is_dir():
        raise FileNotFoundError(
            f"{what} not found at {path}. Put the data folder next to the repository (Data/) "
            "or set DATA_ROOT to its location."
        )
    return path
