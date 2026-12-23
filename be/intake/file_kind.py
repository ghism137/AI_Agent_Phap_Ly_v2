"""Classify downloaded files before intake: usable text, scan, mixed, broken font (spec 002 FR-025, T056).

Files live in `nhap/{group}/` and their names start with the catalog id (`AL-20-2018.pdf`). Nothing is modified:
the result is `xu_ly/kiem_dang_file.csv`. A light model then fills the `model_*` columns from the sample text and a
few pages; those columns survive a re-run while the file is unchanged.

    cd be; python -m intake.file_kind
"""

from __future__ import annotations

import csv
import hashlib
import html
import re
import sys
import unicodedata
import zipfile
from collections import Counter
from pathlib import Path

GROUPS = {"quy_pham": "catalog.csv", "an_le": "an_le.csv", "giai_dap": "giai_dap.csv", "ban_an": "ban_an.csv"}
FIELDS = [
    "id", "nhom", "file", "ket_qua", "so_trang", "ky_tu_moi_trang", "trang_can_ocr", "ly_do", "mau_chu",
    "model_ket_qua", "model_ly_do", "sha256",
]
MIN_PAGE_CHARS = 100  # below this a page has no usable text layer
MIN_VI_RATIO = 0.03  # share of letters that only Vietnamese uses; legacy or broken fonts fall below
SCAN_PIXELS = 1_000_000  # one page image this large means the page is a scan
_VI_ONLY = re.compile("[ăđơưĂĐƠƯ\u1ea0-\u1ef9]")


def page_kind(text: str, image_pixels: int) -> str:
    """`chu` text, `anh` image only, `anh_co_chu` scan with an OCR layer, `vo` broken font, `trong` empty or short."""
    text = unicodedata.normalize("NFC", text)
    letters = sum(ch.isalpha() for ch in text)
    scanned = image_pixels >= SCAN_PIXELS
    if letters < MIN_PAGE_CHARS:
        return "anh" if scanned else "trong"
    if scanned:
        return "anh_co_chu"
    return "chu" if len(_VI_ONLY.findall(text)) / letters >= MIN_VI_RATIO else "vo"


def file_kind(pages: list[str]) -> tuple[str, list[int], str]:
    """Combine page kinds into (result, pages that need OCR, reason)."""
    count = Counter(pages)
    ocr = [i for i, kind in enumerate(pages, 1) if kind not in ("chu", "trong")]
    if not ocr:
        return ("chu", [], "mọi trang có chữ") if count["chu"] else ("hong", [], "không có chữ, không có ảnh trang")
    if count["chu"]:
        return "lan_lon", ocr, f"{count['chu']} trang có chữ, {len(ocr)} trang cần OCR"
    if count["vo"]:
        return "loi_font", ocr, "có lớp chữ nhưng không ra chữ Việt"
    if count["anh_co_chu"]:
        return "scan_co_chu", ocr, "ảnh scan kèm lớp chữ do máy khác OCR, không tin được"
    return "scan", ocr, "trang là ảnh, không có lớp chữ"


def _image_pixels(resources) -> int:
    """Total pixels of images on a page, including images nested in form objects."""
    total, stack, seen = 0, [resources], 0
    while stack and seen < 200:
        res = stack.pop()
        res = res.get_object() if res is not None else None
        xobjects = res.get("/XObject") if res else None
        for ref in (xobjects.get_object().values() if xobjects else ()):
            seen += 1
            obj = ref.get_object()
            if obj.get("/Subtype") == "/Image":
                total += int(obj.get("/Width", 0)) * int(obj.get("/Height", 0))
            elif obj.get("/Subtype") == "/Form":
                stack.append(obj.get("/Resources"))
    return total


def _inspect_pdf(path: Path) -> tuple[list[str], list[str]]:
    from pypdf import PdfReader

    texts, kinds = [], []
    for page in PdfReader(path).pages:
        text = page.extract_text() or ""
        texts.append(text)
        kinds.append(page_kind(text, _image_pixels(page.get("/Resources"))))
    return texts, kinds


def _inspect_docx(path: Path) -> tuple[list[str], list[str]]:
    with zipfile.ZipFile(path) as archive:
        xml = archive.read("word/document.xml").decode("utf-8")
        images = [i.file_size for i in archive.infolist() if i.filename.startswith("word/media/")]
    text = html.unescape(" ".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", xml)))
    pixels = SCAN_PIXELS if images and max(images) > 100_000 else 0
    kind = page_kind(text, 0)
    return [text], ["anh" if kind == "trong" and pixels else kind]


def inspect(path: Path) -> dict[str, str]:
    """Result columns for one file. A file that cannot be read is `hong`, never an exception."""
    suffix = path.suffix.lower()
    try:
        head = path.read_bytes()[:8]
        if suffix == ".doc" and head.startswith(b"\xd0\xcf\x11\xe0"):
            return {"ket_qua": "doc_cu", "ly_do": "file .doc, chuyển sang docx ở B1 rồi kiểm lại"}
        if head.startswith(b"%PDF"):
            texts, kinds = _inspect_pdf(path)
        elif head.startswith(b"PK"):
            texts, kinds = _inspect_docx(path)
        else:
            return {"ket_qua": "hong", "ly_do": f"nội dung không phải pdf, docx hay doc (đuôi {suffix})"}
    except Exception as exc:  # any malformed download must end up in the report
        return {"ket_qua": "hong", "ly_do": f"không đọc được: {type(exc).__name__}"}
    result, ocr, reason = file_kind(kinds)
    chars = sum(len(t) for t in texts) // max(len(texts), 1)
    sample = " ".join(next((t for t in texts if t.strip()), "").split())[:200]
    return {
        "ket_qua": result, "so_trang": str(len(kinds)) if head.startswith(b"%PDF") else "",
        "ky_tu_moi_trang": str(chars), "trang_can_ocr": " ".join(map(str, ocr)), "ly_do": reason, "mau_chu": sample,
    }


def match_id(name: str, ids: set[str]) -> str:
    """Catalog id at the start of a file name (`AL-20-2018 trang nguon.html`), or an empty string."""
    match = re.match(r"[A-Z]{2}-[A-Z0-9]+(?:-[0-9]+)?[a-z]?(?![A-Za-z0-9])", name)
    if match and match[0] in ids:
        return match[0]
    return ""


def check_inbox(inbox: Path, catalogs: Path, previous: dict[str, dict[str, str]]) -> list[dict[str, str]]:
    rows = []
    for group, catalog in GROUPS.items():
        with (catalogs / catalog).open(encoding="utf-8-sig", newline="") as handle:
            ids = {row["id"] for row in csv.DictReader(handle)}
        folder = inbox / group
        files = sorted(p for p in folder.iterdir() if p.is_file()) if folder.is_dir() else []
        pages = {match_id(p.name, ids) for p in files if p.suffix.lower() in (".html", ".htm")}
        for path in files:
            if path.suffix.lower() in (".html", ".htm") or path.name.startswith(("~$", ".")):
                continue
            row = dict.fromkeys(FIELDS, "")
            row.update(id=match_id(path.name, ids), nhom=group, file=path.name)
            row["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
            row.update(inspect(path))
            if not row["id"]:
                row["ly_do"] += "; tên file chưa bắt đầu bằng mã trong " + catalog
            elif row["id"] not in pages:
                row["ly_do"] += "; thiếu trang nguồn .html"
            old = previous.get(row["sha256"], {})
            row["model_ket_qua"], row["model_ly_do"] = old.get("model_ket_qua", ""), old.get("model_ly_do", "")
            rows.append(row)
    return rows


def main() -> int:
    from data_paths import catalog_dir, inbox_dir, require_dir, work_dir

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    report = require_dir(work_dir(), "xu_ly/") / "kiem_dang_file.csv"
    previous = {}
    if report.is_file():
        with report.open(encoding="utf-8-sig", newline="") as handle:
            previous = {row["sha256"]: row for row in csv.DictReader(handle)}
    rows = check_inbox(require_dir(inbox_dir(), "nhap/"), catalog_dir(), previous)
    with report.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    for row in rows:  # no document text on the console (spec 001 FR-025)
        print(f"{row['nhom']}/{row['file']}: {row['ket_qua']} ({row['ly_do']})")
    print(f"{len(rows)} file: {dict(Counter(row['ket_qua'] for row in rows))} -> {report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
